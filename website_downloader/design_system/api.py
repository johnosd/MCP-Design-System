"""Public planning stubs for feature 002; no generation is implemented yet."""
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import Callable, Protocol


@dataclass(frozen=True)
class GenerationOptions:
    source_dir: Path
    site_url: str | None = None
    timeout_seconds: float = 300
    max_contexts: int = 80
    max_components: int = 200
    max_tokens: int = 10000
    max_output_bytes: int = 512 * 1024 * 1024
    max_input_file_bytes: int = 64 * 1024 * 1024
    max_scan_files: int = 20000
    max_elements: int = 2000

    def __post_init__(self):
        import math
        object.__setattr__(self, "source_dir", Path(self.source_dir))
        for name in ("timeout_seconds", "max_contexts", "max_components", "max_tokens",
                     "max_output_bytes", "max_input_file_bytes", "max_scan_files", "max_elements"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError("Limite inválido: " + name)
            if name != "timeout_seconds" and not isinstance(value, int):
                raise ValueError("O limite deve ser inteiro: " + name)
        if self.site_url is not None:
            site_identity(self.site_url)


@dataclass(frozen=True)
class SourceCapture:
    root: Path
    source_id: str
    site_key: str
    origin_url: str | None
    kind: str
    contexts: tuple[dict, ...]
    issues: tuple[dict, ...] = ()


class LocalInspector(Protocol):
    def inspect(self, source: SourceCapture, options: GenerationOptions,
                remaining_seconds: float) -> dict:
        """Return contexts with local measurements/samples; never original observations."""
        ...


class PackageValidator(Protocol):
    def validate(self, package_dir: Path, report: dict, remaining_seconds: float) -> dict:
        """Inspect only generated local copies and distinguish partial from passed."""
        ...


@dataclass(frozen=True)
class GenerationResult:
    status: str
    site_key: str
    output_dir: Path | None
    report_path: Path


def site_identity(url: str) -> str:
    import ipaddress, re
    from urllib.parse import urlsplit
    if not isinstance(url, str) or any(c.isspace() for c in url):
        raise ValueError("URL do site inválida.")
    p = urlsplit(url)
    if p.scheme.lower() not in ("http", "https") or not p.hostname or p.username is not None or p.password is not None:
        raise ValueError("Informe uma URL HTTP/HTTPS sem credenciais.")
    host = p.hostname.rstrip(".").lower()
    if host.startswith("www."): host = host[4:]
    try:
        address = ipaddress.ip_address(host)
        host = "[" + address.compressed + "]" if address.version == 6 else str(address)
    except ValueError:
        host = host.encode("idna").decode("ascii")
        if len(host)>253 or not all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in host.split(".")):
            raise ValueError("Hostname inválido.")
        if host.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}:
            raise ValueError("Nome reservado no Windows.")
    port = p.port
    return host + (":" + str(port) if port and port != (443 if p.scheme.lower()=="https" else 80) else "")


def site_directory(site_key: str) -> str:
    import re
    # '~' cannot occur in a validated DNS hostname; this encoding is collision-free.
    if re.fullmatch(r"[a-z0-9.-]+", site_key):
        value = site_key
    else:
        value = "~" + site_key.encode("utf-8").hex()
    if len(value)>240 or site_key not in (site_identity("https://"+site_key),site_identity("http://"+site_key)):
        # Default port 443 is never present in a canonical key.
        raise ValueError("Identidade de site inválida ou longa demais.")
    return value



