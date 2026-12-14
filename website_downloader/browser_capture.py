"""Bounded browser acquisition. Transformations and publication never occur here."""
import asyncio
import copy
import threading
from dataclasses import replace
from time import monotonic
from functools import wraps
from playwright.async_api import async_playwright
from .capture import DocumentSnapshot, PageSnapshot, ResourceSnapshot, _now
from . import browser_scripts as scripts
from .browser_session import BrowserSession

DESKTOP_PROFILE={"viewport":{"width":1920,"height":1080},"device_scale_factor":1,"is_mobile":False,"has_touch":False}
DEFAULT_MOBILE_DEVICE="iPhone 13"
FONT_SIGNATURES=((b"wOF2","font/woff2"),(b"wOFF","font/woff"),(b"OTTO","font/otf"),(b"\x00\x01\x00\x00","font/ttf"))
_CONTEXT_SLOTS = threading.BoundedSemaphore(6)

def _timed(stage):
    def decorate(function):
        @wraps(function)
        async def measured(self, *args, **kwargs):
            started = monotonic()
            try:
                return await function(self, *args, **kwargs)
            finally:
                stages = self.performance["stages_seconds"]
                stages[stage] = round(stages.get(stage, 0) + monotonic() - started, 6)
        return measured
    return decorate

def profile(playwright, mode, device_name=None):
    if mode=="desktop": return dict(DESKTOP_PROFILE)
    device_name=device_name or DEFAULT_MOBILE_DEVICE
    if device_name not in playwright.devices: raise ValueError("Dispositivo desconhecido: "+device_name)
    return dict(playwright.devices[device_name])

