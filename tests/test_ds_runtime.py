"""The catalog's own behaviour in real Chromium: keyboard, reduced motion, derived toggle, HTTP sandbox and local file (feature 005, US3)."""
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
CONTRAST = """(host) => {
  const root = host.shadowRoot;
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  const rgba = (value) => { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = value; ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const blend = (top, bottom) => [0, 1, 2].map((i) => top[i] * top[3] + bottom[i] * (1 - top[3])).concat([1]);
  const up = (el) => el.parentElement || (el.getRootNode() instanceof ShadowRoot ? el.getRootNode().host : null);
  const background = (el) => { const layers = []; for (let n = el; n; n = up(n)) { const c = rgba(getComputedStyle(n).backgroundColor); if (c[3] > 0) { layers.push(c); if (c[3] > .999) break; } }
    let acc = layers.length && layers[layers.length - 1][3] > .999 ? layers.pop() : [255, 255, 255, 1];
    while (layers.length) acc = blend(layers.pop(), acc); return acc; };
  const faded = (el) => { for (let n = el; n; n = up(n)) if (Number(getComputedStyle(n).opacity) < 1) return true; return false; };
  const out = [];
  for (const el of root.querySelectorAll('*')) {
    const own = Array.from(el.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).length;
    if (!own || !el.getClientRects().length || el.closest('[disabled],.is-disabled') || faded(el)) continue;
    const fg = rgba(getComputedStyle(el).color), bg = background(el);
    const a = lum(blend(fg, bg)), b = lum(bg), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    out.push({text: el.textContent.trim().slice(0, 30), ratio: Math.round(ratio * 100) / 100});
  }
  return out;
}"""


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

    def test_modal_opens_with_enter_and_space_closes_with_escape_and_returns_focus(self):
        with browsing(self.catalog) as page:
            self.assertTrue(page.evaluate("() => document.documentElement.hasAttribute('data-ds-ready')"))
            opener = page.locator('[data-family="modal"] [data-ds-open]').first
            dialog = page.locator('[data-family="modal"] dialog').first
            for key in ("Enter", "Space"):
                opener.focus()
                page.keyboard.press(key)
                self.assertTrue(dialog.evaluate("node => node.open"), key)
                page.keyboard.press("Escape")
                self.assertFalse(dialog.evaluate("node => node.open"))
                self.assertTrue(opener.evaluate("node => node.getRootNode().activeElement === node"), "Focus goes back to the opener")
            opener.focus()
            page.keyboard.press("Enter")
            dialog.locator("[data-ds-close]").first.focus()
            page.keyboard.press("Enter")
            self.assertFalse(dialog.evaluate("node => node.open"))
            self.assertTrue(opener.evaluate("node => node.getRootNode().activeElement === node"))

    def test_tabs_follow_arrows_home_and_end_and_skip_nothing_by_mouse(self):
        with browsing(self.catalog) as page:
            tabs = page.locator('[data-family="tabs"] [role="tab"]')
            panels = page.locator('[data-family="tabs"] [role="tabpanel"]')
            tabs.first.focus()
            selected = lambda: [tabs.nth(i).get_attribute("aria-selected") for i in range(3)]
            page.keyboard.press("End")
            self.assertEqual(selected(), ["false", "false", "true"])
            self.assertTrue(panels.nth(2).is_visible())
            self.assertFalse(panels.nth(0).is_visible())
            page.keyboard.press("ArrowRight")
            self.assertEqual(selected(), ["true", "false", "false"], "Arrows wrap around")
            page.keyboard.press("Home")
            page.keyboard.press("ArrowLeft")
            self.assertEqual(selected(), ["false", "false", "true"])
            tabs.nth(1).click()
            self.assertEqual(selected(), ["false", "true", "false"])
            self.assertEqual(tabs.nth(1).get_attribute("tabindex"), "0")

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

    def test_notice_can_be_closed_and_shown_again_by_keyboard(self):
        with browsing(self.catalog) as page:
            notice = page.locator('[data-family="notice"] .notice').first
            close = page.locator('[data-family="notice"] [data-ds-dismiss]').first
            show = page.locator('[data-family="notice"] [data-ds-show]').first
            self.assertTrue(notice.is_visible())
            self.assertFalse(show.is_visible())
            close.focus()
            page.keyboard.press("Enter")
            self.assertFalse(notice.is_visible())
            self.assertTrue(show.is_visible())
            self.assertTrue(show.evaluate("node => node.getRootNode().activeElement === node"))
            page.keyboard.press("Enter")
            self.assertTrue(notice.is_visible())
            self.assertFalse(show.is_visible())

    def test_frozen_states_are_not_reachable_by_keyboard(self):
        with browsing(self.catalog) as page:
            reachable = page.evaluate("""() => { const out = [];
              const inert = (el) => { for (let n = el; n; n = n.parentElement || (n.getRootNode() instanceof ShadowRoot ? n.getRootNode().host : null)) if (n.hasAttribute('inert')) return true; return false; };
              for (const host of document.querySelectorAll('[data-ds-sample]')) { const state = host.closest('[data-state]');
                if (!state || state.dataset.state === 'default' || !host.shadowRoot) continue;
                for (const el of host.shadowRoot.querySelectorAll('button,input,select,textarea,[tabindex]'))
                  if (!inert(el)) out.push(state.dataset.state + ':' + el.tagName); }
              return out; }""")
            self.assertEqual(reachable, [])

    def test_reduced_motion_removes_transitions_and_loops(self):
        with browsing(self.catalog, reduced_motion="reduce") as page:
            names = page.evaluate("""() => Array.from(document.querySelectorAll('[data-family="loader"] [data-ds-sample]')).flatMap((host) =>
              Array.from(host.shadowRoot.querySelectorAll('.ring,.bar i,.skel i')).map((el) => getComputedStyle(el).animationName))""")
            self.assertGreaterEqual(len(names), 3)
            self.assertEqual(set(names), {"none"}, "Loaders show one still frame")
            transition = page.evaluate("""() => getComputedStyle(document.querySelector('[data-family="button"] [data-variant][data-origin="derived"] [data-ds-sample]').shadowRoot.querySelector('.btn')).transitionDuration""")
            self.assertEqual(transition, "0s")
        with browsing(self.catalog) as page:
            ring = page.evaluate("""() => getComputedStyle(document.querySelector('[data-family="loader"] [data-ds-sample]').shadowRoot.querySelector('.ring')).animationName""")
            self.assertEqual(ring, "ds-spin")

    def test_derived_toggle_hides_and_shows_derived_items_only(self):
        with browsing(self.catalog) as page:
            toggle = page.locator('input[data-ds-toggle="derived"]')
            derived_family = page.locator('[data-family="table"]')
            extracted = page.locator('[data-family="button"] [data-variant][data-origin="extracted"]').first
            derived_state = page.locator('[data-family="button"] [data-state="disabled"]').first
            self.assertTrue(toggle.is_checked())
            self.assertTrue(derived_family.is_visible() and derived_state.is_visible())
            toggle.uncheck()
            self.assertFalse(derived_family.is_visible())
            self.assertFalse(derived_state.is_visible())
            self.assertTrue(extracted.is_visible())
            toggle.check()
            self.assertTrue(derived_family.is_visible() and derived_state.is_visible())

    def test_derived_components_meet_aa_contrast(self):
        with browsing(self.catalog) as page:
            failures, seen = [], 0
            hosts = page.locator('[data-origin="derived"] [data-ds-sample]')
            for index in range(hosts.count()):
                host = hosts.nth(index)
                if not host.is_visible():
                    continue
                for item in host.evaluate(CONTRAST):
                    seen += 1
                    if item["ratio"] < 4.5:
                        failures.append((host.locator("xpath=ancestor::*[@data-family][1]").get_attribute("data-family"), item))
            self.assertGreater(seen, 40)
            self.assertEqual(failures, [])

    def test_page_does_not_scroll_sideways_and_samples_do_not_navigate(self):
        for width in (1440, 390):
            with browsing(self.catalog, width=width, height=900) as page:
                self.assertLessEqual(page.evaluate("() => document.documentElement.scrollWidth"), width)
                before = page.url
                page.evaluate("""() => { const a = document.createElement('a'); a.href = 'https://example.invalid/'; a.textContent = 'x';
                  document.querySelector('[data-ds-sample]').shadowRoot.appendChild(a); a.click(); }""")
                self.assertEqual(page.url, before)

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
