"""Explicit, derived capture operations. Registry input, immutable source, isolated output."""
import hashlib,json,time,uuid
from dataclasses import dataclass,asdict
from pathlib import Path
from .artifact_store import ArtifactStore,atomic_json,site_name
from .capture import CaptureOptions,CaptureResult,_now,canonical_url,url_origin
from .component_evidence import read_component_evidence
from .design_system.source import safe_path

class MaterialUnavailable(ValueError):pass

@dataclass(frozen=True)
class CaptureSource:
    capture_id:str
    root:Path
    report:dict
    registry:Path

def resolve_capture(capture_id,*,sites_dir):
    try:
        if str(uuid.UUID(capture_id))!=capture_id:raise ValueError('Capture ID inválido.')
    except (ValueError,TypeError,AttributeError):raise ValueError('Capture ID inválido.')
    sites=Path(sites_dir).absolute();safe_path(sites,'.')
    matches=[]
    if sites.exists():
        for directory in sites.iterdir():
            if not directory.is_dir() or directory.is_symlink() or getattr(directory,'is_junction',lambda:False)():continue
            try:
                path=safe_path(directory,'capture-report.json',must_exist=True)
                if path.stat().st_size>64*1024*1024:continue
                report=json.loads(path.read_text(encoding='utf-8'))
                if report.get('capture_id')==capture_id and report.get('status')!='error' and not (directory/'.publishing').exists() and safe_path(directory,'index.html',must_exist=True).is_file():matches.append(CaptureSource(capture_id,directory,report,sites))
            except (ValueError,OSError):continue
    if len(matches)!=1:raise FileNotFoundError('Captura útil registrada não encontrada ou identidade ambígua.')
    return matches[0]

def declared_files(source):
    names={'capture-report.json','index.html'}
    def walk(value):
        if isinstance(value,dict):
            for key,item in value.items():
                if isinstance(item,str) and (key.endswith('_path') or key=='path') and item:
                    # Only artifact fields are relative; remote URLs never become file reads.
                    if '://' not in item:names.add(item)
                else:walk(item)
        elif isinstance(value,list):
            for item in value:walk(item)
    walk({k:source.report.get(k) for k in ('pages','resources','checkpoints','extensions')})
    for name in ('capture.json','analysis/styles.json','analysis/tokens.json'):
        if safe_path(source.root,name).is_file():names.add(name)
    if len(names)>20000:raise ValueError('Limite de arquivos de entrada atingido.')
    return sorted(names)

def fingerprint(source,check=lambda:None):
    records=[]
    for name in declared_files(source):
        check();path=safe_path(source.root,name,must_exist=True)
        if path.stat().st_size>64*1024*1024:raise ValueError('Arquivo de entrada excede 64MiB.')
        with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
        records.append({'path':name,'sha256':digest,'bytes':path.stat().st_size})
    return hashlib.sha256(json.dumps(records,sort_keys=True).encode()).hexdigest(),records

def local_limits(limits):
    if limits is None:limits={}
    if not isinstance(limits,dict) or set(limits)-{'timeout_seconds'}:raise ValueError('Reprocessamento aceita somente timeout_seconds.')
    seconds=limits.get('timeout_seconds',600)
    CaptureOptions('http://localhost/',timeout_seconds=seconds)
    return {'timeout_seconds':seconds}

def require_material(source,operation):
    if operation not in ('transform','analyze','validate'):raise ValueError('Operação deve ser transform, analyze ou validate.')
    states=[s for p in source.report.get('pages',[]) for m in p.get('modes',{}).values() for s in m.get('states',[])]
    material=any(s.get('documents') for s in states)
    if operation=='analyze':material=any(s.get('styles') for s in states) or any('css' in r.get('content_type','') for r in source.report.get('resources',[]))
    if operation=='validate':material=any(s.get('screenshot_path') and s.get('documents') for s in states)
    if not material:raise MaterialUnavailable('Captura sem material útil para '+operation+'. Faça uma nova captura explícita.')

