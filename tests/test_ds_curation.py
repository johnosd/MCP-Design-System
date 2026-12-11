import copy,json,tempfile,unittest
from pathlib import Path
from website_downloader.design_system.token_set import inventory
from website_downloader.design_system.inspect import balanced_contexts
from website_downloader.design_system.api import GenerationOptions,generate_design_system

class CurationTests(unittest.TestCase):
    def test_inventory_preserves_every_value_with_its_kinds_and_scopes(self):
        tokens=[{"property":"color","value":"rgb(1, 2, 3)","category":"colors","kind":kind,"scope":scope,"evidence_ids":[scope]} for kind,scope in (("observed","desktop"),("local_computed","mobile"))]
        before=copy.deepcopy(tokens);found=inventory(tokens,[])
        self.assertEqual(found["total_values"],1);entry=found["values"][0]
        self.assertEqual(entry["kinds"],["local_computed","observed"]);self.assertEqual({o["scope"] for o in entry["occurrences"]},{"desktop","mobile"})
        self.assertEqual(tokens,before)
    def test_modes_and_frames_are_balanced_before_more_states(self):
        contexts=[{"context_id":f"{mode}/{state}/{frame}","page_id":"p1","mode":mode,"state_id":state,"frame_id":frame} for mode in ("desktop","mobile") for state in ("initial","s1") for frame in ("main","frame1")]
        result=balanced_contexts(contexts)
        self.assertEqual([x["context_id"] for x in result[:2]],["desktop/initial/main","mobile/initial/main"])
        self.assertEqual(len({x["context_id"] for x in result}),8)
    def test_main_header_without_h1_beats_navigation_links_in_real_browser(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=root/"source";source.mkdir()
            nav="".join('<a href="#target">Navigation '+str(i)+'</a>' for i in range(260))
            (source/"index.html").write_text('<html><head><style>body{margin:0;background:#121212;color:white;font-family:Arial}nav{height:50px;overflow:hidden}main>header{height:420px;background:#620528;padding:30px}main>section{height:220px;padding:30px}button{padding:12px;background:#e60051;color:white}</style></head><body><nav>'+nav+'</nav><main><header id="landing"><h2>Actual source composition</h2><button>Actual action</button></header><section><h2>Actual layout</h2><p>Layout example</p></section></main></body></html>',encoding="utf-8")
            result=generate_design_system(GenerationOptions(source,site_url="https://fixture.example",max_components=6),output_root=root/"out",cache_dir=root/"cache")
            self.assertIsNotNone(result.output_dir)
            report=json.loads(result.report_path.read_text(encoding="utf-8"))
            hero=next(x for x in report["components"] if x["kind"]=="hero")
            self.assertEqual(hero["selector"],"#landing");self.assertEqual(hero["classification_rule"],"main_header")
            self.assertTrue((result.output_dir/hero["preview_path"]).exists())
            self.assertLessEqual(sum(c["kind"]=="link" for c in report["components"]),1)
            html=(result.output_dir/"design-system.html").read_text(encoding="utf-8")
            self.assertIn('id="typography"',html);self.assertIn("Actual source composition",html)
            self.assertTrue((result.output_dir/"tokens-inventory.json").is_file());self.assertTrue((result.output_dir/"evidence.html").is_file())

    def test_real_generation_reserves_examples_for_each_mode_and_state(self):
        from design_system_fixtures import make_modern
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);source=make_modern(root)
            result=generate_design_system(GenerationOptions(source,max_components=8),output_root=root/"out",cache_dir=root/"cache")
            report=json.loads(result.report_path.read_text(encoding="utf-8"))
            represented={(c["context"]["mode"],c["context"]["state_id"]) for c in report["components"]}
            self.assertEqual(represented,{("desktop","initial"),("desktop","s0001"),("mobile","initial"),("mobile","s0001")})
            self.assertLessEqual(len(report["components"]),8)
