"""Parallelism must preserve order, coverage, diagnostics and owned body lifetime."""
import io
import asyncio
import time
import threading
from urllib.parse import urlsplit
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image
from website_downloader.capture import CaptureOptions, DocumentSnapshot, PageSnapshot, StateSnapshot
from website_downloader.service import capture_with_options
from website_downloader.browser_capture import BrowserCaptureAdapter
from website_downloader.parallel_states import merge_results, EvidenceRecorder
from website_downloader.resource_ledger import ResourceLedger
from local_site import local_site
from test_parallel_capture_contract import SlowSite, PAGE


class IndependentPages(SlowSite):
    """Two children can overlap after the root reveals their URLs."""
    lock=threading.Lock()
    active=0
    peak=0
    def do_GET(self):
        path=urlsplit(self.path).path
        if path not in ('/','/b','/c'):
            self.send_error(404);return
        cls=type(self)
        with cls.lock:
            cls.active+=1;cls.peak=max(cls.peak,cls.active)
        try:
            time.sleep(.5)
            links="<a href='/b'>B</a><a href='/c'>C</a>" if path=='/' else ''
            body=PAGE.format(title=path,link=links).encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers();self.wfile.write(body)
        finally:
            with cls.lock:cls.active-=1


class GraphAdapter:
    def __init__(self):
        image = io.BytesIO()
        Image.new('RGB', (100, 100), 'white').save(image, format='PNG')
        self.screenshot = image.getvalue()

    def capture(self, url, mode, remaining_seconds):
        raw = ("<!doctype html><html><body><h1>" + url + "</h1><img src='/missing.png'><a href='/b'>B</a><a href='/c'>C</a><a href='/d'>D</a></body></html>").encode()
        return PageSnapshot(url, url, mode, (DocumentSnapshot('main', url, url, raw, raw.decode()),),
                            links=('https://fixture.invalid/b','https://fixture.invalid/c','https://fixture.invalid/d'), screenshot=self.screenshot)


class PassingValidator:
    def validate(self, *args):
        return {'status':'passed'}


class ParallelCaptureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def capture(self, degree, suffix):
        return capture_with_options(CaptureOptions('https://fixture.invalid/', include_internal=True, max_pages=4,
                         max_depth=1, max_states=0, motion_mode='off', parallelism=degree),
                         sites_dir=self.root/suffix/'sites', adapter=GraphAdapter(), validator=PassingValidator())

    def derivatives(self, result):
        report=json.loads(result.report_path.read_text(encoding='utf-8'))
        paths=['index.html']+[d['offline_path'] for p in report['pages'] for m in p['modes'].values() for s in m['states'] for d in s.get('documents',[])]
        return {path:(result.output_dir/path).read_bytes() for path in paths},report


    def test_broken_process_pool_retries_sequentially_with_the_same_bytes(self):
        from concurrent.futures.process import BrokenProcessPool
        serial=self.capture(1,'serial')
        with patch('concurrent.futures.ProcessPoolExecutor', side_effect=BrokenProcessPool('fixture worker failure')):
            fallback=self.capture(3,'fallback')
        first,_=self.derivatives(serial);second,report=self.derivatives(fallback)
        self.assertEqual(second,first)
        self.assertEqual(report['performance']['counters']['rewrite_process_fallbacks'],1)


    def test_out_of_order_restoration_failures_apply_breaker_before_later_evidence(self):
        def accumulator():
            return SimpleNamespace(_representations=[],_revealed=set(),_rotating=set(),_state_motion=[],
                _motion_frames=[],_motion_used_seconds=0,_motion_used_bytes=0,
                _evidence=EvidenceRecorder('desktop'),_ledger=ResourceLedger('fixture'))
        target=accumulator()
        actions=[{'id':f's{n:04d}','frame_ref':'main' if n<4 else 'frame0001',
                  'restoration':{'status':'failed' if n<3 else 'captured','reason':'target_missing'}} for n in range(1,5)]
        completed={}
        for index in (2,3,1,0):
            lane=accumulator();lane._representations=[index]
            lane._evidence.add(index)
            action=actions[index]
            completed[index]=(lane,StateSnapshot(action['id'],action,status='failed' if index<2 else 'captured'),
                              [{'index':index}],[index],[index])
        states=[];issues=[];resources=[];checkpoints=[]
        merge_results(target,actions,completed,states,issues,resources,checkpoints)
        self.assertEqual([s.status for s in states],['failed','failed','ignored','captured'])
        self.assertEqual(states[2].reason,'restoration_repeated_failure')
        self.assertEqual(target._representations,[0,1,3])
        self.assertEqual(resources,[0,1,3])
        self.assertEqual(target._evidence.calls,[(0,),(1,),(3,)])

    def test_page_limit_and_redirect_aliases_are_integrated_before_next_batch(self):
        class BatchAdapter(GraphAdapter):
            batches=[]
            def capture(self,url,mode,remaining_seconds):
                from dataclasses import replace
                snapshot=super().capture(url,mode,remaining_seconds)
                return replace(snapshot,final_url=url.replace('/alias','/b'),
                    links=tuple('https://fixture.invalid/'+p for p in ('alias','b','c','d')) if url.endswith('/') else ())
            def capture_many(self,jobs,remaining_seconds):
                self.batches.append(list(jobs))
                return [self.capture(url,mode,remaining_seconds) for url,mode in jobs]
        adapter=BatchAdapter()
        result=capture_with_options(CaptureOptions('https://fixture.invalid/',parallelism=3,include_internal=True,
            max_pages=3,max_depth=1,max_states=0,motion_mode='off'),sites_dir=self.root/'limits/sites',adapter=adapter,validator=PassingValidator())
        report=json.loads(result.report_path.read_text(encoding='utf-8'))
        self.assertEqual([p['requested_url'].rsplit('/',1)[-1] for p in report['pages']],['','alias','c'])
        self.assertEqual([p['id'] for p in report['pages']],['p0001','p0002','p0003'])
        self.assertEqual([len(batch) for batch in adapter.batches],[2,1])
        self.assertEqual(report['stop_reason'],'page_limit')
        self.assertTrue(any(p['url'].endswith('/d') for p in report['pending']))

    def test_completed_batch_pages_survive_expired_shared_deadline(self):
        class BatchAdapter(GraphAdapter):
            expired=False
            def capture_many(self,jobs,remaining_seconds):
                results=[self.capture(url,mode,remaining_seconds) for url,mode in jobs]
                self.expired=True
                return results
        adapter=BatchAdapter()
        from website_downloader.capture import capture_site
        result=capture_site(CaptureOptions('https://fixture.invalid/',parallelism=3,include_internal=True,
            max_pages=4,max_states=0,motion_mode='off'),sites_dir=self.root/'deadline/sites',adapter=adapter,
            clock=lambda:1000 if adapter.expired else 0,validator=PassingValidator())
        report=json.loads(result.report_path.read_text(encoding='utf-8'))
        self.assertEqual(len(report['pages']),4)
        self.assertTrue(all(p['modes'].get('desktop') for p in report['pages']))
        self.assertEqual(report['stop_reason'],'time_limit')

    def test_deadline_keeps_completed_lane_and_closes_all_owned_contexts(self):
        class DelayedAdapter(BrowserCaptureAdapter):
            async def _state(self,*args,**kwargs):
                if args[3]['id']!='s0001':await asyncio.sleep(30)
                return await super()._state(*args,**kwargs)
        with local_site(IndependentPages) as origin:
            options=CaptureOptions(origin+'/',parallelism=3,max_states=3,motion_mode='off',timeout_seconds=10)
            adapter=DelayedAdapter(options)
            result=capture_with_options(options,sites_dir=self.root/'lane-deadline/sites',adapter=adapter)
        report=json.loads(result.report_path.read_text(encoding='utf-8'))
        states=report['pages'][0]['modes']['desktop']['states']
        self.assertTrue(any(s['id']=='s0001' and s['status']=='captured' for s in states))
        self.assertFalse(any(s['id'] in ('s0002','s0003') for s in states))
        self.assertEqual(adapter._leased_contexts,set())
        self.assertEqual(report['stop_reason'],'time_limit')

    def test_process_reservations_never_exceed_six_and_are_released(self):
        first=BrowserCaptureAdapter(CaptureOptions('https://fixture.invalid/',parallelism=4))
        second=BrowserCaptureAdapter(CaptureOptions('https://fixture.invalid/',parallelism=4))
        try:
            first._prepare_runtime();second._prepare_runtime()
            self.assertEqual((first._effective_degree,second._effective_degree),(4,2))
        finally:
            first.close();second.close()
        third=BrowserCaptureAdapter(CaptureOptions('https://fixture.invalid/',parallelism=6))
        try:
            third._prepare_runtime();self.assertEqual(third._effective_degree,6)
        finally:third.close()

    def test_cleanup_error_still_releases_process_reservations(self):
        adapter=BrowserCaptureAdapter(CaptureOptions('https://fixture.invalid/',parallelism=4))
        adapter._prepare_runtime()
        try:
            with patch.object(adapter,'_clear_bodies',side_effect=OSError('fixture locked file')):
                with self.assertRaisesRegex(OSError,'locked file'):adapter.close()
            self.assertEqual(adapter._reserved_slots,0)
        finally:adapter.close()


if __name__=='__main__':
    unittest.main()
