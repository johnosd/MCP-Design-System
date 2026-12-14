import json,tempfile,unittest
from dataclasses import replace
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from website_downloader.capture import CaptureOptions,DocumentSnapshot,PageSnapshot,capture_site,canonical_url
from capture_complete_fixtures import FixtureAdapter,reference_page,URL
from local_site import LocalFixture,local_site

def page(url,links):
    html='<html><body><h1 id="part">Graph</h1>'+''.join('<a href="'+link+'">Next</a>' for link in links)+'</body></html>'
    return PageSnapshot(url,url,"desktop",(DocumentSnapshot("main",url,url,html.encode(),html),),links=tuple(urljoin(url,l) for l in links))

class GraphTests(unittest.TestCase):
    def test_defaults_queries_hash_cycles_and_local_links(self):
        root=page(URL,["a?x=1","a?x=2","#part","#/route","https://outside.test/"])
        a,b=URL+"a?x=1",URL+"a?x=2"
        with tempfile.TemporaryDirectory() as tmp:
            sites=Path(tmp)/"sites"
            adapter=FixtureAdapter({URL:root,a:page(a,["/"]),b:page(b,["/deep"])})
            single=capture_site(CaptureOptions(URL),sites_dir=sites,adapter=adapter)
            self.assertEqual(adapter.calls,[(URL,"desktop")])
            adapter=FixtureAdapter({URL:root,a:page(a,["/"]),b:page(b,["/deep"])})
            result=capture_site(CaptureOptions(URL,include_internal=True),sites_dir=sites,adapter=adapter)
            report=json.loads(result.report_path.read_text())
            self.assertEqual(len(report["pages"]),3)
            self.assertTrue(any(p["reason"]=="depth_limit" for p in report["pending"]))
            self.assertTrue(any(p["reason"]=="hash_route_unsupported" for p in report["pending"]))
            html=BeautifulSoup((result.output_dir/"index.html").read_text(),"html.parser")
            self.assertTrue((result.output_dir/html.find_all("a")[0]["href"]).resolve().is_file())
            self.assertEqual(html.find_all("a")[2]["href"],"#part")
            self.assertEqual(html.find_all("a")[3]["href"],URL+"#/route")
            self.assertEqual(html.find_all("a")[4]["href"],"https://outside.test/")
    def test_url_canonicalization_preserves_semantic_query(self):
        self.assertEqual(canonical_url("HTTPS://EXAMPLE.test:443/a/../b?z=1&a=2#part"),"https://example.test/b?z=1&a=2")
        self.assertNotEqual(canonical_url(URL+"?a=1&b=2"),canonical_url(URL+"?b=2&a=1"))
    def test_redirect_final_origin_defines_scope(self):
        final="https://final.test/"
        adapter=FixtureAdapter({URL:replace(page(final,["/a"]),requested_url=URL),final+"a":page(final+"a",[])})
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL,include_internal=True),sites_dir=Path(tmp)/"sites",adapter=adapter)
            report=json.loads(result.report_path.read_text())
            self.assertEqual(report["final_url"],final)
            self.assertEqual(adapter.calls,[(URL,"desktop"),(final+"a","desktop")])

class RedirectFixture(LocalFixture):
    outside=""
    hits=0
    def do_GET(self):
        if self.path=="/redirect":
            self.send_response(302);self.send_header("Location",self.outside+"/outside");self.end_headers();return
        if self.path=="/outside":type(self).hits+=1
        return super().do_GET()

class RedirectBrowserTests(unittest.TestCase):
    def test_later_navigation_refuses_cross_origin_redirect(self):
        from website_downloader.browser_capture import BrowserCaptureAdapter
        from website_downloader.capture import url_origin
        RedirectFixture.hits=0
        with local_site(RedirectFixture) as outside,local_site(RedirectFixture) as origin:
            RedirectFixture.outside=outside
            with BrowserCaptureAdapter(CaptureOptions(origin,max_states=0,motion_mode='off')) as adapter:
                adapter.set_allowed_origin(url_origin(origin))
                try:snapshot=adapter.capture(origin+"/redirect","desktop",10)
                except Exception:snapshot=None
            self.assertEqual(RedirectFixture.hits,0)
            self.assertTrue(snapshot is None or not snapshot.useful)

class ApprovedLimitTests(unittest.TestCase):
    def test_default_five_page_limit(self):
        links=[URL+f"p{i}" for i in range(1,7)]
        adapter=FixtureAdapter({URL:page(URL,links),**{url:page(url,[]) for url in links}})
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL,include_internal=True),sites_dir=Path(tmp)/"sites",adapter=adapter)
            report=json.loads(result.report_path.read_text())
            self.assertEqual(len(report["pages"]),5)
            self.assertEqual(len(adapter.calls),5)
            self.assertEqual(report["stop_reason"],"page_limit")
