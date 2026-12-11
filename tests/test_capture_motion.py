"""Feature003 complementary tests. Locked acceptance cases live separately."""
import json
import tempfile
import unittest
import asyncio
from pathlib import Path
from website_downloader.capture import CaptureOptions,capture_site
from capture_complete_fixtures import FixtureAdapter,URL,reference_page
from test_downloader import FakeValidator
from website_downloader.browser_session import BrowserSession
from website_downloader.browser_capture import BrowserCaptureAdapter
from local_site import LocalFixture,local_site

class MotionOptionsTests(unittest.TestCase):
    def test_motion_options_are_bounded_and_do_not_extend_capture_deadline(self):
        options=CaptureOptions(URL,timeout_seconds=.1,motion_seconds=3)
        self.assertEqual(options.timeout_seconds,.1)
        for values in ({'motion_seconds':30.1},{'max_motion_frames':61},{'max_motion_bytes':256*1024*1024+1}):
            with self.subTest(values=values),self.assertRaises(ValueError):CaptureOptions(URL,**values)
        self.assertEqual(CaptureOptions.from_dict({'url':URL,'motion_mode':'off'}).motion_mode,'off')

    def test_legacy_adapter_reports_performance_without_changing_original(self):
        source=reference_page()
        with tempfile.TemporaryDirectory() as tmp:
            result=capture_site(CaptureOptions(URL,motion_mode='off'),sites_dir=Path(tmp)/'sites',
                adapter=FixtureAdapter({URL:source}),validator=FakeValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            self.assertEqual(report['performance']['counters']['page_mode_attempts'],1)
            for value in report['performance']['stages_seconds'].values():self.assertGreaterEqual(value,0)
            self.assertIn('offline_validation',report['performance']['stages_seconds'])
            doc=report['pages'][0]['modes']['desktop']['documents'][0]
            self.assertEqual((result.output_dir/doc['original_path']).read_bytes(),source.documents[0].raw_body)

class HydrationFixture(LocalFixture):
    def do_GET(self):
        body=b'''<!doctype html><html><body><h1>Visit <span id="visit"></span></h1><div id="slot"></div>
        <script>const n=Number(localStorage.getItem('visits')||0)+1;localStorage.setItem('visits',n);
        document.querySelector('#visit').textContent=n;
        setTimeout(()=>{const f=document.createElement('iframe');f.srcdoc='<h2>Frame arrived</h2>';document.querySelector('#slot').append(f)},100)</script></body></html>'''
        self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(body)

class BrowserOwnershipTests(unittest.TestCase):
    def test_empty_stable_shell_waits_for_late_preview_content(self):
        class Late(LocalFixture):
            def do_GET(self):
                body=b'''<!doctype html><html><body><div id="root"></div><script>setTimeout(()=>{const f=document.createElement('iframe');f.srcdoc='<h1>Late useful preview</h1>';document.querySelector('#root').append(f)},6000)</script></body></html>'''
                self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(body)
        with local_site(Late) as url,BrowserCaptureAdapter(CaptureOptions('http://example.test',max_states=0,motion_mode='auto')) as adapter:
            snapshot=adapter.capture(url,'desktop',25)
            self.assertTrue(snapshot.useful)
            self.assertEqual(len(snapshot.documents),2)
            self.assertIn('Late useful preview',snapshot.documents[1].rendered_html)
            self.assertGreater(adapter.performance['stages_seconds']['hydration_wait'],0)

    def test_one_browser_is_reused_but_storage_and_frames_remain_isolated(self):
        with local_site(HydrationFixture) as url,BrowserCaptureAdapter(CaptureOptions('http://example.test',max_states=0,motion_mode='off')) as adapter:
            first=adapter.capture(url,'desktop',20)
            second=adapter.capture(url,'mobile',20)
            self.assertEqual(adapter.performance['counters']['browser_starts'],1)
            for snapshot in [first,second]:
                self.assertIn('>1</span>',snapshot.documents[0].rendered_html)
                self.assertEqual(len(snapshot.documents),2)
                self.assertIn('Frame arrived',snapshot.documents[1].rendered_html)
        with self.assertRaises(RuntimeError):adapter.capture(url,'desktop',10)

    def test_cancelled_waiter_does_not_leave_factory_running_after_close(self):
        async def scenario():
            stopped=[]
            async def factory():
                try:await asyncio.Event().wait()
                finally:stopped.append(True)
            session=BrowserSession(factory)
            waiter=asyncio.create_task(session.get())
            await asyncio.sleep(0);await asyncio.sleep(0)
            waiter.cancel()
            with self.assertRaises(asyncio.CancelledError):await waiter
            await session.close()
            self.assertEqual(stopped,[True])
        asyncio.run(scenario())

class MotionFixture(LocalFixture):
    def do_GET(self):
        import html
        inside='''<!doctype html><html><style>body{margin:0}.area{height:260px;overflow:auto}.tall{height:1800px}.reveal{opacity:0;transition:opacity .8s}.reveal.active{opacity:1}</style><body><div class="area"><div class="tall"><h2 class="reveal">Inner scroll content</h2><canvas width="120" height="60"></canvas></div></div><script>
        const area=document.querySelector('.area');area.addEventListener('scroll',()=>document.querySelector('.reveal').classList.toggle('active',area.scrollTop>0));
        const c=document.querySelector('canvas').getContext('2d');function draw(t){c.fillStyle=`hsl(${t%360},90%,50%)`;c.fillRect(0,0,120,60);requestAnimationFrame(draw)}requestAnimationFrame(draw);
        </script></body></html>'''
        body='''<!doctype html><html lang="en"><style>body{margin:20px;background:white;color:black}h1{animation:entry .1s both}@keyframes entry{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}.loop{width:80px;height:60px;background:green}button{transition:opacity .7s}button:hover{opacity:.4}button:focus{opacity:.7}iframe{width:500px;height:300px}</style><body><h1>Useful final content</h1><div class="loop"></div><button type="button">Preview effect</button><div id="slot"></div><script>
        document.querySelector('.loop').animate([{transform:'translateX(0px)'},{transform:'translateX(100px)'}],{duration:900,iterations:Infinity});
        setTimeout(()=>{const f=document.createElement('iframe');f.setAttribute('sandbox','allow-scripts');f.srcdoc=INSIDE;document.querySelector('#slot').append(f)},600);
        </script></body></html>'''.replace('INSIDE',json.dumps(inside).replace('<','\\u003c'))
        body=body.encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(body)

class MotionReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from website_downloader.validation import OfflineValidator
        cls.temporary=tempfile.TemporaryDirectory()
        with local_site(MotionFixture) as url:
            options=CaptureOptions(url,timeout_seconds=90,max_states=2,motion_seconds=.5,max_motion_frames=4)
            with BrowserCaptureAdapter(options) as adapter:
                cls.result=capture_site(options,sites_dir=Path(cls.temporary.name)/'sites',adapter=adapter,validator=OfflineValidator())
        cls.report=json.loads(cls.result.report_path.read_text(encoding='utf-8'))
        cls.data=cls.report['pages'][0]['modes']['desktop']
        evidence=Path('.cache/capture-motion');evidence.mkdir(parents=True,exist_ok=True)
        (evidence/'motion-fixture-report.json').write_text(json.dumps(cls.report,ensure_ascii=False,indent=2),encoding='utf-8')

    @classmethod
    def tearDownClass(cls):cls.temporary.cleanup()

    def test_entry_runtime_scroll_and_canvas_are_observed_in_correct_frame(self):
        motion=self.data['motion'];rows=motion['observations']
        self.assertTrue(any(r['kind']=='css-animation' and r['status']=='reproduced' for r in rows),rows)
        self.assertTrue(any(r['kind']=='web-animation' and r['timing']['iterations']=='infinite' and r['status']=='reproduced' for r in rows),rows)
        self.assertTrue(any(r['frame_id']!='main' and r['trigger']['type']=='scroll' for r in rows),rows)
        self.assertTrue(any(r['frame_id']!='main' and r['kind']=='canvas' and r['status']=='evidence_only' for r in rows))
        for trigger in ('hover','focus'):
            self.assertTrue(any(r['trigger']['type']==trigger and r['state_id']!='initial' and r['status']=='reproduced' for r in rows),rows)
        self.assertTrue(any(d['source_kind']=='srcdoc' for d in self.data['documents']))
        frames=motion['frames'];self.assertGreaterEqual(len(frames),2)
        for frame in frames:self.assertTrue((self.result.output_dir/frame['path']).is_file())
        inner=[f for f in frames if f['frame_id']!='main'];self.assertGreaterEqual(len(inner),2)
        self.assertNotEqual((self.result.output_dir/inner[0]['path']).read_bytes(),(self.result.output_dir/inner[-1]['path']).read_bytes())
        self.assertFalse(motion['validation']['blocked_requests']);self.assertFalse(motion['validation']['errors'])

    def test_runtime_reopens_without_network_and_reduce_keeps_text_visible(self):
        from functools import partial
        from http.server import ThreadingHTTPServer
        import threading
        from website_downloader.validation import QuietHandler
        async def scenario(origin):
            from playwright.async_api import async_playwright
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                context=await browser.new_context(reduced_motion='reduce',service_workers='block')
                blocked=[]
                async def guard(route):
                    if route.request.url.startswith(origin+'/'):await route.continue_()
                    else:blocked.append(route.request.url);await route.abort()
                await context.route('**/*',guard)
                page=await context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                await page.goto(origin+'/'+self.data['documents'][0]['offline_path'])
                self.assertEqual(await page.locator('h1').inner_text(),'Useful final content')
                self.assertEqual(await page.locator('h1').evaluate('(e)=>getComputedStyle(e).opacity'),'1')
                self.assertTrue(await page.evaluate('window.__captureMotion.entries.every(e=>e.animation.playState!=="running")'))
                # Offline derived HTML contains only authored runtime and JSON.
                self.assertEqual(await page.locator('script:not([data-capture-runtime]):not([type="application/json"])').count(),0)
                await page.emulate_media(reduced_motion='no-preference')
                await page.evaluate('window.__captureMotion.command("replay")')
                a=await page.evaluate('window.__captureMotion.sample()');await page.wait_for_timeout(100)
                b=await page.evaluate('window.__captureMotion.sample()')
                self.assertNotEqual(a,b)
                inner=page.frames[1]
                await inner.locator('.area').evaluate('(e)=>e.scrollTop=208')
                await page.wait_for_timeout(950)
                self.assertEqual(await inner.locator('.reveal').evaluate('(e)=>getComputedStyle(e).opacity'),'1')
                await inner.locator('.area').evaluate('(e)=>e.scrollTop=0')
                await page.wait_for_timeout(950)
                self.assertEqual(await inner.locator('.reveal').evaluate('(e)=>getComputedStyle(e).opacity'),'0')
                await page.evaluate('window.__captureMotion.command("pause")')
                self.assertTrue(await page.evaluate('window.__captureMotion.entries.every(e=>e.animation.playState!=="running")'))
                self.assertFalse(blocked);self.assertFalse(errors)
                await context.close();await browser.close()
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(self.result.output_dir)))
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        try:asyncio.run(scenario(f'http://127.0.0.1:{server.server_port}'))
        finally:server.shutdown();server.server_close();worker.join()

