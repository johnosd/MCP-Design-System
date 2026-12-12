"""Contracts of feature 006: managing sites and design systems from the web app."""
import os
import time
import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

from website_downloader import app as web
from web_management_fixtures import (
    URL, SITE_FOLDER, DeferredThread, ScriptedAdapter, claude_version, design_systems, download, folders,
    generated_design_system, make_directory_link, recapture, sites, snapshot, web_root,
)


TABS = ("sites", "design-systems", "settings")
OPTION_FIELDS = ("captureMode", "maxPages", "maxDepth", "timeoutSeconds", "maxStates", "motionMode", "parallelism", "dsTimeout")


class WebManagementContract(unittest.TestCase):
    def assert_minimal_home_with_tabs(self, client):
        # US3/AC1-2, FR-001: DOM contract in contracts/web-api.md
        page = BeautifulSoup(client.get("/").get_data(as_text=True), "html.parser")
        tabs = page.select('[role="tab"]')
        self.assertEqual([tab.get("aria-controls") for tab in tabs], ["panel-" + name for name in TABS])
        panels = {name: page.find(id="panel-" + name) for name in TABS}
        for name, panel in panels.items():
            self.assertIsNotNone(panel, name)
            self.assertEqual(panel.has_attr("hidden"), name != "sites", name)
        for identifier in ("urlInput", "downloadBtn"):
            self.assertIsNotNone(panels["sites"].find(id=identifier), identifier)
        for identifier in OPTION_FIELDS:
            self.assertIsNone(panels["sites"].find(id=identifier), identifier)
            self.assertIsNotNone(panels["settings"].find(id=identifier), identifier)
        self.assertIsNotNone(panels["design-systems"].find(id="dsForm"))

    def test_sites_are_listed_with_origin_and_only_the_chosen_one_is_deleted(self):
        # US1/AC1-3, FR-004, FR-005, FR-006, FR-020, FR-021
        root, client = web_root(self)
        download(self, client)
        download(self, client)
        legacy = root / "sites" / "antigo"
        legacy.mkdir()
        (legacy / "index.html").write_text("<h1>Antigo</h1>", encoding="utf-8")
        interrupted = root / "sites" / "interrompida"
        interrupted.mkdir()
        marker = interrupted / ".publishing"
        marker.write_text("00000000-0000-0000-0000-000000000000", encoding="ascii")
        an_hour_ago = time.time() - 3600
        os.utime(marker, (an_hour_ago, an_hour_ago))

        rows = sites(self, client)
        self.assertEqual(set(rows), {SITE_FOLDER, SITE_FOLDER + "-2", "antigo", "interrompida"})
        self.assertEqual(rows["interrompida"]["quality"], "incomplete")
        first = rows[SITE_FOLDER]
        self.assertEqual((first["origin_url"], first["legacy"]), (URL, False))
        self.assertGreater(first["size_bytes"], 0)
        self.assertEqual((rows["antigo"]["origin_url"], rows["antigo"]["legacy"]), (None, True))

        untouched = snapshot(legacy)
        origin_path = f"/api/library/sites/{rows['antigo']['id']}/origin"
        self.assertEqual(client.put(origin_path, json={"url": "não é url"}).status_code, 400)
        self.assertEqual(client.put(origin_path, json={"url": "https://antigo.example/"}).status_code, 200)
        self.assertEqual(sites(self, client)["antigo"]["origin_url"], "https://antigo.example/")
        self.assertEqual(snapshot(legacy), untouched)
        recorded = client.put(f"/api/library/sites/{first['id']}/origin", json={"url": "https://outro.example/"})
        self.assertEqual(recorded.status_code, 400)

        doomed = root / "sites" / (SITE_FOLDER + "-2")
        outside = root / "fora"
        outside.mkdir()
        (outside / "manter.txt").write_text("manter", encoding="utf-8")
        make_directory_link(doomed / "atalho", outside)
        kept = snapshot(root / "sites" / SITE_FOLDER)
        path = f"/api/library/sites/{rows[SITE_FOLDER + '-2']['id']}"

        self.assertEqual(client.delete(path, json={}).status_code, 400)
        for headers in ({"Origin": "https://evil.example"}, {"Origin": "null"},
                        {"Sec-Fetch-Site": "cross-site"}, {"Host": "evil.example"}):
            refused = client.delete(path, json={"confirm": True}, headers=headers)
            self.assertEqual(refused.status_code, 403, headers)
        self.assertTrue(doomed.is_dir())

        deleted = client.delete(path, json={"confirm": True}, headers={"Origin": "http://localhost"})
        self.assertEqual(deleted.status_code, 200, deleted.get_data(as_text=True))
        self.assertFalse(doomed.exists())
        self.assertEqual((outside / "manter.txt").read_text(encoding="utf-8"), "manter")
        self.assertEqual(snapshot(root / "sites" / SITE_FOLDER), kept)
        self.assertEqual(set(sites(self, client)), {SITE_FOLDER, "antigo", "interrompida"})
        self.assertEqual(client.delete(path, json={"confirm": True}).status_code, 404)
        leftover = client.delete(f"/api/library/sites/{rows['interrompida']['id']}", json={"confirm": True})
        self.assertEqual(leftover.status_code, 200, leftover.get_data(as_text=True))
        self.assertFalse(interrupted.exists())

    def test_saved_settings_drive_download_and_recapture_replaces_only_with_useful_content(self):
        # US3/AC2, SC-002, US1/AC5, FR-002, FR-007, Constitution II
        root, client = web_root(self)
        self.assert_minimal_home_with_tabs(client)
        self.assertEqual(client.put("/api/settings", json={"capture": {"max_states": 3}}).status_code, 200)
        self.assertEqual(client.put("/api/settings", json={"capture": {"max_states": -1}}).status_code, 400)
        first = download(self, client)
        self.assertEqual(first["options"]["max_states"], 3)
        self.assertEqual(client.put("/api/settings", json={"capture": {"max_states": 7}}).status_code, 200)

        folder = root / "sites" / SITE_FOLDER
        (folder / "marca.txt").write_text("antiga", encoding="utf-8")
        path = f"/api/library/sites/{sites(self, client)[SITE_FOLDER]['id']}"
        with patch.object(web.threading, "Thread", DeferredThread):
            queued = client.post(path + "/recapture", json={})
            self.assertEqual(queued.status_code, 202, queued.get_data(as_text=True))
            self.assertEqual(client.delete(path, json={"confirm": True}).status_code, 409)
            DeferredThread.run_all()
        done = client.get("/status/" + queued.json["session_id"]).json
        self.assertEqual((done["replaced"], done["site_path"]), (True, "sites/" + SITE_FOLDER), done)
        self.assertEqual((first["quality"], done["quality"]), ("complete", "complete"), done)
        self.assertEqual(done["options"]["max_states"], 3)
        self.assertNotEqual(done["capture_id"], first["capture_id"])
        self.assertEqual(folders(root), [SITE_FOLDER])
        self.assertFalse((folder / "marca.txt").exists())
        self.assertEqual(client.get(f"/captures/{first['capture_id']}/report").status_code, 404)

        ScriptedAdapter.behavior = "partial"
        partial = recapture(self, client, path)
        self.assertEqual((partial["quality"], partial["replaced"]), ("partial", True), partial)

        ScriptedAdapter.behavior = "fail"
        before = snapshot(folder)
        failed = recapture(self, client, path)
        self.assertEqual((failed["status"], failed["replaced"]), ("error", False), failed)
        self.assertEqual(snapshot(folder), before)
        self.assertEqual(folders(root), [SITE_FOLDER])

    def test_every_kind_of_design_system_is_listed_and_only_the_chosen_one_is_deleted(self):
        # US2/AC1, AC3-5, FR-008, FR-010, FR-014, FR-017
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        legacy = root / "design-system" / "original" / "kindle"
        legacy.mkdir()
        (legacy / "index.html").write_text("<h1>Antigo</h1><script>1</script>", encoding="utf-8")
        composed = root / "design-system" / "new" / "Composto"
        composed.mkdir(parents=True)
        (composed / "design_system.html").write_text("<h1>Composto</h1>", encoding="utf-8")
        claude_version(root, "g-example.com", "00000000-0000-0000-0000-000000000000")

        rows = design_systems(self, client)
        self.assertEqual({name: row["kind"] for name, row in rows.items()},
                         {"example.com": "generated", "kindle": "legacy", "Composto": "composed"})
        generated = rows["example.com"]
        self.assertEqual(generated["id"], "g-example.com")
        self.assertEqual(generated["source_item_id"], sites(self, client)[SITE_FOLDER]["id"])
        self.assertEqual(generated["claude"]["status"], "outdated")
        self.assertIsNone(rows["kindle"]["source_item_id"])
        self.assertIn("manual", rows["kindle"]["warnings"])
        opened = client.get(rows["kindle"]["open_url"])
        self.assertEqual(opened.status_code, 200)
        policy = opened.headers["Content-Security-Policy"]
        opened.close()
        self.assertIn("sandbox", policy)
        self.assertNotIn("allow-same-origin", policy)

        path = "/api/library/design-systems/g-example.com"
        self.assertEqual(client.delete(path, json={}).status_code, 400)
        deleted = client.delete(path, json={"confirm": True})
        self.assertEqual(deleted.status_code, 200, deleted.get_data(as_text=True))
        self.assertFalse((root / "design-system" / "original" / "example.com").exists())
        self.assertFalse((root / "design-system" / "claude" / "g-example.com").exists())
        self.assertTrue((legacy / "index.html").is_file())
        self.assertTrue((composed / "design_system.html").is_file())
        self.assertTrue((root / "sites" / SITE_FOLDER / "index.html").is_file())
        self.assertEqual(set(design_systems(self, client)), {"kindle", "Composto"})


if __name__ == "__main__":
    unittest.main()
