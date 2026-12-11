"""Browser port for observable identity; policy and matching remain browser-independent."""
import asyncio
from time import monotonic
from . import browser_scripts as scripts

NODES=r'''() => {
 const all=[],counts=new Map();
 const walk=root=>{for(const e of root.querySelectorAll('*')){all.push(e);if(e.shadowRoot)walk(e.shadowRoot)}};walk(document);
 for(const e of all)if(e.id)counts.set(e.id,(counts.get(e.id)||0)+1);
 const stable=e=>[e.localName,e.getAttribute('role')||'',e.id&&counts.get(e.id)===1&&!/[a-f0-9]{16,}/i.test(e.id)?e.id:''];
 const refs=window.__captureNodeRefs||(window.__captureNodeRefs=new WeakMap());
 for(const e of all.slice(0,2000)){if(!refs.has(e)){window.__captureNodeSerial=(window.__captureNodeSerial||0)+1;refs.set(e,'n'+window.__captureNodeSerial)}e.setAttribute('data-capture-node',refs.get(e))}
 return all.slice(0,2000).map((e,i)=>{
   const ref=refs.get(e);
   const ancestors=[];for(let p=e.parentElement||e.getRootNode().host;p&&ancestors.length<4;p=p.parentElement||p.getRootNode().host)ancestors.push(stable(p));
   const name=(e.getAttribute('aria-label')||e.getAttribute('alt')||[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join(' ')).trim().replace(/\s+/g,' ').slice(0,96);
   const parent=e.parentElement||e.getRootNode().host;
   return {ref,selector:'[data-capture-node="'+ref+'"]',fingerprint:JSON.stringify([stable(e),name,e.getAttribute('aria-controls')||'',ancestors]),tag:e.localName,role:e.getAttribute('role'),name,dom_id:e.id||null,
     classes:typeof e.className==='string'?e.className.split(/\s+/).filter(c=>c&&!/^(is-|active$|open$|selected$)/.test(c)).sort():[],
     state:{disabled:e.matches('button,input,select,textarea,option,[aria-disabled]')?e.matches(':disabled,[aria-disabled="true"]'):null,
       checked:e.matches('input[type="checkbox"],input[type="radio"]')?e.checked:e.getAttribute('aria-checked'),selected:e.tagName==='OPTION'?e.selected:e.getAttribute('aria-selected'),expanded:e.getAttribute('aria-expanded'),focus_visible:e.matches(':focus-visible'),focused:e.matches(':focus'),hovered:e.matches(':hover'),pressed:e.getAttribute('aria-pressed')||(e.matches(':active')?'active':null),busy:e.getAttribute('aria-busy'),invalid:e.getAttribute('aria-invalid'),validation_message:e.matches('input,select,textarea')&&e.validationMessage?e.validationMessage.slice(0,300):null},
     dependencies:[...new Set([e.currentSrc,e.getAttribute('href'),e.getAttribute('xlink:href'),e.getAttribute('src')].filter(v=>typeof v==='string'&&v&&v.length<=4096))],
     structure:{parent_ref:parent?.getAttribute('data-capture-node')||null,children:[...e.children,...(e.shadowRoot?.children||[])].map(n=>n.getAttribute('data-capture-node')).filter(Boolean)}};
 });
}'''
HOST=r'''e => {
 const own=[e.localName,e.getAttribute('title')||'',e.getAttribute('name')||'',e.getAttribute('src')||'srcdoc'];
 if(e.id&&e.ownerDocument.querySelectorAll('[id]').length&&[...e.ownerDocument.querySelectorAll('[id]')].filter(n=>n.id===e.id).length===1)own.push(e.id);
 const parents=[];for(let p=e.parentElement;p&&parents.length<3;p=p.parentElement)parents.push([p.localName,p.getAttribute('role')||'',p.id||'']);
 return JSON.stringify([own,parents]);
}'''
METADATA=r'''() => {
 const conditions=[];
 const walk=(rules,origin,path=[])=>{for(let i=0;i<rules.length;i++){const r=rules[i],at=[...path,i];if(r.conditionText){let match=null;if(r.constructor.name==='CSSMediaRule')match=matchMedia(r.conditionText).matches;else if(r.constructor.name==='CSSSupportsRule')match=CSS.supports(r.conditionText);conditions.push({condition:r.conditionText,type:r.constructor.name,observed_match:match,origin,rule_path:at,evidence_kind:'runtime_cssom'})}if(r.cssRules)walk(r.cssRules,origin,at)}};
 for(const sheet of document.styleSheets)try{walk(sheet.cssRules,sheet.href||'inline')}catch{}
 return {viewport:{width:innerWidth,height:innerHeight},fonts:[...document.fonts].map(f=>({family:f.family,weight:f.weight,style:f.style,status:f.status})),conditions};
}'''


