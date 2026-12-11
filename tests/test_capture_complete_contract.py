"""Five locked acceptance contracts. See plan.md for phases and limitations."""
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bs4 import BeautifulSoup
from website_downloader.capture import CaptureOptions, PageSnapshot, capture_site
from capture_complete_fixtures import BLUE, RED, URL, FixtureAdapter, ManualClock, framed_page, reference_page


class CaptureCompleteContract(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.sites = self.root / "sites"

    def read_report(self, result):
        return json.loads(result.report_path.read_text(encoding="utf-8"))

    def saved_file(self, result, relative):
        path = (result.output_dir / relative).resolve()
        self.assertTrue(path.is_relative_to(result.output_dir.resolve()))
        self.assertTrue(path.is_file(), str(path))
        return path

    def test_us1_preserves_originals_and_css_without_token_collision(self):
        # US1/AC1-2; FR-004..007; SC-002; Constitution II.
        result = capture_site(CaptureOptions(URL), sites_dir=self.sites, adapter=FixtureAdapter({URL: reference_page()}))
        self.assertIn(result.status, ("complete", "partial"))
        report = self.read_report(result)
        document = report["pages"][0]["modes"]["desktop"]["documents"][0]
        self.assertEqual(self.saved_file(result, document["original_path"]).read_bytes(), reference_page().documents[0].raw_body)
        resources = {entry["url"]: entry for entry in report["resources"]}
        for url, body, color in [(URL + "red.css", RED, "#d00000"), (URL + "blue.css", BLUE, "#0000d0")]:
            self.assertEqual(self.saved_file(result, resources[url]["original_path"]).read_bytes(), body)
            offline = self.saved_file(result, resources[url]["local_path"]).read_text(encoding="utf-8")
            self.assertEqual(offline.count(color), 2)
        self.assertEqual(report["acceptance"]["status"], "pending")
        self.assertTrue((result.output_dir / "index.html").is_file())

    def test_us2_preserves_rendered_nested_frames_and_document_base(self):
        # US2/AC1-2; FR-008..011; SC-003. Adapter fixture is not real-browser proof.
        snapshot = framed_page()
        result = capture_site(CaptureOptions(URL), sites_dir=self.sites, adapter=FixtureAdapter({URL: snapshot}))
        report = self.read_report(result)
        documents = {item["id"]: item for item in report["pages"][0]["modes"]["desktop"]["documents"]}
        self.assertEqual(set(documents), {"main", "preview", "nested"})
        for source in snapshot.documents:
            stored = documents[source.document_id]
            self.assertEqual(stored["parent_id"], source.parent_id)
            self.assertEqual(stored["base_url"], source.base_url)
            self.assertEqual(self.saved_file(result, stored["original_path"]).read_bytes(), source.raw_body)
            self.assertEqual(self.saved_file(result, stored["rendered_path"]).read_text(encoding="utf-8"), source.rendered_html)
        for parent_id, frame_id in [("main", "preview"), ("preview", "nested")]:
            parent_path = self.saved_file(result, documents[parent_id]["offline_path"])
            frame = BeautifulSoup(parent_path.read_text(encoding="utf-8"), "html.parser").find("iframe", id=frame_id)
            self.assertIsNotNone(frame)
            self.assertFalse(frame.has_attr("srcdoc"), "Offline frame must use its captured rendered document")
            self.assertEqual((parent_path.parent / frame["src"]).resolve(), self.saved_file(result, documents[frame_id]["offline_path"]))
        frame_path = self.saved_file(result, documents["preview"]["offline_path"])
        image = BeautifulSoup(frame_path.read_text(encoding="utf-8"), "html.parser").find("img")
        self.assertTrue((frame_path.parent / image["src"]).resolve().is_file())
        self.assertIn("Wrapper preserved", self.saved_file(result, documents["main"]["offline_path"]).read_text())

    def test_us1_concurrent_repeated_captures_preserve_existing(self):
        # US1/AC3; FR-003; SC-010; Constitution II (race protection).
        def run(_=None):
            return capture_site(CaptureOptions(URL), sites_dir=self.sites, adapter=FixtureAdapter({URL: reference_page()}))
        first = run()
        marker = first.output_dir / "existing-user-file.txt"
        marker.write_text("preserve me", encoding="utf-8")
        first_report = first.report_path.read_bytes()
        with ThreadPoolExecutor(max_workers=2) as executor:
            repeated = list(executor.map(run, range(2)))
        self.assertEqual(len({first.output_dir, *(item.output_dir for item in repeated)}), 3)
        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve me")
        self.assertEqual(first.report_path.read_bytes(), first_report)
        for result in [first, *repeated]:
            self.assertTrue(result.output_dir.is_relative_to(self.sites))
            self.assertTrue((result.output_dir / "index.html").is_file())
            self.assertEqual(self.read_report(result)["capture_id"], result.capture_id)

    def test_quality_preserves_useful_timeout_and_errors_without_content(self):
        # US2/AC3; US5/AC2-3; FR-022..024,027,030,033; SC-009; Constitution IV.
        clock = ManualClock()
        slow = FixtureAdapter({URL: reference_page(links=(URL + "next",))}, clock=clock, advance=2)
        result = capture_site(CaptureOptions(URL, include_internal=True, timeout_seconds=1), sites_dir=self.sites, adapter=slow, clock=clock)
        self.assertEqual(result.status, "partial")
        self.assertEqual(slow.calls, [(URL, "desktop")])
        self.assertTrue((result.output_dir / "index.html").is_file())
        report = self.read_report(result)
        self.assertEqual(report["stop_reason"], "time_limit")
        self.assertEqual(report["acceptance"]["status"], "pending")
        empty_url = URL + "blocked"
        empty = PageSnapshot(empty_url, empty_url, "desktop", (), issues=("blocked",), useful=False)
        error = capture_site(CaptureOptions(empty_url), sites_dir=self.sites, adapter=FixtureAdapter({empty_url: empty}))
        self.assertEqual(error.status, "error")
        self.assertIsNone(error.output_dir)
        self.assertTrue(error.report_path.is_file())
        self.assertFalse(error.report_path.is_relative_to(self.sites), "Diagnostics are not a usable site")
        self.assertEqual(self.read_report(error)["acceptance"]["status"], "pending")
        self.assertTrue(result.report_path.is_file())

    def test_crawl_both_modes_share_page_limit_and_restrict_origin_depth(self):
        # US6/AC2-5; FR-025..028; SC-006..007; shared-budget failure-prone rule.
        a, b, external = URL + "a", URL + "b", "https://outside.test/"
        root_page = reference_page(links=(a, a, b, external))
        child_page = reference_page(a, links=(URL + "deep",))
        adapter = FixtureAdapter({URL: root_page, a: child_page, b: reference_page(b)})
        result = capture_site(CaptureOptions(URL, mode="both", include_internal=True, max_pages=2, max_depth=1), sites_dir=self.sites, adapter=adapter)
        report = self.read_report(result)
        self.assertEqual(len(report["pages"]), 2)
        self.assertEqual({item["requested_url"] for item in report["pages"]}, {URL, a})
        self.assertEqual(set(adapter.calls), {(URL, "desktop"), (URL, "mobile"), (a, "desktop"), (a, "mobile")})
        self.assertEqual(len(adapter.calls), 4)
        for page in report["pages"]:
            self.assertEqual(set(page["modes"]), {"desktop", "mobile"})
        self.assertEqual(result.status, "partial")
        self.assertEqual(report["stop_reason"], "page_limit")
