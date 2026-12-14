import hashlib,json,tempfile,unittest
from pathlib import Path
from website_downloader.component_evidence import read_component_evidence, coverage_summary, aggregate_gaps, match_instances
from website_downloader.design_system.api import GenerationOptions
from website_downloader.design_system.source import load_source
from component_evidence_fixtures import write_evidence
from capture_fixture_helpers import evidence_source


class EvidenceTests(unittest.TestCase):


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
            # The same real capture verifies regional validation; avoid a second
            # Chromium acquisition of this fixture in test_component_validation.
            refs=[row for row in report.get('checkpoints',[]) if row.get('reference')]
            self.assertTrue(refs)
            self.assertTrue(all((result.output_dir/row['screenshot_path']).is_file() for row in refs))
            regions=[row for ctx in report['validation']['contexts'] for row in ctx.get('regions',[])]
            self.assertTrue(any(row.get('kind')=='component' for row in regions))
            self.assertEqual(report['acceptance']['status'],'pending')
            self.assertIn('temporal',report['quality'])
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
