import copy,unittest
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
