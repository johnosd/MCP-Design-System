import threading
import time
import unittest
from unittest.mock import patch
from website_downloader.capture_jobs import CaptureScheduler
from website_downloader import app as web

class CaptureSchedulerTests(unittest.TestCase):
    def test_callback_failure_releases_waiter_and_running_slot(self):
        scheduler=CaptureScheduler(1)
        for failing in ['queued','running']:
            def callback(state):
                if state==failing:raise RuntimeError('callback failed')
            with self.assertRaises(RuntimeError):scheduler.run(lambda:None,on_state=callback)
            self.assertEqual(scheduler.status(),{'capacity':1,'running':0,'waiting':0})
        self.assertEqual(scheduler.run(lambda:42),42)

    def test_web_waiting_does_not_begin_capture_or_spend_its_budget(self):
        scheduler=CaptureScheduler(1);entered=threading.Event();release=threading.Event();called=[]
        def capture(options,**kwargs):
            called.append(options.timeout_seconds);entered.set();release.wait(4)
            raise RuntimeError('controlled source failure')
        sessions=[]
        with patch.object(web,'capture_scheduler',scheduler),patch.object(web,'capture_with_options',side_effect=capture),patch('builtins.print'):
            client=web.app.test_client()
            try:
                first=client.post('/start-download',json={'url':'https://example.test/a','timeout_seconds':.1}).json
                sessions.append(first['session_id']);self.assertTrue(entered.wait(1))
                second=client.post('/start-download',json={'url':'https://example.test/b','timeout_seconds':.1}).json
                sessions.append(second['session_id'])
                time.sleep(.15)
                result=client.get('/status/'+second['session_id']).json
                self.assertEqual(result['job_phase'],'queued')
                self.assertEqual(result['execution_elapsed_seconds'],0)
                self.assertGreaterEqual(result['queue_wait_seconds'],.1)
                self.assertEqual(called,[.1])
            finally:
                release.set()
                for worker in threading.enumerate():
                    if any(worker.name=='capture-'+sid for sid in sessions):worker.join(3)
            self.assertEqual(called,[.1,.1])
            self.assertTrue(all(client.get('/status/'+sid).json['job_phase']=='finished' for sid in sessions))

    def test_invalid_capacity_and_operation(self):
        for capacity in [0,-1,True,1.5]:
            with self.assertRaises(ValueError):CaptureScheduler(capacity)
        with self.assertRaises(TypeError):CaptureScheduler().run(None)
