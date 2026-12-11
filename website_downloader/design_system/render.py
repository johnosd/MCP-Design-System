"""Static catalog and reusable, inert examples. Original content is never modified."""
import html,json,re
import tinycss2
from pathlib import Path
from bs4 import BeautifulSoup
from .extract import stable,context_ref
from ..artifact_store import atomic_json
from ..offline import relative

def exports(package,tokens,inventory=None):
    """Lean tokens (schema 2) in CSS and JSON; the full inventory goes to its own file."""
    atomic_json(package/"tokens.json",{"schema_version":2,"tokens":tokens})
    (package/"tokens.css").write_text(":root{\n"+"\n".join("  "+t["css_name"]+": "+t["value"]+";" for t in tokens)+"\n}\n",encoding="utf-8")
    if inventory is not None:atomic_json(package/"tokens-inventory.json",inventory)

def examples(source,inspection,package,options,report,bundle):
    components=[]
    for ctx in inspection.get("contexts",[]):
        for sample in ctx.get("samples",[]):
            if len(components)>=options.max_components:
                if not any(i["code"]=="component_limit" for i in report["issues"]):report["issues"].append({"code":"component_limit","message":"Limite de exemplos atingido."})
                break
            identity=stable([ctx["context_id"],sample["selector"],sample["fragment"]])
            base="ds-components/"+identity
            name=base+"/example.html";css_name=base+"/example.css"
            original=source.reader.text(ctx["html_path"])
            rendered=bundle.html(original,ctx["html_path"],name,ctx)
            soup=BeautifulSoup(rendered,"html.parser")
            try:selected=soup.select(sample["selector"])
            except Exception:selected=[]
            isolation="full_context"
            if len(selected)==1:
                target=selected[0];target["data-ds-selected"]=""
                # Keep the inheritance chain and source classes, discarding unrelated siblings.
                current=target
                while current.parent and current.parent.name not in ("html","[document]"):
                    for sibling in list(current.parent.contents):
                        if sibling is not current:sibling.extract()
                    current=current.parent
                    if current.name=="body":break
                isolation="with_ancestors"
            properties=sample.get("frozen_properties",sample.get("properties",{}))
            frozen="".join(k+":"+v+";" for k,v in sorted(properties.items()) if isinstance(v,str) and v and k.replace("-","").isalpha())
            css=bundle.css("[data-ds-selected]{"+frozen+"}",ctx["html_path"],css_name,ctx)
            link=soup.new_tag("link");link["rel"]="stylesheet";link["href"]="example.css";soup.head.append(link)
            out=package/name;out.parent.mkdir(parents=True,exist_ok=True)
            out.write_text(str(soup),encoding="utf-8")
            (package/css_name).write_text(css,encoding="utf-8")
            reference=bundle.asset(ctx["html_path"],ctx)
            association=None
            if len(selected)==1:
                node_ref=selected[0].get('data-capture-node')
                matches=[o for o in ctx.get('component_observations',[]) if o.get('node_ref')==node_ref and o.get('association')=='verified']
                if len(matches)==1:association=matches[0]['instance_id']
            components.append({"id":identity,"kind":sample["kind"],"selector":sample["selector"],
                "context":context_ref(ctx),"evidence_ids":[e for e in sample.get("evidence_ids",[]) if e],
                "html_path":name,"css_path":css_name,"reference_html_path":reference,
                "group_id":association or (stable([ctx["page_id"],ctx["frame_id"],sample["selector"],sample["kind"]]) if sample["selector"].startswith("#") and len(selected)==1 else None),
                "isolation":isolation,"visual_only":sample["kind"] in ("image","icon") and "data-capture-visual-only" in sample["fragment"],
                "text":BeautifulSoup(sample["fragment"],"html.parser").get_text(" ",strip=True)[:240],
                "style":{k:v for k,v in sorted(sample.get("properties",{}).items()) if isinstance(v,str)},"dependencies":[],"issues":[],"preview_path":sample.get("preview_path"),"classification_rule":sample.get("classification_rule"),"visual_signature":sample.get("visual_signature")})
    report["components"]=components
    return components


def rgb(value):
    """Computed sRGB colors only; unsupported syntax cannot prove contrast."""
    import re
    value=value.strip().lower()
    if value.startswith("#") and re.fullmatch(r"#[0-9a-f]{3}(?:[0-9a-f]{3})?",value):
        value=value[1:]
        if len(value)==3:value="".join(c*2 for c in value)
        return tuple(int(value[i:i+2],16)/255 for i in (0,2,4))
    match=re.fullmatch(r"rgba?\(([^)]+)\)",value)
    if not match:return None
    parts=re.split(r"[,/\s]+",match[1].strip())
    if len(parts) not in (3,4):return None
    try:
        if len(parts)==4 and float(parts[3].rstrip("%"))<(100 if parts[3].endswith("%") else 1):return None
        return tuple(max(0,min(1,float(v.rstrip("%"))/(100 if v.endswith("%") else 255))) for v in parts[:3])
    except ValueError:return None

