"""Public capture types, bounded orchestration and snapshot persistence."""
from dataclasses import dataclass
import math
from urllib.parse import urlsplit
from pathlib import Path
from time import monotonic
from typing import Callable, Protocol
from contextlib import contextmanager


@contextmanager
def _measure(report, stage):
    started = monotonic()
    try:
        yield
    finally:
        stages = report.setdefault("performance", {}).setdefault("stages_seconds", {})
        stages[stage] = round(stages.get(stage, 0) + monotonic() - started, 6)


@dataclass(frozen=True)
class CaptureOptions:
    url: str
    mode: str = "desktop"
    device_name: str | None = None
    include_internal: bool = False
    max_pages: int = 5
    max_depth: int = 1
    timeout_seconds: float = 600
    max_states: int = 20
    motion_mode: str = "auto"
    motion_seconds: float = 3
    max_motion_frames: int = 6
    max_motion_bytes: int = 16 * 1024 * 1024
    # Feature 006 (planning stub): accepted and recorded; capture is still sequential.
    parallelism: int = 3

    def __post_init__(self):
        if not isinstance(self.url, str) or not self.url.strip():
            raise ValueError("Informe uma URL HTTP ou HTTPS.")
        url = self.url.strip()
        try:
            parsed = urlsplit(url)
            valid = parsed.scheme in ("http", "https") and bool(parsed.hostname)
            parsed.port
        except ValueError:
            valid = False
        if not valid or any(c.isspace() for c in url) or parsed.username is not None or parsed.password is not None:
            raise ValueError("Informe uma URL HTTP ou HTTPS válida, sem credenciais.")
        object.__setattr__(self, "url", url)
        if self.mode not in ("desktop", "mobile", "both"):
            raise ValueError("O modo deve ser desktop, mobile ou both.")
        if self.device_name is not None and (not isinstance(self.device_name, str) or not self.device_name.strip()):
            raise ValueError("O dispositivo deve ser um nome em texto.")
        if type(self.include_internal) is not bool:
            raise ValueError("include_internal deve ser booleano.")
        if type(self.parallelism) is not int or not 1 <= self.parallelism <= 6:
            raise ValueError("parallelism deve ser inteiro entre 1 e 6.")
        for name, minimum in (("max_pages", 1), ("max_depth", 0), ("max_states", 0)):
            value = getattr(self, name)
            if type(value) is not int or value < minimum:
                raise ValueError(f"{name} deve ser inteiro maior ou igual a {minimum}.")
        if type(self.timeout_seconds) not in (int, float) or not math.isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds deve ser um número finito positivo.")
        if self.motion_mode not in ("auto", "off"):
            raise ValueError("motion_mode deve ser auto ou off.")
        if type(self.motion_seconds) not in (int, float) or not math.isfinite(self.motion_seconds) or not 0 < self.motion_seconds <= 30:
            raise ValueError("motion_seconds deve ser finito, maior que zero e no máximo 30.")
        for name, minimum, maximum in (("max_motion_frames", 2, 60), ("max_motion_bytes", 1024, 256 * 1024 * 1024)):
            value = getattr(self, name)
            if type(value) is not int or not minimum <= value <= maximum:
                raise ValueError(f"{name} deve ser inteiro entre {minimum} e {maximum}.")

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Envie um objeto JSON com a URL.")
        allowed = set(cls.__dataclass_fields__)
        unknown = set(data) - allowed
        if unknown:
            raise ValueError("Opções desconhecidas: " + ", ".join(sorted(unknown)))
        if "url" not in data:
            raise ValueError("Informe uma URL HTTP ou HTTPS.")
        return cls(**data)


@dataclass(frozen=True)
class DocumentSnapshot:
    document_id: str
    url: str
    base_url: str
    raw_body: bytes
    rendered_html: str
    parent_id: str | None = None
    source_kind: str = "network"
    visual_html: str | None = None
    captured_at: str | None = None


@dataclass(frozen=True)
class ResourceSnapshot:
    url: str
    body: bytes | None
    content_type: str
    status_code: int = 200
    error: str | None = None
    body_path: Path | None = None
    state_id: str = "initial"
    final_url: str | None = None
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class StateSnapshot:
    state_id: str
    action: dict
    documents: tuple[DocumentSnapshot, ...] = ()
    screenshot: bytes = b""
    styles: tuple[dict, ...] = ()
    status: str = "captured"
    reason: str | None = None


