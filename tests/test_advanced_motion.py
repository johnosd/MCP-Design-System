import asyncio,json,unittest
from pathlib import Path
from bs4 import BeautifulSoup
from website_downloader.motion import build_motion_bundle,script_json
from website_downloader.component_evidence import build_action_motion

class AdvancedMotionTests(unittest.TestCase):
    def rows(self):
        return [{'id':'pseudo','frame_id':'main','kind':'web-animation','target':'[data-capture-motion="p"]','pseudo':'::before','trigger':{'type':'load'},'keyframes':[{'opacity':'.2','transform':'translateX(0px)'},{'opacity':'.8','transform':'translateX(20px)'}],'timing':{'duration':1000,'fill':'both','endDelay':50,'iterationStart':0}},
                {'id':'stroke','frame_id':'main','kind':'web-animation','target':'[data-capture-motion="s"]','trigger':{'type':'load'},'keyframes':[{'strokeDashoffset':'120px'},{'strokeDashoffset':'0px'}],'timing':{'duration':1000,'fill':'both'}}]
    def test_native_minimums_and_incompatible_timeline_are_distinct(self):
        rows=self.rows();bundle=build_motion_bundle(rows)
        self.assertTrue(all(r['status']=='replay_candidate' for r in bundle['observations']))
        self.assertEqual(bundle['observations'][0]['pseudo'],'::before');self.assertEqual(bundle['observations'][0]['timing']['endDelay'],50)
        rows[0]['unsupported_timeline']=True;rows[0]['timeline']={'type':'ScrollTimeline','progress':.5,'source_script':'evil'}
        normalized=build_motion_bundle(rows)['observations'][0];self.assertEqual(normalized['status'],'evidence_only');self.assertNotIn('source_script',normalized['timeline'])
        frames=[{'frame_id':'main','screenshot':b'same'},{'frame_id':'main','screenshot':b'same'}]
        sequence=build_action_motion({'id':'load','type':'load'},[{'kind':'canvas'}],frames=frames)['sequences'][0]
        self.assertEqual(sequence['status'],'no_change_verified')
        frames[1]['screenshot']=b'different';self.assertEqual(build_action_motion({'id':'load','type':'load'},[],frames=frames)['sequences'][0]['status'],'temporal_change_observed')
    def test_both_authored_runtimes_interpolate_pseudo_and_svg(self):
        from playwright.async_api import async_playwright
        async def scenario():
            async with async_playwright() as pw:
                browser=await pw.chromium.launch()
                try:
                    for ds in (False,True):
                        page=await browser.new_page();source=self.rows();source[1]['timing']['iterations']='infinite';rows=build_motion_bundle(source)['observations']
                        if ds:
                            for i,row in enumerate(rows):row['target']='[data-ds-motion-target="t'+str(i)+'"]'
                        html='<style>#pseudo::before{content:"+";display:block;opacity:.2}</style><div id="pseudo" data-capture-motion="p" data-ds-motion-target="t0">Text</div><svg width="120" height="100"><defs><linearGradient id="paint"><stop stop-color="red"/></linearGradient></defs><circle data-capture-motion="s" data-ds-motion-target="t1" cx="40" cy="40" r="30" fill="none" stroke="url(#paint)" stroke-dasharray="120"/></svg>'
                        await page.set_content(html)
                        await page.evaluate('(x)=>{const s=document.createElement("script");s.id=x.id;s.type="application/json";s.textContent=JSON.stringify(x.data);document.body.append(s)}',{'id':'ds-motion-data' if ds else 'capture-motion-data','data':{'effects':rows} if ds else rows})
                        runtime=Path('website_downloader/design_system/motion_runtime.js' if ds else 'website_downloader/motion_runtime.js').read_text(encoding='utf-8')
                        await page.evaluate(runtime)
                        samples=await page.evaluate('''ds=>{const api=ds?window.__dsMotion:window.__captureMotion;return api.entries.map(e=>{e.animation.pause();e.animation.currentTime=200;const a=getComputedStyle(e.target,e.row.pseudo||null);const before={opacity:a.opacity,stroke:a.strokeDashoffset};e.animation.currentTime=800;const b=getComputedStyle(e.target,e.row.pseudo||null);return {before,after:{opacity:b.opacity,stroke:b.strokeDashoffset}}})}''',ds)
                        self.assertEqual(len(samples),2);self.assertNotEqual(samples[0]['before']['opacity'],samples[0]['after']['opacity']);self.assertNotEqual(samples[1]['before']['stroke'],samples[1]['after']['stroke'])
                        resting=await page.evaluate('''ds=>{const api=ds?window.__dsMotion:window.__captureMotion;api.command('reduce');return getComputedStyle(api.entries[1].target).strokeDashoffset}''',ds)
                        self.assertLess(float(resting.removesuffix('px')),1,'Reduced loop stops before cycle rollover, preserving the visible stroke')
                        await page.close()
                finally:await browser.close()
        asyncio.run(scenario())
    def test_local_svg_defs_survive_component_isolation(self):
        from website_downloader.design_system.motion import _isolated
        soup=BeautifulSoup('<html><body><svg><defs><linearGradient id="paint"><stop/></linearGradient></defs><circle id="target" fill="url(#paint)"/><rect/></svg><p>Other</p></body></html>','html.parser')
        _isolated(soup,[soup.select_one('#target')]);self.assertIsNotNone(soup.select_one('#paint'));self.assertIsNone(soup.find('rect'));self.assertIsNone(soup.find('p'))
