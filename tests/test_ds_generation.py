import json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.api import *
from design_system_fixtures import FixtureInspector,FixtureValidator,tree_hashes
from capture_fixture_helpers import make_modern
from generation_unit_helpers import isolate_catalog_measurements
class GenerationTests(unittest.TestCase):
    def setUp(self):
        isolate_catalog_measurements(self)
    def run_generation(self,root,source,validator=None,**opts):
        return generate_design_system(GenerationOptions(source,**opts),output_root=root/"out",cache_dir=root/"cache",
                    inspector=FixtureInspector(),validator=validator or FixtureValidator())
    def test_partial_replaces_complete_and_removes_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=make_modern(root,"A")
            path=a/"capture-report.json";data=json.loads(path.read_text(encoding='utf-8'));data["status"]="complete";path.write_text(json.dumps(data))
            first=self.run_generation(root,a);self.assertEqual(first.status,"complete")
            before=tree_hashes(a)
            b=make_modern(root,"B",origin="http://design.example/b")
            second=self.run_generation(root,b)
            self.assertEqual(second.status,"partial")
            self.assertEqual(first.output_dir,second.output_dir)
            self.assertNotIn("Offer A",(second.output_dir/"design-system.html").read_text(encoding='utf-8'))
            self.assertEqual(before,tree_hashes(a))
    def test_validation_exception_and_empty_keep_previous(self):
        class Broken:
            def validate(self,*args):raise RuntimeError("controlled validator failure")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=make_modern(root);first=self.run_generation(root,a)
            before=tree_hashes(first.output_dir)
            failed=self.run_generation(root,a,validator=Broken())
            self.assertEqual(failed.status,"error")
            self.assertEqual(before,tree_hashes(first.output_dir))
            empty=root/"empty";empty.mkdir()
            result=self.run_generation(root,empty,site_url="https://design.example")
            self.assertEqual(result.status,"error")
            self.assertEqual(before,tree_hashes(first.output_dir))
    def test_different_port_and_subdomain_do_not_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a=self.run_generation(root,make_modern(root,"A",origin="https://design.example"))
            b=self.run_generation(root,make_modern(root,"B",origin="https://media.design.example:8443"))
            self.assertNotEqual(a.output_dir,b.output_dir)
            self.assertIn("CTA A",(a.output_dir/"design-system.html").read_text(encoding='utf-8'))