class BrowserCaptureAdapter:
    def __init__(self, options, log_callback=None):
        self.options=options
        self.log=log_callback or (lambda _:None)
        self.allowed_origin=None
        self.performance = {"stages_seconds": {}, "counters": {}}
        self._runner = None
        self._session = None
        self._playwright = None
        self._closed = False
        self._owner_thread = None
        self._reserved_slots = 0

    def __enter__(self):
        return self

    def close(self):
        try:
            if self._runner is not None:
                try:
                    self._runner.run(self._close_runtime())
                finally:
                    self._runner.close()
                    self._runner = None
        finally:
            self._closed = True
            try:
                self._clear_bodies()
            finally:
                while self._reserved_slots:
                    _CONTEXT_SLOTS.release()
                    self._reserved_slots -= 1

    def _clear_bodies(self):
        if getattr(self,"_body_dir",None):
            import shutil
            from pathlib import Path
            target=Path(self._body_dir).resolve()
            if target.parent==self._body_root.resolve() and target.name.startswith("adapter-"):
                shutil.rmtree(target)
            self._body_dir=None

    async def _close_runtime(self):
        try:
            if self._session is not None:
                await self._session.close()
        finally:
            if self._playwright is not None:
                await self._playwright.stop()
                self._playwright = None

    async def _launch_browser(self):
        started = monotonic()
        try:
            self._playwright = await async_playwright().start()
            browser = await self._playwright.chromium.launch(timeout=self._launch_timeout)
            counters = self.performance['counters']
            counters['browser_starts'] = counters.get('browser_starts', 0) + 1
            return browser
        finally:
            self.performance['stages_seconds']['browser_start'] = round(monotonic()-started, 6)

    def __exit__(self,*args):
        self.close()

    def _save_body(self,body):
        import tempfile,uuid
        from pathlib import Path
        if not getattr(self,"_body_dir",None):
            self._body_root=Path(__file__).resolve().parents[1]/".cache"/"website-downloader"/"bodies"
            self._body_root.mkdir(parents=True,exist_ok=True)
            self._body_dir=Path(tempfile.mkdtemp(prefix="adapter-",dir=self._body_root))
        import hashlib
        path=self._body_dir/(hashlib.sha256(body).hexdigest()+'.body')
        if not path.exists():path.write_bytes(body)
        return path

    async def _visual(self,frame,frame_id,issues):
        import base64
        from bs4 import BeautifulSoup
        result=await frame.evaluate(scripts.SERIALIZE)
        issues.extend(dict(item,frame_id=frame_id) for item in result["issues"])
        self._revealed.update((frame_id,target) for target in result["revealed"])
        self._rotating.update((frame_id,target) for target in result["rotating"])
        soup=None
        for item in result["representations"]:
            item["frame_id"]=frame_id;item["source_url"]=frame.url;item["state_id"]=self._resource_state
            if item["method"]=="screenshot_pending":
                try:
                    image=await frame.locator("canvas").nth(item["index"]).screenshot(timeout=1000)
                    if soup is None:soup=BeautifulSoup(result["html"],"html.parser")
                    el=soup.find(attrs={"data-capture-canvas":str(item["index"])})
                    if el:el["src"]="data:image/png;base64,"+base64.b64encode(image).decode()
                    item["method"]="screenshot"
                except Exception as error:
                    item["method"]="unavailable"
                    issues.append({"code":"canvas_unavailable","message":str(error),"frame_id":frame_id})
            self._representations.append(item)
        return str(soup) if soup is not None else result["html"]

    def set_allowed_origin(self,origin):
        self.allowed_origin=origin

    def capture(self,url,mode,remaining_seconds):
        if self._closed:
            raise RuntimeError('O adaptador de captura já foi fechado.')
        if remaining_seconds < 1:
            return PageSnapshot(url,url,mode,(),useful=False,issues=({"code":"time_limit","message":"Saldo insuficiente para iniciar Chromium."},))
        self._prepare_runtime()
        return self._runner.run(self._capture(url,mode,remaining_seconds))

    def _prepare_runtime(self):
        import threading
        if self._closed:
            raise RuntimeError('O adaptador de captura já foi fechado.')
        owner = threading.get_ident()
        if self._owner_thread is not None and self._owner_thread != owner:
            raise RuntimeError('O adaptador pertence à thread da sua captura.')
        if self._runner is None:
            self._owner_thread = owner
            self._runtime_owner = self
            self._runner = asyncio.Runner()
            self._session = BrowserSession(self._launch_browser)
            _CONTEXT_SLOTS.acquire()
            self._reserved_slots = 1
            while self._reserved_slots < self.options.parallelism and _CONTEXT_SLOTS.acquire(blocking=False):
                self._reserved_slots += 1
            self._effective_degree = self._reserved_slots
            self._context_limit = asyncio.Semaphore(self._effective_degree)
            self._leased_contexts = set()
            self.performance['counters']['parallelism_effective'] = self._effective_degree
            # Allocate before copying adapters: every fork shares this owned directory.
            self._save_body(b'')

    def capture_many(self, jobs, remaining_seconds):
        self._prepare_runtime()
        async def run():
            origin_ready=asyncio.Event() if self.allowed_origin is None else None
            async def one(index, url, mode):
                if origin_ready is not None and index:
                    await origin_ready.wait()
                fork = copy.copy(self)
                fork._ready_cache = {}
                fork._initial_origin_ready=origin_ready if index==0 else None
                started=monotonic()
                try:
                    return await fork._capture(url, mode, max(.001,remaining_seconds-(started-begun)))
                finally:
                    if origin_ready is not None and index==0:origin_ready.set()
            begun=monotonic()
            return await asyncio.gather(*(one(index,url,mode) for index,(url,mode) in enumerate(jobs)), return_exceptions=True)
        return self._runner.run(run())

    async def _close_context(self, context):
        if context not in self._leased_contexts:
            return
        try:
            await context.close()
        finally:
            self._leased_contexts.remove(context)
            self._context_limit.release()

    @_timed("readiness")
    async def _ready(self,frame,issues,for_frames=False):
        previous=None; stable=0
        if not hasattr(self,'_ready_cache'):self._ready_cache={}
        for _ in range(45):
            result=await frame.evaluate(scripts.READINESS)
            key=(result['document_id'],result['version'],result['signature'],result['ready'],result['useful'])
            stable=stable+1 if result["signature"]==previous else 0
            previous=result["signature"]
            age=650 if for_frames else 300
            cached=self._ready_cache.get(frame)==key
            if result['ready'] and result['useful'] and not result['finite_motion'] and result['age_ms']>=age and (cached or (stable>=2 and result['quiet_ms']>=150)):
                self._ready_cache[frame]=key
                if cached:self.performance['counters']['readiness_reuses']=self.performance['counters'].get('readiness_reuses',0)+1
                for url in result["failedImages"]:
                    issues.append({"code":"image_failed","resource_url":url,"message":"Imagem sem conteúdo decodificado."})
                return
            await asyncio.sleep(.1)
        issues.append({"code":"readiness_limit","message":"Fontes, imagens ou geometria não estabilizaram.","frame_url":frame.url,'signals':{k:result[k] for k in ('ready','useful','finite_motion','quiet_ms','age_ms')}})

    @_timed("scroll")
    async def _scroll(self,frame,issues,checkpoints,frame_id):
        targets=await frame.evaluate(scripts.SCROLL_TARGETS)
        if len(targets)>=30: issues.append({"code":"scroll_container_limit","message":"Limite de containers atingido."})
        await frame.evaluate(scripts.REVEAL,True)
        for target in targets:
            position=0; previous=None; reached=False
            regional=set()
            for step in range(12):
                data=await frame.evaluate(scripts.SCROLL_STEP,{"id":target["id"],"position":position})
                if data.get("missing"):
                    issues.append({"code":"virtualized_container","message":"Container removido durante rolagem.","frame_id":frame_id});break
                await asyncio.sleep(.12)
                await frame.evaluate(scripts.REVEAL,False)
                span=max(1,data['height']-data['viewport']);fraction=data['top']/span
                phase='end' if fraction>=.98 else 'middle' if fraction>=.45 else 'start' if step==0 else None
                if phase and phase not in regional:
                    regional.add(phase)
                    await self._checkpoint_region(frame,target['id'],phase,data,issues,checkpoints,frame_id)
                if previous is not None and data["signature"]!=previous:
                    checkpoints.append({"frame_id":frame_id,"container":target["id"],"position":position,"html":await frame.content()})
                    issues.append({"code":"virtualized_content","message":"Conteúdo do container mudou durante a rolagem; checkpoints preservados, estrutura integral não garantida.","frame_id":frame_id})
                previous=data["signature"]
                if data["top"]+data["viewport"]>=data["height"]-2:
                    reached=True;break
                position=data["top"]+max(100,int(data["viewport"]*.8))
            if not reached: issues.append({"code":"scroll_limit","message":"Rolagem limitada a 12 passos por container.","frame_id":frame_id})
        # Let reveals finish before going back up, which may undo them.
        previous=None;stable=0
        for _ in range(15):
            signature=await frame.evaluate(scripts.REVEAL,False)
            stable=stable+1 if signature==previous else 0
            previous=signature
            if signature is None or stable>=2:break
            await asyncio.sleep(.2)
        await frame.evaluate(scripts.RESET_SCROLL)

    async def _checkpoint_region(self,frame,container,phase,data,issues,checkpoints,frame_id,selector=None):
        if getattr(self,'_region_count',0)>=24:return
        self._region_count=getattr(self,'_region_count',0)+1
        try:
            selector=selector or '[data-capture-scroll="'+container+'"]'
            locator=frame.locator(selector)
            meta=await locator.evaluate('''e=>({bounds:(()=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})(),viewport:{width:innerWidth,height:innerHeight},scroll:{top:e.scrollTop,left:e.scrollLeft},fonts:[...document.fonts].map(f=>({family:f.family,status:f.status,weight:f.weight})),assets:[...e.querySelectorAll('img')].map(i=>({src:i.currentSrc,complete:i.complete,width:i.naturalWidth,height:i.naturalHeight})),text:(e.innerText||'').slice(0,16000)})''')
            # Root reference is its viewport; an internal container includes its own clip.
            image=await (frame.page.screenshot(timeout=1500) if await locator.evaluate('e=>e===document.scrollingElement') and frame==frame.page.main_frame else locator.screenshot(timeout=1500))
            used=getattr(self,'_region_bytes',0)
            if used+len(image)>8*1024*1024:raise ValueError('regional_byte_limit')
            self._region_bytes=used+len(image)
            checkpoints.append({'kind':'component' if phase=='component' else 'region','selector':selector,'frame_id':frame_id,'container':container,'phase':phase,'state_id':self._resource_state,'position':data['top'],'html':await frame.content(),'reference':meta,'screenshot':image})
        except Exception as error:issues.append({'code':'regional_reference_unavailable','frame_id':frame_id,'container':container,'phase':phase,'message':str(error)})

    def _authored_motion(self,rows):
        # A script revealing an element frame by frame fires native transitions nobody authored.
        # Replaying the fade-out of rotating content would leave it hidden for good.
        def authored(row):
            if row.get('kind')!='css-transition':return True
            key=(row.get('frame_id'),row.get('target'))
            if key in self._revealed:return False
            end=(row.get('keyframes') or [{}])[-1].get('opacity')
            return end is None or key not in self._rotating or float(end)>=.99
        return tuple(row for row in rows if authored(row))

    @_timed("documents_inclusive")
    async def _documents(self,page,raw,issues,checkpoints,scroll=True):
        # Readiness before enumerating frames includes asynchronously hydrated srcdoc.
        await self._ready(page.main_frame,issues,for_frames=True)
        from .browser_state import BrowserStatePort
        frames=list(page.frames); ids={page.main_frame:"main"}
        self.log(f"Coletando HTML de {len(frames)} documento(s), incluindo frames.")
        for index,frame in enumerate(frames):
            if frame==page.main_frame:continue
            try:
                host=await frame.frame_element()
                identity=await host.get_attribute("id") or f"frame{index:04d}"
                # Stable capture-only host association, independent of duplicate DOM ids.
                ids[frame]=f"frame{index:04d}"
                await host.evaluate("(el,id)=>el.setAttribute('data-capture-frame',id)",ids[frame])
            except Exception as error:
                issues.append({"code":"frame_inaccessible","message":str(error),"frame_url":frame.url})
        documents=[]
        for frame in frames:
            if frame not in ids:continue
            try:
                self.log(f'Documento {ids[frame]} · aguardando estabilidade'+(' e rolando conteúdo.' if scroll else '.'))
                if frame!=page.main_frame or self.options.motion_mode!='auto':await self._ready(frame,issues)
                if scroll:await self._scroll(frame,issues,checkpoints,ids[frame]);await self._ready(frame,issues)
                source_kind="network"; body=raw.get(frame.url,b"")
                base=await frame.evaluate("document.baseURI")
                if frame!=page.main_frame:
                    host=await frame.frame_element()
                    srcdoc=await host.get_attribute("srcdoc")
                    if srcdoc is not None:
                        source_kind="srcdoc";body=srcdoc.encode("utf-8")
                if not body and source_kind=="network":
                    issues.append({"code":"original_unavailable","message":"Resposta original não observada.","frame_url":frame.url})
                from .browser_state import NODES
                await frame.evaluate(NODES)
                documents.append(DocumentSnapshot(ids[frame],frame.url,base,body,await frame.content(),ids.get(frame.parent_frame),source_kind,await self._visual(frame,ids[frame],issues),captured_at=_now()))
            except Exception as error:
                if isinstance(error,asyncio.CancelledError):raise
                issues.append({"code":"frame_failed","message":str(error),"frame_url":frame.url})
        self._identity_snapshot=await BrowserStatePort(self,page,self._navigation_url,issues,lambda:1).snapshot()
        return tuple(documents)

    @_timed('motion')
    async def _motion(self,page,issues,left):
        observations=[];images=[];started=monotonic();used=0
        async def read():
            rows=[];contexts=[]
            for index,frame in enumerate(page.frames):
                frame_id='main' if frame==page.main_frame else f'frame{index:04d}'
                try:
                    data=await frame.evaluate(scripts.MOTION_READ)
                    rows.extend(dict(row,frame_id=frame_id) for row in data['observations'])
                    if data.get('truncated'):issues.append({'code':'motion_observation_limit','frame_id':frame_id,'message':'Histórico limitado a 128 efeitos por frame.'})
                    for kind in ('canvas','video'):
                        if data.get(kind):rows.append({'id':kind,'frame_id':frame_id,'kind':kind,'trigger':{'type':'load'}})
                    if data.get('unavailable'):issues.append({'code':'motion_inaccessible','frame_id':frame_id,'message':'Instrumentação indisponível neste frame.'})
                    if data['observations'] or data.get('canvas') or data.get('video'):contexts.append((frame,frame_id))
                except Exception as error:issues.append({'code':'motion_frame_failed','frame_id':frame_id,'message':str(error)})
            return rows,contexts
        observations,contexts=await read()
        self._motion_observations=observations
        self._motion_frames=images
        if not contexts:return tuple(observations),()
        action_count=0
        for frame in page.frames:
            try:action_count+=len((await frame.evaluate(scripts.DISCOVER))['actions'])
            except Exception:pass
        load_fraction=1/3 if action_count else 1
        image_limit=max(2,int(self.options.max_motion_frames*load_fraction))
        # A temporal sequence needs two images of the SAME context. Prefer visual-only
        # evidence; native effects also have declarative keyframes for offline review.
        visual={row['frame_id'] for row in observations if row.get('kind') in ('canvas','video','script-style') or row.get('unsupported_timeline')}
        contexts=sorted(contexts,key=lambda pair:pair[1] not in visual)[:max(1,image_limit//2)]
        window=min(self.options.motion_seconds*load_fraction,max(0,left()-.5))
        if window<=0:
            issues.append({'code':'motion_time_limit','message':'Sem saldo para sequência temporal.'});return tuple(observations),()
        rounds=max(2,image_limit//len(contexts))
        for step in range(rounds):
            target=started+step*window/max(1,rounds-1)
            delay=target-monotonic()
            if delay>0:await asyncio.sleep(min(delay,max(0,left()-.2)))
            for frame,frame_id in contexts:
                if len(images)>=image_limit or left()<.2:break
                try:
                    shot=await (page.screenshot(timeout=min(2000,left()*1000)) if frame==page.main_frame else (await frame.frame_element()).screenshot(timeout=min(2000,left()*1000)))
                    if used+len(shot)>self.options.max_motion_bytes:
                        self._motion_used_seconds=monotonic()-started;self._motion_used_bytes=used
                        issues.append({'code':'motion_byte_limit','frame_id':frame_id,'message':'Limite de bytes da sequência atingido.'});return tuple(observations),tuple(images)
                    used+=len(shot)
                    images.append({'frame_id':frame_id,'time_ms':round((monotonic()-started)*1000,3),'trigger':{'type':'load'},'screenshot':shot})
                except Exception as error:issues.append({'code':'motion_screenshot_failed','frame_id':frame_id,'message':str(error)})
        observations,_=await read()
        self._motion_used_seconds=monotonic()-started
        self._motion_used_bytes=used
        return tuple(observations),tuple(images)

    async def _action_image(self,page,frame,action,phase,left):
        if len(self._motion_frames)>=self.options.max_motion_frames or left()<.05:return
        assigned=getattr(self,'_assigned_motion_budget',None)
        if assigned is not None and len(self._motion_frames)>=2:return
        clip=None
        if frame!=page.main_frame:
            box=await (await frame.frame_element()).bounding_box()
            vp=page.viewport_size
            if box and vp:
                x=max(0,box['x']);y=max(0,box['y']);w=min(box['x']+box['width'],vp['width'])-x;h=min(box['y']+box['height'],vp['height'])-y
                if w>0 and h>0:clip={'x':x,'y':y,'width':w,'height':h}
        shot=await page.screenshot(clip=clip,animations='allow',timeout=max(1,min(2000,left()*1000)))
        if self._motion_used_bytes+len(shot)>(assigned[1] if assigned is not None else self.options.max_motion_bytes):
            self._evidence.bundle['gaps'].append({'code':'motion_byte_limit','context_id':action['context_id'],'reason':'sequence_budget'})
            return
        self._motion_used_bytes+=len(shot)
        self._motion_frames.append({'frame_id':action['context_id'].rsplit('/',1)[-1],
            'time_ms':round((monotonic()-self._action_started)*1000,3),'trigger':{'type':action['type'],'element_ref':action.get('trigger_ref',action['element_ref'])},
            'action_id':action['id'],'context_id':action['context_id'],'state_id':action['state_id'],'phase':phase,'region':clip,'screenshot':shot})

    async def _before_action(self,page,frame,action,left):
        self._action_started=monotonic();self._action_budget_started=self._action_started;self._action_window=0
        assigned=getattr(self,'_assigned_motion_budget',None)
        if assigned is not None:
            self._action_window=assigned[0]
            if self._action_window:await self._action_image(page,frame,action,'before',left)
            return
        key=(action['frame_ref'],action['kind'])
        seconds=max(0,self.options.motion_seconds-self._motion_used_seconds)
        if len(self._motion_frames)+2<=self.options.max_motion_frames and seconds>.08 and key not in self._motion_sampled_groups:
            self._motion_sampled_groups.add(key)
            slots=max(1,(self.options.max_motion_frames-len(self._motion_frames))//2)
            self._action_window=min(seconds,seconds/slots)
            await self._action_image(page,frame,action,'before',left)

    async def _observe_action(self,page,port,action,issues,left):
        frame=port.target[0]
        delay=self._action_window-(monotonic()-self._action_budget_started)
        if delay>0:await asyncio.sleep(min(delay,max(0,left()-.1)))
        if self._action_window:
            await self._action_image(page,frame,action,'after',left)
            elapsed=monotonic()-self._action_budget_started
            assigned=getattr(self,'_assigned_motion_budget',None)
            self._motion_used_seconds+=min(elapsed,assigned[0]) if assigned is not None else elapsed
        else:
            pause=0 if hasattr(self,'_assigned_motion_budget') else min(.05,left(),max(0,self.options.motion_seconds-self._motion_used_seconds))
            if pause>0:
                await asyncio.sleep(pause);self._motion_used_seconds+=pause
        from .component_evidence import build_action_motion
        await self._collect_action_motion(page,action)

    async def _collect_action_motion(self,page,action):
        from .component_evidence import build_action_motion
        for fi,f in enumerate(page.frames):
            data=await f.evaluate(scripts.MOTION_READ)
            source=[r for r in data['observations'] if r.get('action_id')==action['id']]
            frame_id='main' if fi==0 else f'frame{fi:04d}'
            rows=[dict(r,id=action['id']+'-'+r['id'],state_id=action['state_id'],frame_id=frame_id) for r in source]
            images=[r for r in self._motion_frames if r.get('action_id')==action['id'] and r['frame_id']==frame_id]
            normalized=build_action_motion(dict(action,context_id='/'.join(('p0001',self._evidence.mode,action['state_id'],frame_id))),rows,frames=images)
            ids={r['id'] for r in normalized['observations']}
            self._state_motion[:]=[r for r in self._state_motion if r['id'] not in ids]+normalized['observations']
            existing=self._evidence.bundle['motion']['observations']
            existing[:]=[r for r in existing if r['id'] not in ids]+normalized['observations']
            sequences=self._evidence.bundle['motion'].setdefault('sequences',[])
            sequences[:]=[r for r in sequences if not(r.get('action_id')==action['id'] and r.get('frame_id')==frame_id)]+normalized['sequences']
            if rows and not images:self._evidence.bundle['gaps'].append({'code':'motion_sequence_incomplete','context_id':action['context_id'],'reason':'shared_motion_budget'})

    @_timed("screenshots")
    async def _screenshot(self,page,left,issues):
        self.log('Salvando screenshot do estado atual.')
        try:return await page.screenshot(full_page=True,timeout=left()*1000)
        except Exception as error:
            issues.append({"code":"screenshot_failed","message":str(error)})
            return b""

    @_timed("styles")
    async def _styles(self,page,issues):
        self.log('Extraindo estilos aplicados aos elementos e pseudo-elementos.')
        observed=[]
        for index,frame in enumerate(page.frames):
            try:
                result=await frame.evaluate(scripts.STYLES)
                self.performance['counters']['style_cache_hits' if result.get('cache_hit') else 'style_full_reads']=self.performance['counters'].get('style_cache_hits' if result.get('cache_hit') else 'style_full_reads',0)+1
                observed.extend(dict(item,frame_id="main" if index==0 else f"frame{index:04d}") for item in result["observations"])
                if result["truncated"]:issues.append({"code":"style_limit","message":"Estilos limitados a 2000 elementos por frame."})
            except Exception as error:issues.append({"code":"styles_failed","message":str(error)})
        self._evidence.add(self._identity_snapshot,observed,self._resource_state,
                           getattr(self,'_current_action',None) if self._resource_state!='initial' else None)
        if self._resource_state=='initial':
            chosen=set()
            for fi,frame in enumerate(page.frames):
                frame_id='main' if fi==0 else f'frame{fi:04d}'
                nodes=next((f['nodes'] for f in self._identity_snapshot['frames'] if f['ref']==frame_id),[])
                for node in nodes:
                    kind=node.get('tag')
                    if kind not in ('button','article','svg','nav','input') or kind in chosen or len(chosen)>=4:continue
                    try:
                        locator=frame.locator(node['selector']);box=await locator.bounding_box()
                        if not box or box['width']<=0 or box['height']<=0 or box['y']+box['height']>page.viewport_size['height']:continue
                        await self._checkpoint_region(frame,None,'component',{'top':0},issues,self._checkpoints,frame_id,selector=node['selector'])
                        chosen.add(kind)
                    except Exception:pass
        return tuple(observed)

    @_timed("states_inclusive")
    async def _states(self,page,url,mode,raw,issues,checkpoints,left):
        from .capture import StateSnapshot
        from .browser_state import BrowserStatePort
        from .restoration import restore_state,RestorationFailures
        baseline_port=BrowserStatePort(self,page,url,issues,left)
        reference=await baseline_port.snapshot()
        reference['responses']=self._ledger.responses
        candidates=[];states=self._states_observed
        for fi,frame in enumerate(page.frames):
            try:
                discovery=await frame.evaluate(scripts.DISCOVER)
                for ignored in discovery["ignored"]:
                    states.append(StateSnapshot(f"ignored{len(states):04d}",dict(ignored,frame_index=fi),status="ignored",reason=ignored["reason"]))
                for action in discovery['actions']:
                    fref='main' if fi==0 else f'frame{fi:04d}'
                    ref=await frame.locator(action['selector']).get_attribute('data-capture-node')
                    if ref:candidates.append(dict(action,frame_index=fi,frame_ref=fref,element_ref=ref))
            except Exception as error:issues.append({"code":"state_discovery_failed","message":str(error)})
        self.log(f"Descobertos {len(candidates)} estados candidatos; limite {self.options.max_states}.")
        applicable=[]
        for action in candidates:
            if mode=="mobile" and action["type"]=="hover":
                states.append(StateSnapshot(f"na{len(states):04d}",action,status="not_applicable",reason="Perfil sem hover."));continue
            applicable.append(action)
        from .browser_state import select_actions
        selected,omitted=select_actions(applicable,self.options.max_states)
        for action in omitted:states.append(StateSnapshot(f"limit{len(states):04d}",action,status="ignored",reason="state_limit"))
        if len(selected)<len([a for a in candidates if not(mode=="mobile" and a["type"]=="hover")]):
            issues.append({"code":"state_limit","message":"Limite de estados adicionais atingido."})
        # Block all business requests and navigation before any exploration. Each action reloads initial.
        await page.context.add_init_script(scripts.READ_ONLY.replace("() => {","{",1))
        self._exploring=True
        for index,action in enumerate(selected):
            state_id=f"s{index+1:04d}"
            action.update(id=state_id,type=action['type'],state_id=state_id,
                          context_id='/'.join(('p0001',mode,state_id,action['frame_ref'])))
        if self._effective_degree>1 and len(selected)>1:
            if self._capture_tasks:await asyncio.gather(*self._capture_tasks)
            from .parallel_states import capture_states
            return await capture_states(self,page,url,mode,selected,reference,raw,issues,checkpoints,left)
        restoration_failures=RestorationFailures()
        for index,action in enumerate(selected):
            self.log(f"Estado {index+1}/{len(selected)} · {mode} · {action['type']} · restaurando página e aplicando interação.")
            state_id=action['id']
            if restoration_failures.blocked(action['frame_ref']):
                states.append(StateSnapshot(state_id,action,status='ignored',reason='restoration_repeated_failure'))
                issues.append({'code':'restoration_repeated_failure','state_id':state_id,'message':'Ações dependentes de frame com restauração repetidamente indisponível ficaram pendentes.'})
                continue
            state=await self._state(page,url,mode,action,reference,raw,issues,checkpoints,left)
            states.append(state)
            result=action.get('restoration',{})
            if result.get('status')=='captured':restoration_failures.reset(action['frame_ref'])
            elif result:restoration_failures.record(action['frame_ref'],result.get('reason','unknown'))
        return tuple(states)

    async def _state(self,page,url,mode,action,reference,raw,issues,checkpoints,left):
        from .capture import StateSnapshot
        from .browser_state import BrowserStatePort
        from .restoration import restore_state
        state_id=action['id']
        self._current_action=action
        self._resource_state=state_id
        try:
            port=BrowserStatePort(self,page,url,issues,left,reference,action)
            result=await restore_state(reference,action,port=port,remaining_seconds=left())
            action['restoration']={k:result[k] for k in ('status','frame_ref','node_ref','reason') if k in result}
            if result.get('status')!='captured':
                raise ValueError('Restauração: '+result.get('reason','indisponível'))
            action['context_id']='/'.join(('p0001',mode,state_id,result['frame_ref']))
            if self.options.motion_mode=='auto':
                await self._observe_action(page,port,action,issues,left)
            docs=await self._documents(page,raw,issues,checkpoints,scroll=False)
            shot=await self._screenshot(page,left,issues)
            styles=await self._styles(page,issues)
            if self.options.motion_mode=='auto':await self._collect_action_motion(page,action)
            return StateSnapshot(state_id,action,docs,shot,styles,status="captured" if shot else "failed",reason=None if shot else "screenshot_missing")
        except Exception as error:
            self.log(f"Estado {state_id} não obtido: {error}")
            issues.append({"code":"state_failed","message":str(error),"state_id":state_id})
            return StateSnapshot(state_id,action,status="failed",reason=str(error))
        finally:self._restore_policy=None

    async def _open_page(self,browser,url,mode,left,deadline,resources,tasks,raw,issues,storage_state=None):
        """Install the same capture instrumentation and guards in one owned context."""
        context=None
        await self._context_limit.acquire()
        try:
            config=profile(self._playwright,mode,self.options.device_name)
            if storage_state is not None:config['storage_state']=storage_state
            context=await browser.new_context(**config,service_workers="block")
            self._leased_contexts.add(context)
            context.set_default_timeout(min(10000,left()*1000))
            await context.add_init_script(scripts.INSTRUMENT)
            if self.options.motion_mode=='auto':await context.add_init_script(scripts.MOTION_INSTRUMENT)
            page=await context.new_page()
            async def guard(route):
                from .capture import url_origin,canonical_url
                target_origin=url_origin(route.request.url)
                external_navigation=self.allowed_origin and route.request.is_navigation_request() and route.request.frame==page.main_frame and target_origin!=self.allowed_origin
                unsafe=self._exploring and (route.request.method not in ("GET","HEAD") or route.request.resource_type in ("xhr","fetch","ping") or (route.request.is_navigation_request() and route.request.frame==page.main_frame and canonical_url(route.request.url)!=canonical_url(self._navigation_url)))
                if self._exploring and self._restore_policy and not external_navigation and monotonic()<deadline:
                    decision=self._restore_policy(self._ledger.request(route.request))
                    if decision['decision']=='fulfill':
                        await route.fulfill(status=decision['status'],body=decision['body'],content_type=decision['content_type'])
                        return
                if not self._exploring and not external_navigation and monotonic()<deadline:
                    decision=self._ledger.cached(route.request)
                    if decision['decision']=='fulfill':
                        await route.fulfill(status=decision['status'],body=decision['body'],content_type=decision['content_type'])
                        return
                if monotonic()>=deadline or external_navigation or unsafe:
                    await route.abort()
                else:await route.continue_()
            await context.route("**/*",guard)
            cdp=await context.new_cdp_session(page)
            root_frame=(await cdp.send("Page.getFrameTree"))["frameTree"]["frame"]["id"]
            async def navigation_guard(event):
                from .capture import url_origin,canonical_url
                request=event["request"];target=request["url"]
                external=event["frameId"]==root_frame and self.allowed_origin and url_origin(target)!=self.allowed_origin
                unsafe=self._exploring and event["frameId"]==root_frame and canonical_url(target)!=canonical_url(self._navigation_url)
                if monotonic()>=deadline or external or unsafe:
                    issues.append({"code":"navigation_refused","message":"Navegação fora do escopo ou orçamento recusada antes do envio.","url":target})
                    await cdp.send("Fetch.failRequest",{"requestId":event["requestId"],"errorReason":"BlockedByClient"})
                else:await cdp.send("Fetch.continueRequest",{"requestId":event["requestId"]})
            cdp.on("Fetch.requestPaused",navigation_guard)
            await cdp.send("Fetch.enable",{"patterns":[{"urlPattern":"*","resourceType":"Document","requestStage":"Request"}]})
            self._navigation_url=url
            async def save(response,state_id):
                request=response.request
                if 300<=response.status<400:return
                chain=[];original=request
                while original is not None:
                    chain.append(original.url);original=original.redirected_from
                if request.resource_type not in ("document","stylesheet","image","font","media","script","xhr","fetch"):return
                try:
                    content_type=response.headers.get("content-type","application/octet-stream")
                    if request.resource_type=="font" and content_type.lower().startswith("text/") and response.url.startswith(("http:","https:")):
                        # Chromium's inspector decodes a body labelled as text and corrupts the
                        # font, so ask again for the raw bytes.
                        again=await context.request.get(response.url,headers=request.headers,timeout=min(10000,left()*1000))
                        if not again.ok:raise ValueError(f"Fonte não obtida novamente: HTTP {again.status}")
                        body=await again.body()
                        content_type=next((kind for magic,kind in FONT_SIGNATURES if body.startswith(magic)),content_type)
                    else:body=await response.body()
                    body_path=None if request.resource_type=='document' else self._save_body(body)
                    if state_id=='initial':self._ledger.record(request,body,content_type,response.status,headers=response.headers,body_path=body_path)
                    if request.resource_type=="document":raw[response.url]=body
                    else:resources.append(ResourceSnapshot(chain[-1],None,content_type,response.status,body_path=body_path,state_id=state_id,final_url=response.url,aliases=tuple(chain)))
                except Exception as error:
                    issues.append({"code":"response_failed","resource_url":response.url,"message":str(error)})
            def schedule(response):
                task=asyncio.create_task(save(response,self._resource_state));tasks.add(task);task.add_done_callback(tasks.discard)
            page.on("response",schedule)
            page.on("requestfailed",lambda request:issues.append({"code":"request_failed","resource_url":request.url,"message":request.failure or "Falha"}) if request.resource_type in ("document","image","font","stylesheet") else None)
            return context,page,config
        except BaseException:
            if context is not None:await self._close_context(context)
            else:self._context_limit.release()
            raise

    async def _capture(self,url,mode,remaining_seconds):
        resources=[];tasks=set();raw={};issues=[];checkpoints=[];browser=None;context=None;latest=None
        self._capture_resources=resources;self._capture_tasks=tasks
        self._checkpoints=checkpoints;self._region_count=0;self._region_bytes=0
        self._exploring=False
        self._restore_policy=None
        from .resource_ledger import ResourceLedger
        import uuid
        self._ledger=ResourceLedger(uuid.uuid4().hex)
        from .component_evidence import EvidenceCollector
        self._evidence=EvidenceCollector(self._ledger.partition,mode)
        self._resource_state="initial"
        self._representations=[]
        self._revealed=set()
        self._rotating=set()
        self._states_observed=[]
        self._state_motion=[]
        self._motion_observations=[]
        self._motion_frames=[]
        self._motion_used_seconds=0
        self._motion_used_bytes=0
        self._motion_sampled_groups=set()
        deadline=monotonic()+remaining_seconds
        def left():return max(.001,deadline-monotonic())
        try:
            async with asyncio.timeout(left()):
                self._launch_timeout=min(30000,max(1,(left()-.25)*1000))
                self._runtime_owner._launch_timeout=self._launch_timeout
                self.log(f"Preparando navegador da captura · {mode}.")
                browser=await self._session.get()
                self._playwright=self._runtime_owner._playwright
                try:
                    context,page,config=await self._open_page(browser,url,mode,left,deadline,resources,tasks,raw,issues)
                    self.log(f"Navegando para {url}")
                    response=await page.goto(url,wait_until="domcontentloaded",timeout=left()*1000)
                    self.log(f"Página respondeu · HTTP {response.status if response else 'sem resposta'} · aguardando recursos.")
                    if response is None or response.status>=400:
                        return PageSnapshot(url,page.url,mode,(),useful=False,issues=("HTTP "+str(response.status if response else "navigation"),))
                    from .capture import url_origin
                    self.allowed_origin=self.allowed_origin or url_origin(page.url)
                    initial_ready=getattr(self,'_initial_origin_ready',None)
                    if initial_ready is not None:
                        self._runtime_owner.allowed_origin=self.allowed_origin
                        initial_ready.set()
                    self._navigation_url=page.url
                    if tasks:await asyncio.gather(*tasks)
                    self.log(f"Recursos iniciais recebidos: {len(resources)}. Verificando conteúdo útil.")
                    text=(await page.locator("body").inner_text()).strip()
                    title=(await page.title()).lower()
                    blocked=any(label in title for label in ("access denied","just a moment","attention required","403 forbidden","404 not found"))
                    useful=not blocked and bool(text or await page.locator("img,canvas,svg,iframe,video").count())
                    if not useful and not blocked:
                        # A stable empty shell can be waiting for its preview payload.
                        # Geometry stabilization alone must not end that acquisition.
                        self.log('Aguardando conteúdo útil da hidratação, incluindo frames tardios.')
                        hydration_started=monotonic()
                        try:
                            await page.wait_for_function("() => !!(document.body?.innerText?.trim() || document.querySelector('img,canvas,svg,iframe,video'))",timeout=min(30000,left()*1000))
                        except Exception as error:
                            issues.append({'code':'hydration_wait_limit','message':str(error)})
                        finally:
                            stages=self.performance['stages_seconds'];stages['hydration_wait']=round(stages.get('hydration_wait',0)+monotonic()-hydration_started,6)
                        await self._ready(page.main_frame,issues)
                        text=(await page.locator("body").inner_text()).strip()
                        useful=bool(text or await page.locator("img,canvas,svg,iframe,video").count())
                    if not useful:return PageSnapshot(url,page.url,mode,(),useful=False,issues=("blocked_or_empty",))
                    # Early useful checkpoint survives later timeout; no extra IO after cancellation.
                    initial=DocumentSnapshot("main",page.url,await page.evaluate("document.baseURI"),raw.get(page.url,b""),await page.content(),captured_at=_now())
                    latest=PageSnapshot(url,page.url,mode,(initial,),tuple(resources))
                    latest=replace(latest,screenshot=await self._screenshot(page,left,issues))
                    documents=await self._documents(page,raw,issues,checkpoints)
                    latest=replace(latest,documents=documents,viewport=config['viewport'])
                    motion=();motion_frames=()
                    if self.options.motion_mode=='auto':
                        motion,motion_frames=await self._motion(page,issues,left)
                        # Markers observed late must be included in the sanitized derivative.
                        refreshed=[]
                        for doc in documents:
                            frame=page.main_frame if doc.document_id=='main' else next((f for i,f in enumerate(page.frames) if f'frame{i:04d}'==doc.document_id),None)
                            refreshed.append(replace(doc,rendered_html=await frame.content(),visual_html=await self._visual(frame,doc.document_id,issues)) if frame else doc)
                        documents=tuple(refreshed)
                        motion=self._authored_motion(motion)
                    if tasks:await asyncio.gather(*tasks)
                    links=tuple(await page.locator("a[href]").evaluate_all("(els)=>els.map(e=>e.href)"))
                    latest=PageSnapshot(url,page.url,mode,documents,tuple(resources),links,tuple(issues),screenshot=await self._screenshot(page,left,issues),
                        viewport=config["viewport"],device_name=self.options.device_name or (DEFAULT_MOBILE_DEVICE if mode=="mobile" else None),checkpoints=tuple(checkpoints),motion=motion,motion_frames=motion_frames)
                    initial_styles=await self._styles(page,issues)
                    if motion:
                        from .component_evidence import build_action_motion
                        for frame_id in dict.fromkeys(r.get('frame_id','main') for r in motion):
                            load={'id':'load','type':'load','state_id':'initial','context_id':'/'.join(('p0001',mode,'initial',frame_id))}
                            bundle=build_action_motion(load,[r for r in motion if r.get('frame_id','main')==frame_id])
                            self._evidence.bundle['motion']['observations'].extend(bundle['observations'])
                    latest=replace(latest,styles=initial_styles)
                    states=await self._states(page,page.url,mode,raw,issues,checkpoints,left)
                    if tasks:await asyncio.gather(*tasks)
                    latest=replace(latest,states=states,styles=initial_styles,checkpoints=tuple(checkpoints),resources=tuple(resources),issues=tuple(issues),representations=tuple(self._representations),motion=motion+tuple(self._state_motion),motion_frames=tuple(self._motion_frames),component_evidence=self._evidence.finish(states))
                    return latest
                finally:
                    for key,value in self._ledger.counters.items():
                        counters=self.performance['counters'];counters[key]=counters.get(key,0)+value
                    for task in tasks:task.cancel()
                    if tasks:await asyncio.gather(*tasks,return_exceptions=True)
                    if context:await self._close_context(context)
        except (TimeoutError,asyncio.TimeoutError):
            self.log("Tempo de captura esgotado; retornando as evidências disponíveis.")
            if latest:return replace(latest,states=tuple(self._states_observed),component_evidence=self._evidence.finish(self._states_observed),representations=tuple(self._representations),resources=tuple(resources),motion=self._authored_motion(self._motion_observations)+tuple(self._state_motion),motion_frames=tuple(self._motion_frames),issues=tuple(issues)+({"code":"time_limit","message":"Orçamento de captura esgotado."},))
            return PageSnapshot(url,url,mode,(),useful=False,issues=("time_limit",))
