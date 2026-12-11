"""Five locked public contracts for feature 005. Synthetic sites in real local Chromium."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from design_system_fixtures import tree_hashes
from ds_limit_fixtures import (
    BASE_FAMILIES, DARK, LIME, LIME_HOVER, SITE_CSS, SQUARE_BODY, SQUARE_CSS, UNUSED,
    generate, opened, read_json, unused_utilities, write_hosted_capture, write_site,
)
from website_downloader.design_system import refine
from website_downloader.design_system.publication import MANIFEST
from website_downloader.design_system.render import contrast

SAMPLE_STYLE = """(host, property) => {
  const root = host.shadowRoot || host;
  const node = root.querySelector('[data-ds-root]');
  return node ? getComputedStyle(node).getPropertyValue(property) : null;
}"""


class DesignSystemLimitContract(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_us1_visible_identity_lean_tokens_and_separate_evidence(self):
        # US1/AC1-3/5; FR-001..003/008/009/014/033/035; SC-002/003/008.
        source = write_site(self.root, css=SITE_CSS + unused_utilities())
        result = generate(self.root, source, "https://limit.example")
        self.assertIsNotNone(result.output_dir)
        tokens = read_json(result.output_dir / "tokens.json")["tokens"]
        by_name = {t["css_name"]: t for t in tokens}
        self.assertLessEqual(len(tokens), 150)
        self.assertEqual(len(by_name), len(tokens))
        self.assertEqual(len({(t["role"], t["value"]) for t in tokens}), len(tokens))
        for name in by_name:
            self.assertRegex(name, r"^--[a-z]+(?:-[a-z0-9]+)+$")
            self.assertIsNone(re.search(r"[0-9a-f]{12,}", name), name)
        self.assertEqual(by_name["--color-bg"]["value"], DARK)
        self.assertEqual(by_name["--color-accent"]["value"], LIME)
        self.assertNotIn(UNUSED.replace(" ", ""), {t["value"].replace(" ", "") for t in tokens})
        inventory = (result.output_dir / "tokens-inventory.json").read_text(encoding="utf-8")
        self.assertIn("29,78,216", inventory.replace(" ", ""))
        evidence = BeautifulSoup((result.output_dir / "evidence.html").read_text(encoding="utf-8"), "html.parser")
        anchors = {node["id"] for node in evidence.select("[id]")}
        with opened(result.output_dir / "design-system.html") as page:
            self.assertEqual(page.evaluate("() => getComputedStyle(document.body).backgroundColor"), DARK)
            items = page.locator("[data-ds-item]")
            self.assertGreater(items.count(), 10)
            for index in range(items.count()):
                item = items.nth(index)
                self.assertIn(item.get_attribute("data-origin"), ("extracted", "derived", "llm"))
                href = item.locator("a[data-evidence]").first.get_attribute("href")
                self.assertTrue(href.startswith("evidence.html#"), href)
                self.assertIn(href.split("#", 1)[1], anchors)
            text = page.locator("body").inner_text()
            for internal in ("qz-cta-91", "zx-go-12", "qz-shell-77", "nth-child", "local_computed"):
                self.assertNotIn(internal, text)
            self.assertFalse(page.external_requests)

    def test_us2_live_variants_merge_duplicates_and_expose_declared_states(self):
        # US2/AC1-4; FR-012..017; SC-005/007/009. The capture only has its initial state.
        source = write_site(self.root)
        result = generate(self.root, source, "https://limit.example")
        with opened(result.output_dir / "design-system.html") as page:
            variants = page.locator('[data-family="button"] [data-variant][data-origin="extracted"]')
            self.assertEqual(variants.count(), 2, "Same look with different classes is one variant")
            found = []
            for index in range(2):
                host = variants.nth(index).locator('[data-state="default"] [data-ds-sample]').first
                self.assertEqual(host.locator("img").count(), 0)
                found.append(host.evaluate(SAMPLE_STYLE, "background-color"))
            self.assertIn(LIME, found)
            primary = variants.nth(found.index(LIME))
            hover = primary.locator('[data-state="hover"]').first
            self.assertNotEqual(hover.get_attribute("data-origin"), "derived")
            self.assertEqual(hover.locator("[data-ds-sample]").evaluate(SAMPLE_STYLE, "background-color"), LIME_HOVER)
            live = primary.locator('[data-state="default"] [data-ds-sample]').first
            live.locator("[data-ds-root]").hover()
            page.wait_for_function("""host => getComputedStyle((host.shadowRoot || host).querySelector('[data-ds-root]')).backgroundColor === '%s'""" % LIME_HOVER,
                                   arg=live.element_handle(), timeout=2000)
            link = page.locator('[data-family="link"] [data-variant][data-origin="extracted"] [data-state="default"] [data-ds-sample]').first
            colour = link.evaluate(SAMPLE_STYLE, "color")
            stage = link.evaluate("""host => { for (let e = host; e; e = e.parentElement) {
                const c = getComputedStyle(e).backgroundColor; if (c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') return c; } return null; }""")
            self.assertGreaterEqual(contrast(colour, stage), 4.5, (colour, stage))
            card = page.locator('[data-family="card"] [data-variant][data-origin="extracted"] [data-ds-sample]').first
            self.assertEqual(card.evaluate(SAMPLE_STYLE, "border-top-left-radius"), "16px")
            self.assertIn("Bloco", card.evaluate("host => (host.shadowRoot || host).querySelector('[data-ds-root]').textContent"))

    def test_us3_base_set_is_derived_in_site_language_and_works_by_keyboard(self):
        # US3/AC1-5; FR-019..028; SC-006/011/012. No script of the source may run.
        source = write_site(self.root, css=SQUARE_CSS, body=SQUARE_BODY)
        result = generate(self.root, source, "https://square.example")
        with opened(result.output_dir / "design-system.html") as page:
            families = set(page.locator("[data-family]").evaluate_all("nodes => nodes.map(n => n.dataset.family)"))
            self.assertLessEqual(BASE_FAMILIES, families)
            table = page.locator('[data-family="table"] [data-variant]').first
            self.assertEqual(table.get_attribute("data-origin"), "derived")
            self.assertIn("derivado", table.inner_text().lower())
            button = page.locator('[data-family="button"] [data-variant][data-origin="extracted"]').first
            self.assertEqual(button.locator('[data-state="disabled"]').first.get_attribute("data-origin"), "derived")
            derived_card = page.locator('[data-family="card"] [data-origin="derived"] [data-ds-sample]').first
            self.assertEqual(derived_card.evaluate(SAMPLE_STYLE, "border-top-left-radius"), "0px")
            self.assertEqual(derived_card.evaluate(SAMPLE_STYLE, "box-shadow"), "none")
            opener = page.locator('[data-family="modal"] [data-ds-open]').first
            dialog = page.locator('[data-family="modal"] dialog').first
            opener.focus()
            page.keyboard.press("Enter")
            self.assertTrue(dialog.evaluate("node => node.open"))
            page.keyboard.press("Escape")
            self.assertFalse(dialog.evaluate("node => node.open"))
            self.assertTrue(opener.evaluate("node => node.getRootNode().activeElement === node"))
            tabs = page.locator('[data-family="tabs"] [role="tab"]')
            tabs.first.focus()
            page.keyboard.press("ArrowRight")
            self.assertEqual(tabs.nth(1).get_attribute("aria-selected"), "true")
            self.assertEqual(tabs.first.get_attribute("aria-selected"), "false")
            self.assertTrue(table.is_visible())
            page.locator('[data-ds-toggle="derived"]').uncheck()
            self.assertFalse(table.is_visible())
            self.assertTrue(button.is_visible())
            self.assertFalse(page.evaluate("() => window.sourceRan === true"))
            self.assertFalse(page.external_requests)
        with opened(result.output_dir / "design-system.html", width=390, height=844) as page:
            self.assertLessEqual(page.evaluate("() => document.documentElement.scrollWidth"), 390)

    def test_us5_refinement_layer_is_validated_typed_and_byte_reversible(self):
        # US5/AC1-3; FR-041/045/048..052; SC-013/014; Constitution II. No LLM is called.
        source = write_site(self.root)
        source_before = tree_hashes(source)
        result = generate(self.root, source, "https://limit.example")
        roots = {"output_root": self.root / "out", "cache_dir": self.root / "cache"}

        def published():
            return {k: v for k, v in tree_hashes(result.output_dir).items() if k != MANIFEST}
        before = published()
        folder = refine.export_request("limit.example", screenshots=False, **roots)
        request = read_json(folder / "request.json")
        self.assertEqual(published(), before, "Export is read-only for the published catalog")
        family = next(t["target"] for t in request["targets"]["names"] if t["target"] == "family:button")
        component = {"family": "banner", "label": "Faixa LLM", "css": ".x{background:var(--color-accent);color:var(--color-on-accent);padding:var(--space-2)}"}
        items = [
            {"id": "ok-name", "kind": "names", "target": family, "value": {"label": "Ações nomeadas por LLM"}},
            {"id": "ok-component", "kind": "components", "value": {**component, "html": '<div class="x">Faixa</div>'}},
            {"id": "bad-script", "kind": "components", "value": {**component, "html": '<div class="x">A</div><script>alert(1)</script>'}},
            {"id": "bad-colour", "kind": "components", "value": {**component, "html": '<div class="x">A</div>', "css": ".x{color:#123456}"}},
            {"id": "bad-remote", "kind": "components", "value": {**component, "html": '<img class="x" src="https://never.invalid/a.png">'}},
            {"id": "bad-token", "kind": "names", "target": family, "value": {"label": "x", "css_value": "#ffffff"}},
            {"id": "bad-target", "kind": "names", "target": "family:inexistente", "value": {"label": "x"}},
            {"id": "bad-fix", "kind": "critique", "value": {"fix": "run_command", "params": {"command": "x"}}},
        ]
        response = {"schema_version": 1, "generation_id": request["generation_id"], "items": items}
        stale = refine.apply_response("limit.example", {**response, "generation_id": "00000000-0000-4000-8000-000000000000"}, **roots)
        self.assertEqual((stale.status, stale.accepted), ("rejected", ()))
        self.assertEqual(published(), before)
        applied = refine.apply_response("limit.example", response, **roots)
        self.assertEqual(set(applied.accepted), {"ok-name", "ok-component"})
        self.assertEqual({r["id"] for r in applied.rejected}, {i["id"] for i in items if i["id"].startswith("bad-")})
        self.assertTrue(all(r["reason"] for r in applied.rejected))
        catalog = result.output_dir / "design-system.html"
        html = catalog.read_text(encoding="utf-8")
        self.assertIn("Ações nomeadas por LLM", html)
        self.assertIn("Faixa LLM", html)
        self.assertNotIn("alert(1)", html)
        self.assertEqual(before["tokens.json"], published()["tokens.json"])
        refine.set_enabled("limit.example", "names", False, **roots)
        html = catalog.read_text(encoding="utf-8")
        self.assertNotIn("Ações nomeadas por LLM", html)
        self.assertIn("Faixa LLM", html)
        refine.remove_layer("limit.example", **roots)
        self.assertEqual(published(), before)
        self.assertEqual(tree_hashes(source), source_before)

    def test_hosted_content_drives_identity_and_generation_is_deterministic(self):
        # Edge case "casca externa"; FR-002/003/018/036/038; SC-003/010/015; Constitution II/VI.
        source = write_hosted_capture(self.root)
        before = tree_hashes(source)
        stable = ("design-system.html", "evidence.html", "tokens.css", "tokens.json", "tokens-inventory.json")
        snapshots = []
        for _ in range(2):
            result = generate(self.root, source)
            self.assertIsNotNone(result.output_dir)
            self.assertEqual([name for name in stable if not (result.output_dir / name).is_file()], [])
            snapshots.append({name: (result.output_dir / name).read_bytes() for name in stable})
        self.assertEqual(snapshots[0], snapshots[1])
        tokens = {t["css_name"]: t["value"] for t in json.loads(snapshots[0]["tokens.json"])["tokens"]}
        self.assertEqual(tokens["--color-bg"], DARK)
        self.assertEqual(tokens["--color-accent"], LIME)
        with opened(result.output_dir / "design-system.html") as page:
            hosts = page.locator('[data-variant][data-origin="extracted"] [data-ds-sample]')
            texts = hosts.evaluate_all("nodes => nodes.map(n => (n.shadowRoot || n).textContent)")
            self.assertTrue(any("Começar agora" in text for text in texts))
            self.assertFalse(any("Hosted by Shell" in text for text in texts))
        self.assertEqual(tree_hashes(source), before)


if __name__ == "__main__":
    unittest.main()
