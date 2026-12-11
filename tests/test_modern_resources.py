import json,tempfile,unittest
from pathlib import Path
from local_site import LocalFixture,local_site
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.browser_capture import BrowserCaptureAdapter

class ModernFixture(LocalFixture):
    def do_GET(self):
        if self.path=="/modern":
            body=b"""<!doctype html><html><head><style id="dynamic"></style><link rel="stylesheet" href="/cycle-a.css"></head><body><h1>Modern</h1><x-open></x-open><x-closed></x-closed>
<picture><source srcset="/image.svg 1x"><img src="/image.svg" srcset="/image.svg 1x, /unused.svg 2x"></picture><canvas width="20" height="20"></canvas>
<script>
document.querySelector('#dynamic').sheet.insertRule('h1 { color: rgb(12, 34, 56); }');
const open=document.querySelector('x-open').attachShadow({mode:'open'});open.innerHTML='<p>Open shadow content</p>';
const sheet=new CSSStyleSheet();sheet.replaceSync('p{color:purple}');open.adoptedStyleSheets=[sheet];
document.querySelector('x-closed').attachShadow({mode:'closed'}).innerHTML='<p>Closed content</p>';
document.querySelector('canvas').getContext('2d').fillRect(0,0,20,20);
</script></body></html>"""
            kind="text/html"
        elif self.path=="/cycle-a.css":body=b'@import "cycle-b.css";h1{border-color:red}';kind="text/css"
        elif self.path=="/cycle-b.css":body=b'@import "cycle-a.css";p{margin:1px}';kind="text/css"
        else:return super().do_GET()
        self.send_response(200);self.send_header("Content-Type",kind);self.end_headers();self.wfile.write(body)

class ModernTests(unittest.TestCase):
    def test_shadow_cssom_canvas_responsive_resources_and_cycle(self):
        with local_site(ModernFixture) as origin,tempfile.TemporaryDirectory() as tmp:
            url=origin+"/modern";options=CaptureOptions(url,max_states=0)
            with BrowserCaptureAdapter(options) as adapter:
                snapshot=adapter.capture(url,"desktop",30)
                self.assertTrue(any(r.body_path and r.body is None for r in snapshot.resources))
                visual=snapshot.documents[0].visual_html
                self.assertIn('shadowrootmode="open"',visual)
                self.assertIn("Open shadow content",visual)
                self.assertIn("color: purple",visual)
                self.assertIn("rgb(12, 34, 56)",visual)
                self.assertIn("data:image/png",visual)
                self.assertIsNone(__import__("bs4").BeautifulSoup(snapshot.documents[0].rendered_html,"html.parser").find("x-open").find("p"))
                self.assertTrue(any(i.get("code")=="closed_shadow_root" for i in snapshot.issues if isinstance(i,dict)))
                self.assertTrue(any(x["visual_only"] for x in snapshot.representations))
                self.assertTrue(any(r.url.endswith("cycle-b.css") for r in snapshot.resources))
                from capture_complete_fixtures import FixtureAdapter
                result=capture_site(options,sites_dir=Path(tmp)/"sites",adapter=FixtureAdapter({url:snapshot}))
                self.assertIn("shadowrootmode",(result.output_dir/"index.html").read_text())
                self.assertTrue((result.output_dir/"analysis/styles.json").exists())
            self.assertFalse(any(r.body_path.exists() for r in snapshot.resources if r.body_path))

class TaintedFixture(LocalFixture):
    image_origin=""
    def do_GET(self):
        if self.path!="/tainted":return super().do_GET()
        body=('<html><body><h1>Canvas visual</h1><img id="source" src="'+self.image_origin+'/image.svg"><canvas width="20" height="20"></canvas><script>const i=document.querySelector("img");i.onload=()=>document.querySelector("canvas").getContext("2d").drawImage(i,0,0);</script></body></html>').encode()
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)

class TaintedTests(unittest.TestCase):
    def test_non_exportable_canvas_uses_real_element_screenshot(self):
        with local_site() as images:
            TaintedFixture.image_origin=images
            with local_site(TaintedFixture) as origin:
                options=CaptureOptions(origin+"/tainted",max_states=0)
                with BrowserCaptureAdapter(options) as adapter:
                    snapshot=adapter.capture(options.url,"desktop",20)
                    self.assertTrue(any(r["kind"]=="canvas" and r["method"]=="screenshot" for r in snapshot.representations))
                    self.assertIn("data:image/png",snapshot.documents[0].visual_html)

