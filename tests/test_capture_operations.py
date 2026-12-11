import contextlib,io,json,tempfile,threading,time,unittest,uuid
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace
from website_downloader.capture import CaptureOptions,capture_site
from website_downloader.operations import resolve_capture,reprocess_capture,complement_capture,complement_plan,MaterialUnavailable
from capture_complete_fixtures import URL,reference_page,FixtureAdapter
from component_evidence_fixtures import write_evidence
from design_system_fixtures import tree_hashes

class CaptureOperationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.sites=self.root/'sites'
        result=capture_site(CaptureOptions(URL,max_states=0,mode='both',motion_mode='off'),sites_dir=self.sites,adapter=FixtureAdapter({URL:reference_page()}))
        self.cid=result.capture_id;report=json.loads(result.report_path.read_text(encoding='utf-8'))
        data={'schema_version':1,'capture_id':self.cid,'contexts':[],'instances':[],'actions':[],'motion':{'observations':[],'frames':[]},'gaps':[{'id':'desktop-gap','code':'state_limit','context_id':'p0001/desktop/limit1/main'},{'id':'mobile-gap','code':'state_limit','context_id':'p0001/mobile/limit1/main'}]}
        report.setdefault('extensions',{})['component_evidence']=write_evidence(result.output_dir,data);result.report_path.write_text(json.dumps(report),encoding='utf-8')
        self.source=resolve_capture(self.cid,sites_dir=self.sites)
    def test_local_reprocess_no_network_new_id_source_immutable_and_strict_input(self):
        before=tree_hashes(self.source.root)
        with patch('socket.create_connection',side_effect=AssertionError('No network')),patch('requests.sessions.Session.request',side_effect=AssertionError('No requests')):
            for operation in ('analyze','transform'):
                result=reprocess_capture(self.source,operation,sites_dir=self.sites);self.assertIsNotNone(result.output_dir)
                report=json.loads(result.report_path.read_text(encoding='utf-8'));self.assertNotEqual(result.capture_id,self.cid);self.assertEqual(report['source_capture_id'],self.cid)
                self.assertEqual(report['provenance']['observation'],'reused_local_evidence; no new external observation');self.assertEqual(report['acceptance']['status'],'pending')
                self.assertEqual(tree_hashes(self.source.root),before)
        with self.assertRaises(ValueError):reprocess_capture(self.source,'generate',sites_dir=self.sites)
        with self.assertRaises(ValueError):reprocess_capture(self.source,'analyze',sites_dir=self.sites,limits={'url':'https://other.test/'})
    def test_complement_is_explicit_new_scope_and_no_cross_session_merge(self):
        before=tree_hashes(self.source.root);adapter=FixtureAdapter({URL:reference_page()})
        result=complement_capture(self.source,['desktop-gap'],adapter=adapter,sites_dir=self.sites,limits={'max_states':2})
        self.assertNotEqual(result.capture_id,self.cid);self.assertEqual(adapter.calls,[(URL,'desktop')]);self.assertEqual(tree_hashes(self.source.root),before)
        report=json.loads(result.report_path.read_text(encoding='utf-8'));self.assertEqual(report['provenance']['requested_gap_ids'],['desktop-gap']);self.assertNotIn('extensions',report)
        self.assertEqual(list(report['pages'][0]['modes']),['desktop'])
        with self.assertRaises(ValueError):complement_plan(self.source,['foreign-gap'])
        with self.assertRaises(ValueError):complement_plan(self.source,['desktop-gap'],{'max_pages':6})
        with self.assertRaises(ValueError):complement_plan(self.source,['desktop-gap'],{'mode':'both'})
        legacy=replace(self.source,report={k:v for k,v in self.source.report.items() if k!='extensions'})
        with self.assertRaises(MaterialUnavailable):complement_plan(legacy,['invented'])
    def test_cli_reprocess_uses_same_registry_and_exit_codes(self):
        from website_downloader.__main__ import main
        with patch('website_downloader.service.SITES_DIR',self.sites),patch('sys.argv',['downloader','reprocess',self.cid,'--operation','analyze']),contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(),0);self.assertIn('Capture ID:',out.getvalue())
        with patch('website_downloader.service.SITES_DIR',self.sites),patch('sys.argv',['downloader','complement',self.cid,'--gap-id','unknown']),contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as e:main()
            self.assertEqual(e.exception.code,2)
    def wait_result(self,client,sid):
        deadline=time.monotonic()+8
        while time.monotonic()<deadline:
            response=client.get('/status/'+sid).get_json()
            if response['status']!='processing':return response
            time.sleep(.01)
        self.fail('operation did not finish')
    def test_api_persistent_result_strict_shapes_and_same_operation(self):
        from website_downloader import app as web
        with patch.object(web,'PROJECT_ROOT',self.root):
            client=web.app.test_client();preview=client.get('/captures/'+self.cid+'/operations');self.assertEqual(preview.status_code,200);self.assertEqual(len(preview.get_json()['gaps']),2)
            self.assertEqual(client.post('/captures/'+self.cid+'/operations',json={'operation':'generate'}).status_code,400)
            self.assertEqual(client.post('/captures/'+self.cid+'/complement',json={'gap_ids':['foreign']}).status_code,400)
            self.assertEqual(client.post('/captures/'+str(uuid.uuid4())+'/operations',json={'operation':'analyze'}).status_code,404)
            started=client.post('/captures/'+self.cid+'/operations',json={'operation':'analyze','limits':{'timeout_seconds':15}})
            self.assertEqual(started.status_code,202);data=started.get_json();status=self.wait_result(client,data['session_id']);self.assertEqual(status['status'],'complete');self.assertEqual(status['operation'],'analyze')
            saved=client.get('/captures/'+data['capture_id']+'/report');self.assertEqual(saved.status_code,200);self.assertEqual(saved.get_json()['source_capture_id'],self.cid)
            self.assertEqual(client.get('/captures/'+data['capture_id']+'/archive').status_code,200)
    def test_operations_share_two_slots_and_release_after_failure(self):
        from website_downloader import app as web
        from website_downloader.capture_jobs import CaptureScheduler
        release=threading.Event();entered=[];lock=threading.Lock();scheduler=CaptureScheduler(2)
        def work(*args,**kwargs):
            with lock:entered.append(1)
            if not release.wait(5):raise TimeoutError('test wait deadline')
            raise TimeoutError('time_limit')
        with patch.object(web,'PROJECT_ROOT',self.root),patch.object(web,'capture_scheduler',scheduler),patch('website_downloader.operations.reprocess_capture',side_effect=work):
            try:
                client=web.app.test_client();jobs=[client.post('/captures/'+self.cid+'/operations',json={'operation':'analyze'}).get_json() for _ in range(3)]
                deadline=time.monotonic()+2
                while scheduler.status()['waiting']!=1 and time.monotonic()<deadline:time.sleep(.01)
                self.assertEqual(scheduler.status(),{'capacity':2,'running':2,'waiting':1});self.assertEqual(len(entered),2)
                queued=client.get('/status/'+jobs[2]['session_id']).get_json();self.assertEqual(queued['job_phase'],'queued');self.assertEqual(queued['execution_elapsed_seconds'],0)
                release.set()
                for job in jobs:self.assertEqual(self.wait_result(client,job['session_id'])['status'],'error')
                self.assertEqual(scheduler.status(),{'capacity':2,'running':0,'waiting':0});self.assertEqual(len(entered),3)
            finally:release.set()