@dataclass(frozen=True)
class PageSnapshot:
    requested_url: str
    final_url: str
    mode: str
    documents: tuple[DocumentSnapshot, ...]
    resources: tuple[ResourceSnapshot, ...] = ()
    links: tuple[str, ...] = ()
    issues: tuple[str | dict, ...] = ()
    useful: bool = True
    screenshot: bytes = b""
    viewport: dict | None = None
    device_name: str | None = None
    checkpoints: tuple[dict, ...] = ()
    states: tuple[StateSnapshot, ...] = ()
    styles: tuple[dict, ...] = ()
    representations: tuple[dict, ...] = ()
    motion: tuple[dict, ...] = ()
    motion_frames: tuple[dict, ...] = ()
    component_evidence: dict | None = None


class CaptureAdapter(Protocol):
    def capture(self, url: str, mode: str, remaining_seconds: float) -> PageSnapshot:
        """Return rendered observations; all IO must obey the remaining budget."""
        ...


class CaptureValidator(Protocol):
    def validate(self, output_dir: Path, remaining_seconds: float) -> dict:
        """Return offline verification; absence must remain explicitly unverified."""
        ...


@dataclass(frozen=True)
class CaptureResult:
    capture_id: str
    status: str
    output_dir: Path | None
    report_path: Path


def _now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

def _extension(content_type, url):
    import mimetypes
    extension = mimetypes.guess_extension(content_type.split(";")[0].strip()) or Path(urlsplit(url).path).suffix
    return extension if extension and len(extension)<12 and extension[1:].isalnum() else ".bin"

