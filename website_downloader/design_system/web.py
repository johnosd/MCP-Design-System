"""Blueprint exposing only registered sources and manifested, sandboxed output."""
import hashlib,json,mimetypes,re,threading
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from flask import Blueprint,Response,jsonify,request
from .api import GenerationOptions,site_directory
from .source import load_source,safe_path
from .publication import DesignSystemPublisher,SiteBusyError,MANIFEST
from .jobs import GenerationJobs
from ..busy import BusyError, hold
from ..settings import load_settings

def sources(root):
    from ..library import _metadata
    manual_origins=_metadata(root)['items']
    folder=Path(root)/"sites"
    if not folder.exists():return []
    rows=[]
    for directory in sorted(folder.iterdir()):
        if not directory.is_dir():continue
        try:
            safe_path(folder,directory.name)
            if (directory/".publishing").exists():continue
            meta={}
            file=safe_path(directory,"capture.json")
            if file.is_file() and file.stat().st_size<=1024*1024:
                try:meta=json.loads(file.read_text(encoding="utf-8"))
                except (OSError,ValueError):pass
            origin=meta.get('url') or manual_origins.get(directory.name,{}).get('origin_url')
            rows.append({"source_id":hashlib.sha256(directory.name.encode()).hexdigest()[:24],
                "label":directory.name,"kind":"modern" if (directory/"capture-report.json").is_file() else "legacy",
                "capture_id":meta.get("capture_id"),"origin_url":origin,
                "quality":meta.get("quality","unknown"),"needs_identity":not bool(origin)})
        except ValueError:continue
    return rows

