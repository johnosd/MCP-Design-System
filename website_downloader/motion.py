"""Bounded declarative motion data; captured source code is never replayed."""
import json
import math
import re
from pathlib import Path

PROPERTIES = frozenset(('opacity','transform','translate','rotate','scale','color','backgroundColor',
    'borderRadius','borderColor','filter','clipPath','boxShadow','textShadow','letterSpacing','offsetDistance','strokeDashoffset'))
TOKEN = re.compile(r'^[\w-]{1,100}$',re.ASCII)
TARGET = re.compile(r'^\[data-capture-motion="[\w-]{1,100}"\]$',re.ASCII)

def finite(value, default=0):
    return value if isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) else default

def trigger_data(value):
    value=value if isinstance(value,dict) else {}
    kind=value.get('type','unknown')
    result={'type':kind if kind in ('load','scroll','hover','focus','click') else 'unknown'}
    element=value.get('element_ref')
    if isinstance(element,str) and TOKEN.fullmatch(element):result['element_ref']=element
    if kind=='scroll':
        result['position']=max(0,finite(value.get('position')))
        result['direction']=value.get('direction') if value.get('direction') in ('up','down') else 'unknown'
        container=value.get('container','root')
        result['container']=container if isinstance(container,str) and TOKEN.fullmatch(container) else 'root'
    return result

def build_motion_bundle(observations):
    rows=[]
    for index,source in enumerate(list(observations)[:128]):
        if not isinstance(source,dict):continue
        row={}
        for key,default in (('id',f'effect{index:04d}'),('frame_id','main'),('kind','unknown')):
            value=source.get(key,default)
            row[key]=value if isinstance(value,str) and TOKEN.fullmatch(value) else default
        state=source.get('state_id','initial')
        row['state_id']=state if isinstance(state,str) and TOKEN.fullmatch(state) else 'initial'
        row['trigger']=trigger_data(source.get('trigger'))
        target=source.get('target','')
        if isinstance(target,str) and TARGET.fullmatch(target):row['target']=target
        frames=[];unsupported=False
        pseudo=source.get('pseudo')
        if pseudo in ('::before','::after'):row['pseudo']=pseudo
        elif pseudo:unsupported=True
        for flag in ('unsupported_timeline','unsupported_effect'):
            if source.get(flag):row[flag]=True
        if isinstance(source.get('timeline'),dict):row['timeline']={k:v for k,v in source['timeline'].items() if k in ('type','progress','current_time') and (isinstance(v,str) and len(v)<=100 or type(v) in (int,float) and math.isfinite(v))}
        for keyframe in list(source.get('keyframes',[]))[:120]:
            if not isinstance(keyframe,dict):unsupported=True;continue
            if keyframe.get('composite','auto') not in ('auto','replace'):unsupported=True
            frame={};offset=keyframe.get('offset')
            if offset is None:offset=keyframe.get('computedOffset')
            if isinstance(offset,(int,float)) and not isinstance(offset,bool) and math.isfinite(offset) and 0<=offset<=1:frame['offset']=offset
            for key,value in keyframe.items():
                if key in ('offset','computedOffset','easing','composite'):continue
                if key not in PROPERTIES:unsupported=True;continue
                if isinstance(value,(str,int,float)) and not isinstance(value,bool):
                    value=str(value)
                    if len(value)<=1000 and not re.search(r'url\s*\(|expression\s*\(|[<>;{}\\]',value,re.I):frame[key]=value
                    else:unsupported=True
                else:unsupported=True
            easing=keyframe.get('easing','linear')
            if isinstance(easing,str) and re.fullmatch(r'[\w\s.,()%+-]{1,100}',easing):frame['easing']=easing
            if any(key in PROPERTIES for key in frame):frames.append(frame)
        timing=source.get('timing',{});timing=timing if isinstance(timing,dict) else {}
        iterations=timing.get('iterations',1)
        infinite=iterations=='infinite' or (isinstance(iterations,float) and iterations==math.inf)
        easing=timing.get('easing','linear')
        row['timing']={'duration':max(0,finite(timing.get('duration'))),'delay':finite(timing.get('delay')),
            'iterations':'infinite' if infinite else max(0,finite(iterations,1)),
            'easing':easing if isinstance(easing,str) and re.fullmatch(r'[\w\s.,()%+-]{1,100}',easing) else 'linear',
            'fill':timing.get('fill') if timing.get('fill') in ('none','forwards','backwards','both','auto') else 'both',
            'direction':timing.get('direction') if timing.get('direction') in ('normal','reverse','alternate','alternate-reverse') else 'normal'}
        for name in ('endDelay','iterationStart'):
            if name in timing:row['timing'][name]=max(0,finite(timing[name])) if name=='iterationStart' else finite(timing[name])
        row['keyframes']=frames
        replay=(row['kind'] in ('web-animation','css-animation','css-transition') and 'target' in row and len(frames)>=2
            and not unsupported and row['trigger']['type']!='unknown' and not (row['trigger']['type']=='scroll' and row['trigger']['direction']=='unknown') and not source.get('unsupported_timeline') and not source.get('unsupported_effect') and row['timing']['duration']>0)
        row['status']='replay_candidate' if replay else 'evidence_only'
        row['reason']='offline_verification_required' if replay else 'unsupported_properties_or_timeline' if unsupported or source.get('unsupported_timeline') else 'no_declarative_equivalent'
        row['observed_at_ms']=max(0,finite(source.get('observed_at_ms')))
        rows.append(row)
    return {'schema_version':1,'observations':rows,'frames':[],'validation':{'status':'not_run'},'replay_policy':'Declarative local triggers only; CSS transitions retain their final value without restoring source class handlers. Conflicting historical effects are activated separately.'}

