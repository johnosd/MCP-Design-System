"""Evidence and deterministic token extraction; syntax never implies observed usage."""
import hashlib,json,re
from pathlib import Path
import tinycss2
from bs4 import BeautifulSoup

def stable(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),default=str).encode()).hexdigest()[:24]

def context_ref(ctx):
    return {k:ctx.get(k) for k in ("context_id","page_id","mode","state_id","document_id","frame_id","viewport")}

def category(prop):
    if prop.startswith("--"):return "custom"
    if prop in ("color","background-color","background-image"):return "colors"
    if prop.startswith(("font","line","letter","text-")):return "typography"
    if prop.startswith(("padding","margin","gap")):return "spacing"
    if prop.startswith(("border","outline")):return "borders"
    if "shadow" in prop:return "shadows"
    if prop.startswith(("animation","transition")):return "motion"
    return "layout"

def declarations(text):
    def walk(nodes,scope=()):
        for node in nodes:
            if node.type=="qualified-rule":
                selector=tinycss2.serialize(node.prelude).strip()
                yield from walk(tinycss2.parse_blocks_contents(node.content),scope+(selector,))
            elif node.type=="at-rule" and node.content is not None:
                label="@"+node.lower_at_keyword+" "+tinycss2.serialize(node.prelude).strip()
                yield from walk(tinycss2.parse_blocks_contents(node.content),scope+(label,))
            elif node.type=="declaration":
                yield node,scope
    yield from walk(tinycss2.parse_stylesheet(text))

def extract(source,inspection,options,report,bundle):
    evidence={};tokens={}
    def add(kind,path,locator,values,ctx=None,scope="",association="verified"):
        try:
            if path not in source.reader.files:source.reader.read(path)
        except (ValueError,OSError) as error:
            report["issues"].append({"code":"evidence_missing","message":str(error)});return None
        item={"kind":kind,"source_path":path,"source_sha256":source.reader.files[path]["sha256"],
              "locator":locator,"context":context_ref(ctx) if ctx else None,"association":association}
        eid=stable(item);item["id"]=eid;evidence[eid]=item
        for prop,raw in sorted(values.items()):
            if not isinstance(raw,str) or not raw.strip():continue
            raw=raw.strip()
            if prop.startswith("-webkit-"):continue
            if category(prop)=="motion" and kind!="declared":continue
            # Parse a wrapped declaration rather than interpolating into a style tag.
            decl=tinycss2.parse_blocks_contents("x:"+raw)
            if len([d for d in decl if d.type=="declaration"])!=1:continue
            if any(t.type=="error" for t in tinycss2.parse_component_value_list(raw)):continue
            value=raw
            if "url(" in raw.lower():
                wrapped=bundle.css("x{"+prop+":"+raw+"}",path,"tokens.css",ctx or source.contexts[0])
                parsed=[d for d in declarations(wrapped)]
                if not parsed:continue
                value=tinycss2.serialize(parsed[0][0].value).strip()
            key=(kind,prop,value,scope)
            if key not in tokens:
                tid=stable(key)
                tokens[key]={"id":tid,"css_name":"--ds-"+tid,"category":category(prop),"property":prop,
                             "value":value,"raw_value":raw,"kind":kind,"scope":scope,"evidence_ids":[]}
                if prop.startswith("--"):tokens[key]["original_name"]=prop
            if eid not in tokens[key]["evidence_ids"]:tokens[key]["evidence_ids"].append(eid)
        return eid
    for ctx in source.contexts:
        reference=ctx.get("reference_path") or ctx["html_path"]
        try:soup=BeautifulSoup(source.reader.text(reference),"html.parser")
        except (ValueError,OSError):
            soup=None
            if "capture-report.json" in source.reader.files:reference="capture-report.json"
        for index,item in enumerate(ctx.get("observed",[])):
            selector=item.get("element","")
            verified=bool(soup and selector.startswith("#") and len(soup.find_all(id=selector[1:]))==1)
            node_ref=item.get('node_ref')
            if soup and isinstance(node_ref,str) and len(soup.find_all(attrs={'data-capture-node':node_ref}))==1:
                verified=True
                selector='[data-capture-node="'+node_ref+'"]'
            add("observed",reference,{"record_index":index,"element":selector,"pseudo":item.get("pseudo")},
                item.get("properties",{}),ctx,ctx["context_id"]+str(item.get("pseudo") or ""),
                "verified" if verified else "context_only")
    for ctx in inspection.get("contexts",[]):
        for item in ctx.get("observations",[]):
            add("local_computed",ctx["html_path"],{"selector":item["selector"],"pseudo":item.get("pseudo")},
                item.get("properties",{}),ctx,ctx["context_id"]+str(item.get("pseudo") or ""),item.get("association","verified"))
        for sample in ctx.get("samples",[]):
            sample["evidence_ids"]=[add("local_computed",ctx["html_path"],{"selector":sample["selector"],"example":True},{},ctx,ctx["context_id"])]
        if ctx.get("ui"):
            ctx["ui"]["evidence_id"]=add("local_computed",ctx["html_path"],{"measured":"page_ui"},{},ctx,ctx["context_id"]+"/ui")
    # Only consumed local sheets: never scan unrelated workspace or consume old inferred tokens.
    for path in sorted(list(source.reader.files)):
        if not path.lower().endswith((".css",".html",".htm")):continue
        text=source.reader.text(path)
        sheets=[text] if path.lower().endswith(".css") else [str(style.get_text()) for style in BeautifulSoup(text,"html.parser").find_all("style")]
        for sheet_index,text in enumerate(sheets):
            for declaration,scope in declarations(text):
                if any(part.startswith("@font-face") for part in scope) and declaration.lower_name in ("src","unicode-range","font-display"):
                    report["exclusions"].append({"source_path":path,"scope":list(scope),"property":declaration.lower_name,"reason":"Metadado de dependência de fonte, preservado no CSS local; não é token visual."})
                    continue
                value=tinycss2.serialize(declaration.value).strip()
                add("declared",path,{"line":declaration.source_line,"column":declaration.source_column,"sheet":sheet_index,"scope":list(scope),"important":declaration.important},
                    {declaration.name:value},None,path+" / sheet:"+str(sheet_index)+" / "+" / ".join(scope))
    report["evidence"]=sorted(evidence.values(),key=lambda e:e["id"])
    result=sorted(tokens.values(),key=lambda t:t["id"])
    for token in result:token["evidence_ids"].sort()
    return result


