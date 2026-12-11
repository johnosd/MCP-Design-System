"""Feature003 acceptance surfaces; five contracts, no external sites/browser."""
import asyncio
import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from website_downloader.capture_jobs import CaptureScheduler
from website_downloader.browser_session import BrowserSession
from website_downloader.motion import build_motion_bundle
from website_downloader.capture import CaptureOptions, capture_site
from capture_complete_fixtures import FixtureAdapter, PNG, URL, reference_page
from test_downloader import FakeValidator


def observation(kind='web-animation', name='route', frame='main'):
    return {'id':name,'frame_id':frame,'target':'[data-capture-motion="'+name+'"]',
            'kind':kind,'trigger':{'type':'load'},
            'keyframes':[{'offset':0,'opacity':'0'},{'offset':1,'opacity':'1'}],
            'timing':{'duration':700,'delay':0,'iterations':1,'easing':'ease'}}


class CaptureMotionContract(unittest.TestCase):
    def test_us1_two_slots_queue_and_release_after_failure(self):
        # US1/AC1,3,4; FR-002..004; SC-003.
        scheduler=CaptureScheduler(capacity=2)
        release=threading.Event();both_entered=threading.Event();queued=threading.Event()
        lock=threading.Lock();active=0;peak=0;entered=0
        def work(index):
            nonlocal active,peak,entered
            with lock:
                active+=1;entered+=1;peak=max(peak,active)
                if entered==2:both_entered.set()
            try:
                release.wait(3)
                if index==0:raise RuntimeError('controlled source failure')
                return index
            finally:
                with lock:active-=1
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures=[pool.submit(scheduler.run,lambda i=i:work(i)) for i in range(2)]
            try:
                self.assertTrue(both_entered.wait(1),'Two capture operations must enter')
                futures.append(pool.submit(scheduler.run,lambda:work(2),on_state=lambda state:queued.set() if state=='queued' else None))
                self.assertTrue(queued.wait(1),'Third operation must report waiting')
                self.assertEqual(scheduler.status(),{'capacity':2,'running':2,'waiting':1})
            finally:release.set()
            with self.assertRaisesRegex(RuntimeError,'controlled source failure'):futures[0].result()
            self.assertEqual([future.result() for future in futures[1:]],[1,2])
        self.assertEqual(peak,2)
        self.assertEqual(scheduler.status(),{'capacity':2,'running':0,'waiting':0})

    def test_us2_capture_owned_browser_is_reused_and_closed_once(self):
        # US2/AC1,5; FR-004,007; expensive resource reuse, not timing thresholds.
        async def scenario():
            starts=[];closed=[]
            class Browser:
                async def close(self):closed.append(True)
            browser=Browser()
            async def factory():
                starts.append(True);await asyncio.sleep(0);return browser
            session=BrowserSession(factory)
            first,second=await asyncio.gather(session.get(),session.get())
            self.assertIs(first,second)
            self.assertEqual(len(starts),1)
            await session.close();await session.close()
            self.assertEqual(len(closed),1)
            with self.assertRaises(RuntimeError):await session.get()
        asyncio.run(scenario())

    def test_us3_motion_is_classified_and_json_safe_without_original_code(self):
        # US3/AC1,2,4; FR-009..014; SC-004,005.
        native=observation();native['timing']['iterations']=float('inf')
        canvas={'id':'scene','frame_id':'preview','kind':'canvas','trigger':{'type':'scroll'}}
        native['source_script']='fetch("https://outside.test/change",{method:"POST"})'
        bundle=build_motion_bundle([native,canvas])
        encoded=json.dumps(bundle,allow_nan=False)
        self.assertNotIn('source_script',encoded)
        self.assertNotIn('outside.test',encoded)
        rows={row['id']:row for row in bundle['observations']}
        self.assertEqual(rows['route']['status'],'replay_candidate')
        self.assertEqual(rows['route']['timing']['iterations'],'infinite')
        self.assertEqual(rows['scene']['status'],'evidence_only')
        self.assertEqual(rows['scene']['frame_id'],'preview')

    def test_us3_motion_artifacts_keep_context_and_original_bytes(self):
        # US3/AC2,3,7; FR-013,015,020; Constitution II/IV.
        snapshot=replace(reference_page(),motion=(observation(),),motion_frames=(
            {'frame_id':'main','time_ms':0,'trigger':{'type':'load'},'screenshot':PNG},
            {'frame_id':'main','time_ms':300,'trigger':{'type':'load'},'screenshot':PNG},))
        with tempfile.TemporaryDirectory() as temporary:
            result=capture_site(CaptureOptions(URL),sites_dir=Path(temporary)/'sites',
                                adapter=FixtureAdapter({URL:snapshot}),validator=FakeValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            mode=report['pages'][0]['modes']['desktop']
            motion=mode['motion']
            manifest=(result.output_dir/motion['manifest_path']).resolve()
            self.assertTrue(manifest.is_relative_to(result.output_dir))
            self.assertEqual(json.loads(manifest.read_text(encoding='utf-8'))['observations'][0]['frame_id'],'main')
            self.assertEqual(len(motion['frames']),2)
            for frame in motion['frames']:
                path=(result.output_dir/frame['path']).resolve()
                self.assertTrue(path.is_relative_to(result.output_dir))
                self.assertEqual(path.read_bytes(),PNG)
                self.assertEqual(frame['frame_id'],'main')
            document=mode['documents'][0]
            self.assertEqual((result.output_dir/document['original_path']).read_bytes(),snapshot.documents[0].raw_body)
            self.assertEqual(report['acceptance']['status'],'pending')

    def test_us3_motion_limits_reject_nonfinite_and_boolean_values(self):
        # US3/AC7; FR-017; bounded sampling even for infinite animations.
        invalid=[{'motion_mode':'all-scripts'},{'motion_seconds':0},{'motion_seconds':True},
                 {'motion_seconds':float('inf')},{'motion_seconds':float('nan')},
                 {'max_motion_frames':True},{'max_motion_frames':1},{'max_motion_frames':1.5},
                 {'max_motion_bytes':-1},{'max_motion_bytes':True}]
        for values in invalid:
            with self.subTest(values=values),self.assertRaises(ValueError):CaptureOptions(URL,**values)
        self.assertEqual(CaptureOptions(URL,motion_mode='off').motion_mode,'off')
