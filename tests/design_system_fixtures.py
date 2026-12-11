"""Locked feature-002 fixtures. Synthetic measurements are not browser proof."""
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from website_downloader.capture import (
    CaptureOptions, DocumentSnapshot, PageSnapshot, ResourceSnapshot, StateSnapshot, capture_site,
)
from capture_complete_fixtures import PNG, ManualClock

RED = "rgb(208, 0, 0)"
BLUE = "rgb(0, 0, 208)"


def tree_hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(root).rglob("*")) if p.is_file()}


def make_modern(base, label="A", *, origin="https://www.design.example/a"):
    class Adapter:
        def capture(self, url, mode, remaining_seconds):
            color = RED if mode == "desktop" else BLUE
            css = b":root{--brand:#d00000} .cta{padding:8px;border-radius:6px} .unused{color:#abcdef}"
            card = '<article id="offer" class="card">Offer A</article>' if label == "A" else ""
            def document(opened):
                text = (
                    '<!doctype html><html><head><meta charset="utf-8">'
                    '<link rel="stylesheet" href="/theme.css"></head><body>'
                    '<section id="hero"><h1>Source hero '+label+'</h1>'
                    '<button id="cta" class="cta" style="color:'+color+'">CTA '+label+'</button>'
                    +card+'<nav id="menu">'+("Open" if opened else "Closed")+'</nav></section>'
                    '<a href="https://external.invalid/act" onclick="alert(1)">Remote</a>'
                    '<form action="https://external.invalid/pay"><button>Pay</button></form>'
                    '<script>window.sourceRan=true</script></body></html>')
                return DocumentSnapshot("main",url,url,text.encode(),text,visual_html=text)
            styles = ({"element":"#cta","pseudo":None,"frame_id":"main",
                       "properties":{"color":color,"padding-top":"8px","border-radius":"6px"}},)
            return PageSnapshot(url,url,mode,(document(False),),
                resources=(ResourceSnapshot(urljoin(url,"/theme.css"),css,"text/css"),),
                screenshot=PNG,viewport={"width":1920 if mode=="desktop" else 390,"height":1080},
                states=(StateSnapshot("s0001",{"type":"click","kind":"menu","selector":"#menu"},
                                      (document(True),),PNG,styles),),styles=styles)
    return capture_site(CaptureOptions(origin,mode="both",max_states=1),
                        sites_dir=Path(base)/"sites",adapter=Adapter()).output_dir


def make_legacy(base):
    root=Path(base)/"sites"/"legacy"
    root.mkdir(parents=True)
    (root/"index.html").write_text(
        '<!doctype html><html><head><link rel="stylesheet" href="theme.css">'
        '<link rel="stylesheet" href="https://missing.invalid/theme.css"></head><body>'
        '<section id="hero"><h1>Legacy hero</h1><button id="cta">Legacy CTA</button></section>'
        '<script>window.sourceRan=true</script></body></html>',encoding="utf-8")
    (root/"theme.css").write_text("#cta{color:rgb(208,0,0);padding:8px}",encoding="utf-8")
    return root


class FixtureInspector:
    def __init__(self):
        self.calls=[]
    def inspect(self, source, options, remaining_seconds):
        self.calls.append((source.kind,len(source.contexts),remaining_seconds))
        contexts=[]
        for context in source.contexts:
            html=(source.root/context["html_path"]).read_text(encoding="utf-8")
            soup=BeautifulSoup(html,"html.parser")
            color=RED if context["mode"] in ("desktop","unknown") else BLUE
            samples=[]
            for selector,kind in (("#hero","hero"),("#cta","button"),("#offer","card")):
                element=soup.select_one(selector)
                if element:
                    samples.append({"selector":selector,"kind":kind,"fragment":str(element),
                                    "properties":{"color":color,"padding-top":"8px"}})
            contexts.append(dict(context,samples=samples,observations=[
                {"selector":"#cta","pseudo":None,"properties":{"color":color,"padding-top":"8px"},
                 "evidence_kind":"local_computed"}]))
        return {"schema_version":1,"contexts":contexts,"issues":[]}


class FixtureValidator:
    def validate(self, package_dir, report, remaining_seconds):
        return {"status":"passed","contexts":[],"blocked_requests":[],"missing_files":[],"errors":[]}


class SimulatedCrash(BaseException):
    pass


class InterruptInstall:
    """Public replace collaborator: crash only on installing a staged directory."""
    def __init__(self, destination):
        self.destination=Path(destination).resolve()
        self.triggered=False
    def __call__(self, source, destination):
        if Path(destination).resolve()==self.destination and not self.triggered:
            self.triggered=True
            raise SimulatedCrash("process interrupted after old destination was moved")
        return os.replace(source,destination)


def make_package(base,label):
    root=Path(base)/("package-"+label);root.mkdir()
    (root/"design-system.html").write_text("<html><body>"+label+"</body></html>",encoding="utf-8")
    (root/"tokens.css").write_text(":root{--ds-label:"+label+"}",encoding="utf-8")
    (root/"tokens.json").write_text(json.dumps({"label":label}),encoding="utf-8")
    (root/"generation-report.json").write_text(json.dumps({"schema_version":1,"site_key":"design.example","label":label}),encoding="utf-8")
    return root,tuple(p.name for p in sorted(root.iterdir()))