class ReplayReleaseTests(unittest.TestCase):
    def test_finished_reveal_releases_hover_and_native_transition(self):
        from website_downloader.motion import attach_runtime,build_motion_bundle
        def row(number,target,keyframes):
            return {'id':f'effect{number}','kind':'css-transition','target':f'[data-capture-motion="{target}"]',
                'trigger':{'type':'scroll','position':100,'direction':'down'},'timing':{'duration':100},'keyframes':keyframes}
        # m1 was captured already revealed; m2 rests hidden, so its end state must be held.
        bundle=build_motion_bundle([
            row(1,'m1',[{'opacity':'0'},{'opacity':'1'}]),
            row(2,'m1',[{'transform':'translateY(40px)'},{'transform':'translateY(0px)'}]),
            row(3,'m2',[{'opacity':'0'},{'opacity':'1'}])])
        page_html=attach_runtime('''<!doctype html><html><body style="margin:0;height:3000px"><style>
            div{width:100px;height:100px;position:fixed;top:0;transition:all .1s}#b{left:200px;opacity:0}
            #a:hover{transform:scale(1.5)}</style><div id="a" data-capture-motion="m1">a</div>
            <div id="b" data-capture-motion="m2">b</div></body></html>''',bundle,'main')
        async def scenario():
            from playwright.async_api import async_playwright
            async with async_playwright() as pw:
                browser=await pw.chromium.launch();page=await browser.new_page()
                await page.set_content(page_html)
                style='(e)=>[getComputedStyle(e).transform,getComputedStyle(e).opacity,getComputedStyle(e).transitionDuration]'
                self.assertEqual((await page.locator('#a').evaluate(style))[2],'0.1s')
                await page.evaluate('window.scrollTo(0,200)');await page.wait_for_timeout(400)
                await page.locator('#a').hover();await page.wait_for_timeout(300)
                self.assertEqual(await page.locator('#a').evaluate(style),['matrix(1.5, 0, 0, 1.5, 0, 0)','1','0.1s'])
                self.assertEqual((await page.locator('#b').evaluate(style))[1],'1')
                self.assertEqual(await page.evaluate('window.__captureMotion.errors'),[])
                await browser.close()
        asyncio.run(scenario())

