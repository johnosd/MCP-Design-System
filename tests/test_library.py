"""Library integration without touching the user's saved references."""
import json
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from website_downloader import app as web, busy, library
from web_management_fixtures import (DeferredThread, ImmediateThread, SITE_FOLDER, URL,
                                     claude_version, download, generated_design_system, make_directory_link, snapshot, web_root)


class LibraryTests(unittest.TestCase):
    def test_parallel_inventory_reads_do_not_report_their_own_probes_as_busy(self):
        root, _ = web_root(self)
        for name in ('first', 'second'):
            directory = root / 'sites' / name
            directory.mkdir(parents=True)
            (directory / 'index.html').write_text('<h1>Saved</h1>')
        real_hold = library.hold
        def slow_probe(*args, **kwargs):
            token = real_hold(*args, **kwargs)
            # Widen the observed race between independent inventory requests.
            time.sleep(.004)
            return token
        with patch.object(library, 'hold', side_effect=slow_probe), ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda _: library.list_sites(root), range(12)))
        self.assertFalse(any(row['busy'] for result in results for row in result))
        with busy.hold(root, ['site-' + library.item_id('first')]):
            rows = {row['name']: row for row in library.list_sites(root)}
            self.assertTrue(rows['first']['busy'])
            self.assertFalse(rows['second']['busy'])

    def test_legacy_without_metadata_and_recapture_requires_origin(self):
        root, client = web_root(self)
        legacy = root / "sites/old"
        legacy.mkdir(parents=True)
        (legacy / "index.html").write_text("<h1>Old</h1>")
        identifier = library.item_id("old")
        row = client.get("/api/library/sites").json["sites"][0]
        self.assertTrue(row["legacy"])
        path = f"/api/library/sites/{identifier}/recapture"
        self.assertEqual(client.post(path, json={}).json["code"], "origin_required")
        client.put("/api/settings", json={"capture": {"max_states": 2}})
        with patch.object(web.threading, "Thread", ImmediateThread):
            response = client.post(path, json={"url": URL})
        self.assertEqual(response.status_code, 202)
        done = client.get(response.json["status_url"]).json
        self.assertEqual((done["replaced"], done["site_path"], done["options"]["max_states"]),
                         (True, "sites/old", 2))
        self.assertFalse((legacy / "index.html").read_text().startswith("<h1>Old"))

    def test_failed_delete_rename_preserves_item_and_metadata(self):
        root, client = web_root(self)
        legacy = root / "sites/old"
        legacy.mkdir(parents=True)
        (legacy / "index.html").write_text("keep")
        identifier = library.item_id("old")
        client.put(f"/api/library/sites/{identifier}/origin", json={"url": URL})
        before = snapshot(root / "sites")
        with patch.object(library, "retrying_replace", side_effect=PermissionError("fixture locked file")):
            response = client.delete(f"/api/library/sites/{identifier}", json={"confirm": True})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(snapshot(root / "sites"), before)
        self.assertEqual(len(client.get("/api/library/sites").json["sites"]), 1)

    def test_font_serving_and_traversal_are_confined(self):
        root, client = web_root(self)
        download(self, client)
        directory = root / "sites" / SITE_FOLDER
        (directory / "font.woff2").write_bytes(b"fixture font")
        identifier = library.item_id(SITE_FOLDER)
        for name in ("index.html", "font.woff2"):
            response = client.get(f"/library-files/sites/{identifier}/{name}")
            self.assertEqual(response.status_code, 200)
            self.assertIn("script-src 'none'", response.headers["Content-Security-Policy"])
            self.assertNotIn("allow-same-origin", response.headers["Content-Security-Policy"])
            if name.endswith("woff2"):
                self.assertEqual(response.headers["Access-Control-Allow-Origin"], "null")
            response.close()
        response = client.get(f"/library-files/sites/{identifier}/../../app-settings.json")
        self.assertEqual(response.status_code, 404)
        response.close()
        outside = root / "outside"
        outside.mkdir()
        (outside / "index.html").write_text("outside")
        make_directory_link(directory / "link", outside)
        response = client.get(f"/library-files/sites/{identifier}/link/index.html")
        self.assertEqual(response.status_code, 404)
        response.close()

    def test_publishing_visibility_and_top_level_links(self):
        root, client = web_root(self)
        fresh = root / "sites/fresh"
        fresh.mkdir(parents=True)
        marker = fresh / ".publishing"
        marker.write_text("publishing")
        self.assertEqual(client.get("/api/library/sites").json["sites"], [])
        os.utime(marker, (time.time() - 600, time.time() - 600))
        rows = client.get("/api/library/sites").json["sites"]
        self.assertEqual(rows[0]["quality"], "incomplete")
        self.assertIsNone(rows[0]["open_url"])
        self.assertEqual(client.post(f"/api/library/sites/{rows[0]['id']}/recapture", json={}).status_code, 400)
        outside = root / "outside"
        outside.mkdir()
        make_directory_link(root / "sites/shortcut", outside)
        self.assertEqual(len(client.get("/api/library/sites").json["sites"]), 1)
        self.assertEqual(client.delete(f"/api/library/sites/{library.item_id('shortcut')}", json={"confirm": True}).status_code, 404)
        self.assertTrue(outside.exists())

    def test_cli_refuses_server_writer_lock_with_exit_code_two(self):
        root, client = web_root(self)
        captured = download(self, client)
        code = """
import sys
from pathlib import Path
from website_downloader import service
from website_downloader.__main__ import operations_main
service.SITES_DIR=Path(sys.argv[1])/'sites'
raise SystemExit(operations_main(['reprocess',sys.argv[2],'--operation','transform']))
"""
        before = snapshot(root / "sites")
        with busy.hold(root, ["site-" + library.item_id(SITE_FOLDER)], exclusive=True):
            result = subprocess.run([sys.executable, "-c", code, str(root), captured["capture_id"]],
                                    capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("ocupada", result.stderr)
        self.assertEqual(snapshot(root / "sites"), before)

    def test_web_reprocess_keeps_reader_lock_until_worker_finishes(self):
        root, client = web_root(self)
        captured = download(self, client)
        key = "site-" + library.item_id(SITE_FOLDER)
        with patch.object(web.threading, "Thread", DeferredThread):
            response = client.post(f"/captures/{captured['capture_id']}/operations", json={"operation": "transform"})
            self.assertEqual(response.status_code, 202, response.json)
            with self.assertRaises(busy.BusyError):
                busy.hold(root, [key], exclusive=True)
            DeferredThread.run_all()
        self.assertEqual(client.get(response.json["status_url"]).json["status"], "complete")
        with busy.hold(root, [key], exclusive=True):
            pass

    def test_header_cache_refreshes_and_never_reads_the_large_payload(self):
        root, _ = web_root(self)
        report = root / "report.json"
        report.write_text('{"source":{"source_id":"first"},"payload":"' + "x" * 20000 + '"}')
        self.assertEqual(library.read_header(report), {"source": {"source_id": "first"}})
        report.write_text('{"source":{"source_id":"updated"}}')
        self.assertEqual(library.read_header(report)["source"]["source_id"], "updated")

    def test_recapture_keeps_catalog_link_by_site_identity(self):
        root, client = web_root(self)
        first = download(self, client)
        generated_design_system(root, first["capture_id"])
        identifier = library.item_id(SITE_FOLDER)
        with patch.object(web.threading, "Thread", ImmediateThread):
            response = client.post(f"/api/library/sites/{identifier}/recapture", json={})
        second = client.get(response.json["status_url"]).json
        self.assertNotEqual(first["capture_id"], second["capture_id"])
        rows = client.get("/api/library/design-systems").json["design_systems"]
        self.assertEqual(rows[0]["source_item_id"], identifier)
        self.assertEqual(client.get("/api/library/sites").json["sites"][0]["design_systems"],
                         [{"id": "g-example.com", "name": "example.com"}])

    def test_generation_holds_site_and_catalog_until_failure_finishes(self):
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        identifier = library.item_id(SITE_FOLDER)
        before = snapshot(root / "design-system")
        with patch.object(web.threading, "Thread", DeferredThread):
            response = client.post("/design-system-api/generations", json={"source_id": identifier})
            self.assertEqual(response.status_code, 202, response.json)
            for path in (f"/api/library/sites/{identifier}", "/api/library/design-systems/g-example.com"):
                self.assertEqual(client.delete(path, json={"confirm": True}).status_code, 409)
            with patch("website_downloader.design_system.jobs.generate_design_system", side_effect=RuntimeError("fixture failure")):
                DeferredThread.run_all()
        self.assertEqual(snapshot(root / "design-system"), before)
        self.assertEqual(client.get(response.json["status_url"]).json["status"], "error")
        self.assertEqual(client.delete("/api/library/design-systems/g-example.com", json={"confirm": True}).status_code, 200)

    def test_cascade_acquires_all_locks_and_removes_only_linked_catalogs(self):
        root, client = web_root(self)
        capture = download(self, client)
        generation = generated_design_system(root, capture["capture_id"])
        claude_version(root, "g-example.com", generation)
        unrelated = root / "design-system/new/unrelated"
        unrelated.mkdir(parents=True)
        (unrelated / "index.html").write_text("keep")
        identifier = library.item_id(SITE_FOLDER)
        before = snapshot(root / "sites"), snapshot(root / "design-system")
        with busy.hold(root, ["ds-g-example.com"]):
            response = client.delete(f"/api/library/sites/{identifier}", json={"confirm": True, "delete_design_systems": True})
            self.assertEqual(response.status_code, 409)
        self.assertEqual((snapshot(root / "sites"), snapshot(root / "design-system")), before)
        response = client.delete(f"/api/library/sites/{identifier}", json={"confirm": True, "delete_design_systems": True})
        self.assertEqual(response.status_code, 200, response.json)
        self.assertFalse((root / "sites" / SITE_FOLDER).exists())
        self.assertFalse((root / "design-system/original/example.com").exists())
        self.assertFalse((root / "design-system/claude/g-example.com").exists())
        self.assertEqual((unrelated / "index.html").read_text(), "keep")

    def test_default_delete_site_keeps_its_catalog_and_unknown_ids_are_404(self):
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        identifier = library.item_id(SITE_FOLDER)
        response = client.delete(f"/api/library/sites/{identifier}", json={"confirm": True})
        self.assertEqual(response.status_code, 200)
        self.assertTrue((root / "design-system/original/example.com/design-system.html").is_file())
        for ds_id in ("g-outside", "not-registered", "..%2f..%2foutside"):
            self.assertEqual(client.delete(f"/api/library/design-systems/{ds_id}", json={"confirm": True}).status_code, 404)

    def test_cascade_rename_failure_restores_every_item_before_purging(self):
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        identifier = library.item_id(SITE_FOLDER)
        before = snapshot(root / "sites"), snapshot(root / "design-system")
        original = library.retrying_replace
        def fail_second(source, destination):
            if source == root / "design-system/original/example.com":
                raise PermissionError("fixture locked catalog")
            return original(source, destination)
        with patch.object(library, "retrying_replace", side_effect=fail_second):
            response = client.delete(f"/api/library/sites/{identifier}", json={"confirm": True, "delete_design_systems": True})
        self.assertEqual(response.status_code, 409)
        self.assertEqual((snapshot(root / "sites"), snapshot(root / "design-system")), before)

    def test_generation_defaults_and_manual_replacement_warning(self):
        root, client = web_root(self)
        download(self, client)
        client.put("/api/settings", json={"generation": {"max_components": 17}})
        target = root / "design-system/original/example.com"
        target.mkdir(parents=True)
        (target / "design-system.html").write_text("manual")
        resolved = client.post("/design-system-api/resolve", json={"source_id": library.item_id(SITE_FOLDER)})
        self.assertEqual(resolved.status_code, 200, resolved.json)
        self.assertTrue(resolved.json["replaces_manual"])
        self.assertEqual(resolved.json["config"]["max_components"], 17)
        self.assertEqual(client.get("/design-system-api/sources").json["defaults"]["max_components"], 17)

    def test_manual_origin_is_reused_for_legacy_generation_without_editing_source(self):
        root, client = web_root(self)
        legacy = root / "sites/old"
        legacy.mkdir(parents=True)
        (legacy / "index.html").write_text("<h1>Old</h1>")
        identifier = library.item_id("old")
        before = snapshot(legacy)
        self.assertEqual(client.put(f"/api/library/sites/{identifier}/origin", json={"url": URL}).status_code, 200)
        source = client.get("/design-system-api/sources").json["sources"][0]
        self.assertEqual(source["origin_url"], URL)
        self.assertFalse(source["needs_identity"])
        response = client.post("/design-system-api/resolve", json={"source_id": identifier})
        self.assertEqual(response.status_code, 200, response.json)
        self.assertEqual(response.json["site_key"], "example.com")
        self.assertEqual(snapshot(legacy), before)


if __name__ == "__main__":
    unittest.main()
