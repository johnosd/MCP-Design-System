"""Bounded component evidence, conservative identity and declarative motion."""
import hashlib
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from typing import Sequence


def match_instances(reference: Sequence[dict], current: Sequence[dict]) -> list[dict]:
    """Return verified/ambiguous/missing correspondences without choosing arbitrary clones."""
    def key(node):
        frame=node.get('frame_key');fingerprint=node.get('fingerprint')
        return (frame,fingerprint) if isinstance(frame,str) and frame and isinstance(fingerprint,str) and fingerprint else None
    before=defaultdict(list);after=defaultdict(list)
    for node in reference:
        if key(node) is not None:before[key(node)].append(node)
    for node in current:
        if key(node) is not None:after[key(node)].append(node)
    rows=[]
    for node in sorted(reference,key=lambda n:str(n.get('ref',''))):
        k=key(node);candidates=after.get(k,[])
        status='missing' if k is None or not candidates else 'verified' if len(before[k])==len(candidates)==1 else 'ambiguous'
        rows.append({'reference_ref':node.get('ref'),'current_ref':candidates[0].get('ref') if status=='verified' else None,
                     'status':status,'reason':'unique_contextual_fingerprint' if status=='verified' else 'insufficient_identity' if k is None else 'non_unique_identity' if status=='ambiguous' else 'target_not_observed'})
    return rows


def build_action_motion(action: dict, observations: Sequence[dict], *, frames: Sequence[dict] = ()) -> dict:
    """Normalize allowlisted action motion while preserving trigger and target separately."""
    from .motion import build_motion_bundle,trigger_data,TOKEN,PROPERTIES,finite
    kind=action.get('type','unknown')
    trigger={'type':kind,'element_ref':action.get('trigger_ref',action.get('element_ref'))}
    if kind=='scroll':trigger.update({k:action[k] for k in ('position','direction','container') if k in action})
    originals=[row for row in observations if isinstance(row,dict)][:128]
    normalized=build_motion_bundle([dict(row,trigger=row.get('trigger',trigger) if kind=='load' else trigger,state_id=action.get('state_id','initial')) for row in originals])
    context=action.get('context_id','')
    if not isinstance(context,str) or not re.fullmatch(r'[\w/-]{1,500}',context):context='unknown'
    action_id=action.get('id') if isinstance(action.get('id'),str) and TOKEN.fullmatch(action['id']) else 'unknown'
    for row,original in zip(normalized['observations'],originals):
        row['context_id']=context
        row['action_id']=action_id
        row['nature']='native_declarative' if row['kind'] in ('web-animation','css-animation','css-transition') else 'script_samples' if row['kind']=='script-style' else 'visual_evidence' if row['kind'] in ('canvas','video') else 'unknown'
        row['reconstruction_limit']='source_code_not_executed; trajectory_requires_observed_phases'
        target=original.get('target_ref')
        if isinstance(target,str) and TOKEN.fullmatch(target):row['target_ref']=target
        samples=[]
        for point in original.get('samples',[])[:120]:
            if not isinstance(point,dict) or not isinstance(point.get('values'),dict):continue
            values={k:str(v) for k,v in point['values'].items() if k in PROPERTIES and isinstance(v,(str,int,float)) and not isinstance(v,bool)
                    and len(str(v))<=1000 and not re.search(r'url\s*\(|expression\s*\(|[<>;{}\\]',str(v),re.I)}
            if values:samples.append({'time_ms':max(0,finite(point.get('time_ms'))),'animation_time_ms':finite(point.get('animation_time_ms'),None),'phase':point.get('phase') if point.get('phase') in ('before','during','rest') else 'during','values':values})
        if samples:row['samples']=samples
        if original.get('association')=='action_window':row['causal_association']='action_window'
    groups=defaultdict(list)
    for frame in frames:
        body=frame.get('screenshot');digest=frame.get('sha256')
        if isinstance(body,bytes):digest=hashlib.sha256(body).hexdigest()
        if not isinstance(digest,str) or not re.fullmatch('[0-9a-f]{64}',digest):continue
        frame_id=frame.get('frame_id','main')
        if not isinstance(frame_id,str) or not TOKEN.fullmatch(frame_id):frame_id='unknown'
        item={'frame_id':frame_id,'context_id':context,'action_id':action_id,
              'time_ms':max(0,float(frame.get('time_ms',0))) if type(frame.get('time_ms',0)) in (int,float) else 0,
              'sha256':digest,'trigger':trigger_data(trigger)}
        if not math.isfinite(item['time_ms']):item['time_ms']=0
        for key in ('path','phase'):
            value=frame.get(key)
            if isinstance(value,str) and len(value)<500 and '..' not in value and ':' not in value:item[key]=value
        normalized['frames'].append(item);groups[frame_id].append(item)
    normalized['sequences']=[]
    for frame_id,rows in groups.items():
        distinct=len({r['sha256'] for r in rows})
        normalized['sequences'].append({'frame_id':frame_id,'context_id':context,'action_id':action.get('id','unknown'),
            'frames':len(rows),'distinct_images':distinct,'status':'temporal_change_observed' if distinct>1 else 'no_change_verified' if len(rows)>1 else 'insufficient_frames'})
    normalized['gaps']=[]
    return normalized