class ScrollRevealFixture(LocalFixture):
    def do_GET(self):
        # Mirrors a ScrollTrigger "play ... reverse": leaving back to the top hides the content again.
        body=b'''<!doctype html><html><body style="margin:0"><style>.space{height:1600px}div,button{width:200px;height:100px}
        #card{transition:transform .2s}#classed{opacity:0;transition:opacity .3s}#classed.on{opacity:1}
        #pinned{position:fixed;bottom:0;opacity:0}#slides{position:relative}#slides div{position:absolute;top:0;opacity:0}</style>
        <h1>Reveal fixture</h1><div class="space"></div><div id="card" style="opacity:0;transform:translateY(30px)">Script card</div>
        <div id="classed">Class reveal</div><div id="slides"><div id="first">1</div><div id="second">2</div></div>
        <button id="pinned">Back to top</button><div class="space"></div><script>
        addEventListener('scroll',()=>{const on=scrollY>600;card.style.opacity=on?1:0;card.style.transform=on?'translateY(0px)':'translateY(30px)';
        classed.classList.toggle('on',on);pinned.style.opacity=on?1:0;second.style.opacity=on?1:0;});</script></body></html>'''
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(body)

class ScrollRevealTests(unittest.TestCase):
    def test_script_reveal_stays_visible_only_in_the_visual_copy(self):
        from bs4 import BeautifulSoup
        options=CaptureOptions('http://example.test',max_states=0,motion_seconds=.5,max_motion_frames=2)
        with local_site(ScrollRevealFixture) as url,BrowserCaptureAdapter(options) as adapter:
            snapshot=adapter.capture(url,'desktop',30)
        document=snapshot.documents[0]
        visual=BeautifulSoup(document.visual_html,'html.parser');rendered=BeautifulSoup(document.rendered_html,'html.parser')
        style=lambda soup,identity:(soup.find(id=identity).get('style') or '').replace(' ','')
        self.assertIn('opacity:1',style(visual,'card'));self.assertIn('translateY(0px)',style(visual,'card'))
        self.assertIn('opacity:0',style(rendered,'card'))
        # Scroll-position widgets and stacked slides keep their resting state.
        self.assertIn('opacity:0',style(visual,'pinned'));self.assertIn('opacity:0',style(visual,'second'))
        # A complete native transition is already replayed on scroll, so it stays hidden at rest.
        self.assertNotIn('opacity',style(visual,'classed'))
        marker=lambda identity:'[data-capture-motion="%s"]'%visual.find(id=identity).get('data-capture-motion')
        transitions=[row.get('target') for row in snapshot.motion if row['kind']=='css-transition']
        self.assertNotIn(marker('card'),transitions)
        self.assertIn(marker('classed'),transitions)
        self.assertTrue(any(item['kind']=='scroll_reveal' for item in snapshot.representations))

