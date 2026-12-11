import unittest
from bs4 import BeautifulSoup
from website_downloader.offline import rewrite_css,rewrite_html

class OfflineTests(unittest.TestCase):
    def test_media_import_escapes_and_order(self):
        source=r'@import "nested.css" screen; @media(min-width:1px){.x{color:#ff0000;background:url(ima\ge.svg)}}'
        out=rewrite_css(source,"https://a.test/css/main.css",lambda u:"local/"+u.rsplit("/",1)[-1])
        self.assertIn('@import "local/nested.css" screen;',out)
        self.assertIn("color:#ff0000",out)
        self.assertIn("url(local/image.svg)",out)
    def test_original_is_not_mutated_and_missing_links_keep_identity(self):
        html='<html><head><base href="/nested/"></head><body><a href="../other?q=1#part">Next</a><img src="x.svg"><script>bad()</script></body></html>'
        issues=[];changes=[]
        out=rewrite_html(html,"https://a.test/","index.html",{"https://a.test/nested/x.svg":"assets/x.svg"},issues=issues,transformations=changes)
        soup=BeautifulSoup(out,"html.parser")
        self.assertEqual(soup.a["href"],"https://a.test/other?q=1#part")
        self.assertEqual(soup.img["src"],"assets/x.svg")
        self.assertIsNone(soup.script)
        self.assertIn("<script>",html)
        self.assertTrue(changes)
