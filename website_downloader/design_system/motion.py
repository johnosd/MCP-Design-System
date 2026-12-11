"""Compile observed component motion into authored, isolated local documentation."""
import base64,hashlib,json,re
from pathlib import Path
from bs4 import BeautifulSoup
from ..motion import build_motion_bundle,script_json


def runtime_text():return Path(__file__).with_name('motion_runtime.js').read_text(encoding='utf-8')


def runtime_hash():return hashlib.sha256(runtime_text().encode()).hexdigest()


def motion_csp(*,sandbox=True):
    token=base64.b64encode(bytes.fromhex(runtime_hash())).decode()
    return ("sandbox allow-scripts; " if sandbox else '')+"default-src 'none'; script-src 'sha256-"+token+"'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'"


def is_authored_motion(body):
    try:
        soup=BeautifulSoup(body.decode('utf-8') if isinstance(body,bytes) else body,'html.parser')
        scripts=soup.find_all('script');active=[s for s in scripts if s.get('type')!='application/json']
        if len(active)!=1 or active[0].get('data-ds-runtime')!='motion-v2':return False
        if active[0].get('src') or active[0].get_text()!=runtime_text():return False
        if len(soup.select('#ds-motion-data'))!=1:return False
        return not soup.select('[onclick],[onsubmit],form[action]')
    except (UnicodeError,ValueError):return False


def artifact_roles(package,names):
    roles={}
    for name in names:
        if re.fullmatch(r'ds-components/motion-[0-9a-f]{24}/motion\.html',name):
            if is_authored_motion((package/name).read_bytes()):roles[name]={'role':'motion-example-v2','runtime_sha256':runtime_hash()}
    return roles


def _isolated(soup,selected):
    keep=set()
    # SVG paint servers and masks are local dependencies, not unrelated visible siblings.
    for defs in soup.find_all('defs'):
        for node in [defs,*defs.find_all(True),*defs.parents]:keep.add(id(node))
    for target in selected:
        for node in [target,*target.find_all(True),*target.parents]:keep.add(id(node))
    for node in reversed(list(soup.body.find_all(True))):
        if id(node) not in keep:node.decompose()
    return soup


