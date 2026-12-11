import json,tempfile,unittest
from pathlib import Path
from website_downloader.capture import CaptureOptions,capture_site
from capture_complete_fixtures import URL,FixtureAdapter,reference_page

class AnalysisTests(unittest.TestCase):
    def test_inferences_are_separate_and_provenanced(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL),sites_dir=Path(tmp)/"sites",adapter=FixtureAdapter({URL:reference_page()}))
            tokens=json.loads((result.output_dir/"analysis/tokens.json").read_text())
            self.assertEqual(tokens["kind"],"inferred")
            self.assertTrue(tokens["tokens"])
            self.assertTrue(all(t["observations"] for t in tokens["tokens"]))
            self.assertEqual(len({t["id"] for t in tokens["tokens"]}),len(tokens["tokens"]))
