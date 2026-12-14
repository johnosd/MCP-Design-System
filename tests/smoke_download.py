"""Real Chromium capture via CLI and web UI; local fixture only."""
import json
import shutil
import subprocess
import sys
import threading
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

# Also works when called directly as python tests/smoke_download.py.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from website_downloader.app import app


class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.endswith("missing"):
            self.send_error(404)
            return
        content_type = "text/html; charset=utf-8"
        content = b"""<!doctype html><html><head><link rel="stylesheet" href="/style.css"></head>
<body><h1 id="rendered">Before JS</h1><img src="/image.svg" alt="fixture">
<script>document.querySelector('#rendered').textContent = 'Rendered by JavaScript';</script></body></html>"""
        if self.path == "/style.css":
            content_type, content = "text/css", b"h1 { color: rgb(20, 40, 60); }"
        elif self.path == "/image.svg":
            content_type, content = "image/svg+xml", b'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><rect width="20" height="20" fill="red"/></svg>'
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *_):
        pass


def check_capture(path):
    assert path.is_relative_to(ROOT / "sites"), path
    html = (path / "index.html").read_text(encoding="utf-8")
    assert "Rendered by JavaScript" in html
    assert "assets/" in html
    assert any(path.glob("assets/*.css"))
    assert any(path.glob("assets/*.svg"))
    assert json.loads((path / "capture.json").read_text(encoding="utf-8"))["url"].startswith("http://127.0.0.1:")


def wait_for_owned_captures():
    # A failed UI assertion must not remove files still used by this test's jobs.
    for worker in threading.enumerate():
        if worker.name.startswith("capture-"):
            worker.join(timeout=150)
            assert not worker.is_alive(), f"Capture did not finish before cleanup: {worker.name}"


