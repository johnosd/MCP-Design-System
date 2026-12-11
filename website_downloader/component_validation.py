"""Evidence comparisons. Missing coverage is unverified, never a successful comparison."""
import math,re

REGION_METADATA="""e=>({bounds:(()=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})(),viewport:{width:innerWidth,height:innerHeight},scroll:{top:e.scrollTop,left:e.scrollLeft},fonts:[...document.fonts].map(f=>({family:f.family,status:f.status,weight:f.weight})),assets:[...e.querySelectorAll('img')].map(i=>({src:i.currentSrc,complete:i.complete,width:i.naturalWidth,height:i.naturalHeight})),text:(e.innerText||'').slice(0,16000)})"""

def compare_region(reference,current):
    gaps=[]
    for field in ('viewport','fonts'):
        if reference.get(field)!=current.get(field):gaps.append(field+'_mismatch')
    if any(abs(reference.get('bounds',{}).get(k,0)-current.get('bounds',{}).get(k,0))>1 for k in ('width','height')):gaps.append('geometry_mismatch')
    if ' '.join(reference.get('text','').split())!=' '.join(current.get('text','').split()):gaps.append('content_mismatch')
    clean=lambda rows:[{k:r.get(k) for k in ('complete','width','height')} for r in rows]
    if clean(reference.get('assets',[]))!=clean(current.get('assets',[])) or any(not r.get('complete') or not r.get('width') for r in current.get('assets',[])):gaps.append('asset_mismatch')
    if abs(reference.get('scroll',{}).get('top',0)-current.get('scroll',{}).get('top',0))>1:gaps.append('region_not_reached')
    return {'status':'partial' if gaps else 'passed','gaps':gaps}

def compare_properties(reference,current):
    errors={}
    for key,want in reference.items():
        got=current.get(key)
        if got==want:continue
        numbers=lambda s:[float(n) for n in re.findall(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?',str(s),re.I)]
        a,b=numbers(want),numbers(got);tolerance=.02 if key=='opacity' else 1
        if not a or len(a)!=len(b) or any(not math.isfinite(y) or abs(x-y)>tolerance for x,y in zip(a,b)):errors[key]={'reference':want,'actual':got,'tolerance':tolerance}
    return errors

def compare_temporal(row,actual,*,trigger_verified=True):
    """Compare observed trajectory at source animation times, requiring start/mid/rest."""
    timing=row.get('timing',{});duration=timing.get('duration',0);delay=timing.get('delay',0)
    samples=[s for s in row.get('samples',[]) if isinstance(s.get('animation_time_ms'),(int,float)) and s.get('values')]
    result={'status':'unverified','trigger_verified':bool(trigger_verified),'tolerances':{'timing_ms':max(50,duration*.1),'opacity':.02,'geometry_px':1},'phases':[],'errors':[]}
    if not trigger_verified:result['errors'].append('trigger_not_verified')
    for phase,fraction in (('start',0),('middle',.5),('rest',1)):
        if phase=='rest' and timing.get('iterations')=='infinite':phase='cycle_boundary'
        target=delay+duration*fraction
        eligible=[s for s in samples if phase!='rest' or s.get('phase')=='rest']
        source=min(eligible,key=lambda s:abs(s['animation_time_ms']-target),default=None)
        if not source or abs(source['animation_time_ms']-target)>result['tolerances']['timing_ms']:
            result['phases'].append({'phase':phase,'status':'unverified','reason':'source_phase_not_observed'});continue
        measured=min(actual,key=lambda s:abs(s.get('animation_time_ms',-1)-source['animation_time_ms']),default=None)
        if not measured or abs(measured['animation_time_ms']-source['animation_time_ms'])>result['tolerances']['timing_ms']:
            result['phases'].append({'phase':phase,'status':'unverified','reason':'replay_phase_not_observed'});continue
        errors=compare_properties(source['values'],measured.get('values',{}));result['phases'].append({'phase':phase,'status':'partial' if errors else 'passed','errors':errors})
    result['status']='partial' if result['errors'] or any(p['status']=='partial' for p in result['phases']) else 'passed' if all(p['status']=='passed' for p in result['phases']) else 'unverified'
    return result
