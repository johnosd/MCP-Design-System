"""Real browser verification of local generated examples, with comparison evidence."""
import asyncio,mimetypes,time
from pathlib import Path
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
from .source import safe_path
from ..validation import compare_images

class LocalPackageValidator:
    def __init__(self,log_callback=None):
        self.log=log_callback or (lambda _:None)
    def validate(self,package_dir,report,remaining_seconds):
        if remaining_seconds<1:return {"status":"not_run","reason":"time_limit","contexts":[]}
        return asyncio.run(self._validate(Path(package_dir),report,remaining_seconds))
    async def _validate(self,root,report,seconds):
        result={"status":"passed","contexts":[],"blocked_requests":[],"missing_files":[],"errors":[],"visual_differences":[]}
        deadline=time.monotonic()+seconds
        left=lambda:max(.001,deadline-time.monotonic())
        try:
            async with asyncio.timeout(left()):
                async with async_playwright() as pw:
                    browser=await pw.chromium.launch(timeout=min(30000,left()*1000))
                    contexts={};references={}
                    async def route(r):
                        parsed=urlsplit(r.request.url)
                        if parsed.scheme=="http" and parsed.netloc=="127.0.0.1:48999" and r.request.method=="GET":
                            try:
                                path=safe_path(root,unquote(parsed.path).lstrip("/"),must_exist=True)
                                await r.fulfill(body=path.read_bytes(),content_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
                                return
                            except (ValueError,OSError):result["missing_files"].append(r.request.url)
                        else:result["blocked_requests"].append(r.request.url)
                        await r.abort()
                    async def load(page,path):
                        await page.goto("http://127.0.0.1:48999/"+path,wait_until="load",timeout=left()*1000)
                        await page.evaluate("() => document.fonts.ready.then(()=>true)")
                        await page.evaluate("() => document.getAnimations().forEach(a=>a.pause())")
                    async def viewport_context(viewport):
                        # One inert context per viewport; opening one per example dominated the time.
                        key=(viewport["width"],viewport["height"])
                        if key not in contexts:
                            context=await browser.new_context(java_script_enabled=False,service_workers="block",viewport=viewport)
                            await context.route("**/*",route)
                            example=await context.new_page()
                            example.on("pageerror",lambda error:result["errors"].append(str(error)))
                            contexts[key]=(context,example)
                        return key,*contexts[key]
                    async def reference_page(key,context,path):
                        # Examples of one document are consecutive; keep a single reference per viewport.
                        current=references.get(key)
                        if current and current[0]==path:return current[1]
                        if current:
                            references.pop(key);await current[1].close()
                        page=await context.new_page()
                        page.on("pageerror",lambda error:result["errors"].append(str(error)))
                        await load(page,path);references[key]=(path,page)
                        return page
                    try:
                        for sample in report["components"]:
                            self.log("Validação local · "+sample["kind"]+" · "+sample["context"]["context_id"])
                            viewport=sample["context"].get("viewport") or {"width":1920,"height":1080}
                            entry={"component_id":sample["id"],"status":"passed"}
                            try:
                                key,context,example=await viewport_context(viewport)
                                screenshots=[]
                                for label,path,selector in (("reference",sample["reference_html_path"],sample["selector"]),
                                                             ("example",sample["html_path"],"[data-ds-selected]")):
                                    if label=="reference":
                                        page=await reference_page(key,context,path)
                                        # Same starting point as a fresh load, including inner scrollers.
                                        await page.evaluate("() => {scrollTo(0,0);for(const e of document.querySelectorAll('*'))if(e.scrollTop||e.scrollLeft){e.scrollTop=0;e.scrollLeft=0;}}")
                                    else:
                                        page=example;await load(page,path)
                                    # Shooting an element taller than the viewport resizes it for a moment; media
                                    # queries then recreate animations that the initial pause no longer covers.
                                    await page.evaluate("() => document.getAnimations().forEach(a=>a.pause())")
                                    locator=page.locator(selector)
                                    if await locator.count()!=1:raise ValueError("Associação visual não verificável.")
                                    screenshot="ds-assets/validation/"+sample["id"]+"-"+label+".png"
                                    target=safe_path(root,screenshot);target.parent.mkdir(parents=True,exist_ok=True)
                                    await locator.screenshot(path=str(target),timeout=min(left()*1000,10000))
                                    screenshots.append(target)
                                diff="ds-assets/validation/"+sample["id"]+"-diff.png"
                                entry["comparison"]=compare_images(*screenshots,safe_path(root,diff))
                                entry["diff_path"]=diff
                                if not entry["comparison"]["identical"]:
                                    entry["status"]="partial";result["visual_differences"].append(dict(entry))
                            except Exception as error:
                                entry["status"]="partial";entry["reason"]=str(error)
                                result["errors"].append(str(error))
                            finally:result["contexts"].append(entry)
                        for context,_ in contexts.values():await context.close()
                        result['motion']=await self._motion(browser,root,report,left)
                        if any(r['status']!='passed' for r in result['motion']):result['status']='partial'
                    finally:await browser.close()
        except (TimeoutError,asyncio.TimeoutError):
            result["reason"]="time_limit";result["status"]="partial"
        if not result["contexts"]:result["status"]="not_run";result["reason"]=result.get("reason","Sem exemplos comparáveis.")
        if any(result[k] for k in ("blocked_requests","missing_files","errors","visual_differences")):result["status"]="partial"
        if len(result["contexts"])<len(report["components"]):result["status"]="partial";result["reason"]="contexts_pending"
        return result

    async def _motion(self,browser,root,report,left):
        from ..component_validation import compare_temporal
        results=[]
        for item in report.get('motion_examples',[]):
            entry={'effect_id':item['effect_id'],'status':'unverified','blocked_requests':[],'errors':[]};results.append(entry)
            context=await browser.new_context(java_script_enabled=True,service_workers='block',viewport={'width':1000,'height':800})
            try:
                async def route(r):
                    parsed=urlsplit(r.request.url)
                    if parsed.scheme=='http' and parsed.netloc=='127.0.0.1:48999' and r.request.method=='GET' and r.request.resource_type not in ('xhr','fetch','websocket'):
                        try:
                            path=safe_path(root,unquote(parsed.path).lstrip('/'),must_exist=True)
                            await r.fulfill(body=path.read_bytes(),content_type=mimetypes.guess_type(path.name)[0] or 'application/octet-stream');return
                        except (ValueError,OSError):pass
                    entry['blocked_requests'].append(r.request.url);await r.abort()
                await context.route('**/*',route);page=await context.new_page();page.on('pageerror',lambda e:entry['errors'].append(str(e)))
                await page.goto('http://127.0.0.1:48999/'+item['html_path'],wait_until='load',timeout=left()*1000)
                await page.locator('[data-motion-command="replay"]').click(timeout=min(2000,left()*1000))
                source=item.get('reference_motion',{});times=[s['animation_time_ms'] for s in source.get('samples',[]) if isinstance(s.get('animation_time_ms'),(int,float))]
                measured=await page.evaluate('''times=>{const api=window.__dsMotion,e=api?.entries[0];if(!e)return null;const keys=[...new Set(e.row.keyframes.flatMap(f=>Object.keys(f)))].filter(k=>!['offset','easing'].includes(k));e.animation.pause();return {errors:api.errors,timing:e.animation.effect.getTiming(),trigger:e.row.trigger.type,samples:times.map(t=>{e.animation.currentTime=t;return {animation_time_ms:t,values:Object.fromEntries(keys.map(k=>[k,getComputedStyle(e.target,e.row.pseudo||null)[k]]))}})}}''',times)
                if not measured:raise ValueError('authored_runtime_missing')
                entry.update(compare_temporal(source,measured['samples'],trigger_verified=measured['trigger']==source.get('trigger',{}).get('type')))
                timing_errors=[]
                for key in ('duration','delay','endDelay','iterationStart','fill','direction','iterations'):
                    expected=source.get('timing',{}).get(key)
                    if expected is not None and expected!='infinite' and measured['timing'].get(key)!=expected:timing_errors.append(key)
                entry['timing_errors']=timing_errors;entry['control_verified']=True;entry['original_trigger']='documented; demonstration activated through replay control'
                if timing_errors or measured['errors'] or entry['errors'] or entry['blocked_requests']:entry['status']='partial'
                item['validation']=dict(entry)
                item['classification']='reproduced' if entry['status']=='passed' else 'unverified'
            except Exception as error:
                entry['errors'].append(str(error));item['validation']=dict(entry);item['classification']='unverified'
            finally:await context.close()
        return results
