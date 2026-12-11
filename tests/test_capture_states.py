import tempfile,unittest
from pathlib import Path
from local_site import LocalFixture,local_site
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.browser_capture import BrowserCaptureAdapter

class StatesFixture(LocalFixture):
    posts=0
    def do_POST(self):
        type(self).posts+=1;self.send_response(500);self.end_headers()
    def do_GET(self):
        if self.path!="/states":return super().do_GET()
        body=b"""<!doctype html><html><head><style>button:hover{box-shadow:0 0 3px red}button:focus{outline:3px solid blue}h1::before{content:'Prefix';color:purple}</style></head><body><h1>States</h1>
<button type="button" aria-expanded="false" aria-controls="menu" onclick="document.querySelector('#menu').hidden=false;this.dataset.open='yes'">Menu</button><div id="menu" hidden>Menu open</div>
<button type="button" role="tab" aria-controls="panel" onclick="document.querySelector('#panel').hidden=false">Tab</button><div id="panel" hidden>Tab panel</div>
<details><summary>Accordion</summary><p>Accordion open</p></details>
<select aria-controls="chosen" onchange="document.querySelector('#chosen').textContent=this.value"><option>a</option><option>b</option></select><p id="chosen">a</p>
<form action="/change" method="post"><input name="x"><button>Save</button></form>
<button type="button" onclick="fetch('/change',{method:'POST'})">Business action</button></body></html>"""
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)

class StateTests(unittest.TestCase):
    def test_classes_isolated_and_no_submission(self):
        StatesFixture.posts=0
        with local_site(StatesFixture) as origin:
            url=origin+"/states"
            adapter=BrowserCaptureAdapter(CaptureOptions(url,max_states=20))
            self.addCleanup(adapter.close)
            snapshot=adapter.capture(url,"desktop",90)
            captured=[s for s in snapshot.states if s.status=="captured"]
            self.assertTrue({"menu","tab","accordion","dropdown","hover","focus"}.issubset({s.action["kind"] for s in captured}))
            self.assertTrue(all(s.screenshot and s.documents for s in captured))
            menu=next(s for s in captured if s.action["kind"]=="menu")
            tab=next(s for s in captured if s.action["kind"]=="tab")
            self.assertIn('data-open="yes"',menu.documents[0].rendered_html)
            self.assertNotIn('data-open="yes"',tab.documents[0].rendered_html)
            self.assertTrue(any(s.status=="ignored" for s in snapshot.states))
            self.assertEqual(StatesFixture.posts,0)
    def test_mobile_no_hover_and_limit_visible(self):
        with local_site(StatesFixture) as origin:
            url=origin+"/states"
            adapter=BrowserCaptureAdapter(CaptureOptions(url,max_states=1))
            self.addCleanup(adapter.close)
            snapshot=adapter.capture(url,"mobile",30)
            self.assertEqual(len([s for s in snapshot.states if s.status=="captured"]),1)
            self.assertTrue(any(s.status=="not_applicable" and s.action["type"]=="hover" for s in snapshot.states))
            self.assertTrue(any(isinstance(i,dict) and i["code"]=="state_limit" for i in snapshot.issues))