def _persist_snapshot(store, report, snapshot, page_id, mode):
    import hashlib
    from dataclasses import asdict
    from .artifact_store import atomic_json
    mode_data={"documents":[], "states":[], "viewport":getattr(snapshot,"viewport",{}), "device_name":getattr(snapshot,"device_name",None),"representations":list(getattr(snapshot,"representations",()))}
    observations=[("initial",snapshot.documents,snapshot.screenshot,{"type":"initial"},getattr(snapshot,"styles",()))]
    state_status={"initial":"captured" if snapshot.screenshot else "failed"}
    for state in getattr(snapshot,"states",()):
        if state.documents:
            state_status[state.state_id]=state.status if state.screenshot else "failed"
            observations.append((state.state_id,state.documents,state.screenshot,state.action,state.styles))
        else:
            mode_data["states"].append({"id":state.state_id,"status":state.status,"action":state.action,"reason":state.reason})
            if state.reason in ("state_limit","restoration_repeated_failure") or state.status=="failed":
                report["pending"].append({"page_id":page_id,"mode":mode,"state_id":state.state_id,"reason":state.reason or "state_failed"})
    resource_map={}
    if not hasattr(store,'_body_digests'):store._body_digests={}
    counters=report.setdefault('performance',{}).setdefault('counters',{})
    for resource in snapshot.resources:
        body=resource.body
        body_path=Path(resource.body_path) if getattr(resource,'body_path',None) else None
        digest=None
        if body is not None:digest=hashlib.sha256(body).hexdigest()
        elif body_path is not None:
            stat=body_path.stat();key=(str(body_path.resolve()),stat.st_size,stat.st_mtime_ns)
            digest=store._body_digests.get(key)
            if digest is None:
                with body_path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
                store._body_digests[key]=digest
                counters['resource_hash_bytes']=counters.get('resource_hash_bytes',0)+stat.st_size
            else:counters['resource_hash_reuses']=counters.get('resource_hash_reuses',0)+1
        rid=hashlib.sha256((resource.url+"\0"+str(digest)+"\0"+page_id+"\0"+mode+"\0"+resource.state_id).encode()).hexdigest()[:24]
        ext=_extension(resource.content_type,resource.url)
        good=digest is not None and resource.status_code<400 and not resource.error
        entry={"resource_id":rid,"url":resource.url,"final_url":resource.final_url or resource.url,"aliases":list(resource.aliases),"body_sha256":digest,"content_type":resource.content_type,"status_code":resource.status_code,"status":"saved" if good else "missing","original_path":None,"local_path":None,"reason":resource.error,"used_by":[{"page_id":page_id,"mode":mode,"state_id":resource.state_id}]}
        def save_once(path):
            target=store.staging/path
            if not target.exists():
                store.write(path,body) if body is not None else store.write_file(path,body_path)
                counters['resource_blob_writes']=counters.get('resource_blob_writes',0)+1
            else:counters['resource_blob_reuses']=counters.get('resource_blob_reuses',0)+1
        if digest is not None:
            entry["original_path"]=f"originals/resources/{digest}{ext}"
            save_once(entry['original_path'])
        if good:
            reusable=resource.content_type.startswith(('image/','font/','audio/','video/')) and 'svg' not in resource.content_type
            entry["local_path"]=f"assets/{digest if reusable else rid}{ext}"
            save_once(entry['local_path'])
            resource_map[resource.url]=entry["local_path"]
        else:
            report["issues"].append({"code":"resource_failed","page_id":page_id,"mode":mode,"resource_url":resource.url,"message":f"Recurso não obtido ({resource.error or resource.status_code}): {resource.url}"})
        # Keep each version/context represented; originals may share a hash.
        report["resources"].append(entry)
    for sid,documents,screenshot,action,styles in observations:
        saved=[]
        for index,doc in enumerate(documents):
            # IDs are metadata. Paths always use generated identifiers.
            name=f"d{index+1:04d}.html"
            item={"id":doc.document_id,"parent_id":doc.parent_id,"url":doc.url,"base_url":doc.base_url,"source_kind":doc.source_kind,"captured_at":doc.captured_at or _now(),"timestamp_kind":"browser_snapshot" if doc.captured_at else "persisted",
                  "original_path":f"originals/documents/{page_id}/{mode}/{sid}/{name}",
                  "rendered_path":f"rendered/{page_id}/{mode}/{sid}/{name}",
                  "offline_path":f"pages/{page_id}/{mode}/{sid}/{name}"}
            store.write(item["original_path"],doc.raw_body)
            store.write(item["rendered_path"],doc.rendered_html)
            if doc.visual_html is not None:
                item["visual_path"]=f"visual/{page_id}/{mode}/{sid}/{name}"
                store.write(item["visual_path"],doc.visual_html)
                report["transformations"].append({"action":"visual_serialization","artifact":item["visual_path"],"source":item["rendered_path"],"reason":"Shadow aberto, CSSOM, canvas, valores de formulário e pseudoestados serializados em cópia visual; DOM de referência intacto."})
            saved.append(item)
        source_path=f"screenshots/{page_id}/{mode}/{sid}-source.png"
        if screenshot: store.write(source_path,screenshot)
        else: report["issues"].append({"code":"screenshot_missing","page_id":page_id,"mode":mode,"state_id":sid,"message":"Sem screenshot de referência."})
        mode_data["states"].append({"id":sid,"status":state_status.get(sid,"captured"),"action":action,"documents":saved,"screenshot_path":source_path if screenshot else None,"styles":list(styles)})
        if sid=="initial": mode_data["documents"]=saved
    for issue in snapshot.issues:
        report["issues"].append(dict(issue,page_id=page_id,mode=mode) if isinstance(issue,dict) else {"code":str(issue),"message":str(issue),"page_id":page_id,"mode":mode})
    for index,checkpoint in enumerate(getattr(snapshot,"checkpoints",())):
        path=f"checkpoints/{page_id}/{mode}/c{index:04d}.html"
        store.write(path,checkpoint["html"])
        row=dict({k:v for k,v in checkpoint.items() if k not in ('html','screenshot')},path=path,page_id=page_id,mode=mode)
        if checkpoint.get('screenshot'):
            row['screenshot_path']=f'checkpoints/{page_id}/{mode}/c{index:04d}.png';store.write(row['screenshot_path'],checkpoint['screenshot'])
        report.setdefault("checkpoints",[]).append(row)
    if report['options'].get('motion_mode','auto') != 'off' and (getattr(snapshot,'motion',()) or getattr(snapshot,'motion_frames',())):
        from .motion import persist_motion
        mode_data['motion']=persist_motion(store,report,snapshot,page_id,mode)
    if getattr(snapshot,'component_evidence',None) is not None:
        from .component_evidence import persist_component_evidence
        persist_component_evidence(store,report,snapshot.component_evidence,page_id,mode,motion_frames=mode_data.get('motion',{}).get('frames',()))
    return mode_data

def _resource_paths(report,page_id,mode,state_id):
    mapping={}
    for resource in report["resources"]:
        if resource["local_path"] and any(u["page_id"]==page_id and u["mode"]==mode and u["state_id"]==state_id for u in resource["used_by"]):
            for url in (resource["url"],resource["final_url"],*resource.get("aliases",[])):
                mapping[url]=resource["local_path"]
    return mapping

