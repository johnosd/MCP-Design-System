import copy,json,tempfile,unittest
from pathlib import Path
from website_downloader.component_validation import compare_region,compare_temporal

class ComponentValidationTests(unittest.TestCase):
    def test_missing_middle_and_end_content_fonts_and_viewport_are_differences(self):
        source={'viewport':{'width':300,'height':150},'fonts':[{'family':'Brand','status':'loaded'}],'bounds':{'width':300,'height':150},'scroll':{'top':400},'text':'Beginning middle end','assets':[{'complete':True,'width':40,'height':30}]}
        same=copy.deepcopy(source);self.assertEqual(compare_region(source,same)['status'],'passed')
        same.update(viewport={'width':1920,'height':1080},fonts=[],text='Beginning',scroll={'top':0})
        gaps=compare_region(source,same)['gaps']
        for code in ('viewport_mismatch','fonts_mismatch','content_mismatch','region_not_reached'):self.assertIn(code,gaps)
    def row(self):return {'timing':{'duration':200,'delay':100,'fill':'both'},'samples':[{'animation_time_ms':100,'values':{'opacity':'0'}},{'animation_time_ms':200,'values':{'opacity':'.5'}},{'animation_time_ms':300,'phase':'rest','values':{'opacity':'1'}}]}
    def test_interpolation_does_not_prove_missing_phases_or_wrong_rest(self):
        row=self.row();self.assertEqual(compare_temporal(row,row['samples'])['status'],'passed')
        wrong=copy.deepcopy(row['samples']);wrong[-1]['values']['opacity']='.5'
        self.assertEqual(compare_temporal(row,wrong)['status'],'partial')
        missing=copy.deepcopy(row);missing['samples']=missing['samples'][1:2]
        self.assertEqual(compare_temporal(missing,missing['samples'])['status'],'unverified')
        late=copy.deepcopy(row['samples']);late[0]['animation_time_ms']+=100
        self.assertNotEqual(compare_temporal(row,late)['status'],'passed')
        self.assertEqual(compare_temporal(row,row['samples'],trigger_verified=False)['status'],'partial')
    def test_real_local_capture_has_regional_denominator_and_keeps_acceptance_pending(self):
        from website_downloader.capture import CaptureOptions,capture_site
        from website_downloader.browser_capture import BrowserCaptureAdapter
        from website_downloader.validation import OfflineValidator
        from component_capture_fixtures import ComponentFixture
        from local_site import local_site
        with local_site(ComponentFixture) as origin,tempfile.TemporaryDirectory() as tmp:
            options=CaptureOptions(origin+'/components',max_states=0,motion_mode='off',timeout_seconds=45)
            with BrowserCaptureAdapter(options) as adapter:result=capture_site(options,sites_dir=Path(tmp)/'sites',adapter=adapter,validator=OfflineValidator())
            report=json.loads(result.report_path.read_text(encoding='utf-8'))
            refs=[r for r in report.get('checkpoints',[]) if r.get('reference')];self.assertTrue(refs)
            self.assertTrue(all((result.output_dir/r['screenshot_path']).is_file() for r in refs))
            regions=[r for ctx in report['validation']['contexts'] for r in ctx.get('regions',[])]
            self.assertTrue(regions);self.assertTrue(any(r.get('kind')=='component' for r in regions))
            self.assertEqual(report['acceptance']['status'],'pending');self.assertIn('temporal',report['quality'])
