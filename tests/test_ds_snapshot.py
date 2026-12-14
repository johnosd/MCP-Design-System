"""Critical real-browser extraction: states, private values and tree limits.

Full identity generation is covered by the locked 005 contracts.
"""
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


    def test_typed_values_links_and_scripts_never_enter_the_tree(self):
        body = ('<form><input type="text" value="segredo-digitado" placeholder="Seu nome"><a href="https://exemplo.invalid/x?token=abc" style="display:inline-block;padding:8px 16px;background:#0a0;color:#fff">Ir</a>'
                '<button onclick="alert(1)" style="padding:8px 16px">Enviar</button></form>')
        encoded = json.dumps(self.nodes(body))
        for forbidden in ("segredo-digitado", "token=abc", "exemplo.invalid", "alert(1)", "onclick"):
            self.assertNotIn(forbidden, encoded)
        self.assertIn("Seu nome", encoded)


    def test_component_above_the_element_limit_is_reported_not_truncated_silently(self):
        items = "".join("<li>item %d</li>" % i for i in range(220))
        node = next(n for n in self.nodes('<ul>' + items + "</ul>", "li{height:4px;overflow:hidden;line-height:4px;font-size:3px}") if n["family"] == "list")
        self.assertEqual(node["issue"], "complexity_limit")
        self.assertLessEqual(node["elements"], 160)


if __name__ == "__main__":
    unittest.main()