def reprocess_capture(source,operation,*,sites_dir,limits=None,validator=None,log=None,capture_id=None):
    limits=local_limits(limits);require_material(source,operation)
    source=resolve_capture(source.capture_id,sites_dir=source.registry);log=log or (lambda _:None)
    start=time.monotonic();deadline=start+limits['timeout_seconds']
    def check():
        if time.monotonic()>=deadline:raise TimeoutError('time_limit')
    source_hash,files=fingerprint(source,check)
    report=json.loads(json.dumps(source.report));report.update(capture_id=capture_id or str(uuid.uuid4()),source_capture_id=source.capture_id,operation=operation,created_at=_now(),finished_at=None,status='processing',execution_status='processing',acceptance={'status':'pending','owner':'user'})
    report['provenance']={'operation':operation,'source_capture_id':source.capture_id,'source_fingerprint':source_hash,'reused_files':files,'observation':'reused_local_evidence; no new external observation','source_created_at':source.report.get('created_at')}
    report['performance']={'stages_seconds':{},'counters':{'reused_files':len(files),'reused_bytes':sum(r['bytes'] for r in files)},'note':'Wall time excludes admission queue. Local copy, selected phase and optional validation run sequentially.'}
    with ArtifactStore(sites_dir,capture_id=report['capture_id']) as store:
        try:
            log('Copiando somente artefatos declarados e verificados da captura registrada.')
            for row in files:
                check()
                if row['path']=='capture-report.json':continue
                target=store.write_file(row['path'],safe_path(source.root,row['path'],must_exist=True))
                with target.open('rb') as stream:
                    if hashlib.file_digest(stream,'sha256').hexdigest()!=row['sha256']:raise ValueError('Fonte mudou durante a leitura.')
            descriptor=report.get('extensions',{}).get('component_evidence')
            if descriptor:
                evidence=read_component_evidence(store.staging,descriptor);evidence['capture_id']=store.capture_id;evidence['provenance']=report['provenance']|{'reused_files_count':len(files)}
                # The file list is already in the report; avoid duplicating it in the evidence.
                evidence['provenance'].pop('reused_files',None);atomic_json(store.staging/descriptor['path'],evidence)
                descriptor['sha256']=hashlib.sha256((store.staging/descriptor['path']).read_bytes()).hexdigest()
            check();stage=time.monotonic()
            report['validation']={'status':'not_run','reason':'Etapa local '+operation+'; nenhuma observação externa nova.'}
            if operation in ('transform','validate'):
                # Rebuild inert copies from rendered material, never run source handlers.
                from .capture import _transform
                from .motion import build_motion_bundle
                for p in report['pages']:
                    for m in p['modes'].values():
                        if m.get('motion'):m['motion']['observations']=build_motion_bundle(m['motion']['observations'])['observations']
                _transform(store,report,log)
            elif operation=='analyze':
                from .analysis import analyze
                log('Reanalisando declarações e observações locais.');analyze(store.staging,report)
            report['performance']['stages_seconds'][operation]=round(time.monotonic()-stage,6);check()
            if operation=='validate':
                from .validation import OfflineValidator
                atomic_json(store.staging/'capture-report.json',report)
                report['validation']=(validator or OfflineValidator(log)).validate(store.staging,max(0,deadline-time.monotonic()))
                if descriptor:descriptor['sha256']=hashlib.sha256((store.staging/descriptor['path']).read_bytes()).hexdigest()
            if fingerprint(source,check)[0]!=source_hash:raise ValueError('Fonte alterada durante o reprocessamento.')
            report.update(status='partial' if report.get('issues') or report.get('pending') or report['validation']['status']!='passed' else 'complete',execution_status='complete',finished_at=_now())
            report['performance']['execution_seconds']=round(time.monotonic()-start,6)
            report['quality']={'operation':operation,'validation':report['validation']['status'],'human_acceptance':'pending','observation':'local_reuse'}
            atomic_json(store.staging/'capture.json',{'capture_id':store.capture_id,'url':report.get('requested_url'),'quality':report['status'],'source_capture_id':source.capture_id,'operation':operation})
            destination=store.publish(site_name(report['requested_url'],report['options'].get('mode','desktop'))+'-derived',report)
            return CaptureResult(store.capture_id,report['status'],destination,destination/'capture-report.json')
        except Exception as error:
            report.update(status='error',execution_status='error',finished_at=_now());report.setdefault('issues',[]).append({'code':'operation_failed','message':str(error)})
            return CaptureResult(store.capture_id,'error',None,store.diagnostic(report))

