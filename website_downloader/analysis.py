"""Observed styles and inferred tokens remain independent of offline CSS."""
import hashlib
import tinycss2
from .artifact_store import atomic_json

def analyze(staging, report):
    observed=[]
    groups={}
    for page in report["pages"]:
        for mode,data in page["modes"].items():
            for state in data["states"]:
                for item in state.get("styles",[]):
                    value=dict(item,page_id=page["id"],mode=mode,state_id=state["id"])
                    observed.append(value)
                    for key,text in item.get("properties",{}).items():
                        if text:
                            groups.setdefault((key,text),[]).append({"page_id":page["id"],"mode":mode,"state_id":state["id"],"element":item.get("element"),"frame_id":item.get("frame_id"),"pseudo":item.get("pseudo")})
    parsed={};css_origins={}
    for entry in report["resources"]:
        if "css" not in entry["content_type"] or not entry.get("original_path"): continue
        path=entry['original_path']
        if path not in parsed:
            text=(staging/path).read_text(encoding='utf-8',errors='replace');colors=[]
            def walk(tokens):
                for t in tokens:
                    if t.type=='hash' and len(t.value) in (3,4,6,8) and all(c in '0123456789abcdefABCDEF' for c in t.value):colors.append(('#'+t.value,t.source_line))
                    for attr in ('prelude','content','arguments'):
                        children=getattr(t,attr,None)
                        if children:walk(children)
            walk(tinycss2.parse_stylesheet(text));parsed[path]=tuple(colors)
        for value,line in parsed[path]:
            key=(entry['resource_id'],entry['url'],value,line)
            if key in css_origins:css_origins[key]['count']=css_origins[key].get('count',1)+1
            else:
                origin={'resource_id':entry['resource_id'],'url':entry['url'],'line':line}
                groups.setdefault(('css-color-candidate',value),[]).append(origin);css_origins[key]=origin
    tokens=[{"id":"inferred-"+hashlib.sha256((key+"\0"+value).encode()).hexdigest()[:16],"property":key,"value":value,"kind":"inferred_group","observations":origins} for (key,value),origins in groups.items()]
    atomic_json(staging/"analysis/styles.json",{"kind":"observed","observations":observed})
    atomic_json(staging/"analysis/tokens.json",{"kind":"inferred","tokens":tokens,"note":"Agrupamentos de valores observados; não substituem o CSS da captura."})