def read_component_evidence(root: Path, descriptor: dict, *, max_bytes: int = 64 * 1024 * 1024) -> dict:
    """Read a bounded relative artifact with verified schema and SHA256; never execute source."""
    if type(max_bytes) is not int or max_bytes <= 0:
        raise ValueError('Limite de evidência inválido.')
    if not isinstance(descriptor,dict) or type(descriptor.get('schema_version')) is not int or descriptor['schema_version']!=1:
        raise ValueError('Schema de evidência incompatível.')
    name=descriptor.get('path');digest=descriptor.get('sha256')
    if not isinstance(name,str) or not name or ':' in name or '\\' in name:
        raise ValueError('Caminho de evidência inválido.')
    rel=Path(name)
    if rel.is_absolute() or '..' in rel.parts or not isinstance(digest,str) or not re.fullmatch('[0-9a-f]{64}',digest):
        raise ValueError('Caminho ou hash de evidência inválido.')
    base=Path(root).absolute();current=base
    for part in [base,*base.parents]:
        if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()):
            raise ValueError('Reparse point recusado.')
    for part in rel.parts:
        current=current/part
        if current.is_symlink() or (hasattr(current,'is_junction') and current.is_junction()):
            raise ValueError('Reparse point recusado.')
    if not current.resolve().is_relative_to(base.resolve()):raise ValueError('Evidência fora da raiz.')
    try:
        with current.open('rb') as stream:body=stream.read(max_bytes+1)
    except OSError as error:raise ValueError('Evidência indisponível.') from error
    if len(body)>max_bytes:raise ValueError('Limite de bytes da evidência atingido.')
    if hashlib.sha256(body).hexdigest()!=digest:raise ValueError('Hash da evidência diverge.')
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('Campo duplicado na evidência.')
            result[key]=value
        return result
    def nonfinite(value):raise ValueError('Número não finito na evidência.')
    try:value=json.loads(body.decode('utf-8'),object_pairs_hook=pairs,parse_constant=nonfinite)
    except (UnicodeError,ValueError) as error:raise ValueError('JSON de evidência inválido.') from error
    if not isinstance(value,dict) or type(value.get('schema_version')) is not int or value['schema_version']!=1:
        raise ValueError('Schema do artefato incompatível.')
    if not all(isinstance(value.get(k),list) for k in ('contexts','instances','actions','gaps')) or not isinstance(value.get('motion'),dict):
        raise ValueError('Estrutura de evidência inválida.')
    if not all(isinstance(value['motion'].get(k),list) for k in ('observations','frames')):
        raise ValueError('Estrutura temporal inválida.')
    if not all(isinstance(row,dict) for key in ('contexts','instances','actions','gaps') for row in value[key]):
        raise ValueError('Registro de evidência inválido.')
    if not all(isinstance(row,dict) for key in ('observations','frames') for row in value['motion'][key]):
        raise ValueError('Registro temporal inválido.')
    for instance in value['instances']:
        if not isinstance(instance.get('id'),str) or not isinstance(instance.get('observations'),list) or not all(isinstance(o,dict) for o in instance['observations']):
            raise ValueError('Instância de evidência inválida.')
    return value


