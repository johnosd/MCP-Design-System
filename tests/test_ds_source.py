import json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.api import GenerationOptions,site_identity,site_directory
from website_downloader.design_system.source import load_source,safe_path
from design_system_fixtures import make_legacy
from capture_fixture_helpers import make_modern

class SourceTests(unittest.TestCase):
    def test_identity_is_stable_and_collision_free(self):
        self.assertEqual(site_identity("https://WWW.Example.COM.:443/a?q=2#x"),"example.com")
        self.assertEqual(site_identity("http://example.com:80/b"),"example.com")
        keys=["example.com","sub.example.com","example.com:8443","[::1]:8443","example.com:443"]
        self.assertEqual(len({site_directory(k) for k in keys}),len(keys))
        self.assertEqual(site_identity("https://ação.example"),"xn--ao-siap.example")
    def test_invalid_options_and_urls(self):
        for kw in ({"max_contexts":True},{"max_tokens":1.5},{"timeout_seconds":float("nan")},{"max_elements":0}):
            with self.subTest(kw=kw),self.assertRaises(ValueError):GenerationOptions(Path("."),**kw)
        for url in ("file:///etc","https://user:pass@example.com","https://../","https://CON","https://bad_host"):
            with self.subTest(url=url),self.assertRaises(ValueError):site_identity(url)
    def test_modern_modes_and_originals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=make_modern(Path(tmp))
            source=load_source(GenerationOptions(root))
            self.assertEqual(source.kind,"modern")
            self.assertEqual(len(source.contexts),4)
            self.assertTrue(all(c["observed"] for c in source.contexts))
            self.assertEqual(source.site_key,"design.example")
            with self.assertRaises(ValueError):load_source(GenerationOptions(root,site_url="https://different.example"))
    def test_legacy_requires_identity_and_no_fake_mobile(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=make_legacy(Path(tmp))
            with self.assertRaisesRegex(ValueError,"identity_required"):load_source(GenerationOptions(root))
            source=load_source(GenerationOptions(root,site_url="https://example.com"))
            self.assertEqual(source.kind,"legacy")
            self.assertEqual(source.contexts[0]["mode"],"unknown")
            self.assertFalse(source.contexts[0]["observed"])
    def test_paths_and_input_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"index.html").write_text("hello")
            with self.assertRaises(ValueError):safe_path(root,"../outside")
            with self.assertRaisesRegex(ValueError,"file_limit"):
                load_source(GenerationOptions(root,site_url="https://example.com",max_input_file_bytes=1)).reader.read("index.html")
    def test_invalid_metadata_falls_back_honestly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=make_legacy(Path(tmp));(root/"capture-report.json").write_text("{}")
            source=load_source(GenerationOptions(root,site_url="https://example.com"))
            self.assertEqual(source.kind,"legacy")
            self.assertTrue(any(i["code"]=="source_metadata" for i in source.issues))
