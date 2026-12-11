import unittest
from test_capture_states import StatesFixture
from local_site import local_site
from website_downloader.capture import CaptureOptions
from website_downloader.browser_capture import BrowserCaptureAdapter

class StyleTests(unittest.TestCase):
    def test_real_computed_properties_and_pseudo_provenance(self):
        with local_site(StatesFixture) as origin:
            url=origin+"/states"
            adapter=BrowserCaptureAdapter(CaptureOptions(url,max_states=0))
            self.addCleanup(adapter.close)
            snapshot=adapter.capture(url,"desktop",30)
            self.assertTrue(snapshot.styles)
            pseudo=next(s for s in snapshot.styles if s["pseudo"]=="::before")
            self.assertIn("font-family",pseudo["properties"])
            self.assertIn("text-shadow",pseudo["properties"])
            self.assertEqual(pseudo["frame_id"],"main")
