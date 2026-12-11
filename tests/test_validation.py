import json,tempfile,unittest
from pathlib import Path
from PIL import Image
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.browser_capture import BrowserCaptureAdapter
from website_downloader.validation import OfflineValidator,compare_images
from local_site import local_site

class ValidationTests(unittest.TestCase):
    def test_real_offline_isolated_and_missing_dependencies_reported(self):
        with local_site() as origin,tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(origin,max_states=0)
            with BrowserCaptureAdapter(options) as adapter:
                result=capture_site(options,sites_dir=Path(tmp)/"sites",adapter=adapter,validator=OfflineValidator())
            report=json.loads(result.report_path.read_text())
            self.assertEqual(report["validation"]["status"],"passed")
            self.assertTrue(all(c["comparison"]["identical"] for c in report["validation"]["contexts"]))
            self.assertEqual(report["acceptance"]["status"],"pending")
            doc=result.output_dir/report["pages"][0]["modes"]["desktop"]["documents"][0]["offline_path"]
            doc.write_text(doc.read_text()+'<img src="http://127.0.0.1:9/remote.svg"><img src="missing.png">')
            validation=OfflineValidator().validate(result.output_dir,20)
            self.assertEqual(validation["status"],"partial")
            self.assertTrue(validation["blocked_requests"])
            self.assertTrue(validation["missing_files"])
    def test_dimensions_are_not_hidden_by_resizing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);a=root/"a.png";b=root/"b.png"
            Image.new("RGB",(2,2),"red").save(a);Image.new("RGB",(3,2),"red").save(b)
            result=compare_images(a,b,root/"diff.png")
            self.assertTrue(result["different_dimensions"])
            self.assertFalse(result["identical"])
            self.assertEqual(result["dimensions"]["source"],[2,2])
