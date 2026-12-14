"""Feature003 integration: three actual UI tabs, actual captures, isolated localhost."""
import contextlib
import functools
import json
import sys
import threading
import zipfile
from io import BytesIO
from pathlib import Path
from time import monotonic, sleep
from unittest.mock import patch
from http.server import ThreadingHTTPServer

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from playwright.sync_api import sync_playwright,expect
from werkzeug.serving import make_server
from website_downloader import app as web,service
from website_downloader.validation import QuietHandler
from test_capture_motion import MotionFixture

OUT=ROOT/'.cache/capture-motion/smoke';WORK=OUT/'root'
failure_gate=threading.Event();events=[];event_lock=threading.Lock()
class Fixture(MotionFixture):
    def do_GET(self):
        if self.path=='/missing':
            failure_gate.wait(20);self.send_error(404);return
        super().do_GET()

def capture(options,log_callback=None,**kwargs):
    entry={'url':options.url,'started':monotonic()}
    with event_lock:events.append(entry)
    try:return service.capture_with_options(options,sites_dir=WORK/'sites',log_callback=log_callback,**kwargs)
    finally:entry['finished']=monotonic()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    servers=[];threads=[];result={'source':'controlled local fixtures, real Chromium, real pipeline'}
    def start(server):
        servers.append(server);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();threads.append(thread);return f'http://127.0.0.1:{server.server_port}'
    fixture=start(ThreadingHTTPServer(('127.0.0.1',0),Fixture))
    ui=start(make_server('127.0.0.1',0,web.app,threaded=True))
    try:
        with (OUT/'execution.log').open('w',encoding='utf-8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log),patch.object(web,'PROJECT_ROOT',WORK),patch.object(web,'capture_with_options',side_effect=capture),sync_playwright() as pw:
            browser=pw.chromium.launch()
            try:
                context=browser.new_context(viewport={'width':1440,'height':1000})
                tabs=[context.new_page() for _ in range(3)]
                for tab,path in zip(tabs,['/missing','/reference','/reference']):
                    tab.goto(ui);tab.locator('#urlInput').fill(fixture+path)
                    tab.locator('#tab-settings').click();tab.locator('#maxStates').fill('0');tab.locator('#timeoutSeconds').fill('60')
                    tab.get_by_text('Limites de movimento por página e modo',exact=True).click()
                    tab.locator('#motionSeconds').fill('0.5');tab.locator('#motionFrames').fill('4');tab.locator('#tab-sites').click()
                for tab in tabs[:2]:tab.locator('#downloadBtn').click()
                tabs[0].wait_for_function('currentSessionId!==null')
                tabs[1].wait_for_function('currentSessionId!==null')
                # Scheduler admits both operations before the third submission.
                assert web.capture_scheduler.status()['running']==2
                tabs[2].locator('#downloadBtn').click()
                # The response can arrive before the worker enters the admission queue.
                tabs[2].wait_for_function('currentSessionId!==null')
                queued_deadline=monotonic()+5
                while web.capture_scheduler.status()['waiting']!=1 and monotonic()<queued_deadline:sleep(.01)
                assert web.capture_scheduler.status()=={'capacity':2,'running':2,'waiting':1}
                expect(tabs[2].locator('#captureProgress')).to_contain_text('Aguardando uma vaga')
                tabs[2].evaluate('window.activityUI.refresh(true)')
                expect(tabs[2].locator('#activeOperationsHeading')).to_contain_text('1 na fila')
                expect(tabs[2].locator('#appActivityState')).to_have_text('3 operações em andamento')
                tabs[2].screenshot(path=str(OUT/'third-queued.png'),full_page=True)
                result['third_queued']=True;failure_gate.set()
                sessions=[tab.evaluate('currentSessionId') for tab in tabs]
                for tab in tabs:
                    expect(tab.locator('#captureForm')).to_have_attribute('aria-busy','false',timeout=90000)
                statuses=[context.request.get(ui+'/status/'+session).json() for session in sessions]
                assert statuses[0]['status']=='error',statuses[0]
                assert all(r['status']=='complete' for r in statuses[1:]),statuses
                assert len({r['site_path'] for r in statuses[1:]})==2
                assert len(set(sessions))==3
                result['isolated_failure']=True;result['distinct_destinations']=True
                assert events[1]['started']<events[0]['finished']
                assert events[2]['started']<events[1]['finished'],events
                result['real_overlap']=True
                for index,tab in enumerate(tabs[1:]):
                    expect(tab.locator('#resultTitle')).to_contain_text('salva',timeout=10000)
                    tab.screenshot(path=str(OUT/f'tab-{index+1}.png'),full_page=True)
                saved=WORK/statuses[1]['site_path'];report=json.loads((saved/'capture-report.json').read_text(encoding='utf-8'))
                motion=report['pages'][0]['modes']['desktop']['motion']
                assert any(r['status']=='reproduced' for r in motion['observations'])
                assert any(r['kind']=='canvas' and r['status']=='evidence_only' for r in motion['observations'])
                assert any(s['status']=='temporal_change_observed' for s in motion['sequences'])
                response=context.request.get(ui+f'/captures/{report["capture_id"]}/archive');assert response.status==200
                with zipfile.ZipFile(BytesIO(response.body())) as archive:
                    names=archive.namelist()
                    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and '\\' not in n for n in names)
                    for path in [motion['manifest_path'],motion['preview_path'],*[f['path'] for f in motion['frames']]]:assert path in names,path
                    assert b'data-capture-runtime' in archive.read('index.html')
                result['portable_zip']=True
                artifact=context.request.get(ui+f'/captures/{report["capture_id"]}/artifacts/'+motion['preview_path'])
                assert 'attachment' in artifact.headers['content-disposition'] and 'sandbox' in artifact.headers['content-security-policy']
                result['artifact_isolation']=True
                with web.state_lock:
                    for session in sessions:web.download_results.pop(session,None);web.message_queues.pop(session,None)
                assert context.request.get(ui+f'/captures/{report["capture_id"]}/report').status==200
                result['persistent_report']=True
                offline=start(ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(saved))))
                replay_context=browser.new_context(service_workers='block');blocked=[]
                def guard(route):
                    if route.request.url.startswith(offline+'/'):route.continue_()
                    else:blocked.append(route.request.url);route.abort()
                replay_context.route('**/*',guard)
                page=replay_context.new_page();page.goto(offline+'/'+motion['preview_path'])
                inner=page.frames[1]
                before=inner.evaluate('window.__captureMotion.sample()');page.wait_for_timeout(100)
                after=inner.evaluate('window.__captureMotion.sample()');assert before!=after
                page.get_by_role('button',name='Pausar',exact=True).click()
                assert inner.evaluate('window.__captureMotion.entries.every(e=>e.animation.playState!=="running")')
                page.get_by_role('button',name='Reiniciar',exact=True).click()
                page.get_by_role('button',name='Menos movimento',exact=True).click()
                assert inner.locator('h1').evaluate('(e)=>getComputedStyle(e).opacity')=='1'
                assert not blocked,blocked
                page.screenshot(path=str(OUT/'motion-preview.png'),full_page=True)
                result['offline_replay_controls']=True;replay_context.close()
                mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
                page=mobile.new_page();page.goto(ui)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert page.locator('label[for="motionMode"]').count()==1
                page.locator('#tab-settings').click()
                page.locator('#motionMode').focus();page.keyboard.press('Tab')
                assert page.evaluate('document.activeElement.tagName')=='SUMMARY'
                page.keyboard.press('Enter')
                expect(page.locator('#motionSeconds')).to_be_visible()
                page.screenshot(path=str(OUT/'ui-mobile.png'),full_page=True)
                result['mobile_keyboard']=True;mobile.close();context.close()
            finally:
                failure_gate.set();browser.close()
                finish_deadline=monotonic()+90
                while any(web.capture_scheduler.status()[key] for key in ('running','waiting')) and monotonic()<finish_deadline:sleep(.05)
        assert web.capture_scheduler.status()=={'capacity':2,'running':0,'waiting':0}
        result['status']='passed'
    finally:
        failure_gate.set()
        for server in servers:server.shutdown();server.server_close()
        for thread in threads:thread.join()
        result['events']=events
        (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='events'},ensure_ascii=False))

if __name__=='__main__':main()
