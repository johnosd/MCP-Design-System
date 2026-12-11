import hashlib,json,tempfile,unittest
from pathlib import Path
from website_downloader.component_evidence import read_component_evidence,coverage_summary,aggregate_gaps,match_instances,EvidenceCollector
from website_downloader.design_system.api import GenerationOptions
from website_downloader.design_system.source import load_source
from component_evidence_fixtures import write_evidence,evidence_source
from design_system_fixtures import make_legacy


class EvidenceTests(unittest.TestCase):
    def test_persistence_keeps_coverage_denominators_per_page_and_mode(self):
        from website_downloader.artifact_store import ArtifactStore
        from website_downloader.component_evidence import persist_component_evidence
        with tempfile.TemporaryDirectory() as tmp,ArtifactStore(Path(tmp)/'sites') as store:
            report={'capture_id':store.capture_id,'pending':[]}
            part={'contexts':[],'instances':[],'actions':[],'gaps':[],'motion':{'observations':[],'frames':[]},'coverage':{'discovered':3,'selected':1,'captured':1,'ignored':2}}
            persist_component_evidence(store,report,part,'p0001','desktop');persist_component_evidence(store,report,part,'p0002','mobile')
            packet=read_component_evidence(store.staging,report['extensions']['component_evidence'])
            self.assertEqual(packet['coverage']['discovered'],6);self.assertEqual(packet['coverage']['selected'],2);self.assertEqual(packet['coverage']['ignored'],4)
            self.assertEqual(len(packet['coverage_by_page_mode']),2);self.assertIn('initial snapshots excluded',packet['coverage_basis'])
    def test_collector_keeps_idless_states_and_families_distinct(self):
        def snap(ref,fingerprint='button/menu'):
            return {'frames':[{'ref':'main','fingerprint':'root','nodes':[{'ref':ref,'fingerprint':fingerprint,
                'frame_key':'root','tag':'button','role':None,'classes':['cta'],'selector':'[data-capture-node="'+ref+'"]'}]}]}
        def styles(ref):return [{'frame_id':'main','node_ref':ref,'properties':{'color':'red'},'bounds':{'x':0,'y':0,'width':100,'height':30}}]
        c=EvidenceCollector('capture-desktop','desktop');c.add(snap('before'),styles('before'))
        c.add(snap('after'),styles('after'),'s0001')
        self.assertEqual(len(c.bundle['instances']),1)
        instance=c.bundle['instances'][0]
        self.assertEqual(len(instance['observations']),2)
        self.assertTrue(all(o['association']=='verified' for o in instance['observations']))
        mobile=EvidenceCollector('capture-mobile','mobile');mobile.add(snap('mobile','different-structure'),styles('mobile'))
        self.assertNotEqual(instance['id'],mobile.bundle['instances'][0]['id'])
        self.assertEqual(instance['family_id'],mobile.bundle['instances'][0]['family_id'])

    def test_document_viewport_and_declared_conditions_remain_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            source,data=evidence_source(Path(tmp))
            data['contexts'][0].update(viewport={'width':300,'height':150},conditions=[{'condition':'(min-width:500px)','observed_match':False,'evidence_kind':'runtime_cssom'}],fonts=[{'family':'Fixture','status':'loaded'}])
            report_path=source/'capture-report.json';report=json.loads(report_path.read_text(encoding='utf-8'))
            report['extensions']['component_evidence']=write_evidence(source,data)
            report_path.write_text(json.dumps(report),encoding='utf-8')
            loaded=load_source(GenerationOptions(source));ctx=next(c for c in loaded.contexts if c['context_id']==data['contexts'][0]['context_id'])
            self.assertEqual(ctx['viewport'],{'width':300,'height':150})
            self.assertEqual(ctx['capture_viewport']['width'],1920)
            self.assertFalse(ctx['conditions'][0]['observed_match'])
            self.assertEqual(len(loaded.contexts),4)

    def test_real_capture_evidence_preserves_originals_and_resolves_nodes(self):
        from local_site import local_site
        from component_capture_fixtures import ComponentFixture
        from website_downloader.service import capture_with_options
        from website_downloader.capture import CaptureOptions
        from bs4 import BeautifulSoup
        with tempfile.TemporaryDirectory() as tmp,local_site(ComponentFixture) as origin:
            result=capture_with_options(CaptureOptions(origin+'/components',max_states=1,motion_mode='off'),sites_dir=Path(tmp)/'sites')
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            data=read_component_evidence(result.output_dir,report['extensions']['component_evidence'])
            button=next(i for i in data['instances'] if i['kind']=='button')
            self.assertGreaterEqual(len(button['observations']),2)
            layouts=[o for i in data['instances'] for o in i['observations'] if o['structure'].get('layout',{}).get('display')=='grid']
            self.assertTrue(layouts)
            self.assertIn('grid-template-columns',layouts[0]['structure']['layout'])
            self.assertTrue(any(c.get('conditions') for c in data['contexts']))
            source=load_source(GenerationOptions(result.output_dir))
            self.assertTrue(any(c.get('component_observations') for c in source.contexts))
            for ctx in source.contexts:
                dom=BeautifulSoup((result.output_dir/ctx['reference_path']).read_text(encoding='utf-8'),'html.parser')
                for row in ctx['component_observations']:
                    self.assertEqual(len(dom.select(row['selector'])),1)
            for state in report['pages'][0]['modes']['desktop']['states']:
                for doc in state.get('documents',[]):
                    self.assertNotIn(b'data-capture-node',(result.output_dir/doc['original_path']).read_bytes())

    def test_reader_bounds_nonfinite_schema_and_source_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            source,data=evidence_source(Path(tmp));descriptor=json.loads((source/'capture-report.json').read_text(encoding='utf-8'))['extensions']['component_evidence']
            with self.assertRaises(ValueError):read_component_evidence(source,descriptor,max_bytes=2)
            loaded=load_source(GenerationOptions(source))
            self.assertEqual(loaded.component_evidence,data)
            self.assertIn(descriptor['path'],loaded.reader.files)
            bad=json.dumps({**data,'schema_version':True}).encode();(source/descriptor['path']).write_bytes(bad)
            with self.assertRaises(ValueError):read_component_evidence(source,{**descriptor,'sha256':hashlib.sha256(bad).hexdigest()})
            partial=load_source(GenerationOptions(source))
            self.assertIsNone(partial.component_evidence)
            self.assertIn('component_evidence_invalid',{i['code'] for i in partial.issues})

    def test_legacy_remains_unobserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            legacy=load_source(GenerationOptions(make_legacy(Path(tmp)),site_url='https://example.test'))
            self.assertFalse(hasattr(legacy,'component_evidence'))
            self.assertIn('legacy_unobserved',{i['code'] for i in legacy.issues})

    def test_reparse_is_not_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);outside=root/'outside';outside.mkdir();capture=root/'capture';capture.mkdir()
            data={'schema_version':1,'contexts':[],'instances':[],'actions':[],'gaps':[],'motion':{'observations':[],'frames':[]}}
            descriptor=write_evidence(outside,data)
            try:(capture/'analysis').symlink_to(outside/'analysis',target_is_directory=True)
            except OSError:
                # Windows without symlink privilege: exercise the same boundary by traversal.
                with self.assertRaises(ValueError):read_component_evidence(capture,{**descriptor,'path':'../outside/'+descriptor['path']})
            else:
                with self.assertRaises(ValueError):read_component_evidence(capture,descriptor)

    def test_denominators_and_ambiguity_are_not_success(self):
        self.assertEqual(coverage_summary([{'status':'failed','selected':True},{'status':'ignored'}]),
                         {'discovered':2,'selected':1,'captured':0,'failed':1,'pending':0,'ignored':1,'not_applicable':0})
        rows=aggregate_gaps([{'code':'missing','context_id':'a','entity_refs':['n']}]*3,max_occurrences=2)
        self.assertEqual(rows[0]['count'],3);self.assertTrue(rows[0]['occurrences_truncated'])
        row=match_instances([{'ref':'x','frame_key':'a','fingerprint':'same'}],[{'ref':'y','frame_key':'b','fingerprint':'same'}])[0]
        self.assertEqual(row['status'],'missing')
