import tempfile,unittest
from pathlib import Path
from website_downloader.design_system.validation import LocalPackageValidator


class SharedPageValidationTests(unittest.TestCase):
    def sample(self, cid, selector, width=800):
        return {"id": cid, "kind": "image", "selector": selector, "reference_html_path": "reference.html", "html_path": cid + ".html",
                "context": {"context_id": "p/desktop/initial/main", "viewport": {"width": width, "height": 600}}}

    def validate(self, body, css, samples):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "reference.html").write_text("<!doctype html><style>" + css + "</style>" + body, encoding="utf-8")
            for sample in samples:
                marked = body.replace('id="' + sample["selector"][1:] + '"', 'id="' + sample["selector"][1:] + '" data-ds-selected=""')
                (root / (sample["id"] + ".html")).write_text("<!doctype html><style>" + css + "</style>" + marked, encoding="utf-8")
            return LocalPackageValidator().validate(root, {"components": samples}, 60)

    def test_animation_recreated_by_a_tall_screenshot_does_not_block_the_next(self):
        css = ("@keyframes drift{from{transform:translateY(0)}to{transform:translateY(300px)}}body{margin:0}"
               "#tall{height:1500px;background:linear-gradient(red,blue)}#late{display:none}"
               "@media(min-width:1000px){#late{display:block;width:60px;height:60px;background:red;animation:drift .5s linear infinite alternate}}")
        body = '<div id="tall"></div><div id="late"></div>'
        result = self.validate(body, css, [self.sample("a", "#tall", 1200), self.sample("b", "#late", 1200)])
        self.assertEqual([c.get("reason") for c in result["contexts"]], [None, None])
        self.assertFalse(result["errors"])

    def test_each_example_starts_from_an_unscrolled_reference_and_own_viewport(self):
        css = "body{margin:0;height:4000px}#bar{position:sticky;top:0;height:30px;background:blue}#low{margin-top:2500px;height:40px;background:red}@media(max-width:500px){#bar{height:60px}}"
        body = '<div id="bar"></div><div id="low"></div>'
        samples = [self.sample("a", "#low"), self.sample("b", "#bar"), self.sample("c", "#bar", 390)]
        result = self.validate(body, css, samples)
        self.assertEqual([c["status"] for c in result["contexts"]], ["passed"] * 3, result)
        self.assertEqual([c["comparison"]["dimensions"]["source"] for c in result["contexts"]], [[800, 40], [800, 30], [390, 60]])


if __name__ == "__main__":
    unittest.main()
