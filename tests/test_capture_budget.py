import json,tempfile,unittest
from pathlib import Path
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.browser_capture import BrowserCaptureAdapter
from capture_complete_fixtures import FixtureAdapter,ManualClock,reference_page,URL

class BudgetTests(unittest.TestCase):
    def test_deadline_after_useful_return_stops_before_validator(self):
        clock=ManualClock()
        class Validator:
            def validate(self,*args):raise AssertionError("must not run")
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL,timeout_seconds=1),sites_dir=Path(tmp)/"sites",adapter=FixtureAdapter({URL:reference_page()},clock=clock,advance=2),clock=clock,validator=Validator())
            self.assertEqual(result.status,"partial")
            self.assertEqual(json.loads(result.report_path.read_text())["stop_reason"],"time_limit")
    def test_real_timeout_is_bounded_and_reported(self):
        from local_site import local_site
        import time
        with local_site() as url:
            start=time.monotonic()
            result=BrowserCaptureAdapter(CaptureOptions(url)).capture(url,"desktop",.1)
            self.assertLess(time.monotonic()-start,5)
            self.assertTrue(any((i.get("code") if isinstance(i,dict) else i)=="time_limit" for i in result.issues))

class ApprovedBudgetTests(unittest.TestCase):
    def test_default_600_seconds_are_shared_between_modes(self):
        clock=ManualClock();seen=[]
        class Adapter(FixtureAdapter):
            def capture(self,url,mode,remaining_seconds):
                seen.append(remaining_seconds)
                return super().capture(url,mode,remaining_seconds)
        adapter=Adapter({URL:reference_page(links=(URL+"child",))},clock=clock,advance=340)
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL,mode="both",include_internal=True),sites_dir=Path(tmp)/"sites",adapter=adapter,clock=clock)
            self.assertEqual(adapter.calls,[(URL,"desktop"),(URL,"mobile")])
            self.assertEqual(seen,[600,260])
            self.assertEqual(result.status,"partial")
            self.assertEqual(json.loads(result.report_path.read_text())["stop_reason"],"time_limit")
