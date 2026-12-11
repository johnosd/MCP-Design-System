"""Layout, icons and motion demonstrations (feature 005, US4), from real local Chromium and synthetic sites."""
import re
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from ds_limit_fixtures import generate, opened, read_json, write_site

ICON = '<svg viewBox="0 0 24 24" width="%d" height="%d" aria-hidden="true"><path d="M4 12h16M12 4v16" stroke="currentColor" stroke-width="2" fill="none"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" stroke-width="2" fill="none"/></svg>'
LOGO = '<svg viewBox="0 0 120 32" width="120" height="32" role="img" aria-label="Marca"><rect width="120" height="32" rx="6" fill="rgb(214,248,102)"/></svg>'

CSS = """
*{box-sizing:border-box}
body{margin:0;background:rgb(10,12,10);color:rgb(245,245,245);font:16px/24px Arial,sans-serif}
header{padding:16px 0;border-bottom:1px solid rgb(50,56,50)}
.wrap{max-width:1120px;margin:0 auto}
header .wrap{display:flex;gap:24px;align-items:center}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;padding:48px 0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:48px;padding:48px 0}
.card{background:rgb(24,28,24);border:1px solid rgb(50,56,50);border-radius:12px;padding:24px;transition:transform 200ms ease-out}
.card:hover{transform:translateY(-2px)}
footer{border-top:1px solid rgb(50,56,50);padding:32px 0}
footer .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.btn{display:inline-block;background:rgb(214,248,102);color:rgb(10,12,10);padding:12px 24px;border-radius:8px;transition:background-color 150ms ease-out}
@media (min-width:768px){.grid3{gap:32px}}
@media (min-width:769px){.split{gap:56px}}
@media (min-width:1200px){.wrap{padding:0 8px}}
"""


