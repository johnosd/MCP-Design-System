"""Bounded, read-only capture loading and provenance of actually consumed files."""
import hashlib
import json
import os
from pathlib import Path
from .api import SourceCapture, site_identity


def safe_path(root, relative, *, must_exist=False):
    root = Path(root).absolute()
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts or ":" in str(relative):
        raise ValueError("Caminho fora da raiz autorizada.")
    for base in [root, *root.parents]:
        if base.is_symlink() or (hasattr(base,"is_junction") and base.is_junction()):
            raise ValueError("Reparse point recusado.")
    current = root
    for part in relative.parts:
        current = current/part
        if current.is_symlink() or (hasattr(current,"is_junction") and current.is_junction()):
            raise ValueError("Reparse point recusado.")
    result = current.resolve()
    if not result.is_relative_to(root.resolve()): raise ValueError("Caminho fora da raiz.")
    if must_exist and not result.is_file(): raise FileNotFoundError(str(relative))
    return result


class SourceReader:
    def __init__(self, root, options, check=lambda:None):
        self.root=Path(root).absolute()
        self.options=options
        self.files={}
        self.check=check
        safe_path(self.root,".")
        if not self.root.is_dir(): raise ValueError("Pasta de captura não encontrada.")

    def read(self, relative):
        path=safe_path(self.root,relative,must_exist=True)
        name=path.relative_to(self.root.resolve()).as_posix()
        known=name in self.files
        if not known:self.check()
        if path.stat().st_size > self.options.max_input_file_bytes: raise ValueError("file_limit: "+name)
        if name not in self.files and len(self.files)>=self.options.max_scan_files: raise ValueError("file_count_limit")
        digest=hashlib.sha256()
        with path.open("rb") as stream:
            chunks=[]
            while block:=stream.read(1024*1024):
                
                if not known:self.check()
                digest.update(block);chunks.append(block)
        body=b"".join(chunks)
        if known and self.files[name]["sha256"]!=digest.hexdigest():raise RuntimeError("source_changed: "+name)
        self.files[name]={"path":name,"sha256":digest.hexdigest(),"bytes":len(body)}
        return body

    def text(self, relative):
        return self.read(relative).decode("utf-8",errors="replace")

    def json(self, relative):
        return json.loads(self.text(relative))

    def fingerprint(self):
        data=json.dumps(sorted((k,v["sha256"]) for k,v in self.files.items()),separators=(",",":"))
        return hashlib.sha256(data.encode()).hexdigest()