def script_json(value):
    return json.dumps(value,ensure_ascii=False,allow_nan=False).replace('<','\\u003c').replace('\u2028','\\u2028').replace('\u2029','\\u2029')

def attach_runtime(html,bundle,frame_id,state_id='initial'):
    from bs4 import BeautifulSoup
    rows=[row for row in bundle['observations'] if row['frame_id']==frame_id and row.get('state_id','initial')==state_id and row['status'] in ('replay_candidate','reproduced')]
    if not rows:return html
    soup=BeautifulSoup(html,'html.parser')
    data=soup.new_tag('script',type='application/json',id='capture-motion-data');data.string=script_json(rows)
    runtime=soup.new_tag('script',attrs={'data-capture-runtime':'motion-v1'})
    runtime.string=Path(__file__).with_name('motion_runtime.js').read_text(encoding='utf-8')
    (soup.body or soup).append(data);(soup.body or soup).append(runtime)
    return str(soup)

def persist_motion(store,report,snapshot,page_id,mode):
    from .artifact_store import atomic_json
    bundle=build_motion_bundle(getattr(snapshot,'motion',()))
    if len(getattr(snapshot,'motion',()))>128:
        report['pending'].append({'page_id':page_id,'mode':mode,'reason':'motion_observation_limit'})
    base=f'motion/{page_id}/{mode}'
    limits=report['options'];count=limits.get('max_motion_frames',6);max_bytes=limits.get('max_motion_bytes',16777216)
    total=0
    for source in getattr(snapshot,'motion_frames',()):
        body=source.get('screenshot',b'')
        if not isinstance(body,bytes) or not body.startswith(b'\x89PNG\r\n\x1a\n'):continue
        if len(bundle['frames'])>=count or total+len(body)>max_bytes:
            report['pending'].append({'page_id':page_id,'mode':mode,'reason':'motion_artifact_limit'});break
        path=f'{base}/f{len(bundle["frames"]):04d}.png'
        try:store.write(path,body)
        except OSError as error:
            report['issues'].append({'code':'motion_artifact_failed','message':str(error),'page_id':page_id,'mode':mode});continue
        frame_id=source.get('frame_id','main')
        bundle['frames'].append({'path':path,'frame_id':frame_id if isinstance(frame_id,str) and TOKEN.fullmatch(frame_id) else 'main',
            'time_ms':max(0,finite(source.get('time_ms'))),'trigger':trigger_data(source.get('trigger'))})
        import hashlib
        bundle['frames'][-1]['sha256']=hashlib.sha256(body).hexdigest()
        for key in ('action_id','context_id','phase','state_id'):
            value=source.get(key)
            if isinstance(value,str) and re.fullmatch(r'[\w/-]{1,500}',value):bundle['frames'][-1][key]=value
        total+=len(body)
    bundle['limits']={'max_frames':count,'max_bytes':max_bytes,'bytes_saved':total,'window_seconds':limits.get('motion_seconds',3)}
    import hashlib
    sequence=[]
    groups=dict.fromkeys((row['frame_id'],row.get('action_id','load')) for row in bundle['frames'])
    groups.update(dict.fromkeys((row['frame_id'],'load') for row in bundle['observations'] if row.get('state_id','initial')=='initial'))
    for frame_id,action_id in groups:
        frames=[row for row in bundle['frames'] if row['frame_id']==frame_id and row.get('action_id','load')==action_id]
        distinct=len({hashlib.sha256((store.staging/row['path']).read_bytes()).hexdigest() for row in frames})
        sequence.append({'frame_id':frame_id,'action_id':action_id,'frames':len(frames),'distinct_images':distinct,'status':'temporal_change_observed' if distinct>1 else 'no_change_verified' if len(frames)>1 else 'insufficient_frames'})
        if len(frames)<2:report['pending'].append({'page_id':page_id,'mode':mode,'frame_id':frame_id,'reason':'motion_sequence_incomplete'})
    bundle['sequences']=sequence
    manifest=f'{base}/manifest.json';preview=f'{base}/index.html'
    result=dict(bundle,manifest_path=manifest,preview_path=preview)
    atomic_json(store.staging/manifest,bundle)
    store.write(preview,preview_html(result,page_id,mode))
    if any(row['status']=='evidence_only' for row in bundle['observations']):
        report['pending'].append({'page_id':page_id,'mode':mode,'reason':'motion_evidence_only'})
    return result

