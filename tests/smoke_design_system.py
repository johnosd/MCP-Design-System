"""Feature 002: real Chromium, local HTTP fixtures and disposable roots; no public-site proof."""
import functools,hashlib,json,os,shutil,socket,subprocess,sys,tempfile,threading,time
from http.server import BaseHTTPRequestHandler,SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen,Request
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
from playwright.sync_api import sync_playwright
import playwright
from design_system_fixtures import tree_hashes
from website_downloader.design_system.api import site_directory,site_identity

EVIDENCE=ROOT/".cache/design-system/evidence/002"
class Fixture(BaseHTTPRequestHandler):
    label="A";hits=[]
    def do_GET(self):
        type(self).hits.append(self.path)
        if self.path=="/font.ttf":
            kind="font/ttf";body=next((Path(playwright.__file__).parent/"driver/package/lib/vite/traceViewer").glob("*.ttf")).read_bytes()
        elif self.path=="/image.svg":
            kind="image/svg+xml";body=b'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48"><rect width="48" height="48" fill="#b45309"/></svg>'
        elif self.path=="/theme.css":
            kind="text/css";body=b"""@font-face{font-family:FixtureFont;src:url(/font.ttf)}body{font-family:FixtureFont,serif;color:rgb(20,40,60);background:rgb(242,246,250);margin:0}#hero{padding:24px;background:#e8eef4}button{font-family:FixtureFont;color:rgb(160,40,20);padding:12px;border:1px solid;border-radius:6px}button::before{content:"+";color:green}#menu{padding:12px}article{padding:12px;border:1px solid} @media(max-width:600px){button{color:rgb(20,40,160)}}.unused{color:#abcdef}"""
        else:
            kind="text/html; charset=utf-8";label=type(self).label
            card='<article id="oldCard">Only A card</article>' if label=="A" else ""
            body=f"""<!doctype html><html><head><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="/theme.css"></head><body>
<section id="hero"><h1>Local hero {label}</h1><img src="/image.svg" alt="Brand">
<button type="button" id="menuButton" aria-expanded="false" aria-controls="menu" onclick="document.querySelector('#menu').hidden=false;this.setAttribute('aria-expanded','true')">Menu</button>
<nav id="menu" hidden>Opened menu {label}</nav><button type="button" id="cta">CTA {label}</button></section>
{card}<script>window.sourceRan=true</script></body></html>""".encode()
        self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def log_message(self,*_):pass

def available_port():
    with socket.socket() as sock:sock.bind(("127.0.0.1",0));return sock.getsockname()[1]

