"""Critical catalog runtime: dropdown keyboard access, local CSP and HTTP sandbox.

Modal/tabs/derived toggle/mobile layout are covered by the locked 005 contract.
"""
import tempfile
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path

from flask import Flask
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from ds_limit_fixtures import SQUARE_BODY, SQUARE_CSS, opened, write_site
from website_downloader.design_system.api import GenerationOptions, generate_design_system
from website_downloader.design_system.catalog import catalog_csp
from website_downloader.design_system.web import register_design_system

SITE = "square.example"


@contextmanager
def browsing(path, *, width=1440, height=900, **options):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, **options)
        try:
            page.goto(Path(path).as_uri(), wait_until="load")
            yield page
        finally:
            browser.close()


class CatalogRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        source = write_site(cls.root, css=SQUARE_CSS, body=SQUARE_BODY)
        result = generate_design_system(GenerationOptions(source, site_url="https://" + SITE), output_root=cls.root / "design-system/original",
                                        cache_dir=cls.root / ".cache/design-system")
        cls.catalog = result.output_dir / "design-system.html"
        assert cls.catalog.is_file(), result

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()


    def test_dropdown_opens_with_arrows_navigates_and_escape_returns_focus(self):
        with browsing(self.catalog) as page:
            trigger = page.locator('[data-family="dropdown"] [data-ds-menu]').first
            menu = page.locator('[data-family="dropdown"] [role="menu"]').first
            items = menu.locator('[role="menuitem"]')
            self.assertFalse(menu.is_visible())
            trigger.focus()
            page.keyboard.press("ArrowDown")
            self.assertTrue(menu.is_visible())
            self.assertEqual(trigger.get_attribute("aria-expanded"), "true")
            self.assertTrue(items.first.evaluate("node => node.getRootNode().activeElement === node"))
            page.keyboard.press("ArrowDown")
            self.assertTrue(items.nth(1).evaluate("node => node.getRootNode().activeElement === node"))
            page.keyboard.press("Escape")
            self.assertFalse(menu.is_visible())
            self.assertTrue(trigger.evaluate("node => node.getRootNode().activeElement === node"))
            trigger.click()
            self.assertTrue(menu.is_visible())
            page.mouse.click(5, 5)
            self.assertFalse(menu.is_visible(), "A click outside closes the menu")


    def test_local_file_has_policy_in_meta_and_makes_no_external_request(self):
        policy = catalog_csp(sandbox=False, local=True)
        with opened(self.catalog) as page:
            self.assertEqual(page.evaluate("() => document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]').content"), policy)
            self.assertEqual(page.locator("script").count(), 1)
            self.assertTrue(page.evaluate("() => document.documentElement.hasAttribute('data-ds-ready')"))
            self.assertFalse(page.external_requests)

    def test_http_with_sandbox_runs_only_the_authored_runtime(self):
        app = Flask("runtime")
        register_design_system(app, lambda: self.root)
        server = make_server("127.0.0.1", 0, app, threaded=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        messages = []
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                try:
                    page = browser.new_page()
                    page.on("console", lambda m: messages.append((m.type, m.text)))
                    page.on("pageerror", lambda e: messages.append(("pageerror", str(e))))
                    response = page.goto("http://127.0.0.1:%d/design-system-files/%s/design-system.html" % (server.server_port, SITE), wait_until="load")
                    self.assertEqual(response.headers["content-security-policy"], catalog_csp())
                    self.assertEqual(page.evaluate("() => window.origin"), "null", "The catalog is sandboxed")
                    self.assertTrue(page.evaluate("() => document.documentElement.hasAttribute('data-ds-ready')"))
                    opener = page.locator('[data-family="modal"] [data-ds-open]').first
                    opener.focus()
                    page.keyboard.press("Enter")
                    self.assertTrue(page.locator('[data-family="modal"] dialog').first.evaluate("node => node.open"))
                    page.keyboard.press("Escape")
                    self.assertFalse(page.evaluate("() => window.sourceRan === true"))
                    injected = page.evaluate("""() => { try { const s = document.createElement('script'); s.textContent = 'window.injected = true'; document.body.appendChild(s); } catch (e) {} return window.injected === true; }""")
                    self.assertFalse(injected, "Any other inline script is blocked by the hash policy")
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
        self.assertEqual([m for m in messages if m[0] == "pageerror"], [])
        self.assertEqual([m for m in messages if "Content Security Policy" in m[1] and "injected" not in m[1] and "script" not in m[1].lower()], [], messages)


if __name__ == "__main__":
    unittest.main()