class FontFixture(LocalFixture):
    font_body=b""
    def do_GET(self):
        if self.path=="/font.ttf":body=self.font_body;kind="font/ttf"
        elif self.path=="/font-page":
            body=b'<html><head><style>@font-face{font-family:CaptureFont;src:url("/font.ttf") format("truetype")}.icon{font-family:CaptureFont}</style></head><body><p class="icon">&#xea60;</p><h1>Font fixture</h1></body></html>';kind="text/html"
        else:return super().do_GET()
        self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)

class FontTests(unittest.TestCase):
    def test_used_font_is_preserved_and_loads_offline(self):
        import playwright
        from website_downloader.validation import OfflineValidator
        candidates=list((Path(playwright.__file__).parent/"driver/package/lib/vite/traceViewer").glob("*.ttf"))
        self.assertTrue(candidates,"Playwright locked package must contain its bundled icon font")
        FontFixture.font_body=candidates[0].read_bytes()
        with local_site(FontFixture) as origin,tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(origin+"/font-page",max_states=0)
            with BrowserCaptureAdapter(options) as adapter:
                result=capture_site(options,sites_dir=Path(tmp)/"sites",adapter=adapter,validator=OfflineValidator())
            report=json.loads(result.report_path.read_text())
            font=next(r for r in report["resources"] if r["url"].endswith("/font.ttf"))
            self.assertEqual((result.output_dir/font["original_path"]).read_bytes(),FontFixture.font_body)
            self.assertEqual(report["validation"]["status"],"passed",report["validation"])

class RedirectResourcesFixture(LocalFixture):
    def do_GET(self):
        if self.path in ("/style.css","/asset.svg"):
            self.send_response(302);self.send_header("Location","/cdn/theme.css" if self.path=="/style.css" else "/cdn/image.svg");self.end_headers();return
        if self.path=="/redirected-resources":
            body=b'<!doctype html><html><head><link rel="stylesheet" href="/style.css"></head><body><h1>Redirected resources</h1><div class="box"></div><img src="/asset.svg"></body></html>';kind="text/html"
        elif self.path=="/cdn/theme.css":
            body=b'.box{width:40px;height:40px;background-image:url(image.svg);background-size:cover}';kind="text/css"
        else:return super().do_GET()
        self.send_response(200);self.send_header("Content-Type",kind);self.end_headers();self.wfile.write(body)

class RedirectResourceTests(unittest.TestCase):
    def test_css_base_and_aliases_follow_final_resource_url(self):
        from website_downloader.validation import OfflineValidator
        with local_site(RedirectResourcesFixture) as origin,tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(origin+"/redirected-resources",max_states=0)
            with BrowserCaptureAdapter(options) as adapter:
                result=capture_site(options,sites_dir=Path(tmp)/"sites",adapter=adapter,validator=OfflineValidator())
            report=json.loads(result.report_path.read_text())
            css=next(r for r in report["resources"] if r["url"]==origin+"/style.css")
            self.assertEqual(css["final_url"],origin+"/cdn/theme.css")
            self.assertIn(origin+"/style.css",css["aliases"])
            self.assertEqual(report["validation"]["status"],"passed",report["validation"])

class MislabelledFontTests(unittest.TestCase):
    def test_font_served_as_text_is_captured_byte_for_byte(self):
        from pathlib import Path
        from website_downloader.browser_capture import BrowserCaptureAdapter
        from website_downloader.capture import CaptureOptions
        from local_site import LocalFixture,local_site
        # Only a font Chromium can really decode triggers the corruption.
        source=next((p for p in map(Path,('C:/Windows/Fonts/arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/System/Library/Fonts/Supplemental/Arial.ttf')) if p.is_file()),None)
        if source is None:self.skipTest('Nenhuma fonte de sistema disponível.')
        font=source.read_bytes()
        class Mislabelled(LocalFixture):
            def do_GET(self):
                body=font if self.path.startswith('/kit') else b'<style>@font-face{font-family:x;src:url(/kit)}body{font-family:x}</style><body>abc'
                self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        with local_site(Mislabelled) as url,BrowserCaptureAdapter(CaptureOptions('http://example.test',max_states=0,motion_mode='off')) as adapter:
            snapshot=adapter.capture(url,'desktop',25)
            fonts=[r for r in snapshot.resources if r.url.endswith('/kit')]
            self.assertTrue(fonts)
            self.assertEqual(Path(fonts[0].body_path).read_bytes(),font)
            self.assertEqual(fonts[0].content_type,'font/ttf')
