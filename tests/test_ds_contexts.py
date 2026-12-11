import json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.api import *
from design_system_fixtures import make_modern,make_legacy,FixtureInspector,FixtureValidator
class ContextTests(unittest.TestCase):
    def test_only_actual_modes_and_grouped_unique_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=make_modern(root)
            file=path/"capture-report.json";data=json.loads(file.read_text(encoding='utf-8'))
            del data["pages"][0]["modes"]["mobile"];file.write_text(json.dumps(data))
            result=generate_design_system(GenerationOptions(path),output_root=root/"out",cache_dir=root/"cache",inspector=FixtureInspector(),validator=FixtureValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            samples=[x for x in report["components"] if x["selector"]=="#cta"]
            self.assertEqual({x["context"]["mode"] for x in samples},{"desktop"})
            self.assertEqual(len({x["group_id"] for x in samples}),1)
            self.assertEqual({x["context"]["state_id"] for x in samples},{"initial","s0001"})
    def test_legacy_missing_css_is_partial_without_original_observation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=make_legacy(root)
            result=generate_design_system(GenerationOptions(path,site_url="https://example.com"),output_root=root/"out",cache_dir=root/"cache",inspector=FixtureInspector(),validator=FixtureValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            self.assertEqual(result.status,"partial")
            self.assertTrue(any(i["code"]=="missing_dependency" for i in report["issues"]))
            self.assertFalse(any(e["kind"]=="observed" for e in report["evidence"]))
    def test_screenshot_alone_is_not_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"input";source.mkdir();(source/"only.png").write_bytes(b"fake")
            result=generate_design_system(GenerationOptions(source,site_url="https://example.com"),output_root=root/"out",cache_dir=root/"cache",inspector=FixtureInspector(),validator=FixtureValidator())
            self.assertEqual(result.status,"error")
