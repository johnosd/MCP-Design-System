import unittest
from website_downloader.capture import CaptureOptions

class OptionsTests(unittest.TestCase):
    def test_defaults_and_normalization(self):
        o = CaptureOptions(" https://example.com/ ")
        self.assertEqual((o.url,o.mode,o.include_internal,o.max_pages,o.max_depth,o.timeout_seconds,o.max_states), ("https://example.com/","desktop",False,5,1,600,20))

    def test_strict_types_limits_and_urls(self):
        for data in ({"url": None}, {"url":"file:///x"}, {"url":"https://a:bad"}, {"url":"https://u:p@a"}, {"url":"https://bad host"},
                     {"max_pages":True}, {"max_depth":-1}, {"max_states":1.2}, {"timeout_seconds":float("nan")},
                     {"timeout_seconds":float("inf")}, {"timeout_seconds":False}, {"include_internal":1}, {"mode":"unknown"}, {"device_name":4}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                CaptureOptions(**({"url":"https://example.com"} | data))
        with self.assertRaises(ValueError):
            CaptureOptions.from_dict({"url":"https://a","unexpected":1})
        self.assertEqual(CaptureOptions("https://a",mode="both",max_depth=0,max_states=0).mode,"both")
