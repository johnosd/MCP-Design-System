"""Serializing observed markup must not acquire resources or run constructors."""
import collections
import threading
import unittest
from http.server import BaseHTTPRequestHandler
from playwright.sync_api import sync_playwright
from local_site import local_site
from website_downloader.browser_scripts import SERIALIZE


class Fixture(BaseHTTPRequestHandler):
    counts=collections.Counter()
    lock=threading.Lock()
    def do_GET(self):
        with self.lock:type(self).counts[self.path]+=1
        if self.path=='/':
            kind='text/html'
            body=b"<html><head><link rel='stylesheet' href='/style.css'></head><body><img src='/image.svg'><x-demo>Reference</x-demo><script>customElements.define('x-demo',class extends HTMLElement{constructor(){super();window.constructed=(window.constructed||0)+1}})</script></body></html>"
        elif self.path=='/style.css':kind,body='text/css',b'body{color:navy}'
        elif self.path=='/image.svg':kind,body='image/svg+xml',b'<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>'
        else:self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type',kind)
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)))
        self.end_headers();self.wfile.write(body)
    def log_message(self,*args):pass


class SerializationTests(unittest.TestCase):
    def test_visual_copy_does_not_reload_images_or_construct_custom_elements(self):
        Fixture.counts=collections.Counter()
        with local_site(Fixture) as origin,sync_playwright() as pw:
            browser=pw.chromium.launch()
            try:
                context=browser.new_context()
                context.route('**/*',lambda route:route.continue_())
                page=context.new_page();page.goto(origin+'/')
                page.wait_for_load_state('networkidle')
                before=page.content();constructed=page.evaluate('window.constructed')
                counts=dict(Fixture.counts)
                for _ in range(5):
                    result=page.evaluate(SERIALIZE)
                    self.assertIn('image.svg',result['html'])
                    self.assertIn('x-demo',result['html'])
                page.wait_for_load_state('networkidle')
                self.assertEqual(page.content(),before)
                self.assertEqual(page.evaluate('window.constructed'),constructed)
                self.assertEqual(dict(Fixture.counts),counts)
            finally:browser.close()