def contrast(first,second):
    a,b=rgb(first),rgb(second)
    if a is None or b is None:return 0
    def luminance(color):
        linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in color]
        return sum(c*w for c,w in zip(linear,(.2126,.7152,.0722)))
    light,dark=sorted((luminance(a),luminance(b)),reverse=True)
    return (light+.05)/(dark+.05)

def catalog_theme(inspection,tokens,report):
    contexts=inspection.get("contexts",[])
    observations=contexts[0].get("observations",[]) if contexts else []
    def is_body(selector):
        import re
        return bool(re.search(r"(?:^|>\s*)body(?::nth-child\(\d+\))?$",selector.strip()))
    body=next((o.get("properties",{}) for o in observations if is_body(o.get("selector","")) and o.get("pseudo") is None),{})
    def safe(value,default):
        return value if value and not any(c in value for c in "{};<") and "url(" not in value.lower() else default
    bg=safe(body.get("background-color"),"rgb(255, 255, 255)")
    if rgb(bg) is None:bg="rgb(255, 255, 255)"
    fg=safe(body.get("color"),"rgb(24, 24, 27)")
    origin="source_body";reason=None
    if not body.get("background-color") or rgb(body.get("background-color","")) is None or rgb(fg) is None:
        origin="documentation_fallback";reason="O contexto não forneceu um par de cores opaco verificável; a documentação usa uma base neutra legível."
    if contrast(bg,fg)<4.5:
        candidates={o.get("properties",{}).get("color","") for o in observations}
        ctxid=contexts[0].get("context_id") if contexts else None
        for token in tokens:
            if token.get("property")=="color" and token.get("kind") in ("observed","local_computed") and (not ctxid or token.get("scope","").startswith(ctxid)):
                candidates.add(token.get("value",""))
        legible=sorted((c for c in candidates if contrast(bg,c)>=4.5),key=lambda c:(-contrast(bg,c),c))
        fg=legible[0] if legible else max(("rgb(255, 255, 255)","rgb(0, 0, 0)"),key=lambda c:contrast(bg,c))
        origin="source_text" if legible else "documentation_fallback"
        reason="O par de cores do body da fonte não era legível na documentação. Tokens e exemplos mantêm os valores originais."
    theme={"background":bg,"color":fg,"font_family":safe(body.get("font-family"),"system-ui, sans-serif"),
           "origin":origin,"contrast_ratio":round(contrast(bg,fg),3),"reason":reason}
    report.setdefault("presentation",{})["catalog"]=theme
    return theme

def catalog_fonts(package,used=None):
    """Rebase captured font rules before moving them into the catalog root."""
    import base64
    from urllib.parse import urlsplit,unquote
    from .source import safe_path
    from ..offline import rewrite_css
    faces=set();embedded={}
    for file in sorted((package/"ds-assets").glob("*")):
        if file.suffix not in (".css",".html",".htm"):continue
        text=file.read_text(encoding="utf-8")
        sheets=[text] if file.suffix==".css" else [s.get_text() for s in BeautifulSoup(text,"html.parser").find_all("style")]
        def resolve(value):
            parsed=urlsplit(value)
            if parsed.scheme or parsed.netloc:return "data:,"
            try:
                target=safe_path(package,unquote(parsed.path),must_exist=True)
                if target in embedded:return embedded[target]
                if target.stat().st_size>64*1024*1024:return "data:,"
                data=target.read_bytes()
                mime=({"wOFF":"font/woff","wOF2":"font/woff2","OTTO":"font/otf"}.get(data[:4].decode("ascii",errors="replace"))
                      or ("font/ttf" if data[:4] in (b"\x00\x01\x00\x00",b"true",b"ttcf") else None))
                if not mime:return "data:,"
                embedded[target]="data:"+mime+";base64,"+base64.b64encode(data).decode()
                return embedded[target]
            except (ValueError,OSError):return "data:,"
        for sheet in sheets:
            for rule in tinycss2.parse_stylesheet(sheet):
                if rule.type=="at-rule" and rule.lower_at_keyword=="font-face":
                    if used is not None:
                        family=re.search(r"font-family\s*:\s*([^;}]+)",tinycss2.serialize([rule]))
                        if not family or family[1].strip(" \"'").lower() not in used:continue
                    faces.add(rewrite_css(tinycss2.serialize([rule]),file.relative_to(package).as_posix(),resolve))
    return "\n".join(sorted(faces)).replace("</style","<\\/style")

def catalog(package,source,model,report):
    """Write catalog, evidence page and model; the motion examples of feature 004 are part of the model."""
    from .catalog import write_catalog,used_families
    write_catalog(package,model,catalog_fonts(package,used_families(model)),report)


def re_color(value):
    import re
    return bool(re.fullmatch(r"(?:#[0-9a-fA-F]{3,8}|(?:rgb|hsl)a?\([0-9.,% /+-]+\)|[a-zA-Z]+)",value))