def generate_design_system(options: GenerationOptions, *, output_root: Path,
                           cache_dir: Path, inspector: LocalInspector | None = None,
                           validator: PackageValidator | None = None,
                           publisher=None, clock: Callable[[], float] = monotonic,
                           log_callback: Callable[[str], None] | None = None,
                           generation_id: str | None = None) -> GenerationResult:
    from dataclasses import asdict
    from datetime import datetime, timezone
    import shutil, tempfile, uuid
    from .source import load_source, safe_path
    from .publication import DesignSystemPublisher, SiteBusyError
    from .assets import AssetBundle
    from .inspect import BrowserInspector
    from .extract import extract,limit_values
    from .render import exports, examples, catalog, catalog_theme
    from .token_set import build_token_set, identity_for
    from .catalog_model import build_model, refresh
    from ..artifact_store import atomic_json

    if not isinstance(options, GenerationOptions): raise ValueError("Use GenerationOptions.")
    output_root,cache_dir=Path(output_root).absolute(),Path(cache_dir).absolute()
    source_root=options.source_dir.absolute()
    for root in (output_root,cache_dir):
        safe_path(root,".")
        if root==source_root or root.is_relative_to(source_root) or source_root.is_relative_to(root):
            raise ValueError("Fonte, saída e cache devem ser separados.")
    deadline=clock()+options.timeout_seconds
    def check():
        if clock()>=deadline:raise TimeoutError("time_limit")
    log=log_callback or (lambda _:None)
    now=lambda:datetime.now(timezone.utc).isoformat()
    generation_id=generation_id or str(uuid.uuid4())
    if str(uuid.UUID(generation_id))!=generation_id:raise ValueError("ID de geração inválido.")
    # Identity is validated before touching the destination; bad input never redirects overwrite.
    source=load_source(options,check)
    cache_dir.mkdir(parents=True,exist_ok=True)
    report={"schema_version":1,"generation_id":generation_id,"generator_version":"002.1",
            "site_key":source.site_key,"site_id":site_directory(source.site_key),
            "source":{"source_id":source.source_id,"kind":source.kind,"origin_url":source.origin_url},
            "config":{k:v for k,v in asdict(options).items() if k not in ("source_dir","site_url")},
            "status":"processing","execution_status":"processing","created_at":now(),
            "evidence":[],"components":[],"contexts":[],"issues":list(source.issues),
            "exclusions":[],"transformations":[],"limits":{"effective":{},"reached":[],"pending":[]},
            "validation":{"status":"not_run","reason":"Aguardando verificação local."},
            "acceptance":{"status":"pending","owner":"user"}}
    report["limits"]["effective"]=dict(report["config"])
    publisher=publisher or DesignSystemPublisher(output_root,cache_dir,max_output_bytes=options.max_output_bytes)
    log("Preparando design system · "+source.site_key+" · limite "+str(options.timeout_seconds)+"s")
    try:
        with publisher.transaction(source.site_key) as tx:
            with tempfile.TemporaryDirectory(prefix="generation-",dir=cache_dir) as temporary:
                package=Path(temporary).resolve()
                if package.parent!=cache_dir.resolve():raise ValueError("Staging fora da raiz.")
                bundle=AssetBundle(source,package,options,report["issues"],check)
                inspector=inspector or BrowserInspector(bundle,log)
                log("Inspecionando documentos e estilos locais.")
                inspection=inspector.inspect(source,options,max(0,deadline-clock()))
                report["issues"].extend(inspection.get("issues",[]))
                if clock()>=deadline:report["issues"].append({"code":"time_limit","message":"Prazo atingido; finalizando evidências já obtidas."})
                prepared=[]
                for ctx in inspection.get("contexts",[]):
                    try:bundle.asset(ctx["html_path"],ctx)
                    except (OSError,ValueError) as error:
                        report["issues"].append({"code":"context_unavailable","message":str(error)})
                        continue
                    prepared.append(ctx)
                inspection["contexts"]=prepared
                log("Extraindo tokens e suas evidências.")
                tokens=limit_values(extract(source,inspection,options,report,bundle),options.max_tokens,report)
                identity,measured=identity_for(inspection.get("contexts",[]),tokens,catalog_theme(inspection,tokens,report))
                ui_evidence=[c["ui"]["evidence_id"] for c in inspection.get("contexts",[]) if (c.get("ui") or {}).get("evidence_id") and c["context_id"] in identity["content_contexts"]]
                lean,inventory=build_token_set(identity,tokens,ui_evidence,measured)
                exports(package,lean,inventory)
                log("Organizando exemplos HTML/CSS e estados.")
                examples(source,inspection,package,options,report,bundle)
                from .motion import compile_motion_examples
                compile_motion_examples(source,inspection,package,options,report,bundle)
                report["contexts"]=[{k:v for k,v in c.items() if k not in ("observed","observations","samples","ui")} for c in inspection.get("contexts",[])]
                if getattr(source,'component_evidence',None):
                    report['component_structure']=[{'instance_id':instance['id'],'family_id':instance.get('family_id'),'kind':instance.get('kind'),
                        'observations':[{k:o[k] for k in ('context_id','association','structure','state','dependencies','variant_id') if k in o} for o in instance.get('observations',[])]}
                        for instance in source.component_evidence['instances']]
                if not tokens and not report["components"]:raise ValueError("Nenhum fundamento ou exemplo útil encontrado.")
                report["status"]="partial" if report["issues"] else "complete"
                model=build_model(source,inspection,tokens,lean,inventory,identity,measured,report,package)
                from .fidelity import verify
                from .catalog import used_families
                from .render import catalog_fonts
                verify(model,package,catalog_fonts(package,used_families(model)),max(0,min(60,deadline-clock())))
                left=deadline-clock()
                if left>0:
                    from .quality import check,SEVERE
                    from .catalog import write_catalog
                    log("Verificando o próprio catálogo em 1440 e 390 px.")
                    fonts=catalog_fonts(package,used_families(model))
                    # With less than a fifth of the time left a single pass is enough; the rest stays as pending items.
                    quality=check(model,package,fonts,min(60,left),passes=1 if left<.2*options.timeout_seconds else 2,write=lambda current:write_catalog(package,current,fonts,report))
                    report["quality"]={key:quality[key] for key in ("passes","fixed","pending","viewports")}
                    report["issues"].extend({"code":"quality_"+p["code"],"message":p["message"],"item_id":p.get("item_id")} for p in quality["pending"] if p["code"] in SEVERE)
                catalog(package,source,model,report)
                if validator is None:
                    from .validation import LocalPackageValidator
                    validator=LocalPackageValidator(log)
                if clock()<deadline:
                    log("Verificando catálogo e exemplos sem rede externa.")
                    report["validation"]=validator.validate(package,report,deadline-clock())
                else:report["validation"]={"status":"not_run","reason":"time_limit"}
                if report.get('motion_examples') and all(e.get('validation',{}).get('status')=='passed' for e in report['motion_examples']):
                    report['issues']=[i for i in report['issues'] if i.get('code')!='motion_review_pending']
                if report["validation"]["status"]!="passed":
                    report["issues"].append({"code":"validation_"+report["validation"]["status"],"message":"Verificação local: "+report["validation"]["status"]})
                report["status"]="partial" if report["issues"] else "complete"
                report["execution_status"]="complete";report["finished_at"]=now()
                report['quality_categories']={'static':report['validation'].get('status','not_run'),'temporal':{s:sum(e.get('validation',{}).get('status','not_run')==s for e in report.get('motion_examples',[])) for s in ('passed','partial','unverified','not_run')},'evidence_only':len(report.get('motion_evidence',[])),'human_acceptance':'pending'}
                report["token_summary"]={"total":len({(t["property"],t["value"]) for t in tokens}),"occurrences":len(tokens)}
                report["source"].update(fingerprint=source.reader.fingerprint(),files=sorted(source.reader.files.values(),key=lambda f:f["path"]))
                report["limits"]["reached"]=sorted({i["code"] for i in report["issues"] if "limit" in i["code"]})
                report["transformations"]=[{"action":"inert_local_copy","reason":"Scripts/ações removidos em cópias; recursos locais e estados separados."}]
                refresh(model,report)
                catalog(package,source,model,report)
                previous_layer=output_root/site_directory(source.site_key)/"ds-llm"/"layer.json"
                if previous_layer.is_file():
                    (package/"ds-llm").mkdir(exist_ok=True);shutil.copy2(previous_layer,package/"ds-llm"/"layer.json")
                report["generated_files"]=sorted(p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file())
                report["generated_files"].append("generation-report.json")
                atomic_json(package/"generation-report.json",report)
                log("Substituindo somente o design system derivado deste site.")
                destination=tx.publish(package,generated_files=tuple(report["generated_files"]))
                log("Design system salvo em: "+str(destination))
                return GenerationResult(report["status"],source.site_key,destination,destination/"generation-report.json")
    except SiteBusyError:
        raise
    except Exception as error:
        report["status"]="error";report["execution_status"]="error";report["finished_at"]=now()
        report["issues"].append({"code":"generation_error","message":str(error)})
        diagnostic=cache_dir/"reports"/generation_id/"generation-report.json"
        atomic_json(diagnostic,report)
        log("Falha na geração; resultado anterior preservado: "+str(error))
        return GenerationResult("error",source.site_key,None,diagnostic)