def persist_component_evidence(store,report,bundle,page_id,mode,*,motion_frames=()):
    """Append observed parts to a capture-owned artifact, retaining the legacy report schema."""
    from .artifact_store import atomic_json
    descriptor=report.get('extensions',{}).get('component_evidence')
    result=read_component_evidence(store.staging,descriptor) if descriptor else {
        'schema_version':1,'capture_id':report['capture_id'],'contexts':[],
        'instances':[],'actions':[],'motion':{'observations':[],'frames':[]},'gaps':[]}
    # Materialize JSON data only; browser callbacks/bytes never enter this artifact.
    part=json.loads(json.dumps(bundle,allow_nan=False))
    mapping={c['context_id']:'/'.join((page_id,mode,c.get('state_id','initial'),c.get('frame_id','main')))
             for c in part.get('contexts',[]) if isinstance(c,dict) and c.get('context_id')}
    def rewrite(value):
        if isinstance(value,dict):return {k:(mapping.get(v,page_id+v[len('p0001'):] if v.startswith('p0001/') else v) if k=='context_id' and isinstance(v,str) else rewrite(v)) for k,v in value.items()}
        if isinstance(value,list):return [rewrite(v) for v in value]
        return value
    part=rewrite(part)
    part['motion']['frames']=[dict(f,context_id='/'.join((page_id,mode,f.get('state_id','initial'),f['frame_id']))) for f in motion_frames]
    for context in part.get('contexts',[]):context.update(page_id=page_id,mode=mode)
    for key in ('contexts','instances','actions','gaps'):result[key].extend(part.get(key,[]))
    for key in ('observations','frames'):result['motion'][key].extend(part.get('motion',{}).get(key,[]))
    result['motion'].setdefault('sequences',[]).extend(part.get('motion',{}).get('sequences',[]))
    if isinstance(part.get('coverage'),dict):
        records=result.setdefault('coverage_by_page_mode',[])
        records.append({'page_id':page_id,'mode':mode,**part['coverage']})
        result['coverage']={key:sum(row.get(key,0) for row in records) for key in ('discovered','selected','captured','failed','pending','ignored','not_applicable')}
        result['coverage_basis']='extra_state_candidates; initial snapshots excluded'
    for gap in part.get('gaps',[]):
        report['pending'].append({'page_id':page_id,'mode':mode,'reason':gap.get('code','component_gap'),'context_id':gap.get('context_id')})
    path='analysis/components.v1.json';atomic_json(store.staging/path,result)
    digest=hashlib.sha256((store.staging/path).read_bytes()).hexdigest()
    report.setdefault('extensions',{})['component_evidence']={'schema_version':1,'path':path,'sha256':digest}


def coverage_summary(rows):
    """Keep observed, selected and omitted denominators distinct."""
    result={'discovered':len(rows),'selected':sum(bool(r.get('selected')) for r in rows)}
    for status in ('captured','failed','pending','ignored','not_applicable'):
        result[status]=sum(r.get('status')==status for r in rows)
    return result


def aggregate_gaps(rows,max_occurrences=64):
    grouped={}
    for source in rows:
        key=tuple(str(source.get(k,'')) for k in ('code','context_id','resource_url','reason'))
        if key not in grouped:
            grouped[key]={k:v for k,v in source.items() if k not in ('count','occurrences')}
            grouped[key].update(id='gap-'+hashlib.sha256(json.dumps(key).encode()).hexdigest()[:20],count=0,occurrences=[])
        row=grouped[key];row['count']+=source.get('count',1)
        if len(row['occurrences'])<max_occurrences:row['occurrences'].append(source.get('entity_refs',[]))
        else:row['occurrences_truncated']=True
    return [grouped[k] for k in sorted(grouped)]


