"""Critical self-check failures: broken files, external requests and timeout."""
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


    def test_broken_resources_and_external_requests_leave_the_reading_flow(self):
        broken = self.inject("broken", '<div data-ds-root><img src="ds-assets/does-not-exist.png" width="40" height="40" alt=""></div>')
        external = self.inject("external", '<div data-ds-root><img src="https://example.invalid/x.png" width="20" height="20" alt=""></div>')
        record = self.run_check()
        self.assertNotIn(broken, self.ids())
        self.assertEqual(next(o for o in self.model["omitted"] if o["id"] == broken)["reason"], "recurso quebrado")
        self.assertTrue(any(f["code"] == "blocked_request" and "example.invalid" in f["message"] for f in record["fixed"]), record)
        self.assertNotIn(external, self.ids())


if __name__ == "__main__":
    unittest.main()