def limit_values(tokens,limit,report):
    """Apply max_tokens to distinct property/value pairs and report what was left out."""
    selected=select_tokens(tokens,limit)
    total=len({(t["property"],t["value"]) for t in tokens})
    kept=len({(t["property"],t["value"]) for t in selected})
    if kept<total:
        report["issues"].append({"code":"token_limit","message":"Limite de valores atingido: "+str(kept)+" de "+str(total)+" valores distintos, priorizando os mais usados."})
    return sorted(selected,key=lambda t:t["id"])


def select_tokens(tokens,limit):
    """Deterministic budget of distinct values; repeated scopes travel with their value.

    Fair share per strongest evidence nature, round-robin by category inside each.
    """
    order=("observed","local_computed","declared")
    groups={}
    for token in tokens:groups.setdefault((token["property"],token["value"]),[]).append(token)
    if len(groups)<=limit:return tokens
    queues={kind:{} for kind in order}
    for (prop,value),members in groups.items():
        kind=min((m["kind"] for m in members),key=order.index)
        use=sum(len(m["evidence_ids"]) for m in members)
        queues[kind].setdefault(members[0]["category"],[]).append((-use,prop,value))
    merged={}
    for kind,by_category in queues.items():
        lists=[sorted(by_category[c]) for c in sorted(by_category)]
        merged[kind]=[items[index] for index in range(max((len(x) for x in lists),default=0)) for items in lists if index<len(items)]
    share={kind:0 for kind in order};left=limit
    active=[k for k in order if merged[k]]
    while left>0 and active:
        each=max(1,left//len(active))
        for kind in list(active):
            take=min(each,len(merged[kind])-share[kind],left)
            share[kind]+=take;left-=take
            if share[kind]>=len(merged[kind]):active.remove(kind)
            if left<=0:break
    chosen=[(prop,value) for kind in order for _,prop,value in merged[kind][:share[kind]]]
    return [t for pair in chosen for t in sorted(groups[pair],key=lambda t:t["id"])]
