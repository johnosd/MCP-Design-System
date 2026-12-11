"""Self-check of the catalog (feature 005, T047): defects are injected into the model of a real catalog and must be corrected or declared."""
import copy
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ds_limit_fixtures import generate, write_site
from website_downloader.design_system import quality
from website_downloader.design_system.catalog import write_catalog
from website_downloader.design_system.model import read_model

LIGHT_ON_DARK = "rgb(245, 245, 245)"


def sample(html, css="", name="default"):
    return {"name": name, "origin": "extracted", "html": html, "css": css, "image": None, "image_reason": None, "interactive": name == "default"}


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        root = Path(cls.temporary.name)
        cls.result = generate(root, write_site(root), "https://quality.example")
        cls.source = cls.result.output_dir

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.package = Path(self.work.name) / "package"
        shutil.copytree(self.source, self.package)
        self.model = read_model(self.package / "catalog-model.json")
        self.family = next(f for f in self.model["families"] if f["id"] == "card" or f["variants"] and f["variants"][0]["origin"] == "extracted")
        self.template = next(v for v in self.family["variants"] if v["origin"] == "extracted")

    def inject(self, key, html, css="", stage=None, label=None):
        variant = copy.deepcopy(self.template)
        variant.update(id="variant-test-" + key, label=label or "Teste " + key, stage=stage or variant["stage"], states=[sample(html, css)])
        self.family["variants"].append(variant)
        self.model["evidence"][variant["id"]] = {"title": variant["label"], "origin": "extracted", "rule": "test", "contexts": [], "selectors": [], "occurrences": 1, "limits": []}
        return variant["id"]

    def run_check(self, **options):
        write = lambda current: write_catalog(self.package, current, "", None)
        return quality.check(self.model, self.package, "", 60, write=write, **options)

    def ids(self):
        return {v["id"] for f in self.model["families"] for v in [*f["variants"], *f["more"]]}

    def test_empty_sample_leaves_the_reading_flow_and_is_explained(self):
        item = self.inject("empty", "<div data-ds-root></div>")
        record = self.run_check()
        self.assertNotIn(item, self.ids())
        self.assertIn(item, [o["id"] for o in self.model["omitted"]])
        self.assertTrue(any(f["item_id"] == item and f["code"] == "omitted_sample" for f in record["fixed"]))
        self.assertIn("Fora da leitura principal", self.model["evidence"][item]["limits"][0])
        self.assertNotIn(item, (self.package / "design-system.html").read_text(encoding="utf-8"))

    def test_broken_resource_leaves_the_reading_flow(self):
        item = self.inject("broken", '<div data-ds-root><img src="ds-assets/does-not-exist.png" width="40" height="40" alt=""></div>')
        self.run_check()
        self.assertNotIn(item, self.ids())
        self.assertEqual(next(o for o in self.model["omitted"] if o["id"] == item)["reason"], "recurso quebrado")

    def test_unreadable_stage_is_swapped_for_a_colour_of_the_site(self):
        dark_on_dark = "<div data-ds-root>Texto escuro</div>"
        item = self.inject("stage", dark_on_dark, "[data-ds-root]{color:rgb(20,20,20);display:inline-block;padding:8px}", stage=self.model["identity"]["background"])
        record = self.run_check()
        variant = next(v for f in self.model["families"] for v in f["variants"] if v["id"] == item)
        self.assertNotEqual(variant["stage"], self.model["identity"]["background"])
        self.assertTrue(any(f["code"] == "stage_changed" and f["item_id"] == item for f in record["fixed"]), record)
        self.assertIn(variant["stage"], [i["value"] for g in self.model["palette"] for i in g["items"]] + [self.model["identity"]["text"], self.model["identity"]["background"]])

    def test_text_that_stays_unreadable_on_any_stage_is_declared_and_kept_faithful(self):
        stage = self.model["identity"]["background"]
        item = self.inject("faithful", "<div data-ds-root>Fiel ao site</div>", "[data-ds-root]{display:inline-block;padding:8px;color:rgb(10,12,10);background:rgb(12,14,12)}", stage=stage)
        record = self.run_check()
        self.assertIn(item, self.ids())
        self.assertTrue(any(p["code"] == "low_contrast" and p["item_id"] == item for p in record["pending"]), record["pending"])

    def test_visually_equal_variants_are_merged_keeping_the_first(self):
        html, css = '<div data-ds-root>Igual</div>', "[data-ds-root]{display:inline-block;padding:8px;background:rgb(214,248,102);color:rgb(10,12,10)}"
        first, second = self.inject("one", html, css, label="Primeiro"), self.inject("two", html, css, label="Segundo")
        record = self.run_check()
        self.assertIn(first, self.ids())
        self.assertNotIn(second, self.ids())
        self.assertTrue(any(f["code"] == "merged_duplicate" and f["item_id"] == second for f in record["fixed"]))

    def test_content_cut_at_390_is_declared_with_the_section(self):
        self.model["brand"] = "W" * 90
        record = self.run_check()
        cuts = [p for p in record["pending"] if p["code"] == "page_overflow"]
        self.assertTrue(cuts, record["pending"])
        self.assertIn(390, {p["viewport"] for p in cuts})
        self.assertIn("page_overflow", quality.SEVERE)

    def test_external_request_is_blocked_and_declared(self):
        item = self.inject("external", '<div data-ds-root><img src="https://example.invalid/x.png" width="20" height="20" alt=""></div>')
        record = self.run_check()
        self.assertTrue(any(f["code"] == "blocked_request" and "example.invalid" in f["message"] for f in record["fixed"]), record)
        self.assertNotIn(item, self.ids())

    def test_a_catalog_without_defects_changes_nothing_and_needs_one_pass(self):
        before = (self.package / "design-system.html").read_bytes()
        record = self.run_check()
        self.assertEqual(record["fixed"], [])
        self.assertEqual(record["passes"], 1)
        self.assertEqual(self.model["omitted"], [])
        self.assertEqual((self.package / "design-system.html").read_bytes(), before, "Measuring never changes the catalog")

    def test_short_time_means_one_pass_and_a_timeout_is_declared_not_raised(self):
        self.inject("late", "<div data-ds-root></div>")
        self.assertEqual(self.run_check(passes=1)["passes"], 1)
        with patch.object(quality, "_measure", side_effect=TimeoutError):
            record = quality.check(self.model, self.package, "", 1, write=lambda current: write_catalog(self.package, current, "", None))
        self.assertEqual(record["passes"], 0)
        self.assertEqual([p["code"] for p in record["pending"]], ["quality_time_limit"])
        self.assertTrue((self.package / "design-system.html").is_file())

    def test_hero_overlap_removes_the_backdrop_when_there_is_one(self):
        self.model["identity"]["backdrop"] = "ds-assets/missing-backdrop.png"
        measured = [{"width": 1440, "samples": [], "pictures": [], "hero_overlaps": [["H1.", "P.lede"]], "sideways": [], "chrome": [], "external": [], "errors": []}]
        fixed, pending = quality.apply_fixes(self.model, measured, {})
        self.assertIsNone(self.model["identity"]["backdrop"])
        self.assertEqual([f["code"] for f in fixed], ["backdrop_removed"])
        self.assertEqual(pending, [])
        fixed, pending = quality.apply_fixes(self.model, measured, {})
        self.assertEqual([p["code"] for p in pending], ["hero_overlap"])

    def test_omitting_the_last_variant_removes_the_family(self):
        only = {"id": "family-test", "label": "Teste", "description": "", "base": False, "variants": [], "more": []}
        self.model["families"].append(only)
        variant = copy.deepcopy(self.template)
        variant["id"] = "variant-only"
        only["variants"].append(variant)
        self.assertTrue(quality.omit(self.model, "variant-only", "teste"))
        self.assertNotIn(only, self.model["families"])
        self.assertFalse(quality.omit(self.model, "variant-only", "teste"))


if __name__ == "__main__":
    unittest.main()
