"""Locked helpers for the feature 006 contracts. Temporary roots, no public network."""
import hashlib
import json
import os
import tempfile
import uuid
from pathlib import Path
from unittest.mock import patch

from website_downloader import app as web
from website_downloader import service
from website_downloader.capture import DocumentSnapshot, PageSnapshot

URL = "https://example.com/reference"
SITE_FOLDER = "example.com_reference"


class ScriptedAdapter:
    behavior = "ok"  # ok | partial | fail

    def __init__(self, options, log_callback=None):
        self.options = options

    def capture(self, url, mode, remaining_seconds):
        if self.behavior == "fail":
            return PageSnapshot(url, url, mode, (), useful=False)
        raw = b"<!doctype html><html><head></head><body><h1>Captured</h1></body></html>"
        issues = ({"code": "fixture_gap", "message": "Lacuna de fixture."},) if self.behavior == "partial" else ()
        # A reference screenshot keeps the "ok" behavior complete, distinct from "partial".
        return PageSnapshot(url, url, mode, (DocumentSnapshot("main", url, url, raw, raw.decode()),),
                            issues=issues, screenshot=b"fixture-screenshot")


class PassingValidator:
    def validate(self, *args):
        return {"status": "passed"}


class ImmediateThread:
    def __init__(self, target=None, args=(), daemon=None, **kwargs):
        self.target, self.args = target, args

    def start(self):
        self.target(*self.args)


class DeferredThread(ImmediateThread):
    pending = []

    def start(self):
        type(self).pending.append(self)

    @classmethod
    def run_all(cls):
        while cls.pending:
            thread = cls.pending.pop(0)
            thread.target(*thread.args)


def web_root(test):
    """Point every collaborator of the web app at a temporary project root."""
    temporary = tempfile.TemporaryDirectory()
    test.addCleanup(temporary.cleanup)
    root = Path(temporary.name).resolve()
    for patcher in (
        patch.object(web, "PROJECT_ROOT", root),
        patch.object(service, "SITES_DIR", root / "sites"),
        patch.object(service, "BrowserCaptureAdapter", ScriptedAdapter),
        patch("website_downloader.validation.OfflineValidator", return_value=PassingValidator()),
    ):
        patcher.start()
        test.addCleanup(patcher.stop)
    ScriptedAdapter.behavior = "ok"
    DeferredThread.pending.clear()
    web.download_results.clear()
    web.message_queues.clear()
    return root, web.app.test_client()


def _finished(test, client, response, expected):
    test.assertEqual(response.status_code, expected, response.get_data(as_text=True))
    return client.get("/status/" + response.json["session_id"]).json


def download(test, client, url=URL, **options):
    with patch.object(web.threading, "Thread", ImmediateThread):
        return _finished(test, client, client.post("/start-download", json={"url": url, **options}), 200)


def recapture(test, client, item_path):
    with patch.object(web.threading, "Thread", ImmediateThread):
        return _finished(test, client, client.post(item_path + "/recapture", json={}), 202)


def sites(test, client):
    response = client.get("/api/library/sites")
    test.assertEqual(response.status_code, 200, response.get_data(as_text=True))
    return {row["name"]: row for row in response.json["sites"]}


def design_systems(test, client):
    response = client.get("/api/library/design-systems")
    test.assertEqual(response.status_code, 200, response.get_data(as_text=True))
    return {row["name"]: row for row in response.json["design_systems"]}


def folders(root):
    return sorted(path.name for path in (root / "sites").iterdir() if path.is_dir())


def snapshot(folder):
    return {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(Path(folder).rglob("*")) if path.is_file()}


def make_directory_link(link, target):
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def generated_design_system(root, capture_id, site_key="example.com"):
    """Same on-disk shape the deterministic generator publishes."""
    folder = root / "design-system" / "original" / site_key
    generation_id = str(uuid.uuid4())
    _write(folder / "design-system.html", "<!doctype html><html lang='pt-BR'><body><h1>Catálogo</h1></body></html>")
    _write(folder / "tokens.css", ":root{--color-accent:#3854c7}\n")
    _write(folder / "tokens.json", "{}")
    _write(folder / "generation-report.json", json.dumps({
        "schema_version": 1, "generation_id": generation_id, "generator_version": "002.1",
        "site_key": site_key, "site_id": site_key,
        "source": {"source_id": capture_id, "kind": "modern", "origin_url": URL}, "status": "complete"}, indent=2))
    names = ("design-system.html", "tokens.css", "tokens.json", "generation-report.json")
    _write(folder / ".design-system-manifest.json", json.dumps({
        "schema_version": 1, "site_key": site_key, "transaction_id": str(uuid.uuid4()),
        "files": {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in names}}))
    return generation_id


def claude_version(root, ds_id, source_generation_id):
    folder = root / "design-system" / "claude" / ds_id
    _write(folder / "design-system.html", "<!doctype html><html><body><h1>Versão</h1></body></html>")
    _write(folder / "changes.md", "Versão de fixture.\n")
    _write(folder / "claude.json", json.dumps({
        "version": 1, "generation_id": str(uuid.uuid4()), "source_generation_id": source_generation_id,
        "capture_id": str(uuid.uuid4()), "model": "claude-fixture", "created_at": "2026-12-12T00:00:00+00:00",
        "live_reference": {"status": "disabled", "reason": None}, "summary": "Versão de fixture."}))
