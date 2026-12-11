import asyncio,unittest
from bs4 import BeautifulSoup
from website_downloader.capture import CaptureOptions
from website_downloader.browser_capture import BrowserCaptureAdapter
from website_downloader.restoration import replay_policy,restore_state,RestorationFailures
from component_evidence_fixtures import RestorationFixturePort,restoration_reference,action
from component_capture_fixtures import ComponentFixture
from local_site import local_site


class RestorationTests(unittest.TestCase):
    def capture(self,url,max_states=2):
        with BrowserCaptureAdapter(CaptureOptions(url,max_states=max_states,motion_mode='off')) as adapter:
            return adapter.capture(url,'desktop',40)

    def test_bootstrap_is_replayed_and_menu_is_captured(self):
        ComponentFixture.payload_requests=0
        with local_site(ComponentFixture) as origin:
            result=self.capture(origin+'/shell')
            captured=[s for s in result.states if s.status=='captured']
            self.assertEqual(len(result.documents),2)
            menu=next(s for s in captured if s.action['type']=='click')
            self.assertTrue(any(BeautifulSoup(d.rendered_html,'html.parser').select_one('#panel.open') for d in menu.documents))
            self.assertEqual(ComponentFixture.payload_requests,1)

    def test_frame_order_changes_without_target_confusion(self):
        with local_site(ComponentFixture) as origin:
            result=self.capture(origin+'/reordered')
            menu=next(s for s in result.states if s.status=='captured' and s.action['type']=='click')
            self.assertTrue(any(BeautifulSoup(d.rendered_html,'html.parser').select_one('#panel.open') for d in menu.documents))

    def test_business_get_and_post_are_not_sent(self):
        ComponentFixture.mutations=0
        with local_site(ComponentFixture) as origin:
            result=self.capture(origin+'/safety')
            menu=next(s for s in result.states if s.status=='captured' and s.action['type']=='click')
            self.assertTrue(any(BeautifulSoup(d.rendered_html,'html.parser').select_one('#panel.open') for d in menu.documents))
            self.assertEqual(ComponentFixture.mutations,0)

    def test_ambiguous_versions_and_unknown_reads_abort(self):
        reference=restoration_reference();request=reference['responses'][0]['request']
        reference['responses'].append({'request':request,'response':{'status':200,'body':'other','content_type':'text/html'}})
        self.assertEqual(replay_policy(reference['responses'])(request),{'decision':'abort'})
        reference=restoration_reference();reference['frames'][1]['nodes']*=2
        port=RestorationFixturePort()
        result=asyncio.run(restore_state(reference,action(),port=port,remaining_seconds=3))
        self.assertEqual(result['status'],'pending');self.assertEqual(port.applied,[])

    def test_deadline_and_unsafe_action_are_pending(self):
        port=RestorationFixturePort()
        self.assertEqual(asyncio.run(restore_state({},action(),port=port,remaining_seconds=0))['reason'],'time_limit')
        self.assertEqual(asyncio.run(restore_state({},dict(action(),type='submit'),port=port,remaining_seconds=2))['reason'],'unsafe_action')

    def test_repeated_failure_circuit_is_scoped_by_frame_and_cause(self):
        circuit=RestorationFailures()
        circuit.record('preview','frame_missing');circuit.record('preview','target_missing')
        self.assertFalse(circuit.blocked('preview'))
        circuit.record('preview','target_missing')
        self.assertTrue(circuit.blocked('preview'));self.assertFalse(circuit.blocked('other'))
        circuit.reset('preview');self.assertFalse(circuit.blocked('preview'))
