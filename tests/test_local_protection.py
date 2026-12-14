"""Foundation checks with disposable roots and real process/OS boundaries."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

from website_downloader import app as web, busy, dirswap
from website_downloader.artifact_store import atomic_json
from website_downloader.operations_log import OperationsLog, get_log
from website_downloader.settings import load_settings, save_settings
from web_management_fixtures import DeferredThread, ScriptedAdapter, download, web_root


LOCK_WORKER = """
import sys
from website_downloader.busy import hold, BusyError
try:
    token = hold(sys.argv[1], ['site-test'], exclusive=sys.argv[2]=='writer')
except BusyError:
    print('busy', flush=True)
    sys.exit(2)
print('held', flush=True)
sys.stdin.read()
token.release()
"""

CRASH_SWAP = """
import os, sys
from pathlib import Path
from website_downloader import dirswap
root = Path(sys.argv[1]); point = sys.argv[2]
original = dirswap.atomic_json
def checkpoint(path, record):
    if point == 'before_' + record['phase']:
        os._exit(31)
    original(path, record)
    if point == record['phase']:
        os._exit(31)
dirswap.atomic_json = checkpoint
dirswap.swap(root/'.cache/library/rc/job/sites/new', root/'sites/saved', work=root/'.cache/library/swap')
"""


class LocalProtectionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()

    def worker(self, mode):
        worker = subprocess.Popen([sys.executable, "-c", LOCK_WORKER, str(self.root), mode],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(self.stop_worker, worker)
        return worker

    @staticmethod
    def stop_worker(worker):
        if worker.poll() is None:
            worker.kill()
        worker.communicate(timeout=10)

    def test_host_and_browser_origin_guard_all_routes(self):
        client = web.app.test_client()
        for host in ("evil.example", "localhost.evil.example", "192.168.1.4"):
            self.assertEqual(client.get("/", headers={"Host": host}).status_code, 403)
        for host in ("localhost", "127.0.0.1:5001", "[::1]:5001"):
            self.assertEqual(client.get("/", headers={"Host": host}).status_code, 200)
        for headers in ({"Origin": "null"}, {"Origin": "https://evil.example"},
                        {"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"}):
            self.assertEqual(client.post("/start-download", json={}, headers=headers).status_code, 403)
        # Headerless local clients and requests from this origin reach normal validation.
        for headers in ({}, {"Origin": "http://localhost", "Sec-Fetch-Site": "same-origin"},
                        {"Sec-Fetch-Site": "none"}):
            self.assertEqual(client.post("/start-download", json={}, headers=headers).status_code, 400)

    def test_readers_coexist_and_exclude_writer_across_processes(self):
        with busy.hold(self.root, ["site-test"]):
            reader = self.worker("reader")
            self.assertEqual(reader.stdout.readline().strip(), "held")
            blocked = self.worker("writer")
            output, error = blocked.communicate(timeout=10)
            self.assertEqual((blocked.returncode, output.strip()), (2, "busy"), error)
            with self.assertRaises(busy.BusyError):
                busy.hold(self.root, ["site-test"], exclusive=True)
            self.stop_worker(reader)
        with busy.hold(self.root, ["site-test"], exclusive=True):
            blocked = self.worker("reader")
            output, error = blocked.communicate(timeout=10)
            self.assertEqual((blocked.returncode, output.strip()), (2, "busy"), error)

    def test_killed_reader_and_writer_leave_no_permanent_lock(self):
        for mode in ("reader", "writer"):
            with self.subTest(mode=mode):
                worker = self.worker(mode)
                self.assertEqual(worker.stdout.readline().strip(), "held")
                self.stop_worker(worker)
                with busy.hold(self.root, ["site-test"], exclusive=True):
                    pass
        self.assertFalse(list((self.root / ".cache/library/locks/site-test").glob("r-*.lock")))

    def test_multi_key_acquisition_rolls_back_and_release_is_idempotent(self):
        with busy.hold(self.root, ["z"], exclusive=True):
            with self.assertRaises(busy.BusyError):
                busy.hold(self.root, ["a", "z"], exclusive=True)
            token = busy.hold(self.root, ["a"], exclusive=True)
            token.release()
            token.release()
        with self.assertRaises(ValueError):
            busy.hold(self.root, ["../outside"], exclusive=True)

    def test_swap_recovers_real_process_crashes_at_each_checkpoint(self):
        for point in ("prepared", "before_old_moved", "old_moved", "before_committed", "committed"):
            with self.subTest(point=point), tempfile.TemporaryDirectory(dir=self.root) as temporary:
                root = Path(temporary)
                target = root / "sites/saved"
                new = root / ".cache/library/rc/job/sites/new"
                target.mkdir(parents=True)
                new.mkdir(parents=True)
                (target / "index.html").write_text("old")
                (new / "index.html").write_text("new")
                result = subprocess.run([sys.executable, "-c", CRASH_SWAP, str(root), point], capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 31, result.stderr)
                dirswap.recover(root)
                self.assertEqual((target / "index.html").read_text(), "new" if point == "committed" else "old")
                self.assertFalse(list((root / ".cache/library/swap").iterdir()))
                self.assertFalse(new.exists())
                dirswap.recover(root)

    def test_swap_failure_restores_old_and_active_swap_is_not_recovered(self):
        target = self.root / "sites/saved"
        new = self.root / ".cache/library/rc/job/sites/new"
        target.mkdir(parents=True)
        new.mkdir(parents=True)
        (target / "index.html").write_text("old")
        (new / "index.html").write_text("new")
        original = dirswap.retrying_replace
        def fail_publication(source, destination):
            if source == new:
                raise PermissionError("fixture: locked output")
            return original(source, destination)
        with patch.object(dirswap, "retrying_replace", side_effect=fail_publication):
            with self.assertRaises(PermissionError):
                dirswap.swap(new, target, work=self.root / ".cache/library/swap")
        self.assertEqual((target / "index.html").read_text(), "old")
        journal = next((self.root / ".cache/library/swap").glob("*.json"))
        with busy.hold(self.root, ["swap-" + journal.stem], exclusive=True):
            dirswap.recover(self.root)
            self.assertTrue(new.exists())
        dirswap.recover(self.root)
        self.assertTrue(target.is_dir())

    def test_journal_cannot_delete_outside_managed_staging(self):
        outside = self.root / "keep"
        outside.mkdir()
        (outside / "keep.txt").write_text("keep")
        tx = str(uuid.uuid4())
        atomic_json(self.root / (".cache/library/swap/" + tx + ".json"),
                    {"tx": tx, "target": "sites/saved", "new_dir": "keep", "phase": "prepared"})
        with self.assertRaises(ValueError):
            dirswap.recover(self.root)
        self.assertEqual((outside / "keep.txt").read_text(), "keep")

    def test_trash_cleanup_is_confined_to_owned_uuid_directories(self):
        trash = self.root / ".cache/library/trash"
        owned = trash / str(uuid.uuid4())
        owned.mkdir(parents=True)
        (owned / "readonly.txt").write_text("old")
        os.chmod(owned / "readonly.txt", 0o444)
        foreign = trash / "keep"
        foreign.mkdir()
        dirswap.purge_trash(self.root)
        self.assertFalse(owned.exists())
        self.assertTrue(foreign.exists())

    def test_settings_validate_and_persist_without_losing_other_sections(self):
        initial = load_settings(self.root)
        self.assertEqual(initial["warnings"], [])
        save_settings(self.root, {"capture": {"max_states": 4}, "claude": {"model": "sonnet"}})
        save_settings(self.root, {"generation": {"max_components": 31}})
        loaded = load_settings(self.root)
        self.assertEqual(loaded["capture"]["max_states"], 4)
        self.assertEqual(loaded["claude"]["model"], "sonnet")
        self.assertEqual(loaded["generation"]["max_components"], 31)
        before = (self.root / "app-settings.json").read_bytes()
        for changes in ({"unknown": {}}, {"capture": {"url": "https://example.com"}},
                        {"capture": {"parallelism": True}}, {"generation": {"max_contexts": 1.5}},
                        {"claude": {"model": "x&whoami"}}, {"claude": {"consented": 1}}, None):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                save_settings(self.root, changes)
            self.assertEqual((self.root / "app-settings.json").read_bytes(), before)

    def test_unreadable_or_invalid_settings_preserve_file_and_warn(self):
        for content in ("{broken", '{"capture":{"max_states":-1}}', "[]"):
            with self.subTest(content=content):
                path = self.root / "app-settings.json"
                path.write_text(content)
                loaded = load_settings(self.root)
                self.assertTrue(loaded["warnings"])
                self.assertEqual(loaded["capture"]["max_states"], 20)
                self.assertEqual(path.read_text(), content)
        with patch("pathlib.Path.read_text", side_effect=PermissionError):
            self.assertTrue(load_settings(self.root)["warnings"])

    def test_settings_routes_drive_url_only_download_and_reset(self):
        root, client = web_root(self)
        self.assertEqual(client.get("/api/settings").status_code, 200)
        saved = client.put("/api/settings", json={"capture": {"max_states": 3}})
        self.assertEqual(saved.status_code, 200)
        result = download(self, client)
        self.assertEqual(result["options"]["max_states"], 3)
        row = client.get("/api/operations").json["operations"][0]
        self.assertEqual((row["status"], row["kind"]), ("complete", "capture"))
        self.assertEqual(row["status_url"], "/status/" + next(iter(web.download_results)))
        self.assertEqual(client.put("/api/settings", json={"capture": {"max_states": -1}}).status_code, 400)
        self.assertEqual(client.delete("/api/settings").json["capture"]["max_states"], 20)
        self.assertFalse((root / "app-settings.json").exists())

    def test_operations_marks_only_dead_workers_interrupted(self):
        code = """