class BrowserStatePort:
    def __init__(self,adapter,page,url,issues,left,reference=None,action=None):
        self.adapter,self.page,self.url,self.issues,self.left=adapter,page,url,issues,left
        self.reference,self.action=reference,action;self.frames={};self.nodes={};self.target=None

    async def snapshot(self):
        rows=[];keys={};self.frames={};self.nodes={}
        async def key(frame):
            if frame in keys:return keys[frame]
            if frame==self.page.main_frame:result='root'
            else:
                parent=await key(frame.parent_frame)
                result=parent+'/'+await (await frame.frame_element()).evaluate(HOST)
            keys[frame]=result;return result
        for i,frame in enumerate(self.page.frames):
            ref='main' if frame==self.page.main_frame else f'frame{i:04d}'
            try:
                fingerprint=await key(frame)
                nodes=await frame.evaluate(NODES)
                for node in nodes:node['frame_key']=fingerprint
                metadata=await frame.evaluate(METADATA)
                rows.append({'ref':ref,'fingerprint':fingerprint,'nodes':nodes,**metadata})
                self.frames[ref]=frame;self.nodes[ref]={n['ref']:n for n in nodes}
            except Exception as error:self.issues.append({'code':'frame_identity_failed','message':str(error)})
        return {'frames':rows}

    async def restore(self,request_policy,remaining_seconds):
        self.adapter._restore_policy=request_policy
        started=monotonic()
        await self.page.goto(self.url,wait_until='domcontentloaded',timeout=max(1,remaining_seconds*1000))
        expected=next((f for f in self.reference['frames'] if f['ref']==self.action['frame_ref']),None)
        self.adapter.log('Restauração · aguardando documento/alvo esperado, com replay local de leituras conhecidas.')
        while True:
            snapshot=await self.snapshot()
            matches=[f for f in snapshot['frames'] if expected and f['fingerprint']==expected['fingerprint']]
            if len(matches)==1:
                await self.adapter._ready(self.frames[matches[0]['ref']],self.issues)
                snapshot=await self.snapshot()
                expected_node=next((n for n in expected['nodes'] if n['ref']==self.action['element_ref']),{})
                candidate=next((f for f in snapshot['frames'] if f['fingerprint']==expected['fingerprint']),{})
                if any(n['fingerprint']==expected_node.get('fingerprint') for n in candidate.get('nodes',[])):return snapshot
            if monotonic()-started>=min(10,remaining_seconds) or self.left()<.1:return snapshot
            await asyncio.sleep(.1)

    async def apply(self,frame_ref,node_ref,action,remaining_seconds):
        self.adapter._restore_policy=None
        frame=self.frames[frame_ref];node=self.nodes[frame_ref][node_ref]
        await frame.evaluate(scripts.READ_ONLY)
        locator=frame.locator(node['selector'])
        timeout=max(1,min(2000,remaining_seconds*1000))
        if self.adapter.options.motion_mode=='auto':
            await locator.scroll_into_view_if_needed(timeout=timeout)
            action['trigger_ref']=node_ref
            action['context_id']='/'.join(('p0001',self.adapter._evidence.mode,action['state_id'],frame_ref))
            await self.adapter._before_action(self.page,frame,action,self.left)
            self.adapter._action_started=monotonic()
            await frame.evaluate('(a)=>window.__captureMotionObserver?.begin(a)',dict(action,element_ref=node_ref))
        if action.get('modality')=='keyboard':await self.page.keyboard.press('Tab')
        if action['type']=='click':await locator.click(timeout=timeout)
        elif action['type']=='hover':await locator.hover(timeout=timeout)
        elif action['type']=='focus':await locator.focus(timeout=timeout)
        elif action['type']=='select':await locator.select_option(action['value'],timeout=timeout)
        self.adapter._ready_cache.pop(frame,None)
        self.target=(frame,node)
        return {'status':'captured','frame_ref':frame_ref,'node_ref':node_ref,'html':await frame.content()}


def select_actions(candidates,limit):
    """Round-robin kinds and then families: repeated links cannot exhaust the budget."""
    from collections import OrderedDict,deque
    kinds=OrderedDict()
    for action in candidates:
        family=(action.get('frame_ref'),action.get('family',action.get('kind')),action['type'])
        queues=kinds.setdefault(action.get('kind',action['type']),OrderedDict())
        queues.setdefault(family,deque()).append(action)
    selected=[]
    while kinds and len(selected)<limit:
        for kind,queues in list(kinds.items()):
            if len(selected)>=limit:break
            family,queue=next(iter(queues.items()));selected.append(queue.popleft())
            if not queue:queues.pop(family)
            else:queues.move_to_end(family)
            if not queues:kinds.pop(kind)
    selected_ids={id(a) for a in selected}
    return selected,[a for a in candidates if id(a) not in selected_ids]
