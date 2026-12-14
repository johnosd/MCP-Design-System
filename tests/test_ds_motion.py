"""Critical motion tests share an immutable generated fixture, never working files."""
import asyncio,copy,hashlib,json,mimetypes,shutil,tempfile,unittest
from pathlib import Path
from flask import Flask
from playwright.async_api import async_playwright
from website_downloader.design_system.api import GenerationOptions,GenerationResult,generate_design_system
from website_downloader.design_system.web import register_design_system
from website_downloader.design_system.motion import is_authored_motion,motion_csp,runtime_hash
from website_downloader.design_system.publication import MANIFEST,DesignSystemPublisher
from design_system_fixtures import FixtureInspector,FixtureValidator,tree_hashes,InterruptInstall,SimulatedCrash
from component_evidence_fixtures import write_evidence
from capture_fixture_helpers import evidence_source
from generation_unit_helpers import isolated_catalog_measurements


class MotionDocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reference=tempfile.TemporaryDirectory(prefix='motion-reference-')
        cls.addClassCleanup(reference.cleanup)
        cls.reference_root=Path(reference.name)
        cls.reference_source,cls.reference_data=evidence_source(cls.reference_root)
        cls.reference_result=generate_design_system(GenerationOptions(cls.reference_source),
            output_root=cls.reference_root/'design-system/original',cache_dir=cls.reference_root/'cache',
            inspector=FixtureInspector(),validator=FixtureValidator())
        assert cls.reference_result.output_dir is not None
        cls.reference_hashes=tree_hashes(cls.reference_root)

    @classmethod
    def tearDownClass(cls):
        if tree_hashes(cls.reference_root)!=cls.reference_hashes:
            raise AssertionError('A test modified the shared motion reference.')

    def test_real_http_catalog_sandbox_permits_only_authored_descendant_runtime(self):
        from werkzeug.serving import make_server
        import threading
        app=Flask(__name__);register_design_system(app,lambda:self.root);server=make_server('127.0.0.1',0,app,threaded=True);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        async def scenario():
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                try:
                    page=await browser.new_page();response=await page.goto(f'http://127.0.0.1:{server.server_port}/design-system-files/design.example/design-system.html')
                    from website_downloader.design_system.catalog import catalog_csp
                    self.assertEqual(response.headers['content-security-policy'],catalog_csp())
                    self.assertNotIn("'unsafe-eval'",response.headers['content-security-policy'])
                    frame=next(f for f in page.frames if f.url.endswith('/motion.html'));await frame.wait_for_function('window.__dsMotion?.entries.length===1')
                    self.assertEqual(await frame.evaluate('window.__dsMotion.errors'),[])
                    self.assertFalse(await frame.evaluate('()=>{try{return !!parent.document.body}catch{return false}}'))
                finally:await browser.close()
        try:asyncio.run(scenario())
        finally:server.shutdown();server.server_close();thread.join()
    def test_parallel_iframe_reads_share_read_admission_without_false_site_busy(self):
        from concurrent.futures import ThreadPoolExecutor
        import threading
        app=Flask(__name__);register_design_system(app,lambda:self.root)
        sample=self.report['motion_examples'][0];paths=[sample['html_path'],*sample['static_refs'],'design-system.html','generation-report.json']*4
        barrier=threading.Barrier(8)
        def read(index):
            if index<8:barrier.wait(timeout=5)
            with app.test_client() as client:
                response=client.get('/design-system-files/design.example/'+paths[index])
                return response.status_code,response.get_data(as_text=True)[:500] if response.status_code!=200 else ''
        with ThreadPoolExecutor(max_workers=8) as pool:statuses=list(pool.map(read,range(len(paths))))
        self.assertEqual(statuses,[(200,'')]*len(paths))
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.source=self.root/self.reference_source.relative_to(self.reference_root)
        output=self.root/self.reference_result.output_dir.relative_to(self.reference_root)
        shutil.copytree(self.reference_source,self.source)
        shutil.copytree(self.reference_result.output_dir,output)
        # Match the already-initialized cache of the former per-test generation
        # before the test starts simultaneous HTTP reads.
        DesignSystemPublisher(self.root/'design-system/original',self.root/'.cache/design-system')
        self.data=copy.deepcopy(self.reference_data)
        self.result=GenerationResult(self.reference_result.status,self.reference_result.site_key,
            output,output/'generation-report.json')
        self.report=json.loads(self.result.report_path.read_text(encoding='utf-8'))

    def generate(self):
        # The shared reference already ran the static catalog checks. These
        # regenerations test source preservation and invalid-evidence handling.
        with isolated_catalog_measurements():
            return generate_design_system(GenerationOptions(self.source),output_root=self.root/'design-system/original',
                cache_dir=self.root/'cache',inspector=FixtureInspector(),validator=FixtureValidator())


    def test_endpoint_does_not_grant_script_to_static_or_tampered_html(self):
        app=Flask(__name__);register_design_system(app,lambda:self.root);client=app.test_client()
        sample=self.report['motion_examples'][0];base='/design-system-files/design.example/'
        response=client.get(base+sample['html_path']);self.assertEqual(response.status_code,200)
        csp=response.headers['Content-Security-Policy']
        self.assertIn('sandbox allow-scripts',csp);self.assertNotIn('allow-same-origin',csp)
        self.assertIn('sha256-',csp);self.assertIn("connect-src 'none'",csp)
        static=client.get(base+sample['static_refs'][0]);self.assertIn("script-src 'none'",static.headers['Content-Security-Policy'])
        path=self.result.output_dir/sample['html_path'];path.write_bytes(path.read_bytes()+b'<script>window.injected=true</script>')
        self.assertEqual(client.get(base+sample['html_path']).status_code,404)

    def test_invalid_evidence_is_partial_without_rewriting_source(self):
        path=self.source/'capture-report.json';report=json.loads(path.read_text(encoding='utf-8'))
        self.data['instances']=[None]
        report['extensions']['component_evidence']=write_evidence(self.source,self.data)
        path.write_text(json.dumps(report),encoding='utf-8');before=tree_hashes(self.source)
        result=self.generate();value=json.loads(result.report_path.read_text(encoding='utf-8'))
        self.assertEqual(result.status,'partial')
        self.assertIn('component_evidence_invalid',{i['code'] for i in value['issues']})
        self.assertEqual(before,tree_hashes(self.source))


    def test_real_browser_controls_keyboard_reduce_and_portability(self):
        moved=self.root/'moved';shutil.copytree(self.result.output_dir,moved)
        async def scenario():
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                try:
                    context=await browser.new_context(service_workers='block');external=[]
                    async def route(r):
                        from urllib.parse import urlsplit,unquote
                        p=urlsplit(r.request.url)
                        if p.scheme=='http' and p.netloc=='package.test' and r.request.method=='GET':
                            relative=unquote(p.path).lstrip('/');path=(moved/relative).resolve()
                            if path.is_relative_to(moved.resolve()) and path.is_file():
                                body=path.read_bytes();headers={}
                                if is_authored_motion(body):headers['Content-Security-Policy']=motion_csp()
                                await r.fulfill(body=body,content_type=mimetypes.guess_type(path.name)[0] or 'application/octet-stream',headers=headers);return
                        external.append(r.request.url);await r.abort()
                    await context.route('**/*',route)
                    page=await context.new_page();await page.goto('http://package.test/design-system.html')
                    self.assertGreater(await page.locator('[data-motion-static]').count(),0)
                    motion=next(f for f in page.frames if f.url.endswith('/motion.html'))
                    await motion.wait_for_function('window.__dsMotion?.entries.length===1')
                    self.assertEqual(await motion.evaluate('window.__dsMotion.errors'),[])
                    self.assertFalse(await motion.evaluate('()=>{try{return !!parent.document.body}catch{return false}}'))
                    play=motion.locator('[data-motion-command="play"]');await play.focus();await play.press('Enter')
                    await motion.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                    first=await motion.evaluate('window.__dsMotion.sample()[0]');self.assertGreater(first['time'],0)
                    await motion.locator('[data-motion-command="pause"]').click()
                    paused=await motion.evaluate('window.__dsMotion.sample()[0].time')
                    await motion.evaluate('()=>new Promise(r=>setTimeout(r,60))')
                    self.assertEqual(paused,await motion.evaluate('window.__dsMotion.sample()[0].time'))
                    await motion.locator('[data-motion-command="replay"]').click()
                    self.assertLess(await motion.evaluate('window.__dsMotion.sample()[0].time'),200)
                    await motion.locator('[data-motion-command="reduce"]').click()
                    self.assertTrue(await motion.evaluate('window.__dsMotion.reduced'))
                    self.assertNotEqual(await motion.evaluate('window.__dsMotion.sample()[0].values.opacity'),'0')
                    await play.focus();await play.press('Tab')
                    self.assertEqual(await motion.evaluate('document.activeElement.dataset.motionCommand'),'pause')
                    await page.emulate_media(reduced_motion='reduce')
                    await motion.goto(motion.url)
                    await motion.wait_for_function('window.__dsMotion?.reduced===true')
                    self.assertNotEqual(await motion.evaluate('window.__dsMotion.sample()[0].values.opacity'),'0')
                    self.assertEqual(external,[])
                    await context.close()
                finally:await browser.close()
        asyncio.run(scenario())
