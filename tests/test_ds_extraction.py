import json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.api import *
from design_system_fixtures import FixtureInspector,FixtureValidator
from capture_fixture_helpers import make_modern
from generation_unit_helpers import isolate_catalog_measurements
class ExtractionTests(unittest.TestCase):
    def setUp(self):
        isolate_catalog_measurements(self)
    def generate(self,root):
        source=make_modern(root)
        result=generate_design_system(GenerationOptions(source),output_root=root/"out",cache_dir=root/"cache",
                                     inspector=FixtureInspector(),validator=FixtureValidator())
        self.assertIsNotNone(result.output_dir,result.report_path.read_text(encoding='utf-8'))
        return result
    def test_declared_unused_does_not_become_observed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=self.generate(Path(tmp))
            tokens=json.loads((result.output_dir/"tokens.json").read_text(encoding='utf-8'))["tokens"]
            found=json.loads((result.output_dir/"tokens-inventory.json").read_text(encoding='utf-8'))["values"]
            unused=[v for v in found if v["value"]=="#abcdef"]
            self.assertTrue(unused)
            self.assertTrue(all(v["kinds"]==["declared"] for v in unused))
            self.assertFalse([t for t in tokens if t["value"]=="#abcdef"],"declared and unused stays out of the lean tokens")
            self.assertTrue(all("primary" not in t["css_name"] for t in tokens))
    def test_nested_rules_and_custom_scopes_remain_distinct(self):
        from website_downloader.design_system.extract import declarations
        import tinycss2
        found=[(d.name,tinycss2.serialize(d.value).strip(),s,d.important)
               for d,s in declarations(":root{--tone:red}.box{--tone:blue}@media(min-width:10px){.box{color:var(--tone)!important}}")]
        self.assertEqual(len(found),3)
        self.assertNotEqual(found[0][2],found[1][2])
        self.assertIn("@media",str(found[2][2]))
        self.assertTrue(found[2][3])
    def test_unknown_original_element_is_context_only(self):
        from website_downloader.design_system.source import load_source
        from website_downloader.design_system.assets import AssetBundle
        from website_downloader.design_system.extract import extract
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=make_modern(root)
            report=json.loads((path/"capture-report.json").read_text(encoding='utf-8'))
            report["pages"][0]["modes"]["desktop"]["states"][0]["styles"][0]["element"]="button@400"
            (path/"capture-report.json").write_text(json.dumps(report))
            options=GenerationOptions(path);source=load_source(options)
            report={"issues":[]};bundle=AssetBundle(source,root/"stage",options,report["issues"])
            extract(source,{"contexts":[]},options,report,bundle)
            self.assertTrue(any(e["association"]=="context_only" for e in report["evidence"]))