@contextmanager
def _parallel_html(store,report):
    """Compute derivatives in processes; integrate all bytes/diagnostics in order later."""
    import os, tempfile
    from concurrent.futures import ProcessPoolExecutor
    from .offline import rewrite_html_worker
    degree=report.get('options',{}).get('parallelism',1)
    documents=sum(len(state.get('documents') or []) for page in report['pages'] for data in page['modes'].values() for state in data['states'])
    if degree<=1 or documents<4:
        yield {}
        return
    workers=min(degree,max(1,(os.cpu_count() or 1)-1))
    if workers<=1:
        yield {}
        return
    jobs=[]
    for page in report['pages']:
        for mode,data in page['modes'].items():
            resources=_resource_paths(report,page['id'],mode,'initial')
            pages={p['final_url'].split('#')[0]:p['modes'].get(mode,next(iter(p['modes'].values())))['documents'][0]['offline_path'] for p in report['pages'] if p['modes']}
            for state in data['states']:
                if not state.get('documents'):continue
                css_bases={alias:r['final_url'] for r in report['resources'] if any(u['page_id']==page['id'] and u['mode']==mode and u['state_id'] in ('initial',state['id']) for u in r['used_by']) for alias in (r['url'],*r.get('aliases',[]))}
                mapping={**resources,**_resource_paths(report,page['id'],mode,state['id'])}
                for doc in state['documents']:
                    frames={d['id']:d['offline_path'] for d in state['documents'] if d['parent_id']==doc['id']}
                    rendered=store.staging/doc.get('visual_path',doc['rendered_path'])
                    jobs.append((rendered,doc['base_url'],doc['offline_path'],mapping,frames,pages,css_bases))
                    if page is report['pages'][0] and mode==next(iter(page['modes'])) and state['id']=='initial' and doc is state['documents'][0]:
                        jobs.append((rendered,doc['base_url'],'index.html',mapping,frames,pages,css_bases))
    with tempfile.TemporaryDirectory(prefix='rewrite-',dir=store.cache) as temporary:
        prepared={}
        try:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for start in range(0,len(jobs),workers):
                    batch=jobs[start:start+workers]
                    inputs=[(job[0].read_text(encoding='utf-8'),*job[1:]) for job in batch]
                    values=list(pool.map(rewrite_html_worker,inputs))
                    for index,(job,value) in enumerate(zip(batch,values),start):
                        html,issues,transformations=value
                        path=Path(temporary)/(str(index)+'.html')
                        path.write_text(html,encoding='utf-8')
                        prepared[job[2]]=(path,issues,transformations)
            report['performance']['counters']['rewrite_workers']=workers
        except Exception:
            # A failed pool must retain sequential error/publication semantics too.
            counters=report['performance']['counters']
            counters['rewrite_process_fallbacks']=counters.get('rewrite_process_fallbacks',0)+1
            yield {}
            return
        yield prepared


