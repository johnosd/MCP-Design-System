"""Contract of feature 006: parallel capture overlaps work and delivers the same content."""
import json
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

from local_site import local_site
from website_downloader.capture import CaptureOptions
from website_downloader.service import capture_with_options

PAGE = ("<!doctype html><html><head><meta charset='utf-8'><style>summary{{padding:8px}}</style></head><body>"
        "<h1>{title}</h1><details><summary>Um</summary><p>Painel um</p></details>"
        "<details><summary>Dois</summary><p>Painel dois</p></details>"
        "<details><summary>Três</summary><p>Painel três</p></details>{link}</body></html>")


class SlowSite(BaseHTTPRequestHandler):
    lock = threading.Lock()
    active = 0
    peak = 0

    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in ("/", "/b", "/c"):
            self.send_error(404)
            return
        cls = type(self)
        with cls.lock:
            cls.active += 1
            cls.peak = max(cls.peak, cls.active)
        try:
            time.sleep(.5)
            link = "<a href='/b'>Página B</a><a href='/c'>Página C</a>" if path == "/" else ""
            body = PAGE.format(title="Início" if path == "/" else path[1:].upper(), link=link).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        finally:
            with cls.lock:
                cls.active -= 1

    def log_message(self, *_):
        pass


def observed(result):
    report = json.loads(result.report_path.read_text(encoding="utf-8"))
    pages = []
    for page in report["pages"]:
        for mode, data in page["modes"].items():
            states = []
            for state in data["states"]:
                content = None
                if state.get("documents"):
                    path = result.output_dir / state["documents"][0]["offline_path"]
                    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
                    content = (" ".join(soup.get_text(" ").split()), [d.has_attr("open") for d in soup.find_all("details")])
                states.append((state["id"], state["status"], state["action"].get("type"), state["action"].get("kind"), content))
            pages.append((page["id"], urlsplit(page["requested_url"]).path, mode, states))
    resources = sorted({(urlsplit(r["url"]).path, r["status"]) for r in report["resources"]})
    return report["options"]["parallelism"], (result.status, pages, resources)


class ParallelCaptureContract(unittest.TestCase):
    def test_parallel_capture_overlaps_work_and_keeps_the_same_content(self):
        # US5/AC1-4, FR-018, FR-019, Constitution VI
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        runs = {}
        with local_site(SlowSite) as origin:
            for degree in (1, 3):
                SlowSite.peak = 0
                options = CaptureOptions(origin + "/", include_internal=True, max_pages=3, max_depth=1,
                                         max_states=6, timeout_seconds=150, motion_mode="off", parallelism=degree)
                result = capture_with_options(options, sites_dir=Path(temporary.name) / str(degree) / "sites")
                recorded, content = observed(result)
                self.assertEqual(recorded, degree)
                runs[degree] = SlowSite.peak, content
        self.assertEqual(runs[1][0], 1, "fixture: a sequential capture never overlaps two documents")
        self.assertGreaterEqual(runs[3][0], 2, "parallel capture did not overlap any document load")
        self.assertEqual(runs[3][1], runs[1][1])


if __name__ == "__main__":
    unittest.main()
