import json,tempfile,threading,time,unittest
from pathlib import Path
from unittest.mock import patch
from flask import Flask
from website_downloader.design_system import api
from website_downloader.design_system.web import register_design_system
from website_downloader.design_system.publication import DesignSystemPublisher
from design_system_fixtures import FixtureInspector,FixtureValidator
from capture_fixture_helpers import make_modern
from generation_unit_helpers import isolate_catalog_measurements

class WebTests(unittest.TestCase):
    def setUp(self):
        isolate_catalog_measurements(self)
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);(self.root/"sites").mkdir()
        self.source=make_modern(self.root)
        self.app=Flask(__name__);register_design_system(self.app,lambda:self.root);self.client=self.app.test_client()
        self.source_id=self.client.get("/design-system-api/sources").json["sources"][0]["source_id"]
        self.body={"source_id":self.source_id,"limits":{"max_components":5}}
    def fast_generate(self,options,**kwargs):
        return api.generate_design_system(options,inspector=FixtureInspector(),validator=FixtureValidator(),**kwargs)
    def wait(self,gid):
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            result=self.client.get("/design-system-api/generations/"+gid).json
            if result["status"]!="processing":return result
            time.sleep(.02)
        self.fail("job timeout")
    def start(self):
        with patch("website_downloader.design_system.jobs.generate_design_system",side_effect=self.fast_generate):
            response=self.client.post("/design-system-api/generations",json=self.body)
            self.assertEqual(response.status_code,202,response.json)
            result=self.wait(response.json["generation_id"])
        self.assertEqual(result["status"],"complete",result)
        return response.json,result
    def test_resolve_limits_identity_root_and_readonly_source(self):
        from design_system_fixtures import tree_hashes
        before=tree_hashes(self.source)
        result=self.client.post("/design-system-api/resolve",json=self.body)
        self.assertEqual(result.status_code,200,result.json)
        self.assertEqual(result.json["destination"],"design-system/original/design.example")
        for bad in ({**self.body,"source_dir":"../"},{**self.body,"limits":{"max_contexts":True}},{**self.body,"site_url":"https://other.example"}):
            self.assertEqual(self.client.post("/design-system-api/resolve",json=bad).status_code,400)
        self.assertEqual(self.client.post("/design-system-api/resolve",json={"source_id":"../../"}).status_code,404)
        self.assertEqual(before,tree_hashes(self.source))
        self.assertFalse((self.root/"design-system").exists())
    def test_legacy_identity_needed_and_field_error(self):
        legacy=self.root/"sites/old";legacy.mkdir();(legacy/"index.html").write_text("<h1>Old</h1>")
        sid=next(s["source_id"] for s in self.client.get("/design-system-api/sources").json["sources"] if s["label"]=="old")
        response=self.client.post("/design-system-api/resolve",json={"source_id":sid})
        self.assertEqual(response.status_code,400);self.assertEqual(response.json["field"],"site_url")
        self.assertEqual(self.client.post("/design-system-api/resolve",json={"source_id":sid,"site_url":"https://old.example"}).status_code,200)
    def test_job_replay_manifest_csp_and_restart(self):
        started,result=self.start();gid=started["generation_id"]
        report=self.client.get(result["report_url"])
        self.assertEqual(report.json["generation_id"],gid)
        self.assertEqual(report.json["acceptance"]["status"],"pending")
        summary=result["catalog_summary"];self.assertGreaterEqual(summary["derived_components"],1);self.assertGreaterEqual(summary["extracted_components"],0)
        self.assertEqual(set(summary),{"extracted_components","derived_components","derived_states","tokens","pending","omitted","corrected"})
        evidence=self.client.get(result["evidence_url"]);self.assertEqual(evidence.status_code,200);self.assertIn("script-src 'none'",evidence.headers["Content-Security-Policy"])
        events=self.client.get(started["events_url"]).text
        self.assertIn("event: log",events);self.assertIn("event: progress",events);self.assertIn("event: done",events)
        replay=self.client.get(started["events_url"],headers={"Last-Event-ID":"9999"}).text
        self.assertNotIn("event: log",replay);self.assertIn("event: done",replay)
        catalog=self.client.get(result["catalog_url"])
        self.assertEqual(catalog.status_code,200);self.assertIn("sandbox",catalog.headers["Content-Security-Policy"])
        from website_downloader.design_system.catalog import catalog_csp
        self.assertEqual(catalog.headers["Content-Security-Policy"],catalog_csp())
        self.assertRegex(catalog.headers["Content-Security-Policy"],r"script-src 'sha256-[A-Za-z0-9+/=]+'")
        # Anything that is not the authored catalog keeps scripts off: old catalogs, other files, a changed role.
        target=self.root/"design-system/original/design.example";manifest=target/".design-system-manifest.json"
        saved=manifest.read_text(encoding="utf-8");data=json.loads(saved)
        self.assertEqual(data["artifact_roles"]["design-system.html"]["role"],"catalog-v5")
        self.assertIn("script-src 'none'",self.client.get(result["catalog_url"].replace("design-system.html","evidence.html")).headers["Content-Security-Policy"])
        self.assertIn("script-src 'none'",self.client.get(result["catalog_url"].replace("design-system.html","tokens.json")).headers["Content-Security-Policy"])
        for change in (lambda d:d["artifact_roles"].pop("design-system.html"),lambda d:d["artifact_roles"]["design-system.html"].update(runtime_sha256="0"*64)):
            changed=json.loads(saved);change(changed);manifest.write_text(json.dumps(changed),encoding="utf-8")
            try:self.assertIn("script-src 'none'",self.client.get(result["catalog_url"]).headers["Content-Security-Policy"])
            finally:manifest.write_text(saved,encoding="utf-8")
        self.assertEqual(self.client.get(result["catalog_url"].replace("design-system.html","capture.json")).status_code,404)
        self.assertIn(self.client.get("/design-system-files/design.example/../../secrets").status_code,(400,404))
        app=Flask("restart");register_design_system(app,lambda:self.root);client=app.test_client()
        self.assertEqual(len(client.get("/design-system-api/sites").json["sites"]),1)
        self.assertEqual(client.get(result["catalog_url"]).status_code,200)
        self.assertEqual(client.get(result["report_url"]).json["generation_id"],gid)
        self.assertEqual(client.get(started["status_url"]).status_code,404)
    def test_same_site_reservation_and_external_lock_diagnostic(self):
        release=threading.Event();entered=threading.Event()
        def slow(options,**kwargs):
            entered.set();release.wait(10);return self.fast_generate(options,**kwargs)
        with patch("website_downloader.design_system.jobs.generate_design_system",side_effect=slow):
            started=self.client.post("/design-system-api/generations",json=self.body).json
            try:
                self.assertTrue(entered.wait(3))
                conflict=self.client.post("/design-system-api/generations",json=self.body)
                self.assertEqual(conflict.status_code,409,conflict.json)
            finally:
                release.set();self.wait(started["generation_id"])
        pub=DesignSystemPublisher(self.root/"design-system/original",self.root/".cache/design-system")
        with pub.transaction("design.example"):
            response=self.client.post("/design-system-api/generations",json=self.body)
            result=self.wait(response.json["generation_id"])
            self.assertEqual(result["status"],"error");self.assertEqual(result["code"],"site_busy")
            self.assertEqual(self.client.get(result["report_url"]).json["status"],"error")
    def test_real_app_registration_preserves_capture_routes(self):
        from website_downloader import app as web
        with patch.object(web,"PROJECT_ROOT",self.root):
            client=web.app.test_client()
            html=client.get("/").text
            self.assertIn('id="captureForm"',html);self.assertIn('id="dsForm"',html)
            self.assertIn('id="generateAfterDownloadBtn"',html)
            self.assertEqual(len(client.get("/design-system-api/sources").json["sources"]),1)
            self.assertEqual(client.post("/start-download",json={"url":"file:///etc/passwd"}).status_code,400)
