import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from website_downloader.artifact_store import ArtifactStore, confined, site_name

class ArtifactTests(unittest.TestCase):
    def test_paths_publication_and_ownership(self):
        with tempfile.TemporaryDirectory() as tmp:
            sites=Path(tmp)/"sites"
            with ArtifactStore(sites) as store:
                with self.assertRaises(ValueError):
                    store.write("../escaped",b"x")
                with self.assertRaises(ValueError):
                    confined(store.staging,Path(tmp))
                store.write("index.html","content")
                report={"capture_id":store.capture_id}
                first=store.publish("example",report)
            (first/"user.txt").write_text("keep")
            with ArtifactStore(sites) as store:
                store.write("index.html","new")
                second=store.publish("example",{"capture_id":store.capture_id})
            self.assertEqual(second.name,"example-2")
            self.assertEqual((first/"user.txt").read_text(),"keep")
            self.assertFalse((second/".publishing").exists())
            self.assertFalse(list((sites.parent/".cache/website-downloader").glob("capture-*")))

    def test_failure_preserves_existing_and_diagnostic(self):
        with tempfile.TemporaryDirectory() as tmp:
            sites=Path(tmp)/"sites"; sites.mkdir()
            (sites/"original").mkdir()
            with ArtifactStore(sites) as store:
                store.write("index.html","useful")
                with patch("website_downloader.artifact_store.shutil.move",side_effect=OSError("disk failure")):
                    with self.assertRaises(OSError):
                        store.publish("failed",{})
                report=store.diagnostic({"status":"error"})
            self.assertEqual([p.name for p in sites.iterdir()],["original"])
            self.assertEqual(json.loads(report.read_text())["status"],"error")
            self.assertFalse(report.is_relative_to(sites))

    def test_windows_names(self):
        self.assertTrue(site_name("https://CON").startswith("site-"))
        self.assertNotIn(":",site_name("http://localhost:5000/path"))