def compile_motion_examples(source,inspection,package,options,report,bundle):
    evidence=getattr(source,'component_evidence',None)
    if not evidence:return
    report['motion_examples']=[];report['motion_evidence']=[]
    contexts={c['context_id']:c for c in source.contexts}
    for raw in evidence.get('motion',{}).get('observations',[])[:128]:
        bundle.check()
        if not isinstance(raw,dict):continue
        rows=build_motion_bundle([raw])['observations']
        if not rows:continue
        row=rows[0];effect_id=row['id'];matches=[]
        for instance in evidence.get('instances',[]):
            for obs in instance.get('observations',[]):
                ctx=contexts.get(obs.get('context_id'))
                if not ctx or obs.get('association')!='verified':continue
                if raw.get('target_ref') not in (instance.get('id'),obs.get('node_ref')):continue
                if raw.get('context_id') and raw['context_id']!=obs['context_id']:continue
                if ctx['state_id']!=row['state_id'] or ctx['frame_id']!=row['frame_id']:continue
                matches.append((instance,obs,ctx))
        if row['status']!='replay_candidate' or len(matches)!=1:
            report['motion_evidence'].append({'effect_id':effect_id,'classification':'evidence_only','reason':row.get('reason') if row['status']!='replay_candidate' else 'component_association_unverified','source_context':raw.get('context_id'),'nature':raw.get('nature',row['kind']),'timeline':row.get('timeline'),'samples':raw.get('samples',[])[:120],'limit':'No reconstruction of source scripts, continuous timelines or additive composition','approximation':False})
            continue
        if len(report['motion_examples'])>=options.max_components:
            report['issues'].append({'code':'motion_example_limit','message':'Limite de exemplos animados atingido.'});break
        instance,obs,ctx=matches[0]
        uid=hashlib.sha256((effect_id+'\0'+ctx['context_id']+'\0'+instance['id']).encode()).hexdigest()[:24]
        name=f'ds-components/motion-{uid}/motion.html';static=f'ds-components/motion-{uid}/still.html'
        text=bundle.html(source.reader.text(ctx['html_path']),ctx['html_path'],name,ctx)
        soup=BeautifulSoup(text,'html.parser')
        try:targets=soup.select(obs['selector'])
        except Exception:targets=[]
        if len(targets)!=1 or soup.body is None:
            report['issues'].append({'code':'motion_target_missing','message':effect_id});continue
        target=targets[0];target['data-ds-motion-target']='t0'
        needed=[target]
        trigger_ref=row['trigger'].get('element_ref')
        if trigger_ref:
            triggers=soup.find_all(attrs={'data-capture-node':trigger_ref})
            if len(triggers)==1:needed.append(triggers[0])
        soup=_isolated(soup,needed)
        for script in soup.find_all('script'):script.decompose()
        soup.body.attrs.pop('inert',None)
        reference=soup.new_tag('div',attrs={'inert':'','data-motion-reference':''})
        for child in list(soup.body.contents):reference.append(child.extract())
        soup.body.append(reference)
        freeze=soup.new_tag('style');freeze.string='[data-motion-reference] *,[data-motion-reference] *::before,[data-motion-reference] *::after{animation:none!important;transition:none!important}';soup.head.append(freeze)
        folder=package/name;folder.parent.mkdir(parents=True,exist_ok=True)
        still=BeautifulSoup(str(soup),'html.parser');rules=[]
        properties=obs.get('properties',{})
        if properties:rules.append('[data-ds-motion-target="t0"]{'+''.join(k+':'+v+'!important;' for k,v in properties.items() if isinstance(v,str))+'}')
        for observed in ctx.get('observed',[]):
            if observed.get('node_ref')==obs.get('node_ref') and observed.get('pseudo') in ('::before','::after'):
                rules.append('[data-ds-motion-target="t0"]'+observed['pseudo']+'{'+''.join(k+':'+v+'!important;' for k,v in observed.get('properties',{}).items() if isinstance(v,str))+'}')
        if rules:
            sheet=still.new_tag('style');sheet.string=bundle.css('\n'.join(rules),ctx['html_path'],static,ctx).replace('<','\\3c ');still.head.append(sheet)
        (package/static).write_text(str(still),encoding='utf-8',newline='\n')
        controls=soup.new_tag('nav',attrs={'aria-label':'Controles do exemplo animado'})
        for command,label in (('play','Reproduzir'),('pause','Pausar'),('replay','Reiniciar'),('reduce','Menos movimento')):
            button=soup.new_tag('button',type='button',attrs={'data-motion-command':command});button.string=label;controls.append(button)
        soup.body.insert(0,controls)
        css=soup.new_tag('style');css.string='body{margin:16px}nav[aria-label]{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}nav[aria-label] button{font:14px system-ui;padding:8px 12px;cursor:pointer}button:focus-visible{outline:3px solid #4676ce;outline-offset:3px}';soup.head.append(css)
        row['target']='[data-ds-motion-target="t0"]'
        data=soup.new_tag('script',type='application/json',id='ds-motion-data');data.string=script_json({'effects':[row]})
        script=soup.new_tag('script',attrs={'data-ds-runtime':'motion-v2'});script.string=runtime_text()
        meta=soup.new_tag('meta',attrs={'http-equiv':'Content-Security-Policy','content':motion_csp(sandbox=False)});soup.head.insert(0,meta)
        soup.body.append(data);soup.body.append(script)
        folder.write_text(str(soup),encoding='utf-8',newline='\n');bundle.enforce_size()
        report['motion_examples'].append({'effect_id':effect_id,'instance_id':instance['id'],'html_path':name,
            'static_refs':[static],'context':{k:ctx[k] for k in ('context_id','mode','state_id','frame_id')},
            'static_nature':'observed_properties_at_context' if properties else 'sanitized_context_with_native_motion_disabled',
            'runtime_sha256':runtime_hash(),'classification':'replay_candidate','source_classification':raw.get('status','observed'),
            'reference_motion':{'timing':row['timing'],'samples':raw.get('samples',[])[:120],'trigger':row['trigger'],'pseudo':row.get('pseudo')},
            'validation':{'status':'not_run'},'isolation':'with_ancestors','evidence_ids':[source.reader.files[ctx['html_path']]['sha256']]})
    if report['motion_examples']:report['issues'].append({'code':'motion_review_pending','message':'Exemplos animados locais requerem verificação temporal própria; evidência e validação são etapas distintas.'})