def main():
    fixture = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
    web = make_server("127.0.0.1", 0, app, threaded=True)
    for server in (fixture, web):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    unique = "integration-" + uuid.uuid4().hex
    tag = unique[:30].replace("-", "_")
    source_url = f"http://127.0.0.1:{fixture.server_port}/{unique}"
    created = []
    try:
        command = [sys.executable, "-m", "website_downloader", source_url]
        # Keep evidence output small; full logs remain available on a failure.
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        created = list((ROOT / "sites").glob(f"*{tag}*"))
        assert result.returncode == 0, result.stdout + result.stderr
        assert len(created) == 1, created
        check_capture(created[0])
        print("PASS CLI: rendered HTML, CSS, image and provenance saved in repository sites/")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{web.server_port}")
            page.fill("#urlInput", source_url)
            page.click("#downloadBtn")
            page.wait_for_function("document.querySelector('#savedPath').textContent.startsWith('sites/')", timeout=120000)
            page.locator('#successMessage > .result-details > summary').click()
            saved = (ROOT / page.locator("#savedPath").inner_text()).resolve()
            check_capture(saved)
            created.append(saved)
            assert saved != created[0], "Repeated capture overwrote the first one"
            assert (created[0] / "index.html").exists()
            zip_url = page.locator("#downloadLink").get_attribute("href")
            response = page.request.get(f"http://127.0.0.1:{web.server_port}" + zip_url)
            assert response.status == 200
            with zipfile.ZipFile(BytesIO(response.body())) as archive:
                assert "index.html" in archive.namelist()
            assert (saved / "index.html").exists()
            evidence = ROOT / ".cache" / "website-downloader" / "evidence"
            evidence.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(evidence / "download-complete.png"), full_page=True)
            browser.close()
        print("PASS web UI: completion path, non-destructive repeat capture and optional ZIP")
        failure = subprocess.run(command[:-1] + [source_url + "/missing"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        assert failure.returncode == 1, failure.stdout + failure.stderr
        print("PASS HTTP 404: CLI reports failure without publishing a site")
        (evidence / "result.json").write_text(json.dumps({"cli": "passed", "web_ui": "passed", "http_404": "passed", "source": "local fixture", "captures": [p.relative_to(ROOT).as_posix() for p in created]}, indent=2) + "\n", encoding="utf-8")
    finally:
        wait_for_owned_captures()
        for server in (fixture, web):
            server.shutdown()
            server.server_close()
        # Only remove this run's unique fixture captures after checking the boundary.
        candidates = set(created) | set((ROOT / "sites").glob(f"*{tag}*"))
        for candidate in candidates:
            resolved = candidate.resolve()
            assert resolved.parent == (ROOT / "sites").resolve() and tag in resolved.name, resolved
            shutil.rmtree(resolved)


from browser_capture_fixtures import RichFixture


class CompleteFixture(RichFixture):
    def do_GET(self):
        if self.path.endswith("/missing"):
            self.send_error(404);return
        if self.path=="/red.css":
            kind,body="text/css",b".red{color:#d00000;border-color:#d00000}"
        elif self.path=="/blue.css":
            kind,body="text/css",b".blue{color:#0000d0;border-color:#0000d0}"
        elif self.path=="/missing-photo.svg":
            self.send_error(404);return
        elif self.path.endswith("/rich"):
            base=self.path[:-len("/rich")]
            kind="text/html"
            body=('''<!doctype html><html><head><link rel="stylesheet" href="/red.css"><link rel="stylesheet" href="/blue.css"></head><body>
<h1 class="red" id="rendered">Before JS</h1><p class="blue">Blue reference</p>
<img src="/image.svg" alt="loaded"><img src="/missing-photo.svg" alt="missing">
<button type="button" aria-expanded="false" aria-controls="menu" onclick="document.querySelector('#menu').hidden=false">Open menu</button><div id="menu" hidden>Menu state</div>
<details><summary>Accordion</summary><p>Accordion state</p></details>
<div style="height:70px;overflow:auto"><div style="height:200px">Scrollable content</div><p>Container bottom</p></div>
<iframe id="preview" src="/embed/"></iframe><x-open></x-open><canvas width="20" height="20"></canvas>
<a id="childLink" href="'''+base+'''/child">Child</a><a href="'''+base+'''/extra">Extra</a>
<script>setTimeout(()=>document.querySelector('h1').textContent='Rendered by JavaScript',150);
const s=document.querySelector('x-open').attachShadow({mode:'open'});s.innerHTML='<style>span{color:purple}</style><span>Shadow reference</span>';
document.querySelector('canvas').getContext('2d').fillRect(0,0,20,20);
</script></body></html>''').encode()
        elif self.path.endswith("/child"):
            kind="text/html";body=('<html><body><h1>Child captured</h1><a href="'+self.path[:-6]+'/rich">Back</a></body></html>').encode()
        elif self.path.endswith("/slow"):
            kind="text/html";body=b'<html><body><h1>Useful before deadline</h1><p id="unstable">0</p><script>let n=0;setInterval(()=>document.querySelector("p").textContent=String(++n),50)</script></body></html>'
        elif self.path.endswith("/late-blank"):
            kind="text/html";body=b'<html><body><div id="root"></div><script>setTimeout(()=>document.querySelector("div").textContent="Initially empty SPA rendered",200)</script></body></html>'
        else:return super().do_GET()
        self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)

def complete_main():
    import hashlib,time,functools,os,urllib.request
    from http.server import SimpleHTTPRequestHandler
    from website_downloader import app as web_module
    fixture=ThreadingHTTPServer(("127.0.0.1",0),CompleteFixture)
    web=make_server("127.0.0.1",0,app,threaded=True)
    for server in (fixture,web):threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{fixture.server_port}/integration-{uuid.uuid4().hex}"
    web_url=f"http://127.0.0.1:{web.server_port}"
    evidence=ROOT/".cache"/"website-downloader"/"evidence"/"complete";evidence.mkdir(parents=True,exist_ok=True)
    created=[];reports=[];ids=[]
    def run_cli(url,*args):
        return subprocess.run([sys.executable,"-m","website_downloader",url,*args],cwd=ROOT,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=150,env={**os.environ,"PYTHONIOENCODING":"utf-8"})
    def result_path(output):
        line=next(line for line in output.splitlines() if line.startswith("Relat") and ": " in line)
        return Path(line.split(": ",1)[1]).resolve()
    try:
        # Confirm initially empty DOM is not rejected before its script renders.
        spa=run_cli(base+"/late-blank","--max-states","0","--timeout-seconds","20")
        assert spa.returncode==0,spa.stdout+spa.stderr
        spa_report=result_path(spa.stdout);created.append(spa_report.parent)
        assert "Initially empty SPA rendered" in (spa_report.parent/"index.html").read_text(encoding="utf-8")
        # A real deadline interrupts unstable content but preserves an early useful snapshot.
        slow=run_cli(base+"/slow","--max-states","0","--timeout-seconds","3")
        assert slow.returncode==0,slow.stdout+slow.stderr
        slow_report=result_path(slow.stdout);created.append(slow_report.parent)
        slow_data=json.loads(slow_report.read_text(encoding="utf-8"))
        assert slow_data["status"]=="partial" and slow_data["stop_reason"]=="time_limit",slow_data
        reports.append({"scenario":"real_deadline","report":str(slow_report),"status":slow_data["status"]})
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(viewport={"width":1280,"height":1000})
            page.goto(web_url)
            page.wait_for_function('window.settingsUI !== undefined')
            page.evaluate('window.settingsUI.ready')
            assert page.locator('[role="tab"]').count()==3
            page.locator('#tab-sites').focus();page.keyboard.press('End')
            assert page.locator('#panel-settings').is_visible()
            page.keyboard.press('ArrowLeft');assert page.locator('#panel-design-systems').is_visible()
            page.keyboard.press('Home');assert page.locator('#panel-sites').is_visible()
            assert not page.locator('#maxPages').is_visible()
            assert page.input_value("#maxPages")=="5"
            assert page.input_value("#maxDepth")=="1" and page.input_value("#timeoutSeconds")=="600"
            assert not page.is_checked("#includeInternal")
            page.fill("#urlInput",base+"/rich");page.click("#tab-settings");page.select_option("#captureMode","both")
            page.check("#includeInternal");page.fill("#maxPages","2");page.fill("#maxStates","2");page.fill("#timeoutSeconds","120")
            page.evaluate('window.settingsUI.flush()')
            configured=page.request.get(web_url+'/api/settings').json()['capture']
            assert configured['mode']=='both' and configured['include_internal'] and configured['max_pages']==2 and configured['max_states']==2,configured
            page.click("#tab-sites")
            page.click("#downloadBtn")
            page.wait_for_function("document.querySelector('#logContainer').textContent.includes('Preparando navegador da captura')",timeout=10000)
            assert not page.inner_text("#savedPath"), "Progress must arrive before capture completion"
            assert page.is_disabled("#downloadBtn")
            page.wait_for_function("document.querySelector('#captureProgress').textContent.includes('Tempo decorrido:')",timeout=5000)
            # Exercise the status fallback while a real browser capture is still running.
            page.evaluate("() => {eventSource.dispatchEvent(new Event('error'));return finish(currentSessionId);}")
            assert page.is_disabled("#downloadBtn"), "Reconnection must not unlock an active capture"
            page.wait_for_function("document.querySelector('#savedPath').textContent.startsWith('sites/')",timeout=150000)
            page.locator('#successMessage > .result-details > summary').click()
            saved=(ROOT/page.inner_text("#savedPath")).resolve();created.append(saved)
            report=json.loads((saved/"capture-report.json").read_text(encoding="utf-8"))
            ids.append(report["capture_id"])
            assert len(report["pages"])==2 and all(set(p["modes"])=={"desktop","mobile"} for p in report["pages"])
            assert report["status"]=="partial" and report["stop_reason"]=="page_limit",report["stop_reason"]
            assert report["acceptance"]["status"]=="pending"
            assert report["validation"]["contexts"],report["validation"]
            for p in report["pages"]:
                for mode,data in p["modes"].items():
                    for state in data["states"]:
                        if state["status"]!="captured":continue
                        assert (saved/state["screenshot_path"]).is_file()
                        assert all((saved/doc["rendered_path"]).is_file() and (saved/doc["offline_path"]).is_file() for doc in state["documents"])
            docs=report["pages"][0]["modes"]["desktop"]["documents"]
            assert len(docs)==3
            assert "Nested rendered late" in (saved/docs[2]["rendered_path"]).read_text(encoding="utf-8")
            assert b"Before JS" in (saved/docs[0]["original_path"]).read_bytes()
            for resource in report["resources"]:
                if resource.get("original_path"):
                    assert hashlib.sha256((saved/resource["original_path"]).read_bytes()).hexdigest()==resource["body_sha256"]
            assert json.loads((saved/"analysis/styles.json").read_text(encoding="utf-8"))["observations"]
            assert page.inner_text("#resultTitle")=="Captura parcial salva"
            page.locator('.capture-logs > summary').click()
            logs=page.inner_text("#logContainer")
            assert "Estado 1/2" in logs and "Preparando arquivos offline" in logs and "Validação offline" in logs, logs
            assert "Tempo decorrido:" in page.inner_text("#captureProgress")
            assert not page.is_disabled("#downloadBtn")
            progress_evidence=ROOT/".cache"/"sdd-bugfix-progress"
            progress_evidence.mkdir(parents=True,exist_ok=True)
            (progress_evidence/"ui-logs.txt").write_text(logs,encoding="utf-8")
            assert page.locator("#artifactList a").count()>4
            page.screenshot(path=str(evidence/"ui-desktop.png"),full_page=True,animations="disabled")
            # Same shipped UI, mobile viewport; check overflow and labeling in one batched pass.
            mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            mobile.goto(web_url)
            assert mobile.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
            mobile.screenshot(path=str(evidence/"ui-mobile.png"),full_page=True,animations="disabled")
            # Reopen actual offline files on a separate origin and inspect preserved modern DOM.
            quiet=functools.partial(__import__("website_downloader.validation",fromlist=["QuietHandler"]).QuietHandler,directory=str(saved))
            offline=ThreadingHTTPServer(("127.0.0.1",0),quiet)
            threading.Thread(target=offline.serve_forever,daemon=True).start()
            try:
                captured=browser.new_page()
                captured.goto(f"http://127.0.0.1:{offline.server_port}/index.html")
                assert captured.evaluate("document.querySelector('x-open').shadowRoot.textContent.includes('Shadow reference')")
                assert captured.evaluate("getComputedStyle(document.querySelector('x-open').shadowRoot.querySelector('span')).color")=="rgb(128, 0, 128)"
                assert captured.locator('[data-capture-visual-only="canvas"]').count()==1
                captured.click("#childLink");assert "Child captured" in captured.inner_text("body")
            finally:offline.shutdown();offline.server_close()
            # Report and ZIP survive removal of transient sessions.
            report_url=page.locator("#reportLink").get_attribute("href")
            archive_url=page.locator("#downloadLink").get_attribute("href")
            web_module.download_results.clear();web_module.message_queues.clear()
            response=page.request.get(web_url+report_url);assert response.status==200
            archive=page.request.get(web_url+archive_url);assert archive.status==200
            with zipfile.ZipFile(BytesIO(archive.body())) as output:assert "capture-report.json" in output.namelist()
            # Real application process restart: a fresh process reconstructs report access from disk.
            port_socket=__import__("socket").socket();port_socket.bind(("127.0.0.1",0));restart_port=port_socket.getsockname()[1];port_socket.close()
            process=subprocess.Popen([sys.executable,"-c",f"from website_downloader.app import app;app.run(host='127.0.0.1',port={restart_port},debug=False)"],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            try:
                for _ in range(100):
                    try:
                        with urllib.request.urlopen(f"http://127.0.0.1:{restart_port}"+report_url,timeout=.2) as response:
                            assert json.load(response)["capture_id"]==report["capture_id"]
                        with urllib.request.urlopen(f"http://127.0.0.1:{restart_port}"+archive_url,timeout=10) as response:
                            with zipfile.ZipFile(BytesIO(response.read())) as archive:
                                for file in saved.rglob("*"):
                                    if file.is_file():assert archive.read(file.relative_to(saved).as_posix())==file.read_bytes()
                        break
                    except OSError:time.sleep(.1)
                else:raise AssertionError("Restarted service did not expose persistent report")
            finally:process.terminate();process.wait(timeout=10)
            # Error has a persistent report and no useful capture.
            error=page.request.post(web_url+"/start-download",data={"url":base+"/missing","timeout_seconds":10})
            error_session=error.json()["session_id"]
            for _ in range(100):
                error_result=page.request.get(web_url+"/status/"+error_session).json()
                if error_result["status"]!="processing":break
                time.sleep(.1)
            assert error_result["status"]=="error" and error_result["quality"]=="error"
            error_report=page.request.get(web_url+error_result["report_url"]);assert error_report.status==200
            assert error_report.json()["acceptance"]["status"]=="pending"
            # Keep a reviewable copy of this local fixture's artifacts after cleaning sites/.
            review=evidence/"capture"
            if review.exists():
                assert review.resolve().parent==evidence.resolve()
                shutil.rmtree(review)
            shutil.copytree(saved,review)
            browser.close()
        (evidence/"result.json").write_text(json.dumps({"source":"local controlled fixtures, real Chromium","status":"passed","capture_id":report["capture_id"],"page_count":len(report["pages"]),"modes":["desktop","mobile"],"real_restart":"passed","deadline":"partial_preserved","error":"diagnostic_only","acceptance":"pending","artifacts":"capture/"},indent=2)+"\n",encoding="utf-8")
        print("PASS complete capture: both modes, bounded pages, nested frames, states, styles, shadow/canvas, offline verification, partial/error, ZIP and actual process restart")
    finally:
        wait_for_owned_captures()
        for server in (fixture,web):server.shutdown();server.server_close()
        from website_downloader.artifact_store import site_name
        prefix=site_name(base+"/rich").rsplit("_",1)[0]
        candidates=set(created)
        for path in (ROOT/"sites").iterdir():
            metadata=path/"capture.json"
            if metadata.is_file():
                try:
                    if json.loads(metadata.read_text(encoding="utf-8")).get("url","").startswith(base+"/"):candidates.add(path)
                except (ValueError,OSError):pass
        for path in candidates:
            resolved=path.resolve()
            assert resolved.parent==(ROOT/"sites").resolve()
            assert json.loads((resolved/"capture.json").read_text(encoding="utf-8"))["url"].startswith(base+"/")
            shutil.rmtree(resolved)

if __name__ == "__main__":
    import tempfile
    from unittest.mock import patch
    from website_downloader import app as web_module, service
    project_root = ROOT
    with tempfile.TemporaryDirectory(prefix="download-e2e-") as temporary:
        ROOT = Path(temporary)
        # Child CLI/restart processes resolve their own package root to this copy.
        shutil.copytree(project_root / "website_downloader", ROOT / "website_downloader",
                        ignore=shutil.ignore_patterns("__pycache__"))
        with patch.object(web_module, "PROJECT_ROOT", ROOT), patch.object(service, "SITES_DIR", ROOT / "sites"):
            main()
            complete_main()
        evidence = project_root / ".cache/verification-006" / ("smoke-download-" + uuid.uuid4().hex)
        shutil.copytree(ROOT / ".cache/website-downloader/evidence", evidence)
        print(evidence)