def load_source(options, check=lambda:None):
    reader=SourceReader(options.source_dir,options,check)
    issues=[];report={};metadata={}
    for name in ("capture-report.json","capture.json"):
        if safe_path(reader.root,name).is_file():
            try:
                value=reader.json(name)
                if not isinstance(value,dict):raise ValueError("Formato inválido")
                if name=="capture-report.json":
                    if value.get("schema_version")!=1 or not isinstance(value.get("pages"),list):raise ValueError("Schema de captura incompatível")
                    report=value
                else:metadata=value
            except (ValueError,OSError) as error:
                issues.append({"code":"source_metadata","message":str(error),"source_path":name})
    origin=report.get("final_url") or report.get("requested_url") or metadata.get("url")
    if not origin and not options.site_url: raise ValueError("identity_required: informe a URL do site.")
    key=site_identity(origin or options.site_url)
    if options.site_url and site_identity(options.site_url)!=key:raise ValueError("A URL informada diverge da origem conhecida.")
    contexts=[]
    if report:
        for page in report["pages"]:
            check()
            for mode,data in page.get("modes",{}).items():
                states=data.get("states") or [{"id":"initial","documents":data.get("documents",[]),"styles":[]}]
                for state in states:
                    for document in state.get("documents",[]):
                        html=document.get("offline_path") or document.get("visual_path") or document.get("rendered_path")
                        if not html:continue
                        safe_path(reader.root,html)  # malformed paths are a hard boundary failure
                        if not safe_path(reader.root,html).is_file():
                            issues.append({"code":"document_missing","message":html});continue
                        if len(contexts)>=options.max_contexts:
                            issues.append({"code":"context_limit","message":"Limite de contextos atingido."});break
                        fid=document.get("id","main")
                        ctx={"context_id":"/".join((page["id"],mode,state["id"],fid)),
                             "page_id":page["id"],"mode":mode,"state_id":state["id"],"document_id":fid,
                             "frame_id":fid,"parent_id":document.get("parent_id"),"html_path":html,
                             "reference_path":document.get("rendered_path"),"viewport":data.get("viewport"),
                             "base_url":document.get("base_url") or document.get("url") or origin,
                             "observed":[item for item in state.get("styles",[]) if item.get("frame_id","main")==fid]}
                        contexts.append(ctx)
                        if state.get("status") not in (None,"captured"):
                            issues.append({"code":"source_state_partial","message":state.get("reason") or state["status"],"context_id":ctx["context_id"]})
        if report.get("status")!="complete":issues.append({"code":"source_partial","message":"A captura de origem possui lacunas."})
    if not report:
        scanned=0
        files=[]
        for directory,dirs,names in os.walk(reader.root,followlinks=False):
            check()
            dirs[:]=sorted(d for d in dirs if d not in (".cache","node_modules","originals","analysis") and not (Path(directory)/d).is_symlink() and not (hasattr(Path(directory)/d,"is_junction") and (Path(directory)/d).is_junction()))
            for name in sorted(names):
                scanned+=1
                if scanned>options.max_scan_files:
                    issues.append({"code":"file_count_limit","message":"Inventário legado limitado."});break
                rel=(Path(directory)/name).relative_to(reader.root).as_posix()
                if name.lower().endswith((".html",".htm")) and not name.lower().startswith(("design-system","design_system")):
                    safe_path(reader.root,rel)
                    files.append(rel)
            if scanned>options.max_scan_files:break
        files.sort(key=lambda v:(v!="index.html",v))
        if len(files)>options.max_contexts:issues.append({"code":"context_limit","message":"Limite de contextos legados."})
        for i,name in enumerate(files[:options.max_contexts]):
            contexts.append({"context_id":f"legacy{i:04d}/unknown/initial/main","page_id":f"legacy{i:04d}",
                             "mode":"unknown","state_id":"initial","document_id":"main","frame_id":"main",
                             "parent_id":None,"html_path":name,"reference_path":name,"base_url":origin or options.site_url,
                             "viewport":None,"observed":[]})
        issues.append({"code":"legacy_unobserved","message":"Entrada legada: estados e estilos originais não foram observados."})
    source=SourceCapture(reader.root,report.get("capture_id") or reader.fingerprint(),key,
                         origin or options.site_url,"modern" if report else "legacy",tuple(contexts),tuple(issues))
    # Nonserialized collaborators and source resource index remain scoped to this invocation.
    object.__setattr__(source,"reader",reader)
    object.__setattr__(source,"resources",tuple(report.get("resources",[])))
    descriptor=report.get('extensions',{}).get('component_evidence')
    if descriptor is not None:
        from ..component_evidence import read_component_evidence
        try:
            evidence=read_component_evidence(reader.root,descriptor,max_bytes=options.max_input_file_bytes)
            if evidence.get('capture_id')!=report.get('capture_id'):raise ValueError('Identidade da evidência diverge da captura.')
            reader.read(descriptor['path'])  # Include the consumed artifact in source fingerprint/limits.
            object.__setattr__(source,'component_evidence',evidence)
            by_context={}
            for instance in evidence.get('instances',[]):
                for observation in instance.get('observations',[]):
                    by_context.setdefault(observation.get('context_id'),[]).append(dict(observation,instance_id=instance['id'],family_id=instance.get('family_id')))
            metadata={c.get('context_id'):c for c in evidence.get('contexts',[])}
            for ctx in source.contexts:
                ctx['component_observations']=by_context.get(ctx['context_id'],[])
                observed_context=metadata.get(ctx['context_id'],{})
                for key in ('fonts','conditions'):ctx[key]=observed_context.get(key,[])
                vp=observed_context.get('viewport')
                if isinstance(vp,dict) and all(type(vp.get(k)) is int and 1<=vp[k]<=8192 for k in ('width','height')):
                    ctx['capture_viewport']=ctx.get('viewport');ctx['viewport']=vp
        except (ValueError,OSError) as error:
            object.__setattr__(source,'component_evidence',None)
            object.__setattr__(source,'issues',source.issues+({'code':'component_evidence_invalid','message':str(error)},))
    return source