import sys, uuid
from website_downloader.operations_log import OperationsLog
log=OperationsLog(sys.argv[1]); identifier=str(uuid.uuid4())
log.begin(identifier,'capture','fixture',status_url='/status/'+identifier)
print(identifier,flush=True);sys.stdin.read()
"""
        worker = subprocess.Popen([sys.executable, "-c", code, str(self.root)], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(self.stop_worker, worker)
        identifier = worker.stdout.readline().strip()
        log = OperationsLog(self.root)
        self.assertEqual(log.list_operations()[0]["status"], "processing")
        self.stop_worker(worker)
        self.assertEqual(log.list_operations()[0]["status"], "interrupted")
        self.assertFalse((self.root / ".cache/library/operations" / (identifier + ".json")).exists())
        self.assertEqual(log.list_operations()[0]["status"], "interrupted")

    def test_release_callback_runs_on_failure_and_thread_start_failure(self):
        root, client = web_root(self)
        releases = []
        options = web.CaptureOptions("https://example.com")
        def fail(log, capture_id):
            raise RuntimeError("fixture failure")
        with patch.object(web.threading, "Thread", DeferredThread):
            queued = web._enqueue(options, runner=fail, release=lambda: releases.append("released"))
            self.assertEqual(client.get("/api/operations").json["operations"][0]["status"], "processing")
            DeferredThread.run_all()
        self.assertEqual(releases, ["released"])
        self.assertEqual(client.get(queued["status_url"]).json["status"], "error")
        with patch.object(web.threading, "Thread", side_effect=RuntimeError("cannot start")):
            with self.assertRaises(RuntimeError):
                web._enqueue(options, release=lambda: releases.append("start failure"))
        self.assertEqual(releases, ["released", "start failure"])
        self.assertTrue(all(row["status"] == "error" for row in web.download_results.values()))
        self.assertFalse(list((root / ".cache/library/operations").glob("*.json")))

    def test_explicit_cache_keeps_failure_report_outside_recapture_staging(self):
        from website_downloader.service import capture_with_options
        options = web.CaptureOptions("https://example.com")
        cache = self.root / ".cache/website-downloader"
        with patch.object(ScriptedAdapter, "behavior", "fail"):
            result = capture_with_options(options, sites_dir=self.root / ".cache/library/rc/job/sites",
                                          cache_dir=cache, adapter=ScriptedAdapter(options))
        self.assertIsNone(result.output_dir)
        self.assertTrue(result.report_path.is_relative_to(cache))

    def test_home_tabs_keep_options_and_generation_form_in_their_panels(self):
        page = BeautifulSoup(web.app.test_client().get("/").data, "html.parser")
        self.assertEqual([tab["aria-controls"] for tab in page.select('[role="tab"]')],
                         ["panel-sites", "panel-design-systems", "panel-settings"])
        sites, ds, settings = (page.find(id="panel-" + name) for name in ("sites", "design-systems", "settings"))
        self.assertFalse(sites.has_attr("hidden"))
        self.assertTrue(ds.has_attr("hidden"))
        self.assertTrue(settings.has_attr("hidden"))
        for identifier in ("captureMode", "maxStates", "parallelism", "dsTimeout"):
            self.assertIsNone(sites.find(id=identifier))
            self.assertIsNotNone(settings.find(id=identifier))
        self.assertIsNotNone(ds.find(id="dsForm"))


if __name__ == "__main__":
    unittest.main()
