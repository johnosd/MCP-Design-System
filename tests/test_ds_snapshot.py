"""Page measurements in real Chromium: paint, identity, component trees and forced states."""
import json
import tempfile
import unittest
from pathlib import Path

from ds_limit_fixtures import write_site
from website_downloader.design_system.api import GenerationOptions
from website_downloader.design_system.assets import AssetBundle
from website_downloader.design_system.inspect import BrowserInspector
from website_downloader.design_system.page_identity import resolve_identity
from website_downloader.design_system.source import load_source

BASE = "*{box-sizing:border-box}body{margin:0;font:16px/24px Arial,sans-serif;background:#fff;color:#111}"


class Measured(unittest.TestCase):
    def measure(self, body, css=""):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        options = GenerationOptions(write_site(root, css=BASE + css, body=body), site_url="https://measure.example")
        source = load_source(options)
        result = BrowserInspector(AssetBundle(source, root / "pkg", options, [])).inspect(source, options, 120)
        context = next(c for c in result["contexts"] if c["frame_id"] == "main")
        return result, context["ui"], resolve_identity(result["contexts"])


class IdentityInBrowserTests(Measured):
    def test_fixed_chrome_does_not_decide_the_background(self):
        body = ('<header style="position:fixed;top:0;left:0;right:0;height:64px;background:#fff">Menu</header>'
                '<section style="background:rgb(8,10,30);color:#eee;height:2400px;padding:80px"><h1>Conteúdo</h1></section>')
        identity = resolve_identity(self.measure(body)[0]["contexts"])
        self.assertEqual((identity["scheme"], identity["background"]), ("dark", "rgb(8, 10, 30)"))

    def test_the_larger_surface_wins_when_light_and_dark_sections_alternate(self):
        body = ('<section style="background:#fff;height:500px">claro</section>'
                '<section style="background:rgb(20,20,20);color:#fff;height:1700px">escuro</section>')
        identity = self.measure(body)[2]
        self.assertEqual(identity["scheme"], "dark")
        body = ('<section style="background:rgb(240,240,236);height:1800px">claro</section><section style="background:#111;color:#fff;height:300px">escuro</section>')
        self.assertEqual(self.measure(body)[2]["background"], "rgb(240, 240, 236)")

    def test_image_or_gradient_background_takes_the_scheme_from_the_text(self):
        body = '<section style="background:linear-gradient(135deg,#102040,#306090);color:#f4f4f4;height:1000px;padding:60px"><h1>Sobre gradiente</h1></section>'
        identity = self.measure(body)[2]
        self.assertEqual(identity["scheme"], "dark")
        self.assertGreaterEqual(identity["text"]["colour"][0], .9)

    def test_neutral_page_has_no_invented_accent_and_unused_colours_stay_out(self):
        css = ".unused{color:rgb(220,30,30);background:rgb(30,30,220)}a{color:#333}button{background:#eee;border:1px solid #bbb;padding:8px 16px}"
        identity = self.measure('<a>link</a> <button>ok</button><p>texto</p>', css)[2]
        self.assertEqual(identity["accent_reason"], "neutral")
        values = {g["value"] for g in [*identity["texts"], *identity["surfaces"], *identity["borders"]]}
        self.assertNotIn("rgb(220, 30, 30)", values)
        self.assertNotIn("rgb(30, 30, 220)", values)

    def test_interactive_background_beats_larger_decorative_colours(self):
        css = ".hero{background:rgb(250,230,200);height:900px}button{background:rgb(0,120,255);color:#fff;border:0;padding:10px 20px}"
        identity = self.measure('<div class="hero"><button>Agir</button></div>', css)[2]
        self.assertEqual(identity["accent"]["value"], "rgb(0, 120, 255)")
        self.assertEqual(identity["on_accent"]["value"], "rgb(255, 255, 255)")


class ComponentTreesTests(Measured):
    def nodes(self, body, css=""):
        ui = self.measure(body, css)[1]
        return ui["nodes"]

    def test_group_hover_media_hover_pseudo_element_and_defaults(self):
        css = (".card{display:block;background:#f4f4f4;border:1px solid #ccc;border-radius:12px;padding:20px;width:320px}.card .t{color:#222}"
               "@media (hover:hover){.card:hover{background:rgb(1,2,3)}.card:hover .t{color:rgb(9,9,9)}}.card::before{content:\"★\";color:red}")
        node = next(n for n in self.nodes('<article class="card"><h3 class="t">Título</h3><p>Texto</p></article>', css) if n["family"] == "card")
        hover = node["states"]["hover"]
        self.assertEqual(hover["0"]["background-color"] if "0" in hover else hover[0]["background-color"], "rgb(1, 2, 3)")
        self.assertTrue(any(props.get("color") == "rgb(9, 9, 9)" for index, props in hover.items() if index != 0 and index != "0"))
        self.assertEqual(node["tree"]["before"]["content"], '"★"')
        self.assertNotIn("margin-top", node["tree"]["style"])
        self.assertNotIn("outline-style", json.dumps(node["states"].get("focus", {})), "the browser's own focus ring is not the site's style")

    def test_the_reference_of_the_capture_travels_with_the_node(self):
        """T026: the link between a measured node and the instance of the component evidence is the attribute written at capture time."""
        nodes = self.nodes('<button data-capture-node="n7" type="button" style="padding:12px 24px;background:#0a7;color:#fff;border:0;border-radius:6px">Comprar</button>')
        button = next(n for n in nodes if n["family"] == "button")
        self.assertEqual(button["capture_ref"], "n7")

    def test_typed_values_links_and_scripts_never_enter_the_tree(self):
        body = ('<form><input type="text" value="segredo-digitado" placeholder="Seu nome"><a href="https://exemplo.invalid/x?token=abc" style="display:inline-block;padding:8px 16px;background:#0a0;color:#fff">Ir</a>'
                '<button onclick="alert(1)" style="padding:8px 16px">Enviar</button></form>')
        encoded = json.dumps(self.nodes(body))
        for forbidden in ("segredo-digitado", "token=abc", "exemplo.invalid", "alert(1)", "onclick"):
            self.assertNotIn(forbidden, encoded)
        self.assertIn("Seu nome", encoded)

    def test_fixed_overlays_are_not_components_and_icons_inside_controls_stay_inline(self):
        body = ('<div style="position:fixed;bottom:0;left:0;right:0;background:#222;color:#fff;padding:20px"><button style="padding:8px 16px">Aceitar tudo</button></div>'
                '<button style="padding:10px 18px;display:inline-flex;gap:8px;align-items:center"><svg width="16" height="16" viewBox="0 0 16 16"><path d="M0 0h16v16H0z" fill="red"/><script>alert(1)</script></svg>Salvar</button>')
        nodes = self.nodes(body)
        self.assertEqual([c["tree"]["children"][-1] for c in nodes if c["family"] == "button"], ["Salvar"])
        svg = next(c for c in nodes if c["family"] == "button")["tree"]["children"][0]
        self.assertEqual(svg["tag"], "svg")
        self.assertIn("<path", svg["svg"])

    def test_component_above_the_element_limit_is_reported_not_truncated_silently(self):
        items = "".join("<li>item %d</li>" % i for i in range(220))
        node = next(n for n in self.nodes('<ul>' + items + "</ul>", "li{height:4px;overflow:hidden;line-height:4px;font-size:3px}") if n["family"] == "list")
        self.assertEqual(node["issue"], "complexity_limit")
        self.assertLessEqual(node["elements"], 160)


if __name__ == "__main__":
    unittest.main()
