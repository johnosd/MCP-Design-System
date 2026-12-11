import json,shutil,tempfile,unittest
from pathlib import Path
from playwright.sync_api import sync_playwright
import playwright
from website_downloader.design_system.api import GenerationOptions,generate_design_system
from website_downloader.design_system.source import load_source
from website_downloader.design_system.assets import AssetBundle

def legacy_fixture(root):
    source=root/"source";source.mkdir()
    font=next((Path(playwright.__file__).parent/"driver/package/lib/vite/traceViewer").glob("*.ttf"))
    (source/"font.ttf").write_bytes(font.read_bytes())
    (source/"image.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30"><rect width="30" height="30" fill="red"/></svg>')
    (source/"theme.css").write_text('@font-face{font-family:TestLocal;src:url(font.ttf)}body{font-family:TestLocal;color:rgb(20,30,40);background:rgb(240,245,250)}#hero{padding:12px}button{color:rgb(208,0,0);padding:8px}button::before{content:"+";color:rgb(0,128,0)}')
    (source/"index.html").write_text('<!doctype html><html><head><link rel="stylesheet" href="theme.css"></head><body><section id="hero"><h1>Real reference</h1><button id="cta">Real CTA</button><img src="image.svg"></section><script>document.querySelector("button").textContent="SCRIPT_RAN"</script><form action="https://never.invalid"><input></form></body></html>')
    return source

class ExportTests(unittest.TestCase):
    def test_css_nested_bases_and_blocked_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=legacy_fixture(root);options=GenerationOptions(source,site_url="https://example.com")
            capture=load_source(options);issues=[];bundle=AssetBundle(capture,root/"package",options,issues)
            path=bundle.asset("index.html",capture.contexts[0])
            self.assertTrue((root/"package"/path).is_file())
            css="".join(p.read_text(encoding='utf-8') for p in (root/"package"/"ds-assets").glob("*.css"))
            self.assertIn("data:font/ttf;base64,",css)
            body=(root/"package"/path).read_text(encoding='utf-8')
            self.assertNotIn("<script",body)
            self.assertNotIn("action=",body)
            self.assertNotIn("https://never.invalid",body)
            self.assertFalse(issues,issues)
    def test_real_chromium_generation_and_ported_font(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=legacy_fixture(root)
            result=generate_design_system(GenerationOptions(source,site_url="https://example.com",timeout_seconds=90,max_components=5),
                                         output_root=root/"out",cache_dir=root/"cache")
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            self.assertIsNotNone(result.output_dir,report)
            self.assertTrue(report["validation"]["contexts"],report["validation"])
            sample=next(c for c in report["components"] if c["selector"]=="#cta")
            moved=root/"moved";shutil.copytree(result.output_dir,moved)
            with sync_playwright() as pw:
                browser=pw.chromium.launch()
                page=browser.new_page(java_script_enabled=False)
                page.goto((moved/sample["html_path"]).as_uri())
                page.evaluate("() => document.fonts.ready.then(()=>true)")
                self.assertEqual(page.locator("#cta").inner_text(),"Real CTA")
                info=page.evaluate("() => ({color:getComputedStyle(document.querySelector('#cta')).color,pseudo:getComputedStyle(document.querySelector('#cta'),'::before').content,fonts:[...document.fonts].map(f=>[f.family,f.status])})")
                self.assertEqual(info["color"],"rgb(208, 0, 0)")
                self.assertEqual(info["pseudo"],'"+"')
                self.assertIn(["TestLocal","loaded"],info["fonts"])
                browser.close()

    def test_empty_html_is_not_useful_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"empty";source.mkdir()
            (source/"index.html").write_text("<html><body></body></html>",encoding="utf-8")
            result=generate_design_system(GenerationOptions(source,site_url="https://empty.example"),output_root=root/"out",cache_dir=root/"cache")
            self.assertEqual(result.status,"error")
            self.assertIsNone(result.output_dir)