class RotatingContentTests(unittest.TestCase):
    def test_content_caught_mid_fade_keeps_its_resting_opacity(self):
        from bs4 import BeautifulSoup
        from website_downloader import browser_scripts as scripts
        page_html='''<!doctype html><html><body><style>div{width:200px;height:50px;transition:opacity .1s}
            #overlay{position:absolute;top:400px}.off{opacity:0}</style>
            <div id="steady">Quote</div><div id="early" style="opacity:0">Already fading</div>
            <div id="overlay">Placeholder</div><div id="classed" class="off">Hidden by design</div></body></html>'''
        async def scenario():
            from playwright.async_api import async_playwright
            async with async_playwright() as pw:
                browser=await pw.chromium.launch();page=await browser.new_page()
                await page.set_content(page_html)
                await page.evaluate("setTimeout(()=>{early.style.opacity='1'},300)")
                await page.evaluate(scripts.REVEAL,True)
                # The rotation fades everything out right before the copy is taken.
                await page.evaluate("for(const e of [steady,early,overlay])e.style.opacity='0'")
                await page.wait_for_timeout(300)
                result=await page.evaluate(scripts.SERIALIZE)
                await browser.close()
                return result
        result=asyncio.run(scenario())
        soup=BeautifulSoup(result['html'],'html.parser')
        style=lambda identity:(soup.find(id=identity).get('style') or '').replace(' ','')
        self.assertIn('opacity:1',style('steady'));self.assertIn('opacity:1',style('early'))
        self.assertIn('opacity:0',style('overlay'));self.assertNotIn('opacity',style('classed'))
        self.assertTrue(any(item['kind']=='rotating_content' and item['count']==2 for item in result['representations']))

    def test_replay_never_keeps_rotating_content_hidden(self):
        adapter=BrowserCaptureAdapter(CaptureOptions('http://example.test'))
        target='[data-capture-motion="m1"]'
        adapter._revealed=set();adapter._rotating={('main',target)}
        row=lambda start,end:{'kind':'css-transition','frame_id':'main','target':target,'keyframes':[{'opacity':start},{'opacity':end}]}
        self.assertEqual(adapter._authored_motion([row('1','0'),row('0','1')]),(row('0','1'),))