class EvidenceCollector:
    """Join observations through conservative matches, never through visual similarity alone."""
    def __init__(self,namespace,mode):
        self.namespace,self.mode=namespace,mode;self.baseline=None;self.base_instances={}
        self.instances={};self.bundle={'schema_version':1,'contexts':[],'instances':[],
            'actions':[],'motion':{'observations':[],'frames':[]},'gaps':[]}

    def identifier(self,*parts):
        return hashlib.sha256(json.dumps([self.namespace,*parts],sort_keys=True).encode()).hexdigest()[:24]

    def add(self,snapshot,styles,state_id='initial',action=None):
        nodes=[dict(n,ref=f['ref']+'/'+n['ref'],local_ref=n['ref'],frame_id=f['ref']) for f in snapshot['frames'] for n in f.get('nodes',[])]
        if self.baseline is None:self.baseline=nodes
        matches=match_instances(self.baseline,nodes)
        verified={m['current_ref']:m['reference_ref'] for m in matches if m['status']=='verified'}
        ambiguous={m['reference_ref'] for m in matches if m['status']=='ambiguous'}
        grouped=defaultdict(list)
        for node in nodes:grouped[node['frame_id']].append(node)
        for frame_id,frame_nodes in grouped.items():
            frame_meta=next(f for f in snapshot['frames'] if f['ref']==frame_id)
            context_id='/'.join(('p0001',self.mode,state_id,frame_id))
            self.bundle['contexts'].append({'context_id':context_id,'page_id':'p0001','mode':self.mode,
                'state_id':state_id,'frame_id':frame_id,'document_id':frame_id,
                **{k:frame_meta[k] for k in ('viewport','fonts','conditions') if k in frame_meta}})
            observed={s.get('node_ref'):s for s in styles if s.get('frame_id')==frame_id and not s.get('pseudo')}
            for node in frame_nodes:
                if node['local_ref'] not in observed:continue
                before=verified.get(node['ref']);key=before if before is not None else state_id+'/'+node['ref']
                if state_id=='initial':key=node['ref']
                iid=self.base_instances.setdefault(key,self.identifier('instance',key))
                props=observed[node['local_ref']].get('properties',{})
                family=[node.get('tag'),node.get('role'),node.get('classes',[])]
                kind=({'button':'button','a':'link','summary':'accordion','details':'accordion','article':'card','svg':'icon',
                       'nav':'menu','input':'input','select':'select','textarea':'textarea','main':'layout','section':'layout'}).get(node.get('tag'),node.get('role') or 'element')
                instance=self.instances.setdefault(iid,{'id':iid,'family_id':hashlib.sha256(json.dumps(family,sort_keys=True).encode()).hexdigest()[:24],
                    'kind':kind,'classification_rule':'observed_tag_role_classes','family_confidence':'inferred','observations':[]})
                association='verified' if state_id=='initial' or before is not None else 'context_only'
                previous=instance['observations'][-1] if instance['observations'] else None
                delta={'base_context_id':previous['context_id'],'changed':{k:v for k,v in props.items() if previous['properties'].get(k)!=v},'removed':[k for k in previous['properties'] if k not in props]} if previous and association=='verified' else None
                instance['observations'].append({'context_id':context_id,'node_ref':node['local_ref'],'selector':node['selector'],
                    'property_delta':delta,'read_strategy':'full_fallback' if delta is None else 'verified_delta',
                    'association':association,'properties':props,'bounds':observed[node['local_ref']].get('bounds'),
                    'structure':dict(node.get('structure',{}),layout={k:v for k,v in props.items() if k.startswith(('grid-','flex-','align-','justify-','overflow','min-','max-')) or k in ('display','position','gap','width','height','top','right','bottom','left','z-index','order')}),
                    'state':node.get('state',{}),'dependencies':node.get('dependencies',[]),'variant_id':self.identifier('variant',props)})
        if ambiguous and state_id!='initial':
            self.bundle['gaps'].append({'code':'ambiguous_instance','reason':'non_unique_identity',
                'context_id':'/'.join(('p0001',self.mode,state_id)),'entity_refs':sorted(ambiguous)})
        if action is not None:
            self.bundle['actions'].append({k:action[k] for k in ('id','type','element_ref','frame_ref','state_id','context_id','kind','restoration') if k in action})
        self.bundle['instances']=list(self.instances.values())

    def finish(self,states):
        rows=[{'status':s.status,'selected':s.status in ('captured','failed') or s.reason=='restoration_repeated_failure'} for s in states]
        self.bundle['coverage']=coverage_summary(rows)
        known={g.get('context_id') for g in self.bundle['gaps']}
        for s in states:
            if s.status=='failed' or s.reason in ('state_limit','restoration_repeated_failure'):
                context='/'.join(('p0001',self.mode,s.state_id,s.action.get('frame_ref','main')))
                if context not in known:
                    self.bundle['gaps'].append({'code':s.reason or 'state_failed','context_id':context,'reason':s.reason or 'state_failed'});known.add(context)
        self.bundle['gaps']=aggregate_gaps(self.bundle['gaps'])
        return self.bundle
