import tempfile
import unittest
from pathlib import Path
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.browser_capture import BrowserCaptureAdapter
from website_downloader.downloader import WebsiteDownloader
from local_site import local_site

class BrowserCaptureTests(unittest.TestCase):
    def test_real_main_document_bytes_rendered_and_screenshot(self):
        with local_site() as url, tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(url)
            adapter=BrowserCaptureAdapter(options)
            self.addCleanup(adapter.close)
            snapshot=adapter.capture(url,"desktop",20)
            self.assertIn(b"Before",snapshot.documents[0].raw_body)
            self.assertIn("Rendered by JavaScript",snapshot.documents[0].rendered_html)
            self.assertTrue(snapshot.screenshot.startswith(b"\\x89PNG".decode("unicode_escape").encode("latin1")))
            persistence_adapter=BrowserCaptureAdapter(options)
            self.addCleanup(persistence_adapter.close)
            result=capture_site(options,sites_dir=Path(tmp)/"sites",adapter=persistence_adapter)
            self.assertTrue((result.output_dir/"index.html").is_file())
            self.assertTrue(list((result.output_dir/"assets").glob("*.css")))
    def test_legacy_facade_refuses_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"capture";path.mkdir();(path/"user").write_text("keep")
            downloader=WebsiteDownloader("https://example.test",path)
            with self.assertRaises(FileExistsError):downloader.process()
            self.assertEqual((path/"user").read_text(),"keep")

class RichFixture(__import__("local_site").LocalFixture):
    def do_GET(self):
        bodies={
          "/rich":"""<!doctype html><html><body><h1>Wrapper preserved</h1><div id="scroll" style="height:100px;overflow:auto"><div style="height:500px">Start</div><p id="late">Before</p></div><iframe id="preview" src="/embed/"></iframe><script>setTimeout(()=>document.querySelector('#late').textContent='Late after execution',200);document.querySelector('#scroll').onscroll=()=>document.querySelector('#late').dataset.scrolled='yes'</script></body></html>""",
          "/embed/":"""<html><head><base href="/embed/"></head><body><h2 id="frame">Before frame</h2><img src="image.svg"><iframe id="nested" srcdoc="&lt;p id='n'&gt;Before nested&lt;/p&gt;&lt;script&gt;setTimeout(()=&gt;document.querySelector('p').textContent='Nested rendered late',180)&lt;/script&gt;"></iframe><script>setTimeout(()=>document.querySelector('#frame').textContent='Frame rendered late',180)</script></body></html>"""
        }
        if self.path not in bodies:return super().do_GET()
        body=bodies[self.path].encode()
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)

class RichBrowserTests(unittest.TestCase):
    def test_nested_rendered_frames_and_container_scroll(self):
        with local_site(RichFixture) as origin:
            url=origin+"/rich"
            adapter=BrowserCaptureAdapter(CaptureOptions(url,max_states=0))
            self.addCleanup(adapter.close)
            snapshot=adapter.capture(url,"desktop",30)
            self.assertEqual(len(snapshot.documents),3)
            self.assertIn("Late after execution",snapshot.documents[0].rendered_html)
            self.assertIn('data-scrolled="yes"',snapshot.documents[0].rendered_html)
            self.assertIn("Frame rendered late",snapshot.documents[1].rendered_html)
            self.assertIn("Nested rendered late",snapshot.documents[2].rendered_html)
            self.assertEqual(snapshot.documents[2].source_kind,"srcdoc")
            self.assertIn(b"Before nested",snapshot.documents[2].raw_body)
            self.assertEqual(snapshot.documents[1].base_url,origin+"/embed/")
            with tempfile.TemporaryDirectory() as tmp:
                from capture_complete_fixtures import FixtureAdapter
                result=capture_site(CaptureOptions(url),sites_dir=Path(tmp)/"sites",adapter=FixtureAdapter({url:snapshot}))
                report=__import__("json").loads(result.report_path.read_text())
                docs=report["pages"][0]["modes"]["desktop"]["documents"]
                html=(result.output_dir/docs[0]["offline_path"]).read_text()
                self.assertIn("Wrapper preserved",html)
                self.assertIn('src="d0002.html"',html)
    def test_http_error_and_blocked_screen_are_not_useful(self):
        with local_site() as origin:
            adapter=BrowserCaptureAdapter(CaptureOptions(origin+"/missing"))
            self.addCleanup(adapter.close)
            result=adapter.capture(origin+"/missing","desktop",10)
            self.assertFalse(result.useful)
