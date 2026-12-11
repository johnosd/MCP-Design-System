"""Five locked feature004 contracts. Public surfaces; no browser or external acquisition."""
import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from bs4 import BeautifulSoup
from website_downloader.restoration import restore_state
from website_downloader.component_evidence import match_instances,build_action_motion,read_component_evidence
from website_downloader.design_system.api import GenerationOptions,generate_design_system
from design_system_fixtures import FixtureInspector,FixtureValidator,tree_hashes
from component_evidence_fixtures import (
    RestorationFixturePort,restoration_reference,action,duplicate_nodes,motion,evidence_source,write_evidence,PNG,
)


class ComponentEvidenceContract(unittest.TestCase):
    def test_us1_restore_replays_known_reads_and_resolves_reordered_frame(self):
        # US1/AC1-3; FR-001..004; SC-001/002; Constitution II/VI.
        port=RestorationFixturePort()
        result=asyncio.run(restore_state(restoration_reference(),action(),port=port,remaining_seconds=5))
        self.assertEqual(result['status'],'captured')
        self.assertEqual(result['frame_ref'],'new-preview')
        self.assertEqual(result['node_ref'],'menu-after')
        self.assertIn('Panel open',result['html'])
        self.assertEqual(len(port.applied),1)
        decisions={r['url']:d for r,d in port.decisions}
        self.assertEqual(decisions['https://source.test/payload']['decision'],'fulfill')
        self.assertEqual(decisions['https://source.test/change']['decision'],'abort')
        self.assertEqual(decisions['https://source.test/unknown-business-get']['decision'],'abort')

    def test_us2_idless_instance_matches_but_duplicate_clones_stay_ambiguous(self):
        # US2/AC1-2; FR-010/011/014; SC-002/004.
        baseline,current=duplicate_nodes()
        rows=match_instances(baseline,current)
        by_ref={r['reference_ref']:r for r in rows}
        self.assertEqual(by_ref['before']['status'],'verified')
        self.assertEqual(by_ref['before']['current_ref'],'after')
        for name in ('clone-a','clone-b'):
            self.assertEqual(by_ref[name]['status'],'ambiguous')
            self.assertIsNone(by_ref[name].get('current_ref'))
        self.assertEqual(rows,match_instances(baseline,list(reversed(current))))

    def test_us3_click_trigger_and_panel_target_survive_normalization(self):
        # US3/AC1; FR-013/025..030/035; SC-005/006.
        source=motion();source.update(target_ref='panel',source_script='fetch("https://evil.invalid/change")')
        source['trigger']={'type':'focus'}  # Incidental focus cannot override the known action.
        a=action()
        frames=[{'frame_id':'preview','time_ms':t,'trigger':{'type':'click'},'screenshot':PNG} for t in (0,250)]
        result=build_action_motion(a,[source],frames=frames)
        row=result['observations'][0]
        self.assertEqual(row['trigger']['type'],'click')
        self.assertEqual(row['trigger']['element_ref'],'menu-before')
        self.assertEqual(row['target_ref'],'panel')
        self.assertEqual(row['state_id'],'s0001')
        self.assertEqual(row['context_id'],a['context_id'])
        self.assertEqual(row['timing']['endDelay'],20)
        encoded=json.dumps(result,allow_nan=False)
        self.assertNotIn('evil.invalid',encoded)
        self.assertNotIn('source_script',encoded)
        self.assertEqual(result['sequences'][0]['status'],'no_change_verified')

    def test_us4_generator_consumes_motion_with_controls_and_preserves_source(self):
        # US4/AC1-3; FR-044..051; SC-010/019; Constitution II/IV.
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source,_=evidence_source(root);before=tree_hashes(source)
            with patch('socket.socket.connect',side_effect=AssertionError('No network in contract')):
                result=generate_design_system(GenerationOptions(source),output_root=root/'out',cache_dir=root/'cache',
                    inspector=FixtureInspector(),validator=FixtureValidator())
            self.assertIn(result.status,('complete','partial'))
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            examples=report.get('motion_examples',[])
            self.assertTrue(examples,'Observed motion must reach the generated catalog')
            sample=next(e for e in examples if e['effect_id']=='cta-fade')
            self.assertEqual(sample['instance_id'],'cta')
            path=(result.output_dir/sample['html_path']).resolve()
            self.assertTrue(path.is_relative_to(result.output_dir.resolve()))
            soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
            self.assertTrue(soup.select_one('[data-ds-runtime="motion-v2"]'))
            for command in ('play','pause','replay'):
                self.assertTrue(soup.select_one('[data-motion-command="'+command+'"]'))
            self.assertNotIn('sourceRan',str(soup))
            self.assertFalse(soup.select('[onclick],[onsubmit],form[action]'))
            catalog=BeautifulSoup((result.output_dir/'design-system.html').read_text(encoding='utf-8'),'html.parser')
            self.assertTrue(catalog.select_one('[data-motion-static]'))
            self.assertEqual(tree_hashes(source),before)
            self.assertEqual(report['acceptance']['status'],'pending')

    def test_evidence_reader_checks_hash_schema_and_root_boundary(self):
        # FR-009/014/015/065; SC-003/019; Constitution II.
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'capture';root.mkdir()
            value={'schema_version':1,'capture_id':'controlled','contexts':[],'instances':[],'actions':[],
                   'motion':{'observations':[],'frames':[]},'gaps':[]}
            descriptor=write_evidence(root,value)
            self.assertEqual(read_component_evidence(root,descriptor),value)
            for invalid in ({**descriptor,'path':'../outside.json'},
                            {**descriptor,'sha256':'0'*64},{**descriptor,'schema_version':999}):
                with self.subTest(invalid=invalid),self.assertRaises(ValueError):
                    read_component_evidence(root,invalid)
