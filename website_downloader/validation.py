"""Offline verification on an isolated local origin, with external network blocked."""
import asyncio
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit
from PIL import Image,ImageChops
from playwright.async_api import async_playwright
from .browser_capture import profile
from .artifact_store import confined

def compare_images(source,offline,diff_path):
    with Image.open(source) as source_image,Image.open(offline) as offline_image:
        a=source_image.convert("RGB");b=offline_image.convert("RGB")
        dimensions={"source":list(a.size),"offline":list(b.size)}
        if a.size!=b.size:
            # Do not resize either input. Padding only makes the mismatch inspectable.
            size=(max(a.width,b.width),max(a.height,b.height))
            aa=Image.new("RGB",size,"magenta");bb=Image.new("RGB",size,"magenta")
            aa.paste(a,(0,0));bb.paste(b,(0,0));a,b=aa,bb
        difference=ImageChops.difference(a,b)
        difference.save(diff_path)
        bounds=difference.getbbox()
        return {"dimensions":dimensions,"different_dimensions":dimensions["source"]!=dimensions["offline"],"difference_bounds":list(bounds) if bounds else None,"identical":bounds is None and dimensions["source"]==dimensions["offline"]}

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def translate_path(self,path):
        result=Path(super().translate_path(path)).resolve()
        if not result.is_relative_to(Path(self.directory).resolve()):
            return str(Path(self.directory)/"__refused__")
        return str(result)