def _transform(store,report,log=lambda _:None):
    log('Preparando arquivos offline e reescrevendo dependências.')
    from .offline import rewrite_html, rewrite_css, relative
    from .analysis import analyze
    with _parallel_html(store,report) as prepared:
        def rewrite(rendered,base,current,resources,frames,pages,css_bases):
            if current not in prepared:
                return rewrite_html(rendered,base,current,resources,frames=frames,pages=pages,
                                    issues=report['issues'],transformations=report['transformations'],css_bases=css_bases)
            path,issues,transformations=prepared[current]
            html=path.read_text(encoding='utf-8')
            for issue in issues:
                if issue.get('code')=='resource_missing' and any(row.get('resource_url')==issue.get('resource_url') for row in report['issues']):continue
                report['issues'].append(issue)
            report['transformations'].extend(transformations)
            return html
        for page in report["pages"]:
            for mode,data in page["modes"].items():
                resources=_resource_paths(report,page["id"],mode,"initial")
                pages={p["final_url"].split("#")[0]:p["modes"].get(mode,next(iter(p["modes"].values())))["documents"][0]["offline_path"] for p in report["pages"] if p["modes"]}
                for state in data["states"]:
                    if not state.get("documents"): continue
                    css_bases={alias:r["final_url"] for r in report["resources"] if any(u["page_id"]==page["id"] and u["mode"]==mode and u["state_id"] in ("initial",state["id"]) for u in r["used_by"]) for alias in (r["url"],*r.get("aliases",[]))}
                    state_resources=dict(resources)
                    state_resources.update(_resource_paths(report,page["id"],mode,state["id"]))
                    for doc in state["documents"]:
                        frames={d["id"]:d["offline_path"] for d in state["documents"] if d["parent_id"]==doc["id"]}
                        rendered=(store.staging/doc.get("visual_path",doc["rendered_path"])).read_text(encoding="utf-8")
                        transformed=rewrite(rendered,doc["base_url"],doc["offline_path"],state_resources,frames,pages,css_bases)
                        if data.get('motion'):
                            from .motion import attach_runtime
                            transformed=attach_runtime(transformed,data['motion'],doc['id'],state['id'])
                            report['transformations'].append({'action':'authored_motion_runtime','artifact':doc['offline_path'],'reason':'Somente dados normalizados e runtime local; transições retêm o estado final sem handlers originais.'})
                        store.write(doc["offline_path"],transformed)
                        if page is report["pages"][0] and mode==next(iter(page["modes"])) and state["id"]=="initial" and doc is state["documents"][0]:
                            root_html=rewrite(rendered,doc["base_url"],"index.html",state_resources,frames,pages,css_bases)
                            if data.get('motion'):
                                from .motion import attach_runtime
                                root_html=attach_runtime(root_html,data['motion'],doc['id'])
                            store.write('index.html',root_html)
                for entry in report["resources"]:
                    if not entry["local_path"] or "css" not in entry["content_type"] or not any(u["page_id"]==page["id"] and u["mode"]==mode for u in entry["used_by"]): continue
                    raw=(store.staging/entry["original_path"]).read_text(encoding="utf-8",errors="replace")
                    css_resources=dict(resources)
                    state_id=entry["used_by"][0]["state_id"]
                    css_resources.update(_resource_paths(report,page["id"],mode,state_id))
                    def resolve(url):
                        from urllib.parse import urldefrag
                        base,fragment=urldefrag(url)
                        if base in css_resources: return relative(css_resources[base],entry["local_path"])+("#"+fragment if fragment else "")
                        if urlsplit(url).scheme in ("http","https"):
                            report["issues"].append({"code":"css_dependency_missing","resource_url":url,"message":"Dependência CSS não obtida."})
                        return url
                    store.write(entry["local_path"],rewrite_css(raw,entry["final_url"],resolve,report["issues"]))
                    report["transformations"].append({"artifact":entry["local_path"],"source":entry["original_path"],"action":"css_urls","reason":"URLs relativas à folha original apontam aos recursos locais."})
        log('Analisando estilos observados e tokens inferidos.')
        with _measure(report, "analysis"):
            analyze(store.staging,report)

def url_origin(url):
    parsed=urlsplit(url)
    return parsed.scheme.lower(),(parsed.hostname or "").lower(),parsed.port or (443 if parsed.scheme.lower()=="https" else 80)

def canonical_url(url):
    from urllib.parse import urlunsplit,urljoin
    parsed=urlsplit(url)
    if parsed.scheme.lower() not in ("http","https") or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError("URL de página inválida.")
    scheme=parsed.scheme.lower();host=parsed.hostname.lower()
    if ":" in host:host="["+host+"]"
    port=parsed.port
    authority=host+(":"+str(port) if port and port!=(443 if scheme=="https" else 80) else "")
    path=urljoin(scheme+"://"+authority+"/",parsed.path or "/")
    return urlunsplit((scheme,authority,urlsplit(path).path,parsed.query,""))

