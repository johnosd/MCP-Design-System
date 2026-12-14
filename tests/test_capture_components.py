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
