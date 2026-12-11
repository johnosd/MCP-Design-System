import importlib
import io
import json
import os
import queue
import tempfile
import unittest
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from website_downloader import app as web
from website_downloader import service


class FakeAdapter:
    fail = False
    missing = False
    def __init__(self, options, log_callback=None):
        self.options=options
    def capture(self,url,mode,remaining_seconds):
        from website_downloader.capture import PageSnapshot,DocumentSnapshot,ResourceSnapshot
        if self.fail or self.missing:
            return PageSnapshot(url,url,mode,(),useful=False)
        raw=b'<html><head><link rel="stylesheet" href="/style.css"></head><body><h1>Captured</h1></body></html>'
        return PageSnapshot(url,url,mode,(DocumentSnapshot("main",url,url,raw,raw.decode()),),resources=(ResourceSnapshot("https://example.com/style.css",b"h1 {color: blue}","text/css"),))


class FakeValidator:
    def validate(self,*args):return {"status":"passed"}


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.sites = self.root / "sites"
        for target, value in [("BrowserCaptureAdapter", FakeAdapter), ("CACHE_DIR", self.root / "cache"), ("SITES_DIR", self.sites)]:
            patcher = patch.object(service, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(self.temporary.cleanup)
        patcher=patch("website_downloader.validation.OfflineValidator",return_value=FakeValidator());patcher.start();self.addCleanup(patcher.stop)

    def download(self, **kwargs):
        return service.download_site("https://example.com/reference", log_callback=lambda _: None, **kwargs)

    def test_publishes_html_assets_and_provenance(self):
        destination = self.download()
        self.assertEqual(destination, self.sites / "example.com_reference")
        self.assertTrue((destination / "index.html").is_file())
        self.assertTrue(bool(list((destination / "assets").glob("*.css"))))
        metadata = json.loads((destination / "capture.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["url"], "https://example.com/reference")
        self.assertEqual(metadata["mode"], "desktop")
        self.assertFalse(list(self.root.rglob("capture-*/site")))

    def test_duplicate_never_overwrites_existing_content(self):
        first = self.download()
        (first / "keep.txt").write_text("original")
        second = self.download()
        self.assertEqual(second.name, first.name + "-2")
        self.assertEqual((first / "keep.txt").read_text(), "original")

    def test_mobile_separate_destination_and_device(self):
        desktop = self.download()
        mobile = self.download(mode="mobile", device_name="Pixel 7")
        self.assertEqual(mobile.name, desktop.name + "-mobile")
        self.assertEqual(json.loads((mobile / "capture.json").read_text())["device_name"], "Pixel 7")

    def test_failed_capture_never_published(self):
        existing = self.download()
        with patch.object(FakeAdapter, "fail", True):
            with self.assertRaises(RuntimeError):
                self.download()
        self.assertEqual(list(self.sites.iterdir()), [existing])
        self.assertFalse(list(self.root.rglob("capture-*/site")))

    def test_exception_cleans_staging(self):
        with patch.object(FakeAdapter, "capture", side_effect=RuntimeError("browser failed")):
            with self.assertRaisesRegex(RuntimeError, "browser failed"):
                self.download()
        self.assertEqual(list(self.sites.iterdir()), [])
        self.assertFalse(list(self.root.rglob("capture-*/site")))

    def test_missing_html_is_failure(self):
        with patch.object(FakeAdapter, "missing", True):
            with self.assertRaises(RuntimeError):
                self.download()
        self.assertEqual(list(self.sites.iterdir()), [])

    def test_publication_failure_preserves_other_sites(self):
        original = self.download()
        with patch("website_downloader.artifact_store.shutil.move", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                self.download()
        self.assertEqual(list(self.sites.iterdir()), [original])

    def test_destination_is_independent_of_working_directory(self):
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            destination = self.download()
        finally:
            os.chdir(previous)
        self.assertEqual(destination.parent, self.sites)

    def test_concurrent_reservations_are_unique(self):
        with ThreadPoolExecutor(max_workers=3) as executor:
            results = list(executor.map(lambda _: self.download(), range(3)))
        self.assertEqual(len(set(results)), 3)
        self.assertTrue(all((path / "index.html").exists() for path in results))

    def test_invalid_input_before_creating_directories(self):
        for url in [None, "", 4, "file:///etc/passwd", "javascript:alert(1)", "https://", "http://example.com:invalid", "http://user:password@example.com", "http://bad host"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                service.download_site(url)
        self.assertFalse(self.sites.exists())


class ImmediateThread:
    def __init__(self, target, args, daemon):
        self.target, self.args = target, args

    def start(self):
        self.target(*self.args)


class WebTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)
        web.download_results.clear()
        web.message_queues.clear()
        patches = [
            patch.object(service, "BrowserCaptureAdapter", FakeAdapter),
            patch.object(service, "CACHE_DIR", self.root / "cache"),
            patch.object(web, "PROJECT_ROOT", self.root),
            patch.object(web.threading, "Thread", ImmediateThread),
            patch.object(web, "capture_with_options", side_effect=lambda options,**kw: service.capture_with_options(options,sites_dir=self.root / "sites",validator=FakeValidator(),**kw)),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.client = web.app.test_client()

    def start(self):
        response = self.client.post("/start-download", json={"url": "https://example.com"})
        self.assertEqual(response.status_code, 200)
        return response.json["session_id"]

    def test_web_completion_exposes_saved_path_and_zip_keeps_site(self):
        session = self.start()
        result = self.client.get(f"/status/{session}").json
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["site_path"], "sites/example.com")
        for _ in range(2):
            response = self.client.get(f"/download-file/{session}")
            self.assertEqual(response.status_code, 200)
            with zipfile.ZipFile(io.BytesIO(response.data)) as archive:
                self.assertIn("index.html", archive.namelist())
            response.close()
        self.assertTrue((self.root / result["site_path"] / "index.html").exists())

    def test_sse_late_connection_receives_done_even_without_logs(self):
        session = self.start()
        web.message_queues[session] = queue.Queue()
        response = self.client.get(f"/stream/{session}")
        self.assertIn("event: done\ndata: complete", response.get_data(as_text=True))

    def test_errors_are_reported_and_not_downloadable(self):
        with patch.object(web, "capture_with_options", side_effect=RuntimeError("capture failed")):
            session = self.start()
        self.assertEqual(self.client.get(f"/status/{session}").json["status"], "error")
        self.assertIn("data: error", self.client.get(f"/stream/{session}").get_data(as_text=True))
        self.assertEqual(self.client.get(f"/download-file/{session}").status_code, 404)

    def test_invalid_json_options_and_missing_sessions(self):
        for value in [None, [], {}, {"url": "file:///tmp"}, {"url": "https://example.com", "mode": []}, {"url": "https://example.com", "device_name": 1}]:
            with self.subTest(value=value):
                self.assertEqual(self.client.post("/start-download", json=value).status_code, 400)
        for endpoint in ["status", "stream", "download-file"]:
            self.assertEqual(self.client.get(f"/{endpoint}/unknown").status_code, 404)

    def test_expiration_removes_metadata_only(self):
        session = self.start()
        path = self.root / web.download_results[session]["site_path"]
        web.download_results[session]["finished_at"] = 1
        web._expire_sessions()
        self.assertNotIn(session, web.download_results)
        self.assertTrue((path / "index.html").exists())

    def test_open_browser_waits_for_server_response(self):
        with patch("sys.argv", ["website_downloader.app", "--open-browser"]), patch.object(web, "create_local_server") as create, patch.object(web.threading, "Thread") as thread, patch("urllib.request.urlopen") as ready, patch("webbrowser.open") as open_browser:
            web.main()
            open_browser.assert_not_called()
            thread.return_value.start.assert_called_once()
            thread.call_args.kwargs["target"]()
            ready.assert_called_once_with("http://127.0.0.1:5001", timeout=0.5)
            open_browser.assert_called_once_with("http://127.0.0.1:5001")
            create.assert_called_once_with(web.app, host="127.0.0.1", port=5001)
            create.return_value.serve_forever.assert_called_once_with()
            create.return_value.server_close.assert_called_once_with()

    def test_interface_displays_saved_path_without_auto_zip(self):
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn('id="savedPath"', page)
        self.assertIn("/status/", page)
        self.assertNotIn("triggerDownload", page)
        self.assertIn("Exportar ZIP", page)


if __name__ == "__main__":
    unittest.main()
