"""One-off local republication: presentation only, no source capture/network/inspection."""
import json,shutil,sys,tempfile
from pathlib import Path
from types import SimpleNamespace
import tinycss2
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from website_downloader.design_system.render import catalog
from website_downloader.design_system.api import site_directory
from website_downloader.design_system.publication import DesignSystemPublisher,MANIFEST,inventory
from website_downloader.design_system.source import safe_path
from website_downloader.artifact_store import atomic_json

def main():
    key=sys.argv[1] if len(sys.argv)>1 else "fiap.com.br"
    cache=ROOT/".cache/design-system";output=ROOT/"design-system/original"
    publisher=DesignSystemPublisher(output,cache)
    target=safe_path(output,site_directory(key))
    assert target.is_dir()
    evidence=Path(__file__).parent
    with publisher.transaction(key) as tx:
        manifest=json.loads(safe_path(target,MANIFEST,must_exist=True).read_text(encoding="utf-8"))
        assert manifest["site_key"]==key
        before=inventory(target)
        old_html=safe_path(target,"design-system.html",must_exist=True).read_text(encoding="utf-8")
        if not (evidence/"before-design-system.html").exists():(evidence/"before-design-system.html").write_text(old_html,encoding="utf-8")
        from bs4 import BeautifulSoup
        props={}
        original_theme=(evidence/"before-design-system.html").read_text(encoding="utf-8")
        for style in BeautifulSoup(original_theme,"html.parser").find_all("style"):
            for rule in tinycss2.parse_stylesheet(style.get_text()):
                if rule.type=="qualified-rule" and tinycss2.serialize(rule.prelude).strip()=="body":
                    props={d.lower_name:tinycss2.serialize(d.value).strip() for d in tinycss2.parse_blocks_contents(rule.content) if d.type=="declaration"}
        if "background-color" not in props:props["background-color"]=props.get("background","")
        report=json.loads(safe_path(target,"generation-report.json",must_exist=True).read_text(encoding="utf-8"))
        tokens=json.loads(safe_path(target,"tokens.json",must_exist=True).read_text(encoding="utf-8"))["tokens"]
        with tempfile.TemporaryDirectory(prefix="catalog-repair-",dir=cache) as temporary:
            package=Path(temporary)
            for name in manifest["files"]:
                src=safe_path(target,name,must_exist=True);dest=safe_path(package,name)
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest)
            ctx=dict(report["contexts"][0]);ctx["observations"]=[{"selector":"body","pseudo":None,"properties":props}]
            source=SimpleNamespace(site_key=key,kind=report["source"]["kind"])
            catalog(package,source,{"contexts":[ctx]},tokens,report)
            report["presentation"]["catalog"]["repair"]="design-system-fiap-catalogo-preto"
            atomic_json(package/"generation-report.json",report)
            tx.publish(package,generated_files=tuple(manifest["files"]))
        after=inventory(target)
        changed=sorted(name for name in set(before)|set(after) if before.get(name)!=after.get(name))
        assert set(changed)<={"design-system.html","generation-report.json",MANIFEST},changed
        result={"site_key":key,"status":"repaired","changed_files":changed,"unchanged_files":len(before)-len(changed),
                "tokens_unchanged":before["tokens.json"]==after["tokens.json"] and before["tokens.css"]==after["tokens.css"],
                "presentation":report["presentation"]["catalog"],"before_hashes":{n:before[n] for n in changed},"after_hashes":{n:after[n] for n in changed}}
        atomic_json(evidence/"repair-result.json",result)
        print(json.dumps(result,ensure_ascii=True,indent=2))
if __name__=="__main__":main()
