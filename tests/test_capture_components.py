import json,unittest
from website_downloader.browser_capture import BrowserCaptureAdapter
from website_downloader.capture import CaptureOptions
from website_downloader.component_evidence import build_action_motion
from component_capture_fixtures import ComponentFixture
from local_site import local_site


class CaptureComponentTests(unittest.TestCase):
    def test_click_action_targets_panel_and_sampling_is_shared(self):
        with local_site(ComponentFixture) as origin:
            options=CaptureOptions(origin+'/components',max_states=3,motion_seconds=.9,max_motion_frames=6)
            with BrowserCaptureAdapter(options) as adapter:result=adapter.capture(options.url,'desktop',45)
            click=next(s for s in result.states if s.status=='captured' and s.action['type']=='click')
            rows=[r for r in result.component_evidence['motion']['observations'] if r.get('action_id')==click.state_id]
            self.assertTrue(rows,'Click transition must be observed before readiness finishes')
            self.assertTrue(all(r['trigger']['type']=='click' for r in rows))
            self.assertTrue(any(r.get('target_ref')!=r['trigger'].get('element_ref') for r in rows))
            self.assertLessEqual(len(result.motion_frames),6)
            self.assertLessEqual(sum(len(r['screenshot']) for r in result.motion_frames),options.max_motion_bytes)
            self.assertTrue(any(f.get('phase')=='before' for f in result.motion_frames))
            self.assertTrue(any(f.get('phase')=='after' for f in result.motion_frames))
            self.assertTrue(all(r.get('state_id')==click.state_id for r in rows))
            json.dumps(result.component_evidence,allow_nan=False)

    def test_unknown_trigger_does_not_become_load_and_frames_are_json_safe(self):
        row={'id':'x','kind':'web-animation','target':'[data-capture-motion="x"]','target_ref':'n1',
             'keyframes':[{'opacity':'0'},{'opacity':'1'}],'timing':{'duration':100}}
        bundle=build_action_motion({'id':'a','type':'unknown','state_id':'s1','context_id':'p/desktop/s1/main'},[row],frames=[{'screenshot':b'raw','time_ms':float('nan')}])
        self.assertEqual(bundle['observations'][0]['trigger']['type'],'unknown')
        self.assertEqual(bundle['observations'][0]['status'],'evidence_only')
        json.dumps(bundle,allow_nan=False)

    def test_round_robin_does_not_spend_two_slots_on_equivalent_links(self):
        from website_downloader.browser_state import select_actions
        links=[{'type':'focus','kind':'focus','family':'link','frame_ref':'main','selector':str(i)} for i in range(12)]
        menu={'type':'click','kind':'menu','family':'button','frame_ref':'main','selector':'menu'}
        selected,omitted=select_actions(links+[menu],2)
        self.assertEqual([a['selector'] for a in selected],['0','menu']);self.assertEqual(len(omitted),11)

    def test_discovery_includes_card_conditional_rule_and_open_shadow(self):
        from website_downloader import browser_scripts
        from website_downloader.browser_state import NODES
        from playwright.async_api import async_playwright
        import asyncio
        async def scenario():
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                try:
                    page=await browser.new_page(viewport={'width':1000,'height':700})
                    await page.set_content('''<style>.card:hover{color:red}@media(min-width:500px){button:hover{color:blue}}</style><div class="card">Card</div><button type="button">Button</button><div id="widget"></div><input type="checkbox" checked disabled>''')
                    await page.evaluate('''()=>{const root=document.querySelector('#widget').attachShadow({mode:'open'});root.innerHTML='<style>button:hover{color:green}</style><button type="button" aria-controls="panel" aria-expanded="false">Menu</button><div id="panel" hidden>Panel</div>'}''')
                    await page.evaluate(NODES)
                    data=await page.evaluate(browser_scripts.DISCOVER)
                    self.assertEqual(sum(a['type']=='hover' for a in data['actions']),3)
                    self.assertTrue(any(a['kind']=='menu' for a in data['actions']))
                    self.assertTrue(any(i['reason']=='form_or_business_action' for i in data['ignored']))
                    await page.set_viewport_size({'width':390,'height':700})
                    smaller=await page.evaluate(browser_scripts.DISCOVER)
                    self.assertEqual(sum(a['type']=='hover' for a in smaller['actions']),2)
                finally:await browser.close()
        asyncio.run(scenario())
