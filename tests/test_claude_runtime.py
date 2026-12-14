"""The exact authored runtime runs by hash in a real sandboxed Chromium page."""
import threading
import unittest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
from website_downloader import app as web
from website_downloader.claude_design import runtime
from web_management_fixtures import claude_version, download, generated_design_system, web_root

HTML = """<!doctype html><html lang='pt-BR'><head><meta name='viewport' content='width=device-width'>
<style>body{font:16px Arial;margin:20px}button{padding:10px} [hidden]{display:none}</style></head><body>
<section data-section='foundations'><h1>Claude runtime</h1></section>
<section data-section='components'><div role='tablist'><button id='tab-a' role='tab' aria-controls='panel-a' aria-selected='true'>A</button><button id='tab-b' role='tab' aria-controls='panel-b' aria-selected='false'>B</button></div>
<div id='panel-a' role='tabpanel'>Panel A</div><div id='panel-b' role='tabpanel'>Panel B</div>
<button id='open' data-ds-open='dialog'>Open dialog</button><dialog id='dialog'><p>Dialog content</p><button data-ds-close>Close dialog</button></dialog>
<button id='menu-button' data-ds-menu aria-expanded='false'>Menu</button><div id='menu' role='menu' hidden><button role='menuitem'>Item one</button><button role='menuitem'>Item two</button></div>
<div class='notice' id='notice-a'>Notice <button data-ds-dismiss>Dismiss</button></div>
<div class='notice' id='notice-b'>Keyboard notice <button data-ds-dismiss>Dismiss keyboard</button></div>
</section><section data-section='example'><form action='/start-download'><button id='submit'>Submit</button></form><a id='link' href='elsewhere.html'>Inert link</a></section></body></html>"""


class ClaudeRuntimeTests(unittest.TestCase):
    def test_mouse_and_keyboard_have_no_network_or_console_errors(self):
        root, client = web_root(self)
        capture = download(self, client)
        generation = generated_design_system(root, capture['capture_id'])
        claude_version(root, 'g-example.com', generation)
        page_path = root / 'design-system/claude/g-example.com/design-system.html'
        page_path.write_text(HTML, encoding='utf-8')
        runtime.inject(page_path)
        server = make_server('127.0.0.1', 0, web.app, threaded=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page()
                errors, requests = [], []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.on('request', lambda request: requests.append(request.url))
                url = f'http://127.0.0.1:{server.server_port}/library-files/claude/g-example.com/design-system.html'
                response = page.goto(url)
                self.assertIn("script-src 'sha256-", response.headers['content-security-policy'])
                self.assertNotIn('allow-same-origin', response.headers['content-security-policy'])
                expect(page.locator('#panel-a')).to_be_visible(); expect(page.locator('#panel-b')).not_to_be_visible()
                page.locator('#tab-a').focus(); page.keyboard.press('ArrowRight')
                expect(page.locator('#panel-b')).to_be_visible()
                page.keyboard.press('Home'); expect(page.locator('#panel-a')).to_be_visible()
                page.locator('#tab-b').click(); expect(page.locator('#panel-b')).to_be_visible()
                page.locator('#open').click(); expect(page.locator('dialog')).to_be_visible()
                page.get_by_role('button', name='Close dialog').click(); expect(page.locator('#open')).to_be_focused()
                page.keyboard.press('Enter'); expect(page.locator('dialog')).to_be_visible()
                page.keyboard.press('Escape'); expect(page.locator('dialog')).not_to_be_visible()
                page.locator('#menu-button').click(); expect(page.locator('#menu')).to_be_visible()
                page.locator('#menu-button').focus(); page.keyboard.press('ArrowDown')
                expect(page.get_by_role('menuitem', name='Item one')).to_be_focused()
                page.keyboard.press('ArrowDown'); expect(page.get_by_role('menuitem', name='Item two')).to_be_focused()
                page.keyboard.press('Escape'); expect(page.locator('#menu')).not_to_be_visible()
                page.locator('#notice-a button').click(); expect(page.locator('#notice-a')).not_to_be_visible()
                page.locator('#notice-b button').focus(); page.keyboard.press('Enter'); expect(page.locator('#notice-b')).not_to_be_visible()
                page.locator('#submit').click(); page.locator('#link').click()
                self.assertEqual(page.url, url)
                self.assertEqual(requests, [url])
                self.assertEqual(errors, [])
                browser.close()
        finally:
            server.shutdown(); server.server_close(); thread.join()


if __name__ == '__main__':
    unittest.main()
