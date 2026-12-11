import functools,json,shutil,tempfile,threading,unittest
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import playwright
from playwright.sync_api import sync_playwright
from website_downloader.design_system.api import GenerationOptions,generate_design_system
from website_downloader.design_system.render import catalog_theme,contrast

class CatalogTests(unittest.TestCase):
    def theme(self,bg,fg,other=()):
        report={};items=[{"selector":"html > body:nth-child(2)","pseudo":None,"properties":{"background-color":bg,"color":fg}}]
        items.extend({"selector":"h1","properties":{"color":value}} for value in other)
        return catalog_theme({"contexts":[{"context_id":"page/desktop/initial/main","observations":items}]},[],report)
    def test_body_black_on_black_uses_readable_source_text(self):
        result=self.theme("rgb(0, 0, 0)","rgb(0, 0, 0)",["rgb(255, 255, 255)","rgb(236, 0, 80)"])
        self.assertEqual(result["background"],"rgb(0, 0, 0)")
        self.assertEqual(result["color"],"rgb(255, 255, 255)")
        self.assertEqual(result["origin"],"source_text")
        self.assertGreaterEqual(result["contrast_ratio"],4.5)
    def test_legible_source_pair_remains_unchanged(self):
        result=self.theme("rgb(245, 245, 245)","rgb(20, 40, 60)",["rgb(0, 0, 0)"])
        self.assertEqual(result["color"],"rgb(20, 40, 60)")
        self.assertEqual(result["origin"],"source_body")
        self.assertIsNone(result["reason"])
    def test_missing_readable_text_has_explicit_documentation_fallback(self):
        result=self.theme("rgb(0, 0, 0)","rgb(0, 0, 0)")
        self.assertEqual(result["origin"],"documentation_fallback")
        self.assertTrue(result["reason"])
        self.assertGreaterEqual(contrast(result["background"],result["color"]),4.5)
    def test_real_catalog_readable_with_bin_font_in_file_and_http(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=root/"source";source.mkdir()
            font=next((Path(playwright.__file__).parent/"driver/package/lib/vite/traceViewer").glob("*.ttf"))
            shutil.copy2(font,source/"font.bin")
            (source/"theme.css").write_text('@font-face{font-family:BinFixture;src:url(font.bin)}body{background:rgb(0,0,0);color:rgb(0,0,0);font-family:BinFixture}h1,p,button{color:rgb(255,255,255)}',encoding="utf-8")
            (source/"index.html").write_text('<html><head><link rel="stylesheet" href="theme.css"></head><body><section id="hero"><h1>Visible source title</h1><button id="cta">Visible CTA</button></section></body></html>',encoding="utf-8")
            result=generate_design_system(GenerationOptions(source,site_url="https://fixture.example",max_components=4),output_root=root/"out",cache_dir=root/"cache")
            self.assertIsNotNone(result.output_dir)
            report=json.loads(result.report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["presentation"]["catalog"]["origin"],"source_text")
            catalog=result.output_dir/"design-system.html"
            self.assertIn("data:font/ttf;base64,",catalog.read_text(encoding="utf-8"))
            class Quiet(SimpleHTTPRequestHandler):
                def log_message(self,*_):pass
            server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(result.output_dir)))
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                with sync_playwright() as pw:
                    browser=pw.chromium.launch();page=browser.new_page()
                    requests=[]
                    def restrict(route):
                        url=route.request.url;requests.append(url)
                        if url.startswith(("file://",f"http://127.0.0.1:{server.server_port}/")):route.continue_()
                        else:route.abort()
                    page.route("**/*",restrict)
                    for url in (catalog.as_uri(),f"http://127.0.0.1:{server.server_port}/design-system.html"):
                        page.goto(url,wait_until="load");page.evaluate("() => document.fonts.ready")
                        info=page.evaluate("() => ({color:getComputedStyle(document.body).color,bg:getComputedStyle(document.body).backgroundColor,fonts:[...document.fonts].map(f=>[f.family,f.status])})")
                        self.assertGreaterEqual(contrast(info["color"],info["bg"]),4.5,info)
                        self.assertIn(["BinFixture","loaded"],info["fonts"])
                        self.assertTrue(page.locator("h1").is_visible())
                    self.assertFalse([u for u in requests if u.startswith("https://")],requests)
                    browser.close()
            finally:server.shutdown();server.server_close()
