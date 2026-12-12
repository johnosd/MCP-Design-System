"""Feature 006: wall time of one capture per parallelism degree. Local fixtures, temporary roots.

  uv run --locked python tests/benchmark_parallel.py --degrees 1      # baseline
  uv run --locked python tests/benchmark_parallel.py --degrees 1,3    # SC-005 (A) and SC-006 (B)
"""
import argparse
import json
import statistics
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from website_downloader.capture import CaptureOptions
from website_downloader.service import capture_with_options

DELAY = .3
TARGETS = {"A": 40.0, "B": 20.0}  # SC-005, SC-006: minimum reduction of the median, percent
PANELS = {"A": 2, "B": 4}         # each <details> yields a click state and a focus state
STYLE = b"body{font:16px Arial;margin:24px}summary{padding:8px}"
IMAGE = b'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"><rect width="200" height="80" fill="#3854c7"/></svg>'


def page(scenario, path):
    panels = "".join(f"<details><summary>Painel {n}</summary><p>Conteúdo {n}</p></details>" for n in range(1, PANELS[scenario] + 1))
    links = "<a href='/A/b'>B</a> <a href='/A/c'>C</a>" if scenario == "A" and path == "/A" else ""
    return ("<!doctype html><html><head><meta charset='utf-8'><link rel='stylesheet' href='/style.css'></head><body>"
            f"<h1>{path}</h1><img src='/image.svg' alt='bloco'>{panels}{links}</body></html>").encode("utf-8")


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/style.css":
            kind, body = "text/css", STYLE
        elif path == "/image.svg":
            kind, body = "image/svg+xml", IMAGE
        elif path in ("/A", "/A/b", "/A/c", "/B"):
            kind, body = "text/html; charset=utf-8", page(path[1], path)
        else:
            self.send_error(404)
            return
        time.sleep(DELAY)
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class QuietServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # The browser aborts requests it no longer needs; anything else is still reported.
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


def options_for(scenario, origin, degree):
    common = dict(timeout_seconds=300, parallelism=degree)
    if scenario == "A":
        return CaptureOptions(origin + "/A", mode="both", include_internal=True, max_pages=3, max_depth=1, max_states=4, **common)
    return CaptureOptions(origin + "/B", max_states=8, **common)


def measure(scenario, origin, degree, folder):
    started = time.monotonic()
    result = capture_with_options(options_for(scenario, origin, degree), sites_dir=folder / "sites")
    seconds = time.monotonic() - started
    report = json.loads(result.report_path.read_text(encoding="utf-8"))
    states = [s for p in report["pages"] for m in p["modes"].values() for s in m["states"]]
    coverage = {"pages": len(report["pages"]), "modes": sum(len(p["modes"]) for p in report["pages"]),
                "states": {key: sum(s["status"] == key for s in states) for key in ("captured", "failed", "ignored")},
                "resources": sum(r["status"] == "saved" for r in report["resources"])}
    return {"seconds": round(seconds, 2), "quality": result.status, "coverage": coverage,
            "stages_seconds": report["performance"]["stages_seconds"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--degrees", default="1,3")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--scenarios", default="A,B")
    args = parser.parse_args()
    degrees = [int(value) for value in args.degrees.split(",")]
    server = QuietServer(("127.0.0.1", 0), Fixture)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    record, failures = {"delay_seconds": DELAY, "runs": args.runs, "scenarios": {}}, []
    try:
        for scenario in args.scenarios.split(","):
            rows = record["scenarios"][scenario] = {}
            for degree in degrees:
                measured = []
                for number in range(args.runs + 1):  # run 0 is warmup
                    with tempfile.TemporaryDirectory() as temporary:
                        row = measure(scenario, origin, degree, Path(temporary))
                    print(scenario, "degree", degree, "warmup" if number == 0 else f"run {number}", row["seconds"], row["coverage"], flush=True)
                    if number:
                        measured.append(row)
                seconds = [row["seconds"] for row in measured]
                rows[degree] = {"median": statistics.median(seconds), "min": min(seconds), "max": max(seconds),
                                "coverage": measured[0]["coverage"], "stages_seconds": measured[0]["stages_seconds"]}
                if any(row["coverage"] != rows[degrees[0]]["coverage"] for row in measured):
                    failures.append(f"{scenario}: coverage differs at degree {degree}")
            if len(degrees) > 1:
                base, best = rows[degrees[0]]["median"], rows[degrees[-1]]["median"]
                gain = round(100 * (base - best) / base, 1)
                rows["reduction_percent"] = gain
                if gain < TARGETS[scenario]:
                    failures.append(f"{scenario}: {gain}% below target {TARGETS[scenario]}%")
    finally:
        server.shutdown()
        server.server_close()
    record["failures"] = failures
    output = ROOT / ".cache" / "parallel-006" / (time.strftime("%Y%m%dT%H%M%S") + ".json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, indent=2), encoding="utf-8")
    for name, rows in record["scenarios"].items():
        print(name, {key: value["median"] if isinstance(value, dict) else value for key, value in rows.items()})
    print("failures:", failures)
    print(output)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
