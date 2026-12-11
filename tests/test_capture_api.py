import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from website_downloader import app as web,service
from test_downloader import FakeAdapter,FakeValidator,ImmediateThread

class CaptureApiTests(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup);self.root=Path(temporary.name)
        web.download_results.clear();web.message_queues.clear()
        for p in (patch.object(web,"PROJECT_ROOT",self.root),patch.object(web.threading,"Thread",ImmediateThread),
                  patch.object(web,"capture_with_options",side_effect=lambda options,**kw:service.capture_with_options(options,sites_dir=self.root/"sites",adapter=FakeAdapter(options),validator=FakeValidator(),**kw))):
            p.start();self.addCleanup(p.stop)
        self.client=web.app.test_client()
    def test_partial_sse_and_persistent_report_after_session_reset(self):
        response=self.client.post("/start-download",json={"url":"https://example.com","mode":"both","max_states":0})
        self.assertEqual(response.status_code,200)
        session=response.json["session_id"];cid=response.json["capture_id"]
        result=self.client.get("/status/"+session).json
        self.assertEqual(result["quality"],"partial")
        self.assertEqual(result["status"],"complete")
        self.assertEqual(result["capture_id"],cid)
        self.assertIn("data: complete",self.client.get("/stream/"+session).get_data(as_text=True))
        report=self.client.get(result["report_url"]).json
        self.assertEqual(report["acceptance"]["status"],"pending")
        path=report["pages"][0]["modes"]["desktop"]["documents"][0]["offline_path"]
        artifact=self.client.get(f"/captures/{cid}/artifacts/{path}")
        self.assertEqual(artifact.status_code,200)
        self.assertIn("attachment",artifact.headers["Content-Disposition"])
        self.assertIn("sandbox",artifact.headers["Content-Security-Policy"]);artifact.close()
        for path in ("../outside","originals/../../../../outside"):
            self.assertEqual(self.client.get(f"/captures/{cid}/artifacts/{path}").status_code,404)
        web.download_results.clear();web.message_queues.clear()
        self.assertEqual(self.client.get(result["report_url"]).status_code,200)
        archive=self.client.get(f"/captures/{cid}/archive");self.assertEqual(archive.status_code,200);archive.close()
        self.assertTrue((self.root/result["site_path"]/"index.html").is_file())
    def test_invalid_options_never_start_worker(self):
        for patch_data in ({"max_pages":True},{"include_internal":1},{"max_depth":-1},{"timeout_seconds":float("nan")},{"max_states":1.5}):
            with self.subTest(value=patch_data):
                response=self.client.post("/start-download",json={"url":"https://example.com",**patch_data})
                self.assertEqual(response.status_code,400)
        self.assertFalse((self.root/"sites").exists())