class MotionDataSafetyTests(unittest.TestCase):
    def test_reject_executable_or_unknown_css_and_escape_embedded_json(self):
        from website_downloader.motion import build_motion_bundle,script_json
        from test_capture_motion_contract import observation
        rows=[]
        for key,value in [('backgroundImage','url(https://outside.test)'),('opacity','</script><script>bad()</script>'),('filter','url(https://outside.test)')]:
            row=observation();row['keyframes'][0][key]=value;rows.append(row)
        bundle=build_motion_bundle(rows)
        self.assertTrue(all(r['status']=='evidence_only' for r in bundle['observations']))
        self.assertNotIn('outside.test',json.dumps(bundle))
        self.assertNotIn('</script>',script_json({'name':'</script><script>bad()</script>'}))
        row=observation();row['target']='body, script';row['frame_id']='../../outside'
        result=build_motion_bundle([row])['observations'][0]
        self.assertEqual(result['status'],'evidence_only');self.assertEqual(result['frame_id'],'main')

    def test_bytes_limits_and_write_failure_keep_useful_artifacts(self):
        from dataclasses import replace
        from unittest.mock import patch
        from website_downloader.artifact_store import ArtifactStore
        from capture_complete_fixtures import PNG
        from test_capture_motion_contract import observation
        snapshot=replace(reference_page(),motion=(observation(),),motion_frames=tuple({'frame_id':'../../bad','time_ms':i*100,'screenshot':PNG,'trigger':{'type':'load'}} for i in range(20)))
        with tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(URL,max_motion_frames=2,max_motion_bytes=1024)
            captured=capture_site(options,sites_dir=Path(tmp)/'sites',adapter=FixtureAdapter({URL:snapshot}),validator=FakeValidator())
            report=json.loads(captured.report_path.read_text(encoding='utf-8'))
            motion=report['pages'][0]['modes']['desktop']['motion']
            self.assertLessEqual(len(motion['frames']),2)
            self.assertTrue(all(f['frame_id']=='main' for f in motion['frames']))
            self.assertTrue(any(p['reason']=='motion_artifact_limit' for p in report['pending']))
            write=ArtifactStore.write
            def failing(store,path,body):
                if str(path).endswith('f0000.png'):raise OSError('controlled disk failure')
                return write(store,path,body)
            with patch.object(ArtifactStore,'write',failing):
                captured=capture_site(options,sites_dir=Path(tmp)/'sites',adapter=FixtureAdapter({URL:snapshot}),validator=FakeValidator())
            report=json.loads(captured.report_path.read_text(encoding='utf-8'))
            self.assertIsNotNone(captured.output_dir)
            self.assertTrue(any(i['code']=='motion_artifact_failed' for i in report['issues']))

    def test_uncaptured_frame_cannot_execute_srcdoc_and_script_preloads_are_removed(self):
        from bs4 import BeautifulSoup
        from website_downloader.offline import rewrite_html
        source='<html><body><link rel="modulepreload" href="/source.js"><link rel="preload" as="script" href="/source.js"><iframe srcdoc="&lt;script&gt;fetch(\'/business\')&lt;/script&gt;" src="https://outside.test"></iframe></body></html>'
        issues=[];result=rewrite_html(source,URL,'index.html',{},issues=issues)
        soup=BeautifulSoup(result,'html.parser')
        self.assertIsNone(soup.find('link'))
        self.assertEqual(soup.iframe['src'],'about:blank');self.assertFalse(soup.iframe.has_attr('srcdoc'))
        self.assertEqual(soup.iframe.get('sandbox'),[])
        self.assertTrue(any(i['code']=='frame_missing' for i in issues))