def _acquire(options,adapter,clock,deadline,store,report,log=lambda _:None,contexts=None):
    from collections import deque
    from urllib.parse import urljoin,unquote
    from bs4 import BeautifulSoup
    queue=deque([(u,0) for u in contexts] if contexts else [(options.url,0)]);known={canonical_url(u) for u,_ in queue};visited=set();origin=None;admitted=0
    modes=("desktop","mobile") if options.mode=="both" else (options.mode,)
    prefetched={}
    def stop(reason,pending):
        if report["stop_reason"] is None:report["stop_reason"]=reason
        report["pending"].extend(pending)
    if clock()<deadline and options.parallelism>1 and len(modes)>1 and callable(getattr(adapter,'capture_many',None)):
        requested=queue[0][0]
        jobs=[(requested,mode) for mode in modes if not contexts or mode in contexts.get(canonical_url(requested),())]
        if jobs:
            prefetched.update(zip(jobs,adapter.capture_many(jobs,max(0,deadline-clock()))))
    while queue:
        if clock()>=deadline and not any((queue[0][0],mode) in prefetched for mode in modes):
            stop("time_limit",[{"url":u,"reason":"time_limit"} for u,_ in queue]);break
        if admitted>=options.max_pages:
            stop("page_limit",[{"url":u,"reason":"page_limit"} for u,_ in queue]);break
        if origin and options.parallelism>1 and callable(getattr(adapter,'capture_many',None)) and not prefetched:
            batch=[]
            for candidate,_ in queue:
                identity=canonical_url(candidate)
                if identity in visited:continue
                batch.append(candidate)
                if len(batch)>=options.max_pages-admitted:break
            jobs=[(candidate,mode) for candidate in batch for mode in modes
                  if not contexts or mode in contexts.get(canonical_url(candidate),())]
            if jobs:
                if callable(getattr(adapter,'set_allowed_origin',None)):adapter.set_allowed_origin(origin)
                results=adapter.capture_many(jobs,max(0,deadline-clock()))
                prefetched.update(zip(jobs,results))
        requested,depth=queue.popleft();identity=canonical_url(requested)
        if identity in visited:
            for mode in modes:prefetched.pop((requested,mode),None)
            continue
        fetched=[prefetched.get((requested,mode)) for mode in modes]
        if any(isinstance(snapshot,PageSnapshot) and canonical_url(snapshot.final_url) in visited
               and canonical_url(snapshot.final_url)!=identity for snapshot in fetched):
            for mode in modes:prefetched.pop((requested,mode),None)
            visited.add(identity)
            continue
        visited.add(identity);admitted+=1
        page_id=f"p{admitted:04d}"
        page={"id":page_id,"requested_url":requested,"final_url":None,"depth":depth,"modes":{}}
        report["pages"].append(page)
        links=[];anchor_ids=set()
        for mode in modes:
            if contexts and mode not in contexts.get(identity,()):continue
            if clock()>=deadline and (requested,mode) not in prefetched:
                stop("time_limit",[{"url":requested,"mode":mode,"reason":"time_limit"}]);break
            try:
                if origin and callable(getattr(adapter,"set_allowed_origin",None)):adapter.set_allowed_origin(origin)
                log(f'Capturando página {admitted}/{options.max_pages} · {mode} · {requested} · saldo {max(0,deadline-clock()):.0f}s')
                counters = report["performance"]["counters"]
                counters["page_mode_attempts"] = counters.get("page_mode_attempts", 0) + 1
                if (requested,mode) in prefetched:
                    snapshot=prefetched.pop((requested,mode))
                    if isinstance(snapshot,BaseException):raise snapshot
                else:snapshot=adapter.capture(requested,mode,max(0,deadline-clock()))
                final_origin=url_origin(snapshot.final_url)
                if origin and final_origin!=origin:
                    report["issues"].append({"code":"redirect_outside_scope","url":snapshot.final_url,"message":"Redirecionamento de página fora da origem inicial recusado."})
                    continue
                if origin is None:
                    origin=final_origin;report["final_url"]=snapshot.final_url
                if snapshot.useful and snapshot.documents:
                    page["final_url"]=page["final_url"] or snapshot.final_url
                    visited.add(canonical_url(snapshot.final_url))
                    log(f"Gravando originais e evidências · {page_id} · {mode} · {len(snapshot.resources)} recursos")
                    with _measure(report, "persistence"):
                        page["modes"][mode]=_persist_snapshot(store,report,snapshot,page_id,mode)
                    links.extend(snapshot.links)
                    anchor_ids.update(el["id"] for el in BeautifulSoup(snapshot.documents[0].rendered_html,"html.parser").find_all(id=True))
                else:
                    report["issues"].append({"code":"no_content","message":"Nenhum conteúdo útil da origem.","page_id":page_id,"mode":mode,"details":list(snapshot.issues)})
                if clock()>=deadline or any((i.get("code") if isinstance(i,dict) else i)=="time_limit" for i in snapshot.issues):
                    stop("time_limit",[{"reason":"time_limit","url":requested,"mode":m} for m in modes if m not in page["modes"]] or [{"reason":"time_limit","url":requested}])
                    if not any((requested,m) in prefetched for m in modes):break
            except Exception as error:
                log(f"Falha na página · {mode}: {error}")
                report["issues"].append({"code":"page_failed","message":str(error),"page_id":page_id,"mode":mode})
        if report["stop_reason"]=="time_limit" and not prefetched:
            report["pending"].extend({"url":u,"reason":"time_limit"} for u,_ in queue);break
        if options.include_internal and not contexts and page["modes"]:
            for link in links:
                absolute=urljoin(page["final_url"],link)
                try:
                    if url_origin(absolute)!=origin:continue
                    candidate=canonical_url(absolute)
                except ValueError:continue
                fragment=urlsplit(absolute).fragment
                if fragment:
                    if candidate==canonical_url(page["final_url"]) and unquote(fragment) in anchor_ids:continue
                    report["issues"].append({"code":"hash_route_unsupported","message":"Fragmento sem âncora não explorado como página/estado; destino preservado.","url":absolute})
                    report["pending"].append({"url":absolute,"reason":"hash_route_unsupported"});continue
                if candidate in known or candidate in visited:continue
                known.add(candidate)
                if depth>=options.max_depth:
                    report["pending"].append({"url":candidate,"reason":"depth_limit"});continue
                queue.append((candidate,depth+1))
        # A depth limitation does not prevent other already admitted sibling candidates.
    if report["stop_reason"] is None:
        for pending in report["pending"]:
            if pending.get("reason") in ("depth_limit","state_limit"):
                report["stop_reason"]=pending["reason"];break
    if report["stop_reason"]=="time_limit":log("Limite de tempo atingido; preservando o conteúdo já obtido.")
    if any(page["modes"] for page in report["pages"]):
        with _measure(report, "offline_transform_inclusive"):
            _transform(store,report,log)

