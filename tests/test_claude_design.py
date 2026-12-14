"""Claude integration tests: fake CLI processes, local fixtures and real Chromium."""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image
from website_downloader import app as web
from website_downloader.claude_design import bundle, cli, live
from website_downloader.claude_design import generate_claude_version
from website_downloader.claude_design.validate import validate
from web_management_fixtures import DeferredThread, download, generated_design_system, snapshot, web_root
from test_claude_design_contract import FakeCli, VALID, unreachable_site
from local_site import local_site


class LiveFixture(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"""<!doctype html><html><head><meta name='viewport' content='width=device-width'><style>
body{font:16px Arial;margin:20px}button{padding:12px} [hidden]{display:none}</style></head><body>
<h1>Reference with safe interactions</h1><button aria-expanded='false' aria-controls='menu'
onclick="this.setAttribute('aria-expanded','true');document.getElementById('menu').hidden=false">Open menu</button>
<div id='menu' role='menu' hidden><button role='menuitem'>Menu item</button></div>
<div role='tablist'><button role='tab' aria-selected='true' aria-controls='one'>First tab</button>
<button role='tab' aria-selected='false' aria-controls='two' onclick="document.getElementById('two').hidden=false;this.setAttribute('aria-selected','true')">Second tab</button></div>
<section id='one' role='tabpanel'>First panel</section><section id='two' role='tabpanel' hidden>Second panel</section>
</body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class ClaudeDesignTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def output(self, html=VALID, css="body{font:16px Arial;margin:16px}"):
        out = self.root / "output"
        out.mkdir(exist_ok=True)
        (out / "design-system.html").write_text(html, encoding="utf-8")
        (out / "tokens.css").write_text(css)
        (out / "changes.md").write_text("Nova hierarquia.")
        return out

    def test_command_and_models_never_relax_confinement(self):
        command = cli.build_command("claude", "sonnet")
        self.assertEqual(command[command.index("--model") + 1], "sonnet")
        for option in ("--tools", "--allowedTools"):
            self.assertEqual(command[command.index(option) + 1], "Read,Write,Edit,Glob,Grep")
        for value in ("x&whoami", "x;ls", "$(whoami)", "--unsafe", "x/../y"):
            with self.assertRaises(ValueError):
                cli.build_command("claude", value)

    def test_status_is_sanitized_and_detects_missing_old_or_logged_out_cli(self):
        with patch.object(cli.shutil, "which", return_value=None):
            self.assertFalse(cli.ClaudeCli().status()["available"])
        binary = cli.ClaudeCli("fake")
        for version, auth, expected in (("2.1.247", "{}", False), ("2.1.346", '{"loggedIn":false}', False),
                                        ("2.1.346", '{"loggedIn":true,"email":"private@example.invalid"}', True)):
            results = [SimpleNamespace(stdout=version, returncode=0), SimpleNamespace(stdout=auth, returncode=0)]
            with patch.object(cli.subprocess, "run", side_effect=results):
                status = binary.status()
            self.assertEqual(status["available"], expected)
            self.assertEqual(set(status), {"available", "reason", "version"})
            self.assertNotIn("private", json.dumps(status))

    def test_fake_process_stream_accepts_unknown_events_and_utf8(self):
        script = self.root / "cli.py"
        script.write_text("import sys,json\nsys.stdout.reconfigure(encoding='utf-8')\nsys.stdin.read()\nprint(json.dumps({'type':'new_event','value':'a\u00e7\u00e3o'},ensure_ascii=False))\nprint(json.dumps({'type':'result','subtype':'success','is_error':False}))\n", encoding="utf-8")
        events = []
        result = cli.ClaudeCli(sys.executable).run([sys.executable, str(script)], cwd=self.root,
                    prompt="reference", env=dict(os.environ), timeout=10, cancel=threading.Event(), on_event=events.append)
        self.assertEqual(result["subtype"], "success")
        self.assertEqual(events[0]["value"], "ação")

    def test_fake_process_timeout_and_cancellation_stop_the_owned_process(self):
        script = self.root / "cli.py"
        script.write_text("import sys,time\nsys.stdin.read()\nprint('{\"type\":\"ready\"}',flush=True)\ntime.sleep(30)\n")
        for cancelled in (False, True):
            cancel = threading.Event()
            def event(value):
                if cancelled:
                    cancel.set()
            started = time.monotonic()
            result = cli.ClaudeCli(sys.executable).run([sys.executable, str(script)], cwd=self.root,
                        prompt="reference", env=dict(os.environ), timeout=5 if cancelled else .3, cancel=cancel, on_event=event)
            self.assertEqual(result["subtype"], "cancelled" if cancelled else "timeout")
            self.assertLess(time.monotonic() - started, 8)

    def test_output_rejects_remote_css_active_svg_and_missing_resources(self):
        out = self.output()
        for css in ('@import "https://evil.invalid/x.css";', 'body{background:url(https://evil.invalid/x)}',
                    'body{background:url(missing.png)}'):
            (out / "tokens.css").write_text(css)
            with self.subTest(css=css), self.assertRaises((ValueError, FileNotFoundError)):
                validate(out)
        (out / "tokens.css").write_text("body{color:black}")
        (out / "evil.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>')
        with self.assertRaises(ValueError):
            validate(out)


    def test_output_rejects_page_overflow_at_mobile_width(self):
        with self.assertRaisesRegex(ValueError, "390px"):
            validate(self.output(css="body{min-width:800px}"))

    def test_bundle_caps_assets_screenshots_and_tokens_and_preserves_sources(self):
        site, catalog = self.root / "site", self.root / "catalog"
        site.mkdir(); catalog.mkdir()
        (site / "index.html").write_text('<h1>Original</h1><script>untrusted()</script><img src="data:image/png;base64,xxx">')
        (catalog / "design-system.html").write_text('<section data-family="buttons"><h3>Botões</h3></section><script>untrusted()</script>', encoding="utf-8")
        (catalog / "tokens.css").write_text(":root{--accent:red}")
        (catalog / "tokens.json").write_text("x" * (201 * 1024))
        for i in range(45):
            (site / f"font-{i:02d}.woff2").write_bytes(b"font")
        screenshots = site / "screenshots"
        screenshots.mkdir()
        Image.new("RGB", (2560, 2800), "white").save(screenshots / "initial-source.png")
        before = snapshot(site), snapshot(catalog)
        dest = self.root / "input"
        report = bundle.build(site, catalog, dest)
        self.assertLessEqual(len(list((dest / "assets").glob("*.woff2"))), 40)
        self.assertFalse((dest / "catalog/tokens.json").exists())
        self.assertNotIn("<script", (dest / "capture/index.html").read_text())
        self.assertNotIn("data:", (dest / "capture/index.html").read_text())
        self.assertEqual(report["families"][0]["label"], "Botões")
        for image in (dest / "capture/screenshots").glob("*.png"):
            with Image.open(image) as opened:
                self.assertLessEqual(opened.width, 1280)
                self.assertLessEqual(opened.height, 1400)
        self.assertEqual((snapshot(site), snapshot(catalog)), before)

    def test_live_fixture_contains_before_after_menu_and_tab_states(self):
        with local_site(LiveFixture) as origin:
            result = live.collect_live_reference(origin + "/", self.root / "live", 65)
        self.assertEqual(result["status"], "collected", result)
        index = (self.root / "live/index.md").read_text(encoding="utf-8")
        self.assertIn("desktop/initial", index)
        self.assertIn("mobile/initial", index)
        self.assertIn("tab", index)
        self.assertIn("menu", index)
        self.assertIn("antes:", index)
        self.assertIn("depois:", index)

    def test_http_consent_busy_cancel_and_sse_do_not_invoke_a_real_provider(self):
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture["capture_id"])
        fake = FakeCli()
        with patch("website_downloader.claude_design.jobs.ClaudeCli", return_value=fake), patch.object(web.threading, "Thread", DeferredThread):
            path = "/api/claude/design-systems/g-example.com"
            self.assertEqual(client.post(path, json={}).json["code"], "consent_required")
            started = client.post(path, json={"consent": True})
            self.assertEqual(started.status_code, 202, started.json)
            self.assertEqual(client.post(path, json={}).json["code"], "claude_busy")
            self.assertEqual(client.delete("/api/library/design-systems/g-example.com", json={"confirm": True}).status_code, 409)
            cancelled = client.delete(started.json["status_url"])
            self.assertEqual(cancelled.status_code, 200)
            DeferredThread.run_all()
        self.assertEqual(client.get(started.json["status_url"]).json["status"], "cancelled")
        self.assertEqual(fake.calls, [])
        response = client.get(started.json["events_url"])
        self.assertIn("event: done", response.get_data(as_text=True))
        self.assertIn("cancelled", response.get_data(as_text=True))
        response.close()
        self.assertTrue(client.get("/api/settings").json["claude"]["consented"])
        self.assertEqual(client.put("/api/settings", json={"claude": {"model": "bad&command"}}).status_code, 400)

    def test_unexpected_init_tools_abort_without_publishing(self):
        root, client = web_root(self)
        capture = download(self, client)
        generated_design_system(root, capture['capture_id'])
        class UnexpectedTools(FakeCli):
            def run(self, command, **kwargs):
                kwargs['on_event']({'type':'system','subtype':'init','tools':['Read','Bash']})
                return super().run(command, **kwargs)
        result = generate_claude_version(root, 'g-example.com', cli=UnexpectedTools(), live=unreachable_site)
        self.assertEqual(result['status'], 'error')
        self.assertIn('ferramentas fora', result['reason'])
        self.assertFalse((root/'design-system/claude/g-example.com').exists())


if __name__ == "__main__":
    unittest.main()
