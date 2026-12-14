"""006: real Chromium and capture/generation, with a disposable library only."""
import json
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PROJECT), str(PROJECT / "tests")]
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server
from website_downloader import app as web, service


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        time.sleep(.7)
        body = b"""<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width'><style>
body{font:16px Arial;color:#16324f;background:#f5f7fb;margin:24px}h1{font-size:32px}
button{background:#2455a8;color:white;padding:12px;border-radius:8px;border:0}
</style></head><body><h1>Reference library</h1><p>A local, disposable reference.</p>
<button type='button'>Example button</button></body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def choose_action(page, selector):
    action = page.locator(selector)
    if not action.is_visible():
        menu = action.locator('xpath=ancestor::details[1]')
        if menu.get_attribute('open') is None:
            menu.locator('summary').click()
    action.click()


def main():
    out = PROJECT / ".cache/verification-006" / ("smoke-management-" + uuid.uuid4().hex[:10])
    out.mkdir(parents=True)
    checks = []
    with tempfile.TemporaryDirectory(prefix="management-e2e-") as temporary:
        root = Path(temporary)
        fixture = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        server = make_server("127.0.0.1", 0, web.app, threaded=True)
        threads = [threading.Thread(target=item.serve_forever, daemon=True) for item in (fixture, server)]
        for thread in threads:
            thread.start()
        origin = f"http://127.0.0.1:{fixture.server_port}/"
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with patch.object(web, "PROJECT_ROOT", root), patch.object(service, "SITES_DIR", root / "sites"), sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={"width": 1440, "height": 1000})
                errors, requests = [], []
                def page_error(error):
                    errors.append(str(error))
                    print('BROWSER_ERROR:', str(error), flush=True)
                page.on("pageerror", page_error)
                page.on("request", lambda request: requests.append(request.post_data_json) if request.url.endswith("/start-download") else None)
                page.goto(base)
                expect(page.locator("#panel-sites")).to_be_visible()
                expect(page.locator("#captureMode")).not_to_be_visible()
                page.fill("#urlInput", origin)
                page.click("#downloadBtn")
                page.wait_for_function("currentSessionId!==null")
                session = page.evaluate("currentSessionId")
                page.reload()
                page.wait_for_function("currentSessionId!==null")
                assert page.evaluate("currentSessionId") == session
                expect(page.locator("#captureForm")).to_have_attribute("aria-busy", "false", timeout=90000)
                assert requests == [{"url": origin}], requests
                state = page.request.get(base + "/status/" + session).json()
                assert state["status"] == "complete", state
                saved = root / state["site_path"]
                assert saved.is_dir()
                expect(page.locator("#sitesLibrary .library-item")).to_have_count(1)
                assert page.locator("#sitesLibrary").get_by_role("link", name=origin, exact=True).count() == 1
                checks.append("URL-only download, reload while running, visible origin, real saved files")
                (saved / "old-marker.txt").write_text("old")
                choose_action(page, '[data-action="recapture"]')
                expect(page.locator("#confirmMessage")).to_contain_text("parcial")
                page.locator("#confirmAction").click()
                page.wait_for_function("old=>currentSessionId!==old", arg=session)
                recapture_id = page.evaluate('currentSessionId')
                expect(page.locator('[data-action="recapture"] .spinner')).to_be_visible()
                page.locator('[data-action="recapture"]').click()
                expect(page.locator('.capture-logs')).to_have_attribute('open', '')
                expect(page.locator('#captureTarget')).to_contain_text(f'127.0.0.1:{fixture.server_port}')
                assert page.evaluate('currentSessionId') == recapture_id
                expect(page.locator("#captureForm")).to_have_attribute("aria-busy", "false", timeout=90000)
                assert not (saved / "old-marker.txt").exists()
                assert len(list((root / "sites").glob("*/index.html"))) == 1
                checks.append("recapture replaces useful content at the same name")
                choose_action(page, '[data-action="generate"]')
                expect(page.locator('#panel-sites')).to_be_visible()
                expect(page.locator('[data-action="generate"] .spinner')).to_be_visible()
                page.locator('[data-action="generate"]').click()
                expect(page.locator("#panel-design-systems")).to_be_visible()
                expect(page.locator('#dsLogDetails')).to_have_attribute('open', '')
                expect(page.locator("#dsResult")).to_be_visible(timeout=90000)
                expect(page.locator("#dsCatalog")).to_be_visible()
                expect(page.locator('#dsSaved [data-action="delete-ds"]')).to_have_count(1)
                catalog = next((root / "design-system/original").glob("*/design-system.html"))
                previous_generation = json.loads((catalog.parent / 'generation-report.json').read_text())['generation_id']
                page.click('#tab-sites')
                expect(page.locator('[data-action="generate"]')).to_have_text('Recriar design system')
                expect(page.locator('#sitesLibrary').get_by_role('link', name='Abrir design system', exact=True)).to_be_visible()
                page.locator('[data-action="generate"]').click()
                expect(page.locator('[data-action="generate"] .spinner')).to_be_visible()
                page.wait_for_function("document.querySelector('#sitesLibrary [data-action=generate]').dataset.operationId !== 'local-generation'")
                page.reload()
                expect(page.locator('#panel-sites')).to_be_visible()
                expect(page.locator('#sitesLibrary [data-action="generate"] .spinner')).to_be_visible()
                page.locator('[data-action="generate"]').click()
                expect(page.locator('#dsResult')).to_be_visible(timeout=90000)
                regenerated = json.loads((catalog.parent / 'generation-report.json').read_text())['generation_id']
                assert regenerated != previous_generation
                assert len(list((root / 'design-system/original').glob('*/design-system.html'))) == 1
                checks.append('per-site spinners open matching capture/generation logs; repeat generation replaces the same catalog')
                choose_action(page, '#dsSaved [data-action="delete-ds"]')
                page.locator("#confirmAction").click()
                expect(page.locator("#dsSaved .library-item")).to_have_count(0)
                assert not catalog.exists() and saved.is_dir()
                checks.append("real generation and confirmed DS deletion preserve the source")
                page.click("#tab-settings")
                page.fill("#maxStates", "2")
                page.click("#settingsSave")
                expect(page.locator("#settingsMessage")).to_contain_text("Padrões salvos")
                page.reload()
                page.click("#tab-settings")
                expect(page.locator("#maxStates")).to_have_value("2")
                assert json.loads((root / "app-settings.json").read_text())["capture"]["max_states"] == 2
                page.click("#settingsReset")
                expect(page.locator("#maxStates")).to_have_value("20")
                checks.append("settings persisted after reload and restored to defaults")
                page.click("#tab-sites")
                choose_action(page, '[data-action="delete-site"]')
                expect(page.locator("#confirmMessage")).to_contain_text("Não há lixeira")
                page.locator('#libraryConfirm button[value="cancel"]').click()
                assert saved.is_dir()
                choose_action(page, '[data-action="delete-site"]')
                page.locator("#confirmAction").click()
                expect(page.locator("#sitesLibrary .library-item")).to_have_count(0)
                assert not saved.exists()
                legacy = root / "sites/legacy"
                legacy.mkdir()
                (legacy / "index.html").write_text("<h1>Legacy</h1>")
                page.click("#sitesRefresh")
                expect(page.locator("#sitesLibrary .library-item")).to_have_count(1)
                page.locator('#sitesLibrary .action-menu > summary').click()
                archive_url = page.locator("#sitesLibrary").get_by_role("link", name="Exportar ZIP").get_attribute("href")
                response = page.request.get(archive_url)
                assert response.status == 200
                with zipfile.ZipFile(BytesIO(response.body())) as archive:
                    assert archive.read("index.html") == b"<h1>Legacy</h1>"
                checks.append("cancel/confirm site deletion and ZIP for a legacy capture")
                page.set_viewport_size({"width": 390, "height": 844})
                for tab in ("sites", "design-systems", "settings"):
                    page.click("#tab-" + tab)
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), tab
                    page.screenshot(path=str(out / (tab + "-390.png")), full_page=True)
                assert not errors, errors
                checks.append("three panels at 390px without horizontal overflow or page errors")
                browser.close()
        finally:
            for item in (fixture, server):
                item.shutdown()
                item.server_close()
            for thread in threads:
                thread.join()
    (out / "result.json").write_text(json.dumps({"status": "passed", "source": "controlled local fixtures, real Chromium and real pipeline",
                                               "checks": checks, "acceptance": "pending"}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(out / "result.json")


if __name__ == "__main__":
    main()