def complement_plan(source,gap_ids,limits=None):
    if not isinstance(gap_ids,list) or not gap_ids or any(not isinstance(g,str) for g in gap_ids) or len(set(gap_ids))!=len(gap_ids):raise ValueError('Selecione uma lista não vazia de gap IDs únicos.')
    descriptor=source.report.get('extensions',{}).get('component_evidence')
    if not descriptor:raise MaterialUnavailable('Esta captura não possui lacunas endereçáveis. Faça uma nova captura explícita.')
    evidence=read_component_evidence(source.root,descriptor);gaps={g.get('id'):g for g in evidence['gaps'] if isinstance(g.get('id'),str)}
    if set(gap_ids)-gaps.keys():raise ValueError('Gap ID desconhecido nesta captura.')
    contexts={};origin=url_origin(source.report['requested_url'])
    for gid in gap_ids:
        gap=gaps[gid];parts=gap.get('context_id','').split('/')
        if len(parts)<2:raise MaterialUnavailable('Escopo da lacuna indisponível.')
        pages=[p for p in source.report['pages'] if p['id']==parts[0] and parts[1] in p['modes']]
        if len(pages)!=1:raise MaterialUnavailable('Escopo da lacuna ambíguo ou não observado.')
        url=canonical_url(pages[0]['final_url'] or pages[0]['requested_url'])
        if url_origin(url)!=origin:raise MaterialUnavailable('Origem da lacuna diverge da captura.')
        modes=contexts.setdefault(url,[])
        if parts[1] not in modes:modes.append(parts[1])
    limits={} if limits is None else limits
    allowed={'timeout_seconds','max_states','max_pages','max_depth','motion_mode','motion_seconds','max_motion_frames','max_motion_bytes'}
    if not isinstance(limits,dict) or set(limits)-allowed:raise ValueError('Limites complementares inválidos.')
    original=CaptureOptions.from_dict(source.report['options']);values=asdict(original);values.update(limits)
    if values['max_pages']>original.max_pages or values['max_depth']>original.max_depth:raise ValueError('A complementação não amplia o escopo de páginas/profundidade.')
    modes={m for mm in contexts.values() for m in mm};values.update(url=next(iter(contexts)),mode='both' if len(modes)>1 else next(iter(modes)),include_internal=False)
    values['max_pages']=min(values['max_pages'],len(contexts))
    if values['max_pages']<len(contexts):raise ValueError('Limite de páginas menor que o escopo selecionado.')
    return CaptureOptions.from_dict(values),contexts

def complement_capture(source,gap_ids,*,sites_dir=None,limits=None,adapter=None,validator=None,log=None,capture_id=None):
    source=resolve_capture(source.capture_id,sites_dir=source.registry)
    options,contexts=complement_plan(source,gap_ids,limits);digest,_=fingerprint(source)
    from .service import capture_with_options
    return capture_with_options(options,sites_dir=sites_dir or source.registry,adapter=adapter,validator=validator,log_callback=log,capture_id=capture_id,contexts=contexts,provenance={'operation':'complement','source_capture_id':source.capture_id,'source_fingerprint':digest,'requested_gap_ids':gap_ids,'scope':contexts,'observation':'new_external_observation; source evidence was not merged','observed_at':_now()})