def register_design_system(app,root_provider):
    blueprint=Blueprint("design_system",__name__)
    managers={};managers_lock=threading.Lock();read_locks={}
    def root():return Path(root_provider()).absolute()
    def manager():
        key=str(root())
        with managers_lock:
            if key not in managers:managers[key]=GenerationJobs(root())
            return managers[key]
    def publisher():return DesignSystemPublisher(root()/"design-system/original",root()/".cache/design-system")
    @contextmanager
    def reading(site_key):
        # Parallel iframe/resource reads must not compete for the publication mutex.
        # Keep the OS lock for publication/recovery and external process exclusion.
        key=(str(root()),site_key)
        with managers_lock:lock=read_locks.setdefault(key,threading.RLock())
        with lock:
            with publisher().transaction(site_key) as tx:yield tx
    def decode():
        body=request.get_json(silent=True)
        if not isinstance(body,dict) or set(body)-{"source_id","site_url","limits"}:raise ValueError("Corpo de geração inválido.")
        limits=body.get("limits",{})
        if not isinstance(limits,dict):raise ValueError("Limites inválidos.")
        known={k for k in GenerationOptions.__dataclass_fields__ if k not in ("source_dir","site_url")}
        if set(limits)-known:raise ValueError("Limite desconhecido.")
        row=next((r for r in sources(root()) if r["source_id"]==body.get("source_id")),None)
        if row is None:raise FileNotFoundError("Captura não encontrada.")
        options=GenerationOptions(safe_path(root()/"sites",row["label"]),site_url=body.get("site_url") or row.get('origin_url') or None,**{**load_settings(root())["generation"],**limits})
        source=load_source(options)
        return options,source
    def defaults():
        return load_settings(root())["generation"]
    def find_site(sid):
        if not re.fullmatch(r"[a-z0-9.~\-]{1,240}",sid):raise FileNotFoundError("Site desconhecido.")
        target=safe_path(root()/"design-system/original",sid)
        manifest=safe_path(target,MANIFEST,must_exist=True)
        data=json.loads(manifest.read_text(encoding="utf-8"))
        if site_directory(data["site_key"])!=sid:raise ValueError("Identidade divergente.")
        return data,target
    def recover_all():
        pub=publisher()
        journal_folder=pub.cache_dir/"journals"
        for path in journal_folder.glob("*.json"):
            data=json.loads(safe_path(journal_folder,path.name,must_exist=True).read_text())
            if path.stem!=site_directory(data["site_key"]):raise ValueError("Journal inválido.")
            try:pub.recover(data["site_key"])
            except SiteBusyError:continue
    @blueprint.errorhandler(ValueError)
    def invalid(error):
        return jsonify(error=str(error),code="identity_required" if "identity_required" in str(error) else "invalid_input",field="site_url" if "identity_required" in str(error) else None),400
    @blueprint.errorhandler(FileNotFoundError)
    def missing(error):return jsonify(error=str(error)),404
    @blueprint.errorhandler(BusyError)
    @blueprint.errorhandler(SiteBusyError)
    def busy(error):return jsonify(error=str(error),code="site_busy"),409
    @blueprint.get("/design-system-api/sources")
    def list_sources():return jsonify(sources=sources(root()),defaults=defaults())
    @blueprint.post("/design-system-api/resolve")
    def resolve():
        options,source=decode();sid=site_directory(source.site_key)
        return jsonify(source_id=source.source_id,site_key=source.site_key,site_id=sid,
            destination="design-system/original/"+sid,replaces_existing=(root()/"design-system/original"/sid/"design-system.html").exists(),
            replaces_manual=(root()/"design-system/original"/sid/"design-system.html").is_file() and not (root()/"design-system/original"/sid/MANIFEST).is_file(),
            config={k:v for k,v in asdict(options).items() if k not in ("source_dir","site_url")},issues=list(source.issues))
    @blueprint.post("/design-system-api/generations")
    def generate():
        options,source=decode()
        key=hashlib.sha256(options.source_dir.name.encode()).hexdigest()[:24]
        token=hold(root(),['site-'+key,'ds-g-'+site_directory(source.site_key)])
        try:gid=manager().submit(options,source,on_finish=token.release)
        except BaseException:
            token.release();raise
        return jsonify(generation_id=gid,site_key=source.site_key,site_id=site_directory(source.site_key),
            destination="design-system/original/"+site_directory(source.site_key),status="processing",
            config={k:v for k,v in asdict(options).items() if k not in ("source_dir","site_url")},
            status_url="/design-system-api/generations/"+gid,
            events_url="/design-system-api/generations/"+gid+"/events"),202
    @blueprint.get("/design-system-api/generations/<gid>")
    def status(gid):
        result=manager().get(gid)
        if result is None:raise FileNotFoundError("Sessão indisponível; consulte os design systems salvos.")
        return jsonify(result)
    @blueprint.get("/design-system-api/generations/<gid>/events")
    def events(gid):
        if manager().get(gid) is None:raise FileNotFoundError("Geração não encontrada.")
        try:last=max(0,int(request.headers.get("Last-Event-ID","0")))
        except ValueError:last=0
        return Response(manager().events(gid,last),mimetype="text/event-stream",
                        headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})
    @blueprint.get("/design-system-api/sites")
    def sites():
        recover_all();rows=[];folder=root()/"design-system/original"
        for directory in sorted(folder.iterdir()):
            if not directory.is_dir():continue
            try:
                data,target=find_site(directory.name)
                with reading(data["site_key"]):
                    report=json.loads(safe_path(target,"generation-report.json",must_exist=True).read_text(encoding="utf-8"))
                from .refine import layer_info
                rows.append({"llm":layer_info(target,report["generation_id"]),"site_id":directory.name,"site_key":data["site_key"],"quality":report["status"],
                    "generation_id":report["generation_id"],"catalog_url":"/design-system-files/"+directory.name+"/design-system.html",
                    "report_url":"/design-system-api/sites/"+directory.name+"/report"})
            except (ValueError,OSError,KeyError,SiteBusyError):continue
        return jsonify(sites=rows)
    @blueprint.post("/design-system-api/sites/<sid>/llm")
    def llm_toggle(sid):
        from . import refine
        body=request.get_json(silent=True)
        if not isinstance(body,dict) or set(body)!={"kind","enabled"} or not isinstance(body["enabled"],bool) or body["kind"] not in refine.KINDS:raise ValueError("Corpo inválido.")
        data,_=find_site(sid)
        refine.set_enabled(data["site_key"],body["kind"],body["enabled"],output_root=root()/"design-system/original",cache_dir=root()/".cache/design-system")
        return jsonify(ok=True)
    @blueprint.delete("/design-system-api/sites/<sid>/llm")
    def llm_remove(sid):
        from . import refine
        data,_=find_site(sid)
        refine.remove_layer(data["site_key"],output_root=root()/"design-system/original",cache_dir=root()/".cache/design-system")
        return jsonify(ok=True)
    @blueprint.get("/design-system-api/sites/<sid>/report")
    def report(sid):
        recover_all();data,target=find_site(sid)
        with reading(data["site_key"]):
            value=json.loads(safe_path(target,"generation-report.json",must_exist=True).read_text(encoding="utf-8"))
        return jsonify(value)
    @blueprint.get("/design-system-api/reports/<gid>")
    def diagnostic(gid):
        import uuid
        if str(uuid.UUID(gid))!=gid:raise FileNotFoundError("Relatório não encontrado.")
        return jsonify(json.loads(safe_path(root()/".cache/design-system","reports/"+gid+"/generation-report.json",must_exist=True).read_text(encoding="utf-8")))
    @blueprint.get("/design-system-files/<sid>/<path:relative>")
    def artifact(sid,relative):
        recover_all();data,target=find_site(sid)
        with reading(data["site_key"]):
            data=json.loads(safe_path(target,MANIFEST,must_exist=True).read_text(encoding="utf-8"))
            if relative not in data["files"]:raise FileNotFoundError("Artefato não gerado ou inexistente.")
            file=safe_path(target,relative,must_exist=True);body=file.read_bytes()
        response=Response(body,content_type=mimetypes.guess_type(file.name)[0] or "application/octet-stream")
        response.headers["Content-Security-Policy"]="sandbox; default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; frame-src 'self'; form-action 'none'; base-uri 'none'; script-src 'none'"
        if relative=='design-system.html':
            # An ancestor's sandbox flags are inherited by all descendants. Permit
            # descendant script sandboxes while keeping the catalog itself JS-off.
            if hashlib.sha256(body).hexdigest()!=data['files'][relative]:raise FileNotFoundError('Integridade do catálogo inválida.')
            response.headers['Content-Security-Policy']=response.headers['Content-Security-Policy'].replace('sandbox;','sandbox allow-scripts;',1)
        role=data.get('artifact_roles',{}).get(relative)
        if isinstance(role,dict) and role.get('role')=='catalog-v5':
            # Script only when the manifest role, the file hash and the page itself agree on the authored runtime.
            from .catalog import runtime_hash as catalog_hash,is_authored_catalog,catalog_csp
            if relative=='design-system.html' and role.get('runtime_sha256')==catalog_hash() and is_authored_catalog(body):
                response.headers['Content-Security-Policy']=catalog_csp()
            role=None
        if role is not None:
            from .motion import runtime_hash,is_authored_motion,motion_csp
            if (not isinstance(role,dict) or role.get('role')!='motion-example-v2' or role.get('runtime_sha256')!=runtime_hash()
                or hashlib.sha256(body).hexdigest()!=data['files'][relative] or not is_authored_motion(body)):
                raise FileNotFoundError('Integridade do exemplo animado inválida.')
            response.headers['Content-Security-Policy']=motion_csp()
        response.headers["X-Content-Type-Options"]="nosniff"
        if request.args.get("download")=="1":response.headers["Content-Disposition"]="attachment; filename="+file.name
        return response
    app.register_blueprint(blueprint)
    return blueprint
