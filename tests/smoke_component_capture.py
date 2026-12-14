"""004 integrated local evidence: real UI, capture, generation, portable package and operations."""
import contextlib,functools,hashlib,json,re,shutil,subprocess,sys,threading,time,uuid,zipfile
from io import BytesIO
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from playwright.sync_api import sync_playwright,expect
from werkzeug.serving import make_server
from website_downloader import app as web,service
from website_downloader.validation import QuietHandler
from website_downloader.design_system.api import site_directory
from component_capture_fixtures import ComponentFixture
from design_system_fixtures import tree_hashes

class Fixture(ComponentFixture):
    def do_GET(self):
        if self.path=='/showcase':
            body=b'''<!doctype html><meta name="viewport" content="width=device-width"><style>body{font:16px Arial;margin:16px}iframe{width:calc(100% - 4px);height:720px;border:1px solid #ccc}</style><h1>Component reference</h1><script>fetch('/payload').then(r=>r.text()).then(t=>{const f=document.createElement('iframe');f.title='Component reference';f.srcdoc=t;document.body.append(f)})</script>'''
            self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        else:super().do_GET()

def main():
    out=ROOT/'.cache/capture-components/smoke'/('run-'+time.strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex[:8]);out.mkdir(parents=True,exist_ok=False);work=out/'root';servers=[];threads=[]
    result={'source':'controlled localhost corpus; real Chromium and real pipeline','run_id':out.name,'checks':[],'acceptance':'pending'}
    def start(server):
        servers.append(server);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();threads.append(thread);return f'http://127.0.0.1:{server.server_port}'
    def record(name):result['checks'].append(name)
    def capture(options,**kwargs):return service.capture_with_options(options,sites_dir=work/'sites',**kwargs)
    fixture=start(ThreadingHTTPServer(('127.0.0.1',0),Fixture));ui=start(make_server('127.0.0.1',0,web.app,threaded=True))
    try:
        with (out/'execution.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log),patch.object(web,'PROJECT_ROOT',work),patch.object(web,'capture_with_options',side_effect=capture),sync_playwright() as pw:
            browser=pw.chromium.launch()
            try:
                context=browser.new_context(viewport={'width':1440,'height':1000},service_workers='block');page=context.new_page();page.goto(ui)
                page.locator('#urlInput').fill(fixture+'/showcase');page.locator('#tab-settings').click();page.locator('#captureMode').select_option('both');page.locator('#maxStates').fill('3');page.locator('#timeoutSeconds').fill('150')
                page.get_by_text('Limites de movimento por página e modo',exact=True).click();page.locator('#motionSeconds').fill('1.2');page.locator('#motionFrames').fill('6');page.locator('#tab-sites').click();page.locator('#downloadBtn').click()
                expect(page.locator('#captureForm')).to_have_attribute('aria-busy','false',timeout=180000)
                session=page.evaluate('currentSessionId');status=context.request.get(ui+'/status/'+session).json();assert status['status']=='complete',status
                cid=status['capture_id'];saved=work/status['site_path'];report=json.loads((saved/'capture-report.json').read_text(encoding='utf-8'));before=tree_hashes(saved)
                packet=json.loads((saved/report['extensions']['component_evidence']['path']).read_text(encoding='utf-8'))
                assert packet['instances'] and packet['gaps'];assert {'desktop','mobile'}=={c['mode'] for c in packet['contexts']};assert any(c['frame_id']!='main' for c in packet['contexts'])
                assert any(a['type']=='click' for a in packet['actions']);assert report['acceptance']['status']=='pending';record('capture UI desktop/mobile, frame, click, identity and explicit gaps')
                page.screenshot(path=str(out/'ui-desktop.png'),full_page=True)
                sources=context.request.get(ui+'/design-system-api/sources').json()['sources'];source=next(s for s in sources if s['capture_id']==cid)
                started=context.request.post(ui+'/design-system-api/generations',data={'source_id':source['source_id'],'limits':{'timeout_seconds':180,'max_contexts':16,'max_components':16,'max_elements':500}})
                assert started.status==202,(started.status,started.text());gid=started.json()['generation_id'];deadline=time.monotonic()+200
                while time.monotonic()<deadline:
                    generation=context.request.get(ui+'/design-system-api/generations/'+gid).json()
                    if generation['status']!='processing':break
                    page.wait_for_timeout(200)
                assert generation['status']=='complete',generation;package=work/generation['destination'];generated=json.loads((package/'generation-report.json').read_text(encoding='utf-8'))
                assert generated.get('motion_examples'),generated.get('motion_evidence');assert generated.get('component_structure');record('real local generation with structure and authored animation examples')
                catalog=context.new_page();catalog.goto(ui+generation['catalog_url']);expect(catalog.locator('[data-motion-static]')).not_to_have_count(0)
                motion=next(f for f in catalog.frames if f.url.endswith('/motion.html'));motion.wait_for_function('window.__dsMotion?.entries.length>0');assert not motion.evaluate('window.__dsMotion.errors')
                play=motion.locator('[data-motion-command="play"]');play.focus();play.press('Enter');motion.locator('[data-motion-command="pause"]').click();paused=motion.evaluate('window.__dsMotion.sample()[0].time');page.wait_for_timeout(60);assert motion.evaluate('window.__dsMotion.sample()[0].time')==paused
                motion.locator('[data-motion-command="replay"]').click();motion.locator('[data-motion-command="reduce"]').click();assert motion.evaluate('window.__dsMotion.reduced');assert not motion.evaluate('()=>{try{return !!parent.document.body}catch{return false}}')
                play.focus();play.press('Tab');assert motion.evaluate('document.activeElement.dataset.motionCommand')=='pause';catalog.locator('#observed-motion').screenshot(path=str(out/'ds-motion-desktop.png'));record('actual controls, keyboard, pause stability, reduced motion and opaque iframe isolation')
                archive=context.request.get(ui+'/captures/'+cid+'/archive');assert archive.status==200
                with zipfile.ZipFile(BytesIO(archive.body())) as z:
                    assert report['extensions']['component_evidence']['path'] in z.namelist();assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
                moved=out/'exported-package';shutil.copytree(package,moved);export_origin=start(ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(moved))))
                offline=browser.new_context(service_workers='block');external=[]
                def guard(route):
                    if route.request.url.startswith(export_origin+'/'):route.continue_()
                    else:external.append(route.request.url);route.abort()
                offline.route('**/*',guard);portable=offline.new_page();portable.goto(export_origin+'/design-system.html');portable.locator('#observed-motion').scroll_into_view_if_needed();mf=next(f for f in portable.frames if f.url.endswith('/motion.html'));mf.wait_for_function('window.__dsMotion?.entries.length>0');assert not external;record('exported package runs over HTTP without external network')
                mobile=browser.new_context(**pw.devices['iPhone 13'],reduced_motion='reduce');mobile_page=mobile.new_page();mobile_page.goto(export_origin+'/design-system.html');mobile_page.locator('#observed-motion').scroll_into_view_if_needed();mobile_frame=next(f for f in mobile_page.frames if f.url.endswith('/motion.html'));mobile_frame.wait_for_function('window.__dsMotion?.reduced===true');mobile_page.locator('#observed-motion').screenshot(path=str(out/'ds-motion-mobile.png'));record('mobile emulation and system reduced-motion preference')
                origin_page=context.new_page();origin_page.goto(fixture+'/showcase');origin_page.wait_for_function('document.querySelector("iframe")?.contentDocument?.querySelector("#panel")');origin_page.screenshot(path=str(out/'source-desktop.png'),full_page=True)
                capture_origin=start(ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(saved))));captured=context.new_page();captured.goto(capture_origin+'/index.html');captured.screenshot(path=str(out/'capture-desktop.png'),full_page=True)
                source_mobile=mobile.new_page();source_mobile.goto(fixture+'/showcase');source_mobile.wait_for_function('document.querySelector("iframe")?.contentDocument?.querySelector("#panel")');source_mobile.screenshot(path=str(out/'source-mobile.png'),full_page=True)
                captured_mobile=mobile.new_page();captured_mobile.goto(capture_origin+'/pages/p0001/mobile/initial/d0001.html');captured_mobile.screenshot(path=str(out/'capture-mobile.png'),full_page=True)
                page.locator('#captureOperationsPanel').evaluate('(e)=>e.open=true');page.evaluate('(cid)=>window.captureOperations.refresh(cid)',cid);expect(page.locator('#operationReprocess')).to_be_enabled();page.locator('#operationKind').select_option('analyze');previous_session=page.evaluate('currentSessionId');page.locator('#operationReprocess').click();page.wait_for_function('old=>currentSessionId!==old',arg=previous_session);expect(page.locator('#captureForm')).to_have_attribute('aria-busy','false',timeout=30000)
                reprocessed=context.request.get(ui+'/status/'+page.evaluate('currentSessionId')).json();assert reprocessed['status']=='complete' and reprocessed['capture_id']!=cid and reprocessed['operation']=='analyze';assert tree_hashes(saved)==before;record('UI local reprocess produces derived output and preserves source hashes')
                page.locator('#captureOperationsPanel').evaluate('(e)=>e.open=true');page.evaluate('(cid)=>window.captureOperations.refresh(cid)',cid);expect(page.locator('#operationGaps input')).not_to_have_count(0);page.locator('#operationGaps input').first.check();page.locator('#operationStates').fill('2');page.locator('#operationTimeout').fill('90');previous_session=page.evaluate('currentSessionId');page.locator('#operationComplement').click();page.wait_for_function('old=>currentSessionId!==old',arg=previous_session);expect(page.locator('#captureForm')).to_have_attribute('aria-busy','false',timeout=120000)
                complemented=context.request.get(ui+'/status/'+page.evaluate('currentSessionId')).json();assert complemented['status']=='complete' and complemented['operation']=='complement';new_report=json.loads((work/complemented['site_path']/'capture-report.json').read_text(encoding='utf-8'));assert new_report['source_capture_id']==cid and new_report['provenance']['observation'].startswith('new_external_observation');assert tree_hashes(saved)==before;record('UI explicit complement keeps original immutable and records separate observation')
                code='from pathlib import Path; import sys; from website_downloader import service; from website_downloader.__main__ import main; service.SITES_DIR=Path('+repr(str(work/'sites'))+');sys.argv=["downloader","reprocess",'+repr(cid)+',"--operation","analyze","--timeout-seconds","30"];raise SystemExit(main())'
                cli=subprocess.run([sys.executable,'-c',code],cwd=ROOT,text=True,capture_output=True,timeout=45);(out/'cli.log').write_text(cli.stdout+cli.stderr,encoding='utf-8');assert cli.returncode==0,cli.stderr;assert tree_hashes(saved)==before;record('CLI actual local reprocess, shared registry and zero source mutation')
                result.update(status='passed',capture_id=cid,generation_id=gid,reprocess_capture_id=reprocessed['capture_id'],complement_capture_id=complemented['capture_id'],generation_quality=generated['status'],motion_examples=len(generated['motion_examples']),source_hashes_preserved=True,source_fixture_sha256=hashlib.sha256(Fixture.__name__.encode()+Path('tests/component_capture_fixtures.py').read_bytes()).hexdigest())
                mobile.close();offline.close();context.close()
            finally:browser.close()
    finally:
        for server in servers:server.shutdown();server.server_close()
        for thread in threads:thread.join()
        (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(out/'result.json')
    assert result.get('status')=='passed'

if __name__=='__main__':main()