class OfflineValidator:
    def __init__(self,log_callback=None):
        self.log=log_callback or (lambda _:None)

    def validate(self,output_dir,remaining_seconds):
        if remaining_seconds<1:
            return {"status":"not_run","reason":"time_limit","contexts":[]}
        root=Path(output_dir).resolve()
        report=json.loads((root/"capture-report.json").read_text(encoding="utf-8"))
        server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(QuietHandler,directory=str(root)))
        server.daemon_threads=True
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            return asyncio.run(self._validate(root,report,f"http://127.0.0.1:{server.server_port}",remaining_seconds))
        finally:
            server.shutdown();server.server_close();thread.join()

    async def _validate(self,root,report,origin,remaining_seconds):
        result={"status":"passed","contexts":[],"blocked_requests":[],"missing_files":[],"errors":[],"visual_differences":[]}
        deadline=monotonic()+remaining_seconds
        def left():return max(.001,deadline-monotonic())
        try:
            async with asyncio.timeout(left()):
                async with async_playwright() as pw:
                    browser=await pw.chromium.launch(timeout=min(30000,max(1,(left()-.25)*1000)))
                    try:
                        jobs=[(page_info,mode,data,state) for page_info in report['pages'] for mode,data in page_info['modes'].items() for state in data['states'] if state['status']=='captured']
                        degree=report.get('options',{}).get('parallelism',1)
                        degree=min(degree,report.get('performance',{}).get('counters',{}).get('parallelism_effective',degree))
                        completed={}
                        async def one(index,job):
                            value=await self._validate_state(browser,pw,root,report,origin,deadline,left,*job)
                            completed[index]=value
                        if degree<=1:
                            try:
                                for index,job in enumerate(jobs):await one(index,job)
                            finally:
                                for index in sorted(completed):
                                    for key,rows in completed[index].items():result[key].extend(rows)
                        else:
                            slots=asyncio.Semaphore(degree)
                            async def limited(index,job):
                                async with slots:await one(index,job)
                            tasks=[asyncio.create_task(limited(index,job)) for index,job in enumerate(jobs)]
                            try:await asyncio.gather(*tasks)
                            finally:
                                for task in tasks:
                                    if not task.done():task.cancel()
                                await asyncio.gather(*tasks,return_exceptions=True)
                                for index in sorted(completed):
                                    for key,rows in completed[index].items():result[key].extend(rows)
                        await self._validate_motion(browser,pw,root,report,origin,left,result)
                    finally:await browser.close()
        except (TimeoutError,asyncio.TimeoutError):
            result["status"]="partial";result["reason"]="time_limit"
        except Exception as error:
            result["status"]="failed";result["errors"].append(str(error))
        if not result["contexts"] and result["status"]=="passed":
            result["status"]="not_run";result["reason"]="Nenhum estado com screenshot de referência."
        if result["status"]=="passed" and (result["blocked_requests"] or result["missing_files"] or result["errors"] or any(c["status"]!="passed" for c in result["contexts"])):
            result["status"]="partial"
        return result

    async def _validate_state(self,browser,pw,root,report,origin,deadline,left,page_info,mode,data,state):
        local={key:[] for key in ('contexts','blocked_requests','missing_files','errors','visual_differences')}
        self.log(f"Validação offline · {page_info['id']} · {mode} · {state['id']}")
        context=await browser.new_context(**profile(pw,mode,data.get("device_name")),service_workers="block",java_script_enabled=False)
        entry={"page_id":page_info["id"],"mode":mode,"state_id":state["id"],"status":"passed"}
        try:
            async def guard(route):
                parsed=urlsplit(route.request.url)
                if route.request.url.startswith(origin+"/") and monotonic()<deadline:
                    await route.continue_()
                elif parsed.scheme in ("data","about"):
                    await route.continue_()
                else:
                    local["blocked_requests"].append({"url":route.request.url,**entry})
                    await route.abort()
            await context.route("**/*",guard)
            page=await context.new_page()
            page.on("pageerror",lambda error:local["errors"].append(str(error)))
            page.on("response",lambda response:local["missing_files"].append(response.url) if response.status>=400 else None)
            page.on("console",lambda message:local["errors"].append(message.text) if message.type=="error" else None)
            path=state["documents"][0]["offline_path"]
            confined(root,path)
            await page.goto(origin+"/"+path,wait_until="load",timeout=left()*1000)
            await page.evaluate("() => document.fonts.ready.then(()=>true)")
            offline=f"screenshots/{page_info['id']}/{mode}/{state['id']}-offline.png"
            diff=f"screenshots/{page_info['id']}/{mode}/{state['id']}-diff.png"
            await page.screenshot(path=str(confined(root,offline)),full_page=True,timeout=left()*1000)
            source=state.get("screenshot_path")
            entry.update(offline_path=offline,diff_path=diff)
            if source and confined(root,source).is_file():
                comparison=compare_images(confined(root,source),confined(root,offline),confined(root,diff))
                entry["comparison"]=comparison
                if not comparison["identical"]:
                    entry["status"]="partial"
                    local["visual_differences"].append(dict(entry))
            else:
                entry["status"]="partial";entry["reason"]="source_screenshot_missing"
            regions=await self._validate_regions(page,root,report,page_info,mode,state,origin,left)
            if regions:
                entry['regions']=regions
                if any(r['status']!='passed' for r in regions):entry['status']='partial'
            dynamic=await page.evaluate("() => document.getAnimations().filter(a=>a.playState==='running').map(a=>({target:a.effect?.target?.tagName,reason:'animation'}))")
            if dynamic:
                entry["variable_regions"]=dynamic;entry["status"]="partial"
            local["contexts"].append(entry)
        except Exception as error:
            entry["status"]="failed";entry["reason"]=str(error);local["contexts"].append(entry);local["errors"].append(str(error))
        finally:await context.close()
        return local

    async def _validate_regions(self,page,root,report,page_info,mode,state,origin,left):
        from .component_validation import compare_region,REGION_METADATA
        rows=[]
        checkpoints=[c for c in report.get('checkpoints',[]) if c.get('reference') and c.get('page_id')==page_info['id'] and c.get('mode')==mode and c.get('state_id','initial')==state['id']]
        for index,checkpoint in enumerate(checkpoints):
            row={k:checkpoint.get(k) for k in ('kind','frame_id','container','phase','selector')};row['status']='unverified';rows.append(row)
            try:
                doc=next(d for d in state['documents'] if d['id']==checkpoint['frame_id'])
                frame=next(f for f in page.frames if urlsplit(f.url).path.lstrip('/')==doc['offline_path'])
                locator=frame.locator(checkpoint['selector'])
                if await locator.count()!=1:raise ValueError('region_target_missing_or_ambiguous')
                if checkpoint.get('container') is not None:await locator.evaluate('(e,y)=>e.scrollTop=y',checkpoint['position'])
                row.update(compare_region(checkpoint['reference'],await locator.evaluate(REGION_METADATA)))
                if checkpoint.get('screenshot_path'):
                    path=f"checkpoints/{page_info['id']}/{mode}/validated-{state['id']}-{index:04d}.png"
                    root_scroll=await locator.evaluate('e=>e===document.scrollingElement') and frame==page.main_frame
                    await (page.screenshot(path=str(confined(root,path)),timeout=min(2000,left()*1000)) if root_scroll else locator.screenshot(path=str(confined(root,path)),timeout=min(2000,left()*1000)))
                    diff=path.replace('.png','-diff.png');row['comparison']=compare_images(confined(root,checkpoint['screenshot_path']),confined(root,path),confined(root,diff));row['diff_path']=diff
                    if not row['comparison']['identical']:row['status']='partial';row.setdefault('gaps',[]).append('regional_visual_difference')
            except Exception as error:row['reason']=str(error)
        # Every discovered scroll container has an explicit start/middle/end denominator.
        for container in dict.fromkeys((c['frame_id'],c.get('container')) for c in checkpoints if c.get('kind')=='region'):
            observed={c.get('phase') for c in checkpoints if (c['frame_id'],c.get('container'))==container}
            for phase in ('start','middle','end'):
                if phase not in observed:rows.append({'frame_id':container[0],'container':container[1],'phase':phase,'status':'unverified','reason':'source_region_not_reached'})
        return rows

    async def _validate_motion(self,browser,pw,root,report,origin,left,result):
        """Separate JS-on context; verify interpolation on real targets, never source JS."""
        from .artifact_store import atomic_json
        from .component_evidence import read_component_evidence
        from .component_validation import compare_temporal
        descriptor=report.get('extensions',{}).get('component_evidence');evidence=None
        if descriptor:
            try:evidence=read_component_evidence(root,descriptor)
            except ValueError:pass
        results=[]
        for page_info in report['pages']:
            for mode,data in page_info['modes'].items():
                motion=data.get('motion')
                if not motion:continue
                entry={'page_id':page_info['id'],'mode':mode,'effects':[],'blocked_requests':[],'errors':[]}
                results.append(entry)
                candidates=[r for r in motion['observations'] if r['status']=='replay_candidate']
                if candidates and left()>.2:
                    context=await browser.new_context(**profile(pw,mode,data.get('device_name')),service_workers='block',java_script_enabled=True)
                    try:
                        async def guard(route):
                            if route.request.url.startswith(origin+'/') and route.request.method in ('GET','HEAD') and route.request.resource_type not in ('xhr','fetch','websocket'):
                                await route.continue_()
                            elif urlsplit(route.request.url).scheme in ('about','data'):await route.continue_()
                            else:entry['blocked_requests'].append(route.request.url);await route.abort()
                        await context.route('**/*',guard)
                        page=await context.new_page()
                        page.on('pageerror',lambda error:entry['errors'].append(str(error)))
                        for state in data['states']:
                            if not state.get('documents') or not any(r.get('state_id','initial')==state['id'] for r in candidates):continue
                            path=state['documents'][0]['offline_path'];confined(root,path)
                            await page.goto(origin+'/'+path,wait_until='load',timeout=left()*1000)
                            # Freeze two times on actual targets to prove interpolation.
                            for frame in page.frames:
                                frame_path=urlsplit(frame.url).path.lstrip('/')
                                doc=next((d for d in state['documents'] if d['offline_path']==frame_path),None)
                                refs={r['id']:r for r in (evidence or {}).get('motion',{}).get('observations',[]) if r.get('frame_id')==(doc['id'] if doc else None) and r.get('state_id','initial')==state['id']}
                                verified=await frame.evaluate("""async refs => {
                                  const api=window.__captureMotion;if(!api)return [];
                                  for(const e of api.entries){
                                    if(e.row.trigger.type==='hover')(e.triggerTarget||e.target).dispatchEvent(new Event('mouseenter'));
                                    if(e.row.trigger.type==='focus')(e.triggerTarget||e.target).dispatchEvent(new Event('focus'));
                                    if(e.row.trigger.type==='click')(e.triggerTarget||e.target).dispatchEvent(new Event('click'));
                                    if(e.row.trigger.type==='scroll'){
                                      const t=e.row.trigger;
                                      const root=t.container==='root'?document.scrollingElement:document.querySelector(`[data-capture-scroll="${t.container}"]`);
                                      if(root){root.scrollTop=t.position;(root===document.scrollingElement?document:root).dispatchEvent(new Event('scroll'));}
                                    }
                                  }
                                  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
                                  return api.entries.map(e=>{
                                    // Historical effects sharing properties are verified
                                    // independently, rather than masking one another.
                                    api.entries.filter(other=>other!==e).forEach(other=>other.animation.cancel());
                                    const keys=Object.keys(e.row.keyframes[0]).filter(k=>!['offset','easing'].includes(k));
                                    const read=()=>JSON.stringify(keys.map(k=>getComputedStyle(e.target)[k]));
                                    e.animation.pause();e.animation.currentTime=e.row.timing.delay+e.row.timing.duration*.13;const before=read();
                                    e.animation.currentTime=e.row.timing.delay+e.row.timing.duration*.73;const after=read();
                                    const reference=refs[e.row.id],samples=(reference?.samples||[]).filter(s=>typeof s.animation_time_ms==='number').map(s=>{e.animation.currentTime=s.animation_time_ms;return {animation_time_ms:s.animation_time_ms,values:Object.fromEntries(keys.map(k=>[k,getComputedStyle(e.target,e.row.pseudo||null)[k]]))}});
                                    return {id:e.row.id,changed:before!==after,trigger_verified:e.triggered,before,after,samples};
                                  });
                                }""",refs)
                                for v in verified:
                                    if v['id'] in refs:
                                        source=refs[v['id']];source['validation']=compare_temporal(source,v['samples'],trigger_verified=v['trigger_verified'])
                                        source['status']='reproduced' if source['validation']['status']=='passed' else 'unverified'
                                entry['effects'].extend(dict(v,frame_id=doc['id'] if doc else 'unknown',state_id=state['id']) for v in verified)
                        for row in candidates:
                            proof=next((v for v in entry['effects'] if v['id']==row['id'] and v['frame_id']==row['frame_id'] and v['state_id']==row.get('state_id','initial') and v['changed'] and v['trigger_verified']),None)
                            # Other blocked resources remain global quality gaps; a local
                            # target's verified change is still a fact with network denied.
                            row['status']='reproduced' if proof and not entry['errors'] else 'unverified'
                            row['reason']='offline_trigger_and_property_interpolation_verified' if row['status']=='reproduced' else 'offline_change_not_verified'
                            row['proof_level']='trigger_and_interpolation';row['fidelity']='see_component_evidence_temporal_validation' if evidence else 'unverified_without_source_phases'
                    except Exception as error:
                        entry['errors'].append(str(error))
                        for row in candidates:row['status']='unverified';row['reason']='offline_validation_failed'
                    finally:await context.close()
                else:
                    for row in candidates:row['status']='unverified';row['reason']='time_limit'
                motion['validation']={'status':('passed' if candidates else 'evidence_only') if not entry['errors'] and not entry['blocked_requests'] and all(r['status']=='reproduced' for r in candidates) else 'partial','effects':entry['effects'],'errors':entry['errors'],'blocked_requests':entry['blocked_requests']}
                entry['status']=motion['validation']['status']
                atomic_json(confined(root,motion['manifest_path']),{k:v for k,v in motion.items() if k not in ('manifest_path','preview_path')})
        if results:result['motion']=results
        if evidence:
            import hashlib
            rows=evidence['motion']['observations']
            evidence['motion']['validation']={'status':'passed' if rows and all(r.get('validation',{}).get('status')=='passed' for r in rows) else 'partial','effects':[{k:r[k] for k in ('id','context_id','status','validation') if k in r} for r in rows]}
            atomic_json(confined(root,descriptor['path']),evidence);descriptor['sha256']=hashlib.sha256(confined(root,descriptor['path']).read_bytes()).hexdigest()
            result['temporal']=evidence['motion']['validation']
            if evidence['motion']['validation']['status']!='passed' and rows:result['status']='partial'