def preview_html(bundle,page_id,mode):
    from html import escape
    frames=''.join(f'<figure><img src="{Path(row["path"]).name}" alt="Frame {escape(row["frame_id"])} aos {row["time_ms"]:.0f} ms"><figcaption>{escape(row["frame_id"])} · {row["time_ms"]:.0f} ms · {escape(row["trigger"]["type"])}</figcaption></figure>' for row in bundle['frames'])
    return f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Revisão de movimento</title>
    <style>body{{font:16px system-ui;background:#151920;color:#edf0f4;margin:24px}}button,a{{color:inherit}}button{{background:#303945;padding:10px;margin:4px;border:1px solid #79899c;border-radius:6px}}iframe{{width:100%;height:70vh;border:1px solid #79899c}}.frames{{display:flex;overflow:auto}}figure{{margin:12px}}img{{max-width:320px;max-height:240px}}</style>
    <h1>Revisão de movimento</h1><p>Replay declarativo e sequência temporal são provas diferentes. Consulte manifest.json e capture-report.json para os resultados da validação.</p>
    <button data-command="play">Reproduzir</button><button data-command="pause">Pausar</button><button data-command="replay">Reiniciar</button><button data-command="reduce">Menos movimento</button>
    <iframe title="Cópia offline" src="../../../pages/{page_id}/{mode}/initial/d0001.html"></iframe><h2>Sequência observada</h2><div class="frames">{frames or '<p>Sem sequência disponível neste limite.</p>'}</div>
    <script>document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{function send(w){{try{{w.__captureMotion?.command(b.dataset.command);for(let i=0;i<w.frames.length;i++)send(w.frames[i])}}catch(e){{}}}}send(document.querySelector('iframe').contentWindow)}});</script></html>'''