def main():
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    checks=[];process=None;log=None
    fixture=ThreadingHTTPServer(("127.0.0.1",0),Fixture)
    threading.Thread(target=fixture.serve_forever,daemon=True).start()
    with tempfile.TemporaryDirectory(prefix="ds-e2e-") as temporary:
        root=Path(temporary);port=available_port();base=f"http://127.0.0.1:{port}"
        origin=f"http://127.0.0.1:{fixture.server_port}"
        env={**os.environ,"PYTHONIOENCODING":"utf-8","DS_TEST_ROOT":str(root),"DS_TEST_PORT":str(port)}
        def record(name):
            checks.append(name);print("PASS "+name,flush=True)
        def start_server():
            nonlocal process,log
            log=(EVIDENCE/"server.log").open("a",encoding="utf-8")
            code="""import os
from pathlib import Path
from website_downloader import app as web,service
root=Path(os.environ['DS_TEST_ROOT']);web.PROJECT_ROOT=root;service.SITES_DIR=root/'sites';service.CACHE_DIR=root/'.cache/website-downloader'
from werkzeug.serving import make_server
import threading
server=make_server('127.0.0.1',int(os.environ['DS_TEST_PORT']),web.app,threaded=True)
@web.app.post('/__test_shutdown')
def stop():
 threading.Thread(target=server.shutdown,daemon=True).start()
 return {'stopping':True}
server.serve_forever();server.server_close()
"""
            process=subprocess.Popen([sys.executable,"-c",code],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            deadline=time.monotonic()+20
            while time.monotonic()<deadline:
                if process.poll() is not None:raise AssertionError((EVIDENCE/"server.log").read_text(encoding='utf-8'))
                try:
                    with urlopen(base,timeout=1) as response:
                        if response.status==200:return
                except OSError:time.sleep(.1)
            raise AssertionError("Server startup timeout")
        def stop_server():
            nonlocal process,log
            if process:
                try:
                    with urlopen(Request(base+"/__test_shutdown",data=b"",method="POST"),timeout=3):pass
                    process.wait(timeout=10)
                except (OSError,subprocess.TimeoutExpired):
                    process.terminate();process.wait(timeout=10)
                process=None
            if log:log.close();log=None
        def report_for(page):
            response=page.request.get(base+page.locator("#dsReport").get_attribute("href"))
            assert response.status==200,response.text()
            return response.json()
        def capture(page,path):
            page.click("#tab-sites");page.fill("#urlInput",origin+path);page.click("#tab-settings");page.select_option("#captureMode","both")
            page.fill("#maxStates","1");page.fill("#timeoutSeconds","90")
            page.click("#tab-sites")
            page.click("#downloadBtn")
            page.wait_for_function("document.querySelector('#savedPath').textContent.startsWith('sites/')",timeout=120000)
            page.locator('#successMessage > .result-details > summary').click()
            source=root/page.locator("#savedPath").inner_text()
            assert source.is_dir(),source
            return source
        def wait_result(page):
            page.wait_for_function("!document.querySelector('#dsResult').hidden",timeout=120000)
            assert not page.locator("#dsCatalog").is_hidden(),page.locator("#dsResult").inner_text()
            return report_for(page)
        try:
            start_server()
            with sync_playwright() as pw:
                browser=pw.chromium.launch()
                page=browser.new_page(viewport={"width":1280,"height":1000})
                errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
                page.goto(base)
                source=capture(page,"/a")
                source_hashes=tree_hashes(source)
                assert not list((root/"design-system/original").glob("*/design-system.html"))
                assert page.locator("#generateAfterDownloadBtn").is_visible()
                record("download real desktop/mobile sem geração automática")
                # Options above the fold are used by both entry points.
                page.click("#tab-settings");page.fill("#dsTimeout","90");page.fill("#dsComponents","40")
                # Force SSE disconnection; independent status polling must complete.
                page.route("**/design-system-api/generations/*/events",lambda route:route.abort())
                page.click("#tab-sites");page.click("#generateAfterDownloadBtn")
                page.wait_for_function("document.querySelector('#dsLogs').childElementCount>0 || document.querySelector('#dsProgress').textContent.includes('interrompida')",timeout=20000)
                assert page.locator("#dsGenerate").is_disabled()
                first=wait_result(page)
                page.unroute("**/design-system-api/generations/*/events")
                key=first["site_key"];sid=first["site_id"];target=root/"design-system/original"/sid
                assert first["acceptance"]["status"]=="pending"
                assert {c["mode"] for c in first["contexts"]}=={"desktop","mobile"}
                assert len({c["state_id"] for c in first["contexts"]})>=2,first["contexts"]
                assert any(c["kind"]=="hero" for c in first["components"])
                assert any(c["selector"]=="#cta" for c in first["components"])
                lean=json.loads((target/"tokens.json").read_text(encoding='utf-8'))["tokens"];assert 0<len(lean)<=150 and all(t["origin"] in ("extracted","derived") and t["evidence_ids"] for t in lean)
                inventory=json.loads((target/"tokens-inventory.json").read_text(encoding='utf-8'))
                assert any("declared" in v["kinds"] and v["value"] in ("#abcdef","rgb(171, 205, 239)") for v in inventory["values"]),"o valor declarado e não usado fica no inventário"
                assert not any(t["value"] in ("#abcdef","rgb(171, 205, 239)") for t in lean),"o valor não usado não entra nos tokens enxutos"
                assert (target/"evidence.html").is_file() and (target/"catalog-model.json").is_file()
                assert first["validation"]["contexts"],first["validation"]
                assert tree_hashes(source)==source_hashes
                assert not errors,errors
                record("botão pós-download + polling após perda de SSE + contextos e tokens reais")
                # Replay does not consume logs, including completion after reconnect.
                gid=first["generation_id"];events_url=base+"/design-system-api/generations/"+gid+"/events"
                events=page.request.get(events_url).text()
                assert "event: log" in events and "event: done" in events
                replay=page.request.get(events_url,headers={"Last-Event-ID":"1"}).text()
                assert "id: 1\n" not in replay and "event: done" in replay
                record("SSE com replay por Last-Event-ID e término consultável")
                # Sandbox preview must load child CSS/images/fonts and never execute source JS.
                component=next(c for c in first["components"] if c["selector"]=="#cta" and c["context"]["mode"]=="desktop")
                preview=browser.new_page();preview.goto(base+"/design-system-files/"+sid+"/"+component["html_path"])
                preview.evaluate("() => document.fonts.ready")
                info=preview.evaluate("() => ({color:getComputedStyle(document.querySelector('#cta')).color,pseudo:getComputedStyle(document.querySelector('#cta'),'::before').content,fonts:[...document.fonts].map(f=>[f.family,f.status]),ran:window.sourceRan||false})")
                assert info["color"]=="rgb(160, 40, 20)",info
                assert info["pseudo"]=='"+"',info
                assert ["FixtureFont","loaded"] in info["fonts"],info
                assert not info["ran"],info
                catalog=browser.new_page();catalog.goto(base+"/design-system-files/"+sid+"/design-system.html")
                assert key in catalog.locator("body").inner_text()
                assert catalog.locator(".hero").count()==1 and catalog.locator("[data-ds-item] a[data-evidence]").count()>=5
                catalog.locator("#components").scroll_into_view_if_needed()
                catalog.screenshot(path=str(EVIDENCE/"catalog-desktop.png"))
                # Real iframe nesting under CSP must show content.
                assert catalog.locator("#components [data-ds-sample]").count()>=1 and {"button","card","table","modal"}<=set(catalog.locator("[data-family]").evaluate_all("n=>n.map(e=>e.dataset.family)"))
                record("preview CSP: CSS/fonte/pseudo-elemento e iframe local; scripts inertes")
                # Feature 005: evidence page, hash policy, recorded LLM layer, restart and a copied folder (SC-011..SC-014).
                head=browser.new_page().request.get(base+"/design-system-files/"+sid+"/design-system.html").headers
                assert "script-src 'sha256-" in head["content-security-policy"] and "sandbox" in head["content-security-policy"],head
                evidence=browser.new_page();evidence.goto(base+"/design-system-files/"+sid+"/evidence.html")
                assert evidence.locator("section[id]").count()>=5 and evidence.locator("script").count()==0
                first_item=catalog.locator("[data-ds-item] a[data-evidence]").first.get_attribute("href").split("#")[1]
                assert evidence.locator("#"+first_item).count()==1
                from website_downloader.design_system import refine
                roots={"output_root":root/"design-system/original","cache_dir":root/".cache/design-system"}
                before=tree_hashes(target)
                request=json.loads((refine.export_request(key,screenshots=False,**roots)/"request.json").read_text(encoding="utf-8"))
                reply={"schema_version":1,"generation_id":request["generation_id"],"items":[
                    {"id":"nome","kind":"names","target":"family:button","value":{"label":"Ações gravadas"}},
                    {"id":"ruim","kind":"components","value":{"family":"faixa","label":"Faixa","html":"<script>1</script>","css":".a{color:#000}"}}]}
                applied=refine.apply_response(key,reply,**roots)
                assert applied.accepted==("nome",) and [r["id"] for r in applied.rejected]==["ruim"],applied
                catalog.reload()
                assert "Ações gravadas" in catalog.locator("body").inner_text() and catalog.locator(".tag.llm").count()>=1
                refine.set_enabled(key,"names",False,**roots)
                catalog.reload();assert "Ações gravadas" not in catalog.locator("body").inner_text()
                refine.set_enabled(key,"names",True,**roots)
                copy_with_layer=root/"copy-with-layer";shutil.copytree(target,copy_with_layer)
                local=browser.new_page();local.goto((copy_with_layer/"design-system.html").as_uri())
                assert "Ações gravadas" in local.locator("body").inner_text(),"a camada gravada viaja com a pasta copiada"
                refine.remove_layer(key,**roots)
                assert {k:v for k,v in tree_hashes(target).items() if k!=".design-system-manifest.json"}=={k:v for k,v in before.items() if k!=".design-system-manifest.json"}
                record("evidências, CSP por hash, camada gravada (liga/desliga/remove) e cópia da pasta")
                # Copy only published result; source server requests may not increase.
                hits=len(Fixture.hits)
                moved=root/"moved";shutil.copytree(target,moved)
                class Quiet(SimpleHTTPRequestHandler):
                    def log_message(self,*_):pass
                portable=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(moved)))
                threading.Thread(target=portable.serve_forever,daemon=True).start()
                try:
                    local=f"http://127.0.0.1:{portable.server_port}"
                    requested=[]
                    def restrict(route):
                        requested.append(route.request.url)
                        if route.request.url.startswith(local+"/") or route.request.url.startswith(moved.as_uri()+"/"):route.continue_()
                        else:route.abort()
                    context=browser.new_context();context.route("**/*",restrict)
                    moved_page=context.new_page();moved_page.goto(local+"/"+component["html_path"]);moved_page.evaluate("() => document.fonts.ready")
                    assert moved_page.locator("#cta").inner_text()=="CTA A"
                    assert ["FixtureFont","loaded"] in moved_page.evaluate("() => [...document.fonts].map(f=>[f.family,f.status])")
                    assert all(url.startswith(local+"/") for url in requested),requested
                    assert len(Fixture.hits)==hits
                    moved_page.goto((moved/component["html_path"]).as_uri())
                    assert moved_page.locator("#cta").inner_text()=="CTA A"
                    context.close()
                finally:portable.shutdown();portable.server_close()
                record("saída movida HTTP e file://, fontes locais, sem requisições ao site de origem")
                # Preserve pre-existing unrelated content, and remove stale generated examples.
                (target/"index.html").write_bytes(b"ORIGINAL INDEX");(target/"assets").mkdir();(target/"assets/keep.txt").write_bytes(b"ORIGINAL ASSET")
                owned_before=set(json.loads((target/".design-system-manifest.json").read_text(encoding='utf-8'))["files"])
                Fixture.label="B";page.reload();source_b=capture(page,"/b")
                assert len(list((root/"design-system/original").glob("*/design-system.html")))==1
                page.click("#tab-design-systems");page.locator('#dsCreatePanel > summary').click();page.click("#dsRefresh")
                page.wait_for_function("document.querySelector('#dsSource').options.length>=3")
                selected=next(row for row in page.request.get(base+"/design-system-api/sources").json()["sources"] if row["label"]==source_b.name)
                page.select_option("#dsSource",selected["source_id"])
                page.wait_for_function("document.querySelector('#dsDestination').textContent.includes('substituída')")
                page.click("#tab-settings");page.fill("#dsTimeout","90");page.fill("#dsComponents","40");page.click("#tab-design-systems");page.click("#dsGenerate")
                second=wait_result(page)
                assert second["site_id"]==sid
                assert "CTA B" in (target/"design-system.html").read_text(encoding='utf-8')
                assert "Only A card" not in (target/"design-system.html").read_text(encoding='utf-8')
                assert (target/"index.html").read_bytes()==b"ORIGINAL INDEX"
                assert (target/"assets/keep.txt").read_bytes()==b"ORIGINAL ASSET"
                owned_after=set(json.loads((target/".design-system-manifest.json").read_text(encoding='utf-8'))["files"])
                for obsolete in owned_before-owned_after:assert not (target/obsolete).exists(),obsolete
                assert tree_hashes(source)==source_hashes
                record("seleção de captura salva: A→B em destino único, obsoletos removidos, originais preservados")
                page.locator("#dsHeading").scroll_into_view_if_needed()
                page.screenshot(path=str(EVIDENCE/"interface-desktop.png"))
                page.set_viewport_size({"width":390,"height":844})
                page.locator("#dsHeading").scroll_into_view_if_needed()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                page.screenshot(path=str(EVIDENCE/"interface-mobile.png"))
                # Legacy without identity: explicit URL solely identifies the destination.
                legacy_hits=len(Fixture.hits)
                legacy=root/"sites/legacy";legacy.mkdir()
                (legacy/"index.html").write_text('<html><head><style>body{color:#123456}button{padding:8px}</style></head><body><section id="hero"><h1>Legacy hero</h1><button id="cta">Legacy CTA</button></section><script>fetch("https://never.invalid")</script></body></html>')
                page.click("#tab-design-systems");page.locator('#dsCreatePanel > summary').click();page.click("#dsRefresh")
                page.wait_for_function("Array.from(document.querySelector('#dsSource').options).some(o=>o.textContent.includes('legacy'))")
                legacy_id=next(row["source_id"] for row in page.request.get(base+"/design-system-api/sources").json()["sources"] if row["label"]=="legacy")
                page.select_option("#dsSource",legacy_id);assert page.locator("#dsIdentityGroup").is_visible()
                page.fill("#dsSiteUrl","https://legacy.example");page.click("#tab-settings");page.fill("#dsComponents","4");page.click("#tab-design-systems");page.click("#dsGenerate")
                legacy_report=wait_result(page)
                assert legacy_report["status"]=="partial"
                assert {c["mode"] for c in legacy_report["contexts"]}=={"unknown"}
                assert any(i["code"]=="legacy_unobserved" for i in legacy_report["issues"])
                assert len(Fixture.hits)==legacy_hits
                record("legado sem identidade: URL informada, qualidade parcial e modo desconhecido")
                # Failure without useful content keeps prior result byte-for-byte.
                prior=tree_hashes(target)
                empty=root/"sites/empty";empty.mkdir();(empty/"index.html").write_text("<html><body></body></html>")
                empty_id=next(row["source_id"] for row in page.request.get(base+"/design-system-api/sources").json()["sources"] if row["label"]=="empty")
                response=page.request.post(base+"/design-system-api/generations",data={"source_id":empty_id,"site_url":origin,"limits":{"max_components":4}})
                assert response.status==202,response.text()
                failure=response.json();deadline=time.monotonic()+30
                while time.monotonic()<deadline:
                    final=page.request.get(base+failure["status_url"]).json()
                    if final["status"]!="processing":break
                    time.sleep(.1)
                assert final["status"]=="error",final
                assert tree_hashes(target)==prior
                assert page.request.get(base+final["report_url"]).json()["status"]=="error"
                record("entrada vazia: diagnóstico persistente e saída anterior intacta")
                assert not errors,errors
                # Restart actual app process, and recover an interrupted directory swap.
                stop_server()
                package=root/"crash-package";shutil.copytree(target,package)
                code="""from pathlib import Path
import sys,os,json
from website_downloader.design_system.publication import DesignSystemPublisher
root=Path(sys.argv[1]);key=sys.argv[2];sid=sys.argv[3];target=root/'design-system/original'/sid
def replace(src,dest):
 if Path(dest)==target:os._exit(19)
 return os.replace(src,dest)
p=DesignSystemPublisher(root/'design-system/original',root/'.cache/design-system',replace=replace)
names=tuple(json.loads((root/'crash-package/.design-system-manifest.json').read_text(encoding='utf-8'))['files'])
with p.transaction(key) as tx:tx.publish(root/'crash-package',generated_files=names)
"""
                crash=subprocess.run([sys.executable,"-c",code,str(root),key,sid],cwd=ROOT,capture_output=True,timeout=20)
                assert crash.returncode==19,crash.stderr
                assert not target.exists()
                start_server()
                rows=page.request.get(base+"/design-system-api/sites").json()["sites"]
                assert any(r["site_id"]==sid for r in rows)
                assert tree_hashes(target)==prior
                assert page.request.get(base+"/design-system-api/sites/"+sid+"/report").json()["generation_id"]==second["generation_id"]
                assert page.request.get(base+"/design-system-api/generations/"+second["generation_id"]).status==404
                assert page.request.get(base+"/design-system-files/"+sid+"/design-system.html").status==200
                record("morte real entre renames + reinício do servidor recupera saída e consulta persistente")
                # Separate process lock: API must report error without modifying output.
                ready=root/"lock-ready";release=root/"lock-release"
                lockcode="""from pathlib import Path
import sys,time
from website_downloader.design_system.publication import DesignSystemPublisher
root=Path(sys.argv[1]);p=DesignSystemPublisher(root/'design-system/original',root/'.cache/design-system')
with p.transaction(sys.argv[2]):
 (root/'lock-ready').write_text('ready')
 deadline=time.monotonic()+30
 while not (root/'lock-release').exists() and time.monotonic()<deadline:time.sleep(.05)
"""
                locker=subprocess.Popen([sys.executable,"-c",lockcode,str(root),key],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                try:
                    deadline=time.monotonic()+10
                    while not ready.exists() and time.monotonic()<deadline:time.sleep(.05)
                    assert ready.exists()
                    response=page.request.post(base+"/design-system-api/generations",data={"source_id":selected["source_id"],"limits":{"max_components":4}})
                    assert response.status==202,response.text()
                    job=response.json()
                    deadline=time.monotonic()+20
                    while time.monotonic()<deadline:
                        final=page.request.get(base+job["status_url"]).json()
                        if final["status"]!="processing":break
                        time.sleep(.1)
                    assert final["status"]=="error" and final["code"]=="site_busy",final
                    assert tree_hashes(target)==prior
                finally:release.write_text("release");locker.communicate(timeout=15)
                record("lock entre processos: conflito explícito e nenhuma alteração na saída")
                (EVIDENCE/"generation-report.json").write_text(json.dumps(second,ensure_ascii=False,indent=2),encoding="utf-8")
                (EVIDENCE/"result.json").write_text(json.dumps({"status":"passed","checks":checks,"source":"local HTTP fixture","browser":"real Chromium","public_sites":"not_run","human_acceptance":"pending","capture_hashes_preserved":True,"package_fingerprint":hashlib.sha256(json.dumps(prior,sort_keys=True).encode()).hexdigest()},ensure_ascii=False,indent=2),encoding="utf-8")
                browser.close()
        finally:
            stop_server();fixture.shutdown();fixture.server_close()
    print("PASS all feature-002 browser checks",flush=True)
if __name__=="__main__":main()
