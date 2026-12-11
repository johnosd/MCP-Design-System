"""Chromium local measurements: page scripts and real network are disabled."""
import asyncio,mimetypes,time
from urllib.parse import urlsplit,unquote
from playwright.async_api import async_playwright
from .source import safe_path
from .identity import choose_contexts
from . import snapshot

PROPERTIES=['font-family','font-size','font-weight','font-style','line-height','letter-spacing','text-shadow','text-transform','text-decoration','color','background-color','background-image','padding-top','padding-right','padding-bottom','padding-left','margin-top','margin-right','margin-bottom','margin-left','gap','border-top','border-right','border-bottom','border-left','border-radius','box-shadow','width','height','display','position','opacity','transform','transition-property','transition-duration','transition-timing-function','animation-name','animation-duration','animation-timing-function','outline','outline-offset']
SCRIPT=r"""({properties,limit,componentLimit})=>{
 const observations=[],samples=[];const all=[];
 const useful=!!document.body?.innerText.trim()||[...document.querySelectorAll('img,svg,canvas,iframe,video,input,textarea,select')].some(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden';});
 if(!useful)return {observations,samples,truncated:false,component_truncated:false};
 const walk=root=>{for(const e of root.querySelectorAll('*')){all.push(e);if(e.shadowRoot)walk(e.shadowRoot);}};walk(document);
 const path=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
  let a=[];while(e&&e!==document.documentElement){a.unshift(e.localName+':nth-child('+([...e.parentNode.children].indexOf(e)+1)+')');e=e.parentElement;}return 'html > '+a.join(' > ');};
 const firstH1=document.querySelector('h1');
 const priority=[document.body,...document.querySelectorAll('main > header,main > section,main > div,[role="banner"],[id*="hero"],[class*="hero"]'),...(firstH1?[firstH1,firstH1.parentElement]:[])].filter(Boolean);
 const ordered=[...new Set([...priority,...all])].slice(0,limit),candidates=[];
 let heroFound=false;
 for(const e of ordered){
  const r=e.getBoundingClientRect(),cs=getComputedStyle(e);
  if(!r.width||!r.height||cs.visibility==='hidden'||cs.display==='none'||Number(cs.opacity)===0)continue;
  const selector=path(e),values=Object.fromEntries(properties.map(p=>[p,cs.getPropertyValue(p)]));
  const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join(' ').replace(/\s+/g,' ').trim().slice(0,90);
  observations.push({selector,pseudo:null,properties:values,evidence_kind:'local_computed',association:e.getRootNode()===document?'verified':'context_only',tag:e.localName,text:own});
  for(const pseudo of ['::before','::after']){const p=getComputedStyle(e,pseudo);if(!['none','normal','""'].includes(p.content))
   observations.push({selector,pseudo,properties:Object.fromEntries(properties.map(k=>[k,p.getPropertyValue(k)])),evidence_kind:'local_computed'});}
  let kind=null,rule='element';const tag=e.localName,role=e.getAttribute('role'),classes=typeof e.className==='string'?e.className:'';
  const mainHeader=e.matches('main > header')&&r.width>=innerWidth*.5&&r.height>=180;
  const namedHero=/hero/i.test(e.id+' '+classes)&&r.height>=120;
  if(!heroFound&&(mainHeader||namedHero||firstH1&&e===firstH1.parentElement)){kind='hero';rule=mainHeader?'main_header':namedHero?'named_hero':'heading_container';heroFound=true;}
  else if(e.matches('main > section,main > div')&&r.width>=innerWidth*.45&&r.height>=160&&!/menu|cookie|modal|consent/i.test(classes)){kind='layout';rule='main_section';}
  else if(e.shadowRoot)kind='shadow_component';
  else if(tag==='article'||/\bcard\b|_card_|-card_/i.test(classes)){kind='card';rule='card_structure';}
  else if(['button','a','input','textarea','select','details','summary','nav','img','svg'].includes(tag))kind=({details:'accordion',summary:'accordion',a:'link',nav:'menu',img:'image',svg:'icon'})[tag]||tag;
  else if(['button','tab','menu','menuitem','textbox'].includes(role))kind=role;
  else if(['grid','inline-grid'].includes(cs.display))kind='grid';
  if(!kind)continue;
  const text=(e.innerText||e.getAttribute('aria-label')||e.getAttribute('alt')||'').trim().replace(/\s+/g,' ');
  const signature=[kind,tag,classes,cs.fontFamily,cs.fontSize,cs.color,cs.backgroundColor,cs.borderRadius,cs.padding].join('|');
  const score=({hero:1200,layout:900,card:800,grid:750,button:650,input:620,select:610,textarea:600,accordion:580,tab:570,menu:450,image:250,icon:200,link:150})[kind]||400;
  candidates.push({e,selector,kind,rule,text,signature,score:score+(text?20:0)+Math.min(30,r.width*r.height/50000),properties:values});
 }
 candidates.sort((a,b)=>b.score-a.score||a.selector.localeCompare(b.selector));
 const unique=[],seen=new Set();
 for(const c of candidates){if(seen.has(c.signature))continue;seen.add(c.signature);unique.push(c);}
 const chosen=[],kinds=new Set();
 for(const c of unique)if(!kinds.has(c.kind)&&chosen.length<componentLimit){chosen.push(c);kinds.add(c.kind);}
 for(const c of unique)if(chosen.length<componentLimit&&!chosen.includes(c))chosen.push(c);
 for(const c of chosen){const cs=getComputedStyle(c.e);samples.push({selector:c.selector,kind:c.kind,classification_rule:c.rule,visual_signature:c.signature,fragment:c.e.outerHTML,properties:c.properties,frozen_properties:Object.fromEntries([...cs].map(k=>[k,cs.getPropertyValue(k)]))});}
 return {observations,samples,truncated:all.length>limit,component_truncated:unique.length>componentLimit,candidate_count:candidates.length,unique_candidates:unique.length};
}"""

