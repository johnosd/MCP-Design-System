import json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.api import *
from design_system_fixtures import FixtureInspector,FixtureValidator,ManualClock
from capture_fixture_helpers import make_modern
from generation_unit_helpers import isolate_catalog_measurements
class BudgetTests(unittest.TestCase):
    def setUp(self):
        isolate_catalog_measurements(self)
    def test_deadline_preserves_already_observed_foundations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=make_modern(root);clock=ManualClock()
            class Inspector(FixtureInspector):
                def inspect(self,*args):
                    result=super().inspect(*args);clock.seconds+=301;return result
            result=generate_design_system(GenerationOptions(source),output_root=root/"out",cache_dir=root/"cache",inspector=Inspector(),validator=FixtureValidator(),clock=clock)
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            self.assertEqual(result.status,"partial",report)
            self.assertEqual(report["validation"]["status"],"not_run")
            self.assertTrue(report["token_summary"]["total"])
            self.assertIn("time_limit",report["limits"]["reached"])
    def test_limits_are_enforced_and_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=make_modern(root)
            result=generate_design_system(GenerationOptions(source,max_contexts=1,max_components=1,max_tokens=2),output_root=root/"out",cache_dir=root/"cache",inspector=FixtureInspector(),validator=FixtureValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            self.assertEqual(result.status,"partial")
            self.assertLessEqual(len(report["components"]),1)
            self.assertLessEqual(report["token_summary"]["total"],2)
            self.assertIn("context_limit",report["limits"]["reached"])
    def test_output_budget_cannot_erase_previous(self):
        from design_system_fixtures import tree_hashes
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=make_modern(root)
            kw=dict(output_root=root/"out",cache_dir=root/"cache",inspector=FixtureInspector(),validator=FixtureValidator())
            first=generate_design_system(GenerationOptions(source),**kw);before=tree_hashes(first.output_dir)
            failed=generate_design_system(GenerationOptions(source,max_output_bytes=1),**kw)
            self.assertEqual(failed.status,"error")
            self.assertEqual(before,tree_hashes(first.output_dir))
