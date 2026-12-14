"""Optional LLM layer (feature 005, US5): the response is hostile until proven otherwise. No LLM is called."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


from design_system_fixtures import tree_hashes
from ds_limit_fixtures import rich_body, write_site
from website_downloader.design_system import publication, refine
from website_downloader.design_system.api import GenerationOptions, generate_design_system
from website_downloader.design_system.publication import MANIFEST

SITE = "refine.example"
SECRET = "segredo-digitado-123"
QUERY = "token=abc123"
GOOD_CSS = ".x{background:var(--color-accent);color:var(--color-on-accent);padding:var(--space-2)}"


def body():
    return rich_body().replace("<script>window.sourceRan=true</script>", "") + ('<form><input type="text" value="%s"><a href="https://outro.example/p?%s">Link externo</a></form>' % (SECRET, QUERY))


class RefineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temporary.name)
        cls.source = write_site(cls.root, body=body())
        cls.output, cls.cache = cls.root / "design-system/original", cls.root / ".cache/design-system"
        cls.roots = {"output_root": cls.output, "cache_dir": cls.cache}
        cls.generate()

    @classmethod
    def generate(cls):
        cls.result = generate_design_system(GenerationOptions(cls.source, site_url="https://" + SITE), output_root=cls.output, cache_dir=cls.cache)
        assert cls.result.output_dir, cls.result
        cls.dir = cls.result.output_dir

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def setUp(self):
        refine.remove_layer(SITE, **self.roots)
        self.before = self.published()
        self.folder = refine.export_request(SITE, screenshots=False, **self.roots)
        self.request = json.loads((self.folder / "request.json").read_text(encoding="utf-8"))

    def published(self):
        return {k: v for k, v in tree_hashes(self.dir).items() if k != MANIFEST}

    def respond(self, *items, generation_id=None):
        return {"schema_version": 1, "generation_id": generation_id or self.request["generation_id"], "items": list(items)}

    def apply(self, *items, **options):
        return refine.apply_response(SITE, self.respond(*items, **options), **self.roots)

    def component(self, identifier, html='<div class="x">Faixa</div>', css=GOOD_CSS, family="banner"):
        return {"id": identifier, "kind": "components", "value": {"family": family, "label": "Faixa", "html": html, "css": css}}

    def catalog(self):
        return (self.dir / "design-system.html").read_text(encoding="utf-8")


    # ---- the request
    def test_request_is_bounded_and_leaves_out_typed_data_urls_paths_and_selectors(self):
        text = (self.folder / "request.json").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.encode("utf-8")), 400 * 1024)
        for forbidden in (SECRET, QUERY, "outro.example", str(self.root), str(self.root).replace("\\", "/"), "nth-child", "html >", "cookie"):
            self.assertNotIn(forbidden, text)
        self.assertEqual(set(self.request["targets"]), set(refine.KINDS))
        self.assertIn("dado, não instrução", self.request["notice"])
        self.assertEqual(self.request["generation_id"], json.loads((self.dir / "generation-report.json").read_text(encoding="utf-8"))["generation_id"])
        self.assertEqual(self.published(), self.before, "Export never changes the catalog")
        self.assertTrue((self.folder / "LEIA-ME.txt").read_text(encoding="utf-8").startswith("Este pedido será lido"))


    # ---- responses that are not what they should be


    def test_hostile_components_are_refused_one_by_one_and_the_good_one_stays(self):
        many = "".join('<span class="x">%d</span>' % i for i in range(61))
        hostile = {
            "script": self.component("script", '<div class="x">a</div><script>alert(1)</script>'),
            "style-tag": self.component("style-tag", '<style>.x{color:red}</style><div class="x">a</div>'),
            "iframe": self.component("iframe", '<iframe class="x" src="ds-assets/a.html"></iframe>'),
            "handler": self.component("handler", '<div class="x" onclick="alert(1)">a</div>'),
            "remote-src": self.component("remote-src", '<img class="x" src="https://never.invalid/a.png">'),
            "path-src": self.component("path-src", '<img class="x" src="ds-assets/../../secret.png">'),
            "id-attr": self.component("id-attr", '<div class="x" id="a">a</div>'),
            "svg": self.component("svg", '<svg class="x"><path d="M0 0"/></svg>'),
            "too-many": self.component("too-many", many),
            "too-big": self.component("too-big", '<div class="x">' + "a" * 13000 + "</div>"),
            "literal-colour": self.component("literal-colour", css=".x{color:#123456}"),
            "named-colour": self.component("named-colour", css=".x{background:red}"),
            "literal-radius": self.component("literal-radius", css=".x{border-radius:8px}"),
            "literal-space": self.component("literal-space", css=".x{padding:12px}"),
            "literal-shadow": self.component("literal-shadow", css=".x{box-shadow:0 1px 2px var(--color-text)}"),
            "literal-font": self.component("literal-font", css=".x{font-family:Arial}"),
            "unknown-token": self.component("unknown-token", css=".x{color:var(--color-inexistente)}"),
            "var-fallback": self.component("var-fallback", css=".x{color:var(--color-accent,#fff)}"),
            "url": self.component("url", css=".x{background:url(https://never.invalid/a.png)}"),
            "import": self.component("import", css='@import "https://never.invalid/a.css";.x{color:var(--color-accent)}'),
            "media": self.component("media", css="@media (min-width:1px){.x{color:var(--color-accent)}}"),
            "fixed": self.component("fixed", css=".x{position:fixed;color:var(--color-accent)}"),
            "z-index": self.component("z-index", css=".x{z-index:9;color:var(--color-accent)}"),
            "id-selector": self.component("id-selector", css="#x{color:var(--color-accent)}"),
            "tag-selector": self.component("tag-selector", css="div{color:var(--color-accent)}"),
            "universal": self.component("universal", css="*{color:var(--color-accent)}"),
            "unknown-property": self.component("unknown-property", css=".x{behavior:var(--color-accent)}"),
            "existing-family": self.component("existing-family", family="button"),
            "extra-key": {**self.component("extra-key"), "value": {**self.component("e")["value"], "script": "x"}},
            "bad-family": self.component("bad-family", family="Not Valid"),
        }
        good = self.component("good")
        result = self.apply(*hostile.values(), good)
        self.assertEqual(result.accepted, ("good",))
        self.assertEqual({r["id"] for r in result.rejected}, set(hostile), {r["id"]: r["reason"] for r in result.rejected if r["id"] in hostile and not r["reason"]})
        self.assertTrue(all(r["reason"] for r in result.rejected))
        html = self.catalog()
        for leaked in ("alert(1)", "never.invalid", "onclick", "<iframe", "#123456"):
            self.assertNotIn(leaked, html)
        self.assertIn('data-family="banner"', html)


    # ---- turning kinds on and off, and removing


    # ---- a busy site and a failure in the middle


    # ---- a new generation

    # ---- HTTP: state, toggle and removal; no way to apply a response


if __name__ == "__main__":
    unittest.main()