def balanced_contexts(contexts):
    """Round-robin pages/modes/frames before consuming additional states."""
    groups={}
    for context in contexts:
        key=(context.get("page_id"),context.get("mode"),context.get("frame_id"))
        groups.setdefault(key,[]).append(context)
    keys=sorted(groups,key=lambda key:(key[2]!="main",key[0] or "",key[1] or "",key[2] or ""))
    result=[]
    for index in range(max((len(v) for v in groups.values()),default=0)):
        result.extend(groups[key][index] for key in keys if index<len(groups[key]))
    return result



def component_quotas(contexts,budget):
    """Reserve contexts, then give initial main documents room for control families."""
    quotas=[0]*len(contexts);left=budget
    for i in range(len(contexts)):
        if left<=0:break
        quotas[i]=1;left-=1
    for i,ctx in enumerate(contexts):
        if ctx.get("frame_id")=="main" and ctx.get("state_id")=="initial":
            extra=min(left,max(0,min(10,budget)-quotas[i]))
            quotas[i]+=extra;left-=extra
    while left and contexts:
        for i,ctx in enumerate(contexts):
            extra=min(left,3 if ctx.get("frame_id")=="main" else 1)
            quotas[i]+=extra;left-=extra
            if not left:break
    return quotas

class BrowserInspector:
    def __init__(self,bundle,log=lambda _:None):
        self.bundle,self.log=bundle,log
    def inspect(self,source,options,remaining_seconds):
        return asyncio.run(self._inspect(source,options,remaining_seconds))
    def _route(self,result):
        async def route(request_route):
            request=request_route.request
            parsed=urlsplit(request.url)
            if parsed.scheme=="http" and parsed.netloc=="127.0.0.1:48999" and request.method=="GET":
                try:
                    name=unquote(parsed.path).lstrip("/")
                    file=safe_path(self.bundle.package,name,must_exist=True)
                    await request_route.fulfill(body=file.read_bytes(),content_type=mimetypes.guess_type(file.name)[0] or "application/octet-stream")
                    return
                except (ValueError,OSError):pass
            result["issues"].append({"code":"blocked_request","message":request.url})
            await request_route.abort()
        return route
    @staticmethod
    def link_frames(entries,paths):
        """A child frame's cover is the share of the parent's window its iframe occupies."""
        by_key={(c.get("page_id"),c.get("mode"),c.get("state_id"),c.get("frame_id")):c for c in entries}
        for child in entries:
            ui=child.get("ui")
            if not ui or not child.get("parent_id"):continue
            parent=by_key.get((child.get("page_id"),child.get("mode"),child.get("state_id"),child.get("parent_id")))
            target=paths.get(child["context_id"])
            if not parent or not parent.get("ui") or not target:continue
            for frame in parent["ui"].get("frames",[]):
                if urlsplit(frame["src"]).path.lstrip("/")==target:
                    ui["content"]["frame_cover"]=round(frame["cover"],3);break
    async def _nodes_pass(self,browser,result,paths,options,left):
        """Second pass: component trees and states, only where the page's real content lives."""
        chosen=choose_contexts(result["contexts"])
        entries={c["context_id"]:c for c in result["contexts"]}
        result["identity_contexts"]=chosen
        backdrops=0
        for cid in chosen["content"][:4]:
            ctx=entries[cid]
            if left()<2 or not ctx.get("ui"):break
            vp=ctx.get("viewport") or {"width":1920,"height":1080}
            if not all(isinstance(vp.get(k),int) and 1<=vp[k]<=8192 for k in ("width","height")):vp={"width":1920,"height":1080}
            context=await browser.new_context(java_script_enabled=False,service_workers="block",viewport=vp)
            try:
                await context.route("**/*",self._route(result))
                page=await context.new_page()
                await page.goto("http://127.0.0.1:48999/"+paths[cid],wait_until="load",timeout=left()*1000)
                await page.evaluate("() => document.fonts.ready.then(()=>true)")
                self.log("Medindo componentes · "+cid)
                import hashlib
                shots=(self.bundle.package/".ds-tmp",hashlib.sha256(cid.encode()).hexdigest()[:12])
                ctx["ui"]["nodes"]=await snapshot.collect_nodes(page,options,shots)
                # Layout pictures come before the backdrop: the backdrop hides every text of the page.
                try:
                    ctx["ui"]["layout"]=await snapshot.collect_layout(page,self.bundle.package,shots[1])
                    for composition in ctx["ui"]["layout"]["compositions"]:composition["mode"]=ctx.get("mode")
                    self.bundle.enforce_size()
                except (TimeoutError,asyncio.TimeoutError):raise
                except Exception as error:result["issues"].append({"code":"layout_unavailable","message":cid+": "+str(error)[:160]})
                if cid==chosen["primary"] and ctx.get("mode")!="mobile" and backdrops==0:
                    import hashlib
                    name="ds-assets/backdrop-"+hashlib.sha256(cid.encode()).hexdigest()[:24]+".png"
                    target=safe_path(self.bundle.package,name);target.parent.mkdir(parents=True,exist_ok=True)
                    try:
                        await snapshot.backdrop(page,target);self.bundle.enforce_size();ctx["ui"]["backdrop"]=name;backdrops+=1
                    except Exception as error:result["issues"].append({"code":"backdrop_unavailable","message":str(error)[:160]})
            except (TimeoutError,asyncio.TimeoutError):raise
            except Exception as error:
                result["issues"].append({"code":"components_unavailable","message":cid+": "+str(error)[:160]})
            finally:await context.close()
    async def _inspect(self,source,options,remaining_seconds):
        result={"schema_version":1,"contexts":[],"issues":[]}
        deadline=time.monotonic()+remaining_seconds
        left=lambda:max(.001,deadline-time.monotonic())
        browser=None;preview_count=0;paths={}
        contexts=balanced_contexts(source.contexts)
        quotas=component_quotas(contexts,options.max_components)
        try:
            async with asyncio.timeout(left()):
                async with async_playwright() as pw:
                    browser=await pw.chromium.launch(timeout=min(30000,left()*1000))
                    try:
                        for context_index,ctx in enumerate(contexts):
                            if left()<.1:break
                            self.log("Inspecionando "+ctx["context_id"])
                            try:path=self.bundle.asset(ctx["html_path"],ctx);paths[ctx["context_id"]]=path
                            except TimeoutError:raise
                            except (ValueError,OSError) as error:
                                result["issues"].append({"code":"document_unavailable","message":str(error)})
                                continue
                            vp=ctx.get("viewport") or {"width":1920,"height":1080}
                            if not all(isinstance(vp.get(k),int) and 1<=vp[k]<=8192 for k in ("width","height")):vp={"width":1920,"height":1080}
                            context=await browser.new_context(java_script_enabled=False,service_workers="block",viewport=vp)
                            try:
                                await context.route("**/*",self._route(result))
                                page=await context.new_page()
                                await page.goto("http://127.0.0.1:48999/"+path,wait_until="load",timeout=left()*1000)
                                await page.evaluate("() => document.fonts.ready.then(()=>true)")
                                quota=quotas[context_index]
                                await snapshot.settle(page)
                                data=await page.evaluate(SCRIPT,{"properties":PROPERTIES,"limit":options.max_elements,"componentLimit":quota})
                                import hashlib
                                for sample in data["samples"]:
                                    if preview_count>=24 or sample["kind"] not in ("hero","layout","card","grid","button","input","menu","accordion","tab"):continue
                                    try:
                                        node=page.locator(sample["selector"]);box=await node.bounding_box()
                                        if not box or box["height"]>3200 or box["width"]>4200:continue
                                        name="ds-assets/preview-"+hashlib.sha256((ctx["context_id"]+sample["selector"]).encode()).hexdigest()[:24]+".png"
                                        target=safe_path(self.bundle.package,name);target.parent.mkdir(parents=True,exist_ok=True)
                                        for attempt in (0,1):  # one slow frame must not decide whether a preview exists: two runs of one capture have to agree
                                            try:
                                                await node.screenshot(path=str(target),timeout=min(3000,left()*1000),animations="disabled");break
                                            except Exception:
                                                if attempt:raise
                                                await page.wait_for_timeout(120)
                                        sample["preview_path"]=name;preview_count+=1;self.bundle.enforce_size()
                                    except Exception as error:sample["preview_issue"]=str(error)[:200]

                                entry=dict(ctx,**{k:data[k] for k in ("observations","samples")})
                                if ctx.get("state_id")=="initial":
                                    try:entry["ui"]=await snapshot.collect_ui(page,options.max_elements)
                                    except Exception as error:result["issues"].append({"code":"ui_unavailable","message":ctx["context_id"]+": "+str(error)[:160]})
                                result["contexts"].append(entry)
                                if data["truncated"]:result["issues"].append({"code":"element_limit","message":ctx["context_id"]})
                                if data["component_truncated"]:result["issues"].append({"code":"component_limit","message":ctx["context_id"]})
                            finally:await context.close()
                        self.link_frames(result["contexts"],paths)
                        if left()>2:await self._nodes_pass(browser,result,paths,options,left)
                    finally:await browser.close()
        except (TimeoutError,asyncio.TimeoutError):
            result["issues"].append({"code":"time_limit","message":"Inspeção local interrompida pelo limite de tempo."})
        return result