def capture_reasons(report):
    reasons=[i.get("message",i.get("code","")) for i in report.get("issues",[])]
    labels={"time_limit":"Tempo total atingido.","page_limit":"Limite de páginas atingido.","depth_limit":"Profundidade de links atingida.","state_limit":"Limite de estados atingido.","hash_route_unsupported":"Rota por fragmento não capturada; destino preservado."}
    reasons.extend(labels.get(p.get("reason"),p.get("reason","")) for p in report.get("pending",[]))
    validation=report.get("validation",{})
    if validation.get("status")!="passed":
        details=[]
        for key,label in (("visual_differences","diferenças visuais"),("blocked_requests","solicitações externas bloqueadas"),("missing_files","arquivos locais ausentes"),("errors","erros")):
            if validation.get(key):details.append(f"{len(validation[key])} {label}")
        if validation.get("reason"):details.append(validation["reason"])
        reasons.append("Verificação offline: "+validation.get("status","not_run")+(" — "+", ".join(details) if details else ""))
    return list(dict.fromkeys(reason for reason in reasons if reason))

def capture_site(options: CaptureOptions, *, sites_dir: Path, adapter: CaptureAdapter,
                 clock: Callable[[], float] = monotonic,
                 log_callback: Callable[[str], None] | None = None,
                 validator: CaptureValidator | None = None,
                 capture_id: str | None = None,contexts=None,provenance=None,cache_dir=None) -> CaptureResult:
    """Capture through collaborators; originals are persisted before transformations."""
    from dataclasses import asdict
    from .artifact_store import ArtifactStore, atomic_json, site_name
    if not isinstance(options,CaptureOptions): raise ValueError("Use CaptureOptions.")
    if contexts:
        allowed=('desktop','mobile') if options.mode=='both' else (options.mode,)
        if len(contexts)>options.max_pages or any(canonical_url(u)!=u or url_origin(u)!=url_origin(options.url) or not modes or any(m not in allowed for m in modes) for u,modes in contexts.items()):raise ValueError('Escopo complementar inválido.')
    log=log_callback or (lambda _:None)
    log(f'Iniciando captura · {options.mode} · limite compartilhado de {options.timeout_seconds:g}s · até {options.max_states} estados extras por página e modo')
    deadline=clock()+options.timeout_seconds
    with ArtifactStore(sites_dir,capture_id=capture_id,cache_dir=cache_dir) as store:
        report={"schema_version":1,"capture_id":store.capture_id,"requested_url":options.url,"final_url":None,"created_at":_now(),"options":asdict(options),
                "status":"processing","stop_reason":None,"acceptance":{"status":"pending","owner":"user"},"pages":[],"resources":[],"issues":[],"transformations":[],"pending":[],"validation":{"status":"not_run","reason":"Validador não fornecido." if validator is None else "Aguardando validação."}}
        report["performance"] = {"stages_seconds": {}, "counters": {}, "note": "Etapas inclusive contêm as subetapas; não somar como tempos independentes."}
        from .diagnostics import IssueLog
        report['issues']=IssueLog(report['issues'])
        if provenance:report['provenance']=provenance;report['source_capture_id']=provenance['source_capture_id'];report['operation']=provenance['operation']
        try:
            with _measure(report, "acquisition_inclusive"):
                _acquire(options,adapter,clock,deadline,store,report,log,contexts)
            measured=getattr(adapter,'performance',{})
            if isinstance(measured,dict):
                report['performance']['counters'].update(measured.get('counters',{}))
            if any(p["modes"] for p in report["pages"]) and validator is not None and clock()<deadline:
                atomic_json(store.staging/"capture-report.json",report)
                log("Validando a referência offline com rede externa bloqueada.")
                with _measure(report, "offline_validation"):
                    report["validation"]=validator.validate(store.staging,deadline-clock())
                # Validation can enrich derived evidence; descriptor stays bound to its bytes.
                import json
                validated=json.loads((store.staging/'capture-report.json').read_text(encoding='utf-8'))
                descriptor=validated.get('extensions',{}).get('component_evidence')
                if descriptor:
                    import hashlib
                    report['extensions']['component_evidence']['sha256']=hashlib.sha256((store.staging/descriptor['path']).read_bytes()).hexdigest()
                # Validator updates manifests, not the static report file it read.
                import json
                for page_info in report['pages']:
                    for data in page_info['modes'].values():
                        if data.get('motion'):
                            motion=data['motion']
                            verified=json.loads((store.staging/motion['manifest_path']).read_text(encoding='utf-8'))
                            motion.update(verified)
                            if any(row['status'] in ('replay_candidate','unverified','failed') for row in motion['observations']):
                                report['pending'].append({'page_id':page_info['id'],'reason':'motion_replay_unverified'})
                log("Verificação offline: "+report["validation"]["status"])
                if clock()>=deadline or report["validation"].get("reason")=="time_limit":
                    report["stop_reason"]=report["stop_reason"] or "time_limit"
                    report["pending"].append({"reason":"time_limit","work":"validation"})
            if validator is not None and clock()>=deadline and report["validation"]["status"]=="not_run":
                report["validation"]["reason"]="time_limit"
            useful=any(p["modes"] for p in report["pages"])
            report["status"]="error" if not useful else "partial" if report["stop_reason"] or report["pending"] or report["issues"] or report["validation"].get("status")!="passed" else "complete"
        except Exception as error:
            report["issues"].append({"code":"capture_error","message":str(error)})
            report["status"]="partial" if report["pages"] and (store.staging/"index.html").exists() else "error"
            report["stop_reason"]="error"
        log("Resultado da captura: "+report["status"])
        measured = getattr(adapter, "performance", {})
        if isinstance(measured, dict):
            for section in ("stages_seconds", "counters"):
                report["performance"][section].update(measured.get(section, {}))
        report["reasons"]=capture_reasons(report)
        report["finished_at"]=_now()
        report['execution_status']='error' if report['status']=='error' else 'complete'
        report['quality']={'static':report['validation'].get('status','not_run'),'temporal':report['validation'].get('temporal',{}).get('status','not_run'),'regional':{'passed':sum(r.get('status')=='passed' for c in report['validation'].get('contexts',[]) for r in c.get('regions',[])),'pending':sum(r.get('status')!='passed' for c in report['validation'].get('contexts',[]) for r in c.get('regions',[]))},'human_acceptance':'pending'}
        report['performance']['execution_seconds']=round(max(0,clock()-(deadline-options.timeout_seconds)),6)
        all_states=[s for p in report['pages'] for m in p['modes'].values() for s in m.get('states',[])]
        report['performance']['coverage']={key:sum(s.get('status')==key for s in all_states) for key in ('captured','failed','pending','ignored')}
        report['performance']['stage_semantics']={'acquisition_inclusive':'inclusive; includes browser stages, transformation and persistence','execution_seconds':'wall time; exclusive of web admission queue','browser_start':'nested in acquisition','readiness':'nested in acquisition','scroll':'nested in acquisition','offline_validation':'sequential after acquisition'}
        report["summary"]={"pages":len(report["pages"]),"resources_saved":sum(r["status"]=="saved" for r in report["resources"]),"issues":len(report["issues"]),"acceptance":"pending"}
        if report["status"]=="error":
            return CaptureResult(store.capture_id,"error",None,store.diagnostic(report))
        atomic_json(store.staging/"capture.json",{"url":options.url,"mode":options.mode,"device_name":options.device_name,"saved_at":report["finished_at"],"capture_id":store.capture_id,"quality":report["status"]})
        try:
            log("Publicando os arquivos preservados na pasta sites.")
            destination=store.publish(site_name(options.url,options.mode),report)
        except Exception as error:
            report["status"]="error"; report["stop_reason"]="error"
            report["issues"].append({"code":"publication_failed","message":str(error)})
            report["reasons"]=capture_reasons(report)
            report["summary"]["issues"]=len(report["issues"])
            return CaptureResult(store.capture_id,"error",None,store.diagnostic(report))
        log(f"Salvo em: {destination}")
        return CaptureResult(store.capture_id,report["status"],destination,destination/"capture-report.json")