def body():
    cards = "".join('<article class="card"><span class="ic">%s</span><h3>Recurso %d</h3><p>Texto do recurso %d</p></article>' % (ICON % (24, 24), i, i) for i in (1, 2, 3))
    return ('<header><div class="wrap">' + LOGO + '<nav><a href="#a">Produto</a> <a href="#b">Preços</a></nav></div></header>'
            '<main><div class="wrap"><h1>Plataforma para equipes</h1><p><a class="btn" href="#c">Começar</a></p>'
            '<section class="grid3">' + cards + '</section>'
            '<section class="split"><div><h2>Planeje</h2><p>Organize o trabalho em um só lugar.</p></div><div><h2>Acompanhe</h2><p>Veja o andamento de cada etapa.</p>' + ICON % (32, 32) + ARROW + '</div></section></div></main>'
            '<footer><div class="wrap"><div>Empresa</div><div>Produto</div><div>Suporte</div><div>Legal</div></div></footer>')


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        source = write_site(cls.root, css=CSS, body=body())
        cls.result = generate(cls.root, source, "https://layout.example")
        cls.out = cls.result.output_dir
        cls.model = read_json(cls.out / "catalog-model.json")
        cls.html = BeautifulSoup((cls.out / "design-system.html").read_text(encoding="utf-8"), "html.parser")

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_container_and_space_scale_are_measured_and_shown(self):
        container = self.model["foundations"]["container"]
        self.assertEqual(container["width"], 1120, container)
        section = self.html.select_one("#layout")
        self.assertIn("1120", section.get_text())
        bars = section.select("[data-space-step] span")
        self.assertGreaterEqual(len(bars), 3)
        widths = [float(re.search(r"width:\s*([\d.]+)px", b["style"])[1]) for b in bars]
        self.assertEqual(widths, sorted(widths), "Steps grow in order")

    def test_near_equal_breakpoints_are_one_named_step_in_order(self):
        points = self.model["foundations"]["breakpoints"]
        values = [p["pixels"] for p in points]
        self.assertEqual(values, sorted(values))
        self.assertEqual(len([v for v in values if 760 <= v <= 780]), 1, values)
        self.assertTrue(all(re.fullmatch(r"--breakpoint-[a-z0-9]+", p["token"]) for p in points))

    def test_recurring_compositions_have_schema_and_real_example(self):
        kinds = {c["kind"] for c in self.model["layout"]}
        self.assertTrue({"grid", "split", "footer"} <= kinds, kinds)
        grid = next(c for c in self.model["layout"] if c["kind"] == "grid")
        self.assertEqual(grid["columns"], 3)
        self.assertEqual(len(grid["schema"]), 3)
        self.assertEqual(next(c for c in self.model["layout"] if c["kind"] == "footer")["columns"], 4)
        cards = self.html.select("#layout [data-composition]")
        self.assertGreaterEqual(len(cards), 3)
        for card in cards:
            self.assertTrue(card.select_one("[data-schema]"), "Schema")
            self.assertTrue(card.select_one("img[src^='ds-assets/']"), "Real example beside the schema")
            self.assertTrue((self.out / card.select_one("img")["src"]).is_file())
        self.assertTrue(any(c["kind"] == "hero" or "Abertura" in c["title"] for c in self.model["layout"]) or self.model["identity"].get("hero_text"))

    def test_icons_have_their_own_gallery_without_repetition_and_outside_components(self):
        gallery = self.html.select_one("#icons")
        icons = gallery.select("[data-icon]")
        self.assertEqual(len(icons), 2, "Four copies of the plus (24px and 32px) and the arrow are two icons: " + str(len(icons)))
        self.assertTrue(all(i.select_one("svg") for i in icons))
        self.assertEqual(sorted(int(i.get("data-count", 1)) for i in icons), [1, 4])
        self.assertTrue(gallery.select("[data-brand]"), "The logo is shown as brand")
        self.assertIsNone(self.html.select_one('[data-family] [data-icon]'))
        self.assertEqual(len({i.select_one("svg").get_text() + str(i.select_one("path")) for i in icons}), len(icons))

    def test_icons_and_brand_have_evidence(self):
        anchors = {n["id"] for n in BeautifulSoup((self.out / "evidence.html").read_text(encoding="utf-8"), "html.parser").select("[id]")}
        for item in self.html.select("#icons [data-ds-item], #layout [data-ds-item], #motion [data-ds-item]"):
            self.assertIn(item.select_one("a[data-evidence]")["href"].split("#")[1], anchors)

    def test_motion_collects_site_timing_and_keeps_feature_004_hooks(self):
        section = self.html.select_one("#motion")
        self.assertIsNotNone(section)
        text = section.get_text(" ")
        self.assertIn("0.15s", text, "The capture reports 150ms as 0.15s")
        self.assertIn("0.2s", text)
        self.assertIn("ease-out", text)
        self.assertTrue(section.select("[data-motion-demo]"))
        self.assertEqual(self.html.select_one("#observed-motion").find_parent(id="motion").get("id"), "motion") if self.html.select_one("#observed-motion") else None

    def test_motion_demo_runs_and_stops_with_reduced_motion(self):
        with opened(self.out / "design-system.html") as page:
            demo = page.locator("[data-motion-demo]").first
            toggle = demo.locator("input[type=checkbox]")
            dot = demo.locator("[data-dot]")
            before = dot.bounding_box()["x"]
            toggle.check()
            page.wait_for_timeout(700)
            self.assertGreater(dot.bounding_box()["x"], before)
        with opened(self.out / "design-system.html") as page:
            page.emulate_media(reduced_motion="reduce")
            demo = page.locator("[data-motion-demo]").first
            self.assertEqual(demo.locator("[data-dot]").evaluate("n => getComputedStyle(n).transitionDuration"), "0s")

    def test_page_fits_wide_and_narrow_windows(self):
        for width in (1440, 390):
            with opened(self.out / "design-system.html", width=width, height=900) as page:
                self.assertLessEqual(page.evaluate("() => document.documentElement.scrollWidth"), width)
                self.assertFalse(page.external_requests)


class DesktopOnlyTests(unittest.TestCase):
    def test_without_a_mobile_capture_the_catalog_does_not_claim_mobile_behaviour(self):
        with tempfile.TemporaryDirectory() as folder:
            source = write_site(Path(folder), css=CSS, body=body())
            result = generate(Path(folder), source, "https://desktop.example")
            model = read_json(result.output_dir / "catalog-model.json")
            self.assertNotIn("mobile", model["identity"]["modes"])
            text = BeautifulSoup((result.output_dir / "design-system.html").read_text(encoding="utf-8"), "html.parser").select_one("#layout").get_text(" ")
            self.assertRegex(text.lower(), r"sem captura (?:em )?(?:móvel|mobile)|comportamento móvel não verificado")


if __name__ == "__main__":
    unittest.main()
