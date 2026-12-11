"""Catalog organised like the collection references; every value shown comes from the capture."""
import tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from website_downloader.design_system.catalog import render_catalog,blank_image
from website_downloader.design_system.extract import select_tokens


def token(i,kind,category,prop,value,scope="ctx",refs=1):
    return {"id":f"{kind}-{i:04d}","css_name":f"--ds-{i}","category":category,"property":prop,"value":value,"raw_value":value,
            "kind":kind,"scope":scope,"evidence_ids":[f"e{i}-{n}" for n in range(refs)]}


def observation(tag,text,size,weight="400",color="rgb(255, 255, 255)"):
    return {"selector":"html > body > "+tag,"pseudo":None,"tag":tag,"text":text,
            "properties":{"font-family":"Arial","font-size":size,"font-weight":weight,"line-height":"normal","color":color,
                          "background-color":"rgb(10, 10, 10)"}}


class PresentationTests(unittest.TestCase):
    def render(self,tokens,observations,components=()):
        with tempfile.TemporaryDirectory() as temporary:
            package=Path(temporary)
            inspection={"contexts":[{"context_id":"p0001/desktop/initial/main","mode":"desktop","state_id":"initial","frame_id":"main",
                                     "observations":[{"selector":"html > body","pseudo":None,"tag":"body","text":"",
                                                      "properties":{"background-color":"rgb(10, 10, 10)","color":"rgb(255, 255, 255)","font-family":"Arial"}}]+observations}]}
            report={"status":"partial","issues":[],"components":list(components),"contexts":[{"mode":"desktop"}],"validation":{"contexts":[]}}
            model=render_catalog(package,SimpleNamespace(site_key="example.com"),inspection,tokens,report)
            return (package/"design-system.html").read_text(encoding="utf-8"),model

    def test_token_budget_is_shared_between_natures_and_categories(self):
        tokens=[token(i,"observed","spacing","padding-top",f"{i}px",refs=5) for i in range(50)]
        tokens+=[token(100+i,"declared","motion","transition-duration",f"{i}ms") for i in range(5)]
        tokens+=[token(200+i,"declared","layout","display",f"v{i}") for i in range(20)]
        chosen=select_tokens(tokens,20)
        self.assertEqual(len(chosen),20)
        self.assertEqual(chosen,select_tokens(list(reversed(tokens)),20))
        self.assertEqual(sum(t["kind"]=="observed" for t in chosen),10)
        self.assertEqual(sum(t["category"]=="motion" for t in chosen),5)
        self.assertEqual(select_tokens(tokens[:3],20),tokens[:3])

    def test_uniform_screenshot_is_not_a_visual_reference(self):
        from PIL import Image,ImageDraw
        with tempfile.TemporaryDirectory() as temporary:
            flat=Path(temporary)/"flat.png";Image.new("RGB",(200,80),(0,0,0)).save(flat)
            busy=Path(temporary)/"busy.png";image=Image.new("RGB",(200,80),(0,0,0))
            ImageDraw.Draw(image).rectangle((20,10,180,70),fill=(237,20,91));image.save(busy)
            self.assertTrue(blank_image(flat,{}));self.assertFalse(blank_image(busy,{}))

    def test_type_scale_uses_roles_and_captured_text(self):
        page,model=self.render([],[observation("h1","Real captured headline","48px","700"),observation("p","Paragraph from the source page","16px")])
        self.assertIn("Heading 1",page);self.assertIn("Real captured headline",page)
        self.assertIn("Parágrafo",page);self.assertIn("Paragraph from the source page",page)
        self.assertNotIn("Amostra de texto da documentação",page)
        self.assertEqual(len(model["typography"]["scale"]),2)
        self.assertIn("01 — Tipografia",page)

    def test_palette_groups_by_use_and_names_tokens_without_inventing_values(self):
        tokens=[token(1,"observed","colors","background-color","rgb(10, 10, 10)",refs=3),token(2,"observed","colors","color","rgb(255, 255, 255)"),
                token(3,"observed","colors","color","rgb(237, 20, 91)"),token(4,"observed","borders","border-top","1px solid rgb(237, 20, 91)")]
        page,model=self.render(tokens,[])
        for label in ("Fundos e superfícies","Texto","Bordas","Destaques","#ED145B","--color-accent"):self.assertIn(label,page)
        values={i["value"] for g in model["palette"] for i in g["items"] if i["origin"]=="extracted"}
        self.assertTrue(values<= {"rgb(10, 10, 10)","rgb(255, 255, 255)","rgb(237, 20, 91)"},values)

    def test_live_control_uses_measured_style_and_breakpoints_come_from_declared_css(self):
        button={"id":"b1","kind":"button","selector":"#cta","context":{"context_id":"c","mode":"desktop","state_id":"initial","page_id":"p0001","frame_id":"main"},
                "evidence_ids":["e"],"html_path":"ds-components/b1/example.html","css_path":"ds-components/b1/example.css","isolation":"with_ancestors",
                "text":"Send now","style":{"background-color":"rgb(237, 20, 91)","color":"rgb(255, 255, 255)","padding-top":"12px","border-radius":"4px"}}
        page,model=self.render([],[],[button])
        self.assertIn("data-ds-sample",page);self.assertIn("Send now",page);self.assertIn("background-color:rgb(237, 20, 91)",page)
        extracted=[f["id"] for f in model["families"] if any(v["origin"]=="extracted" for v in f["variants"])]
        self.assertEqual(extracted,["button"])
        self.assertTrue(all(v["origin"]=="derived" for f in model["families"] if f["id"]!="button" for v in f["variants"]),"The rest of the base set is derived, never extracted")
        declared=[token(1,"declared","motion","transition-duration","200ms",scope="a.css / sheet:0 / @media (min-width: 768px) / .x")]
        page,model=self.render(declared,[],[button])
        self.assertEqual(model["scales"]["breakpoint"]["items"][0]["value"],"768px");self.assertIn("--breakpoint-sm",page)


if __name__=="__main__":
    unittest.main()
