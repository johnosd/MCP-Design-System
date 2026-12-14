"""Small observable browser operations. No global library teardown."""
READINESS = """() => {
 const imgs=[...document.images]; const b=document.body;
 return {useful:!!(b?.innerText?.trim()||document.querySelector("img,canvas,svg,iframe,video")),ready:document.readyState!=='loading' && (!document.fonts||document.fonts.status==='loaded') && imgs.every(i=>i.complete),
 signature:[b?.scrollHeight,b?.scrollWidth,b?.innerText?.length,b?.innerText?.slice(0,4000),document.querySelectorAll('*').length].join(':'),
 failedImages:imgs.filter(i=>i.complete && !i.naturalWidth).map(i=>i.currentSrc||i.src),
 document_id:window.__captureDocumentId||'',version:window.__captureVersion||0,age_ms:performance.now(),quiet_ms:performance.now()-(window.__captureContentAt||0),
 finite_motion:document.getAnimations().some(a=>a.playState==='running'&&Number.isFinite(a.effect?.getComputedTiming().activeDuration))};
}"""
SCROLL_TARGETS = """() => {
 const all=[...new Set([document.scrollingElement,...document.querySelectorAll('*')].filter(Boolean))];
 return all.filter(e=>e.scrollHeight>e.clientHeight+8 && (e===document.scrollingElement||/(auto|scroll)/.test(getComputedStyle(e).overflowY)))
 .slice(0,30).map((e,i)=>{e.setAttribute('data-capture-scroll',String(i)); return {id:String(i),height:e.scrollHeight,viewport:e.clientHeight};});
}"""
SCROLL_STEP = """({id,position}) => {
 const e=document.querySelector('[data-capture-scroll="'+id+'"]');
 if(!e)return {missing:true}; e.scrollTop=position;
 return {top:e.scrollTop,height:e.scrollHeight,viewport:e.clientHeight,signature:(e.innerText||'').slice(0,200)};
}"""
RESET_SCROLL = """() => { for(const e of document.querySelectorAll('[data-capture-scroll]'))e.scrollTop=0; window.scrollTo(0,0); }"""

# What the snapshot must not freeze: content revealed by scrolling (hidden again on the way
# back to the top) and rotating content caught in the middle of a fade.
# start=true marks both before scrolling; later calls keep the most visible state seen.
REVEAL = """async (start) => {
 const props=['opacity','visibility','transform','translate','rotate','scale','filter','clip-path','stroke-dashoffset'];
 const score=css=>css.visibility==='hidden'?0:Number(css.opacity);
 if(start){
  const found=new Map();window.__captureReveal=found;
  const stacked=(a,b)=>{const w=Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left)),h=Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)),area=Math.max(a.width*a.height,b.width*b.height);return area>0&&w*h/area>.8;};
  const fades=css=>{const times=css.transitionDuration.split(', ');return css.transitionProperty.split(', ').some((name,i)=>(name==='opacity'||name==='all')&&parseFloat(times[i%times.length])>0);};
  for(const e of [...document.querySelectorAll('body *')].slice(0,5000)){
   if(found.size>=1000)break;
   const css=getComputedStyle(e);
   if(css.display==='none'||css.animationName!=='none')continue;
   const hidden=score(css)<.99,fader=fades(css)&&!['absolute','fixed','sticky'].includes(css.position);
   if(!hidden&&!fader)continue;
   if(css.visibility==='hidden'&&Number(css.opacity)>=.99&&getComputedStyle(e.parentElement).visibility==='hidden')continue;
   const box=e.getBoundingClientRect(),below=box.top>=innerHeight*.75;
   if(!fader&&!below)continue;
   // Widgets tied to the scroll position and stacked slides are left as they are.
   let pinned=false;for(let p=e;p&&!pinned;p=p.parentElement)pinned=['fixed','sticky'].includes(getComputedStyle(p).position);
   if(pinned||[...e.parentElement.children].some(o=>o!==e&&o.tagName===e.tagName&&stacked(box,o.getBoundingClientRect())))continue;
   found.set(e,{initial:score(css),best:score(css),values:null,fader,below,rests:fader&&!hidden});
  }
  // Content a script is fading right now comes back without any scrolling; a reveal does not.
  const waiting=()=>[...found].filter(([e,item])=>item.fader&&!item.rests&&e.style.opacity!=='');
  for(let i=0;i<15&&waiting().length;i++){
   await new Promise(resolve=>setTimeout(resolve,100));
   for(const [e,item] of waiting())if(score(getComputedStyle(e))>=.99)item.rests=true;
  }
 }
 const found=window.__captureReveal;if(!found?.size)return null;
 const signature=[];
 for(const [e,item] of found){
  const css=getComputedStyle(e),now=score(css);
  signature.push(now.toFixed(2)+css.transform);
  if(item.below&&now>item.initial+.01&&now>=item.best-.001){item.best=now;item.values=props.map(p=>[p,css.getPropertyValue(p),e.style.getPropertyValue(p)]);}
 }
 return signature.join('|');
}"""

DISCOVER = r"""() => {
 const result=[],ignored=[],elements=[],roots=[];
 const visit=root=>{roots.push(root);for(const e of root.querySelectorAll('*')){elements.push(e);if(e.shadowRoot)visit(e.shadowRoot)}};visit(document);
 const selector=e=>{const ref=window.__captureNodeRefs?.get(e);if(ref)return '[data-capture-node="'+ref+'"]';const parts=[];while(e&&e.nodeType===1){const parent=e.parentElement;parts.unshift(e.localName+':nth-child('+(parent?[...parent.children].indexOf(e)+1:1)+')');e=parent;}return parts.join(' > ')};
 const visible=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const hoverRules=new Map();
 function rules(list,anchors){for(const rule of list){
   if(rule.cssRules){if(rule.constructor.name==='CSSMediaRule'&&!matchMedia(rule.conditionText).matches)continue;if(rule.constructor.name==='CSSSupportsRule'&&!CSS.supports(rule.conditionText))continue;rules(rule.cssRules,anchors)}
   if(rule.selectorText?.includes(':hover'))for(const part of rule.selectorText.split(',')){const anchor=part.slice(0,part.indexOf(':hover')).trim();if(anchor)anchors.push(anchor)}
 }}
 for(const root of roots){const anchors=[];hoverRules.set(root,anchors);const sheets=root===document?[...document.styleSheets]:[...root.querySelectorAll('style,link[rel="stylesheet"]')].map(e=>e.sheet).filter(Boolean);sheets.push(...(root.adoptedStyleSheets||[]));for(const sheet of sheets)try{rules(sheet.cssRules,anchors)}catch{}}
 for(const e of elements){
   if(!visible(e))continue;
   const control=e.matches('summary,[role="tab"],[aria-expanded],[aria-haspopup],select,a[href],button,input,textarea,[tabindex]');
   let hover=false;for(const rule of hoverRules.get(e.getRootNode())||[])try{if(e.matches(rule)){hover=true;break}}catch{}
   if(!control&&!hover)continue;
   const path=selector(e),target=e.getAttribute('aria-controls'),root=e.getRootNode();
   const panels=target?[...root.querySelectorAll('[id]')].filter(p=>p.id===target):[];const panel=panels.length===1?panels[0]:null;
   const role=e.getAttribute('role'),isSubmit=(e.tagName==='BUTTON'&&e.type==='submit'&&(e.form||e.getAttribute('type')==='submit'))||(e.tagName==='INPUT'&&['submit','image'].includes(e.type));
   if(isSubmit||e.closest('form')||e.matches('[disabled],[aria-disabled="true"]')){ignored.push({selector:path,reason:'form_or_business_action'});continue}
   const family=[e.localName,role||'',getComputedStyle(e).borderRadius,getComputedStyle(e).fontSize].join('|');
   const add=(type,kind,extra={})=>result.push({type,selector:path,kind,family,...extra});
   const safeSummary=e.tagName==='SUMMARY'&&e.parentElement?.tagName==='DETAILS';
   const safePanel=panel&&!e.closest('a[href]')&&(role==='tab'||e.hasAttribute('aria-expanded')||e.hasAttribute('aria-haspopup'));
   if(safeSummary||safePanel)add('click',safeSummary?'accordion':role==='tab'?'tab':e.hasAttribute('aria-haspopup')?'dropdown':'menu');
   else if(e.tagName==='BUTTON')ignored.push({selector:path,reason:'unclassified_action'});
   if(e.tagName==='SELECT'&&!e.closest('form')&&e.options.length>1&&panel)add('select','dropdown',{value:e.options[1].value});
   if(hover)add('hover','hover');
   if(control)add('focus','focus',{modality:'keyboard'});
 }
 return {actions:result,ignored};
}"""
READ_ONLY = """() => {
 window.__captureReadOnly=true;
 document.addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();},true);
 document.addEventListener('click',e=>{if(e.target.closest('a[href],button[type="submit"],input[type="submit"]')){e.preventDefault();e.stopImmediatePropagation();}},true);
 HTMLFormElement.prototype.submit=function(){};
 HTMLFormElement.prototype.requestSubmit=function(){};
 window.open=()=>null;
}"""
STYLES = """() => {
 const properties=['font-family','font-size','font-weight','font-style','line-height','letter-spacing','text-shadow','text-transform','text-decoration','color','background-color','background-image','padding-top','padding-right','padding-bottom','padding-left','margin-top','margin-right','margin-bottom','margin-left','gap','border-top','border-right','border-bottom','border-left','border-radius','box-shadow','width','height','display','position','opacity','transform','grid-template-columns','grid-template-rows','grid-auto-flow','flex-direction','flex-wrap','flex-grow','flex-shrink','flex-basis','align-items','align-content','justify-content','justify-items','order','min-width','max-width','min-height','max-height','overflow-x','overflow-y','top','right','bottom','left','z-index','outline','outline-offset','stroke-dashoffset'];
 const all=[]; const visit=(root,prefix='')=>{for(const e of root.querySelectorAll('*')){all.push({e,prefix});if(e.shadowRoot)visit(e.shadowRoot,prefix+e.localName+'::shadow ');}};
 visit(document);const observations=[];
 const roots=all.map(o=>o.e).some(e=>e.shadowRoot),motion=document.getAnimations().some(a=>a.playState==='running'||a.pending);
 let sheets='';let accessible=!roots&&all.every(o=>window.__captureNodeRefs?.get(o.e));
 try{for(const sheet of [...document.styleSheets,...document.adoptedStyleSheets])sheets+=[...sheet.cssRules].map(r=>r.cssText).join('');}catch{accessible=false}
 if(sheets.length>1048576||sheets.includes('data-capture-'))accessible=false;
 const interaction=[...document.querySelectorAll(':hover,:focus-visible,:checked,:disabled')].map(e=>window.__captureNodeRefs?.get(e)||e.localName);
 const values=[...document.querySelectorAll('input,select,textarea')].map(e=>[e.value,e.checked,e.selectedIndex]);
 const images=[...document.images].map(e=>[e.currentSrc,e.complete,e.naturalWidth,e.naturalHeight]);
 const stamp=JSON.stringify([window.__captureVersion,innerWidth,innerHeight,devicePixelRatio,location.href,document.fonts.status,[...document.fonts].map(f=>[f.family,f.weight,f.status]),interaction,values,images,sheets]);
 const cached=window.__captureStylesCache;
 if(accessible&&!motion&&cached?.stamp===stamp){
   const nodes=new Map(all.map(o=>[window.__captureNodeRefs?.get(o.e),o.e]));
   return {observations:cached.observations.map(row=>{const e=nodes.get(row.node_ref),r=e?.getBoundingClientRect();return r?{...row,bounds:{x:r.x,y:r.y,width:r.width,height:r.height}}:row}),truncated:all.length>2000,cache_hit:true};
 }
 for(let i=0;i<Math.min(all.length,2000);i++){const {e,prefix}=all[i];const r=e.getBoundingClientRect();if(!r.width&&!r.height)continue;
   const element=prefix+(e.id?'#'+e.id:e.localName+'@'+i);
   for(const pseudo of [null,'::before','::after']){const cs=getComputedStyle(e,pseudo);if(pseudo&&['none','normal','""'].includes(cs.content))continue;
     observations.push({element,node_ref:e.getAttribute('data-capture-node'),pseudo,properties:Object.fromEntries(properties.map(p=>[p,cs.getPropertyValue(p)])),bounds:{x:r.x,y:r.y,width:r.width,height:r.height}});
   }
 }
 if(accessible&&!motion)window.__captureStylesCache={stamp,observations};else window.__captureStylesCache=null;
 return {observations,truncated:all.length>2000,cache_hit:false};
}"""

INSTRUMENT = """(() => {
 window.__captureClosedRoots=0;
 window.__captureDocumentId=Math.random().toString(36).slice(2);window.__captureVersion=0;window.__captureContentAt=performance.now();
 const owned=new Set(['data-capture-node','data-capture-motion','data-capture-frame','data-capture-scroll','data-capture-canvas','data-capture-revealed']);
 new MutationObserver(records=>{const relevant=records.filter(r=>r.type!=='attributes'||!owned.has(r.attributeName));if(relevant.length)window.__captureVersion++;if(relevant.some(r=>r.type!=='attributes'||!['style','class'].includes(r.attributeName)))window.__captureContentAt=performance.now()}).observe(document,{subtree:true,childList:true,characterData:true,attributes:true});
 window.addEventListener('resize',()=>window.__captureVersion++);
 document.fonts?.addEventListener('loadingdone',()=>window.__captureVersion++);
 const attach=Element.prototype.attachShadow;
 Element.prototype.attachShadow=function(options){if(options.mode==='closed')window.__captureClosedRoots++;return attach.call(this,options);};
})()"""
SERIALIZE = """() => {
 const inert=document.implementation.createHTMLDocument('');
 const issues=[];const representations=[];const revealed=[];const rotating=[];let revealCount=0,fadeCount=0;
 // A complete native opacity transition is replayed on scroll, so that element stays at rest.
 const replayed=new Set((window.__captureMotionObserver?.read().observations||[]).filter(r=>r.kind==='css-transition'&&r.keyframes?.length&&Number(r.keyframes[0].opacity)<=.1&&Number(r.keyframes[r.keyframes.length-1].opacity)>=.9).map(r=>r.target));
 const reveal=(node,copy)=>{
   const item=window.__captureReveal?.get(node);if(!item)return;
   const marker=node.getAttribute('data-capture-motion'),selector=marker&&'[data-capture-motion="'+marker+'"]';
   if(item.rests){
     // Visible at rest and faded by a script: never keep the instant in between.
     if(node.style.opacity==='')return;
     if(selector)rotating.push(selector);
     if(Number(getComputedStyle(node).opacity)<.99){copy.style.setProperty('opacity','1');fadeCount++;}
     return;
   }
   if(!item.values||replayed.has(selector))return;
   const css=getComputedStyle(node);
   for(const [property,value,inline] of item.values)if(css.getPropertyValue(property)!==value)copy.style.setProperty(property,inline||value);
   copy.setAttribute('data-capture-revealed','');revealCount++;if(selector)revealed.push(selector);
 };
 const sheetText=sheets=>{let text='';for(const sheet of sheets||[]){try{text+=[...sheet.cssRules].map(r=>r.cssText).join('\\n')+'\\n';}catch{issues.push({code:'cssom_inaccessible',message:sheet.href||'stylesheet'});}}return text;};
 const clone=(node)=>{
   const copy=inert.importNode(node,false);
   if(node.nodeType!==Node.ELEMENT_NODE && node.nodeType!==Node.DOCUMENT_NODE){return copy;}
   if(node.nodeType===Node.ELEMENT_NODE){
     reveal(node,copy);
     if(node instanceof HTMLInputElement){copy.setAttribute('value',node.value);if(node.checked)copy.setAttribute('checked','');else copy.removeAttribute('checked');}
     if(node instanceof HTMLTextAreaElement){copy.textContent=node.value;return copy;}
     if(node instanceof HTMLOptionElement){if(node.selected)copy.setAttribute('selected','');else copy.removeAttribute('selected');}
     if(node.matches(':hover,:focus')){const css=getComputedStyle(node);for(const key of ['color','background-color','box-shadow','text-shadow','outline','outline-offset','border-color','opacity','transform','filter','text-decoration','font-weight'])copy.style.setProperty(key,css.getPropertyValue(key));}
     if(node instanceof HTMLImageElement && node.currentSrc)copy.setAttribute('data-capture-current-src',node.currentSrc);
     if(node instanceof HTMLCanvasElement){
       const img=inert.createElement('img'); img.width=node.width;img.height=node.height;
       img.setAttribute('data-capture-visual-only','canvas');img.setAttribute('style',node.getAttribute('style')||'');
       try{img.src=node.toDataURL('image/png');representations.push({kind:'canvas',visual_only:true,method:'data_url'});}
       catch{const index=[...document.querySelectorAll('canvas')].indexOf(node);img.setAttribute('data-capture-canvas',String(index));representations.push({kind:'canvas',visual_only:true,method:'screenshot_pending',index});}
       return img;
     }
     if(node.shadowRoot){
       const template=inert.createElement('template');template.setAttribute('shadowrootmode','open');
       for(const child of node.shadowRoot.childNodes)template.content.appendChild(clone(child));
       const css=sheetText(node.shadowRoot.adoptedStyleSheets);
       if(css){const style=inert.createElement('style');style.textContent=css;template.content.appendChild(style);}
       copy.appendChild(template);
     }
   }
   for(const child of node.childNodes)copy.appendChild(clone(child));
   return copy;
 };
 const output=clone(document.documentElement);
 // CSS rules inserted into ordinary sheets are absent from their textContent.
 const sourceSheets=[...document.styleSheets];
 const targetStyles=[...output.querySelectorAll('style')];
 const sourceStyles=[...document.querySelectorAll('style')];
 sourceStyles.forEach((source,i)=>{try{if(source.sheet&&targetStyles[i])targetStyles[i].textContent=[...source.sheet.cssRules].map(r=>r.cssText).join('\\n');}catch{issues.push({code:'cssom_inaccessible',message:'inline stylesheet'});}});
 for(const sheet of sourceSheets){if(sheet.ownerNode?.tagName==='LINK'){try{
   const href=sheet.ownerNode.getAttribute('href');const link=[...output.querySelectorAll('link')].find(e=>e.getAttribute('href')===href);
   if(link){const style=inert.createElement('style');style.setAttribute('data-capture-css-base',sheet.href);style.textContent=[...sheet.cssRules].map(r=>r.cssText).join(' ');link.replaceWith(style);}
 }catch{/* Network body preserves sheets whose CSSOM is inaccessible. */}}}
 const adopted=sheetText(document.adoptedStyleSheets);
 if(adopted){const style=inert.createElement('style');style.textContent=adopted;(output.querySelector('head')||output).appendChild(style);}
 if(window.__captureClosedRoots)issues.push({code:'closed_shadow_root',message:'Shadow roots fechados não possuem estrutura extraída.',count:window.__captureClosedRoots});
 if(revealCount)representations.push({kind:'scroll_reveal',visual_only:true,method:'revealed_state',count:revealCount});
 if(fadeCount)representations.push({kind:'rotating_content',visual_only:true,method:'resting_opacity',count:fadeCount});
 return {html:(document.doctype?new XMLSerializer().serializeToString(document.doctype)+'\\n':'')+output.outerHTML,issues,representations,revealed,rotating};
}"""

# Installed before navigation in every context/frame, including late srcdoc.
MOTION_INSTRUMENT = r'''(() => {
  if (window.__captureMotionObserver) return;
  const history = [], seen = new WeakMap(), tracked=new Set(),targetIds=new WeakMap(); let serial=0, targetSerial=0, truncated=false,activeAction=null;
  let lastTrigger={type:'load'}, triggerTime=0;const scrollPositions=new WeakMap();
  const stamp=()=>performance.now();
  function mark(target) {
    if(!target?.setAttribute)return null;
    let id=targetIds.get(target);
    if(!id){id='m'+(++targetSerial);targetIds.set(target,id)}
    target.setAttribute('data-capture-motion',id);
    return '[data-capture-motion="'+id+'"]';
  }
  function remember(animation) {
    try {
      if (seen.has(animation) || !animation.effect?.target) return;
      if(history.length>=128){truncated=true;seen.set(animation,null);return;}
      const target=animation.effect.target, targetSelector=mark(target);
      if(!targetSelector)return;
      const effect=animation.effect,timing=effect.getTiming();
      const allFrames=effect.getKeyframes(),frames=allFrames.slice(0,120);
      if(allFrames.length>120)truncated=true;
      if(!frames.length)return;
      const trigger=activeAction?{type:activeAction.type,element_ref:activeAction.element_ref}:stamp()-triggerTime<600?{...lastTrigger}:{type:'load'};
      const row={id:'effect'+(++serial),target:targetSelector,kind:animation.constructor.name==='CSSAnimation'?'css-animation':animation.constructor.name==='CSSTransition'?'css-transition':'web-animation',
        keyframes:frames,timing:{...timing,iterations:timing.iterations===Infinity?'infinite':timing.iterations},
        trigger,observed_at_ms:stamp(),unsupported_timeline:!!animation.timeline && animation.timeline!==document.timeline,
        pseudo:effect.pseudoElement||null,timeline:{type:animation.timeline?.constructor.name||'none',progress:effect.getComputedTiming().progress},
        unsupported_effect:allFrames.length>120 || (effect.pseudoElement&&!['::before','::after'].includes(effect.pseudoElement)) || (effect.composite && effect.composite!=='replace') || effect.iterationComposite==='accumulate'};
      seen.set(animation,row);
      tracked.add(animation);
      row.target_ref=target.getAttribute('data-capture-node');
      if(activeAction){row.action_id=activeAction.id;row.context_id=activeAction.context_id;row.action_started_ms=activeAction.started;row.association='action_window'}
      if(history.length<128)history.push(row);else truncated=true;
    }catch(e){}
  }
  function sample(){try{[...new Set([...document.getAnimations(),...tracked])].forEach(animation=>{
    remember(animation);const row=seen.get(animation);if(!row)return;
    row.target_ref=animation.effect.target.getAttribute('data-capture-node');
    if((!activeAction&&!row.action_id)||(row.action_id&&row.action_id===activeAction?.id)){
      row.samples=row.samples||[];if(row.samples.length<120){
        const css=getComputedStyle(animation.effect.target,animation.effect.pseudoElement||null);
        const keys=[...new Set(row.keyframes.flatMap(k=>Object.keys(k)))].filter(k=>!['offset','computedOffset','easing','composite'].includes(k));
        row.samples.push({time_ms:stamp()-(activeAction?.started||row.observed_at_ms),animation_time_ms:typeof animation.currentTime==='number'?animation.currentTime:null,phase:animation.playState==='finished'?'rest':'during',values:Object.fromEntries(keys.map(k=>[k,css[k]||'']))});
      }
    }
  })}catch(e){}}
  const animate=Element.prototype.animate;
  Element.prototype.animate=function(...args){const result=animate.apply(this,args);remember(result);return result};
  document.addEventListener('animationstart',sample,true);
  document.addEventListener('transitionrun',sample,true);
  document.addEventListener('scroll',e=>{
    const el=e.target===document?document.scrollingElement:e.target;
    let container='root';
    if(el!==document.scrollingElement){container=el.getAttribute('data-capture-scroll');if(!container){container='motion-scroll-'+(++targetSerial);el.setAttribute('data-capture-scroll',container)}}
    const previous=scrollPositions.get(el)||0;scrollPositions.set(el,el.scrollTop);
    lastTrigger={type:'scroll',position:el.scrollTop,container,direction:el.scrollTop<previous?'up':'down'};triggerTime=stamp();sample();
  },true);
  document.addEventListener('mouseover',()=>{lastTrigger={type:'hover'};triggerTime=stamp();sample()},true);
  document.addEventListener('focusin',()=>{lastTrigger={type:'focus'};triggerTime=stamp();sample()},true);
  const mutations=new Map();
  const observer=new MutationObserver(records=>{
    for(const record of records){
      if(mutations.size>=64 && !mutations.has(record.target)){truncated=true;continue;}
      const target=record.target;
      const style=target.getAttribute('style')||'';
      if(!/(transform|opacity|translate|rotate|scale|filter)/i.test(style))continue;
      const previous=mutations.get(target);
      if(previous && previous.value!==style){previous.changes++;previous.value=style;previous.last=stamp();if(previous.samples.length<120){const css=getComputedStyle(target);previous.samples.push({time_ms:stamp()-previous.first,phase:'during',values:{opacity:css.opacity,transform:css.transform,filter:css.filter}})}}
      else if(!previous){const css=getComputedStyle(target);mutations.set(target,{value:style,changes:1,first:stamp(),last:stamp(),trigger:{...lastTrigger},samples:[{time_ms:0,phase:'before',values:{opacity:css.opacity,transform:css.transform,filter:css.filter}}]});}
    }
  });
  observer.observe(document,{subtree:true,attributes:true,attributeFilter:['style']});
  const timer=setInterval(sample,100);
  window.__captureMotionObserver={
    begin(action){sample();mutations.clear();activeAction={...action,started:stamp()};},
    read(){sample();const extra=[];for(const [target,m] of mutations){if(m.changes>1 && m.last-m.first>20 && !target.getAnimations().length)extra.push({id:'script-'+mark(target).match(/"([^"]+)"/)[1],target:mark(target),target_ref:target.getAttribute('data-capture-node'),kind:'script-style',trigger:m.trigger,action_id:activeAction?.id,context_id:activeAction?.context_id,samples:m.samples,observed_at_ms:m.first})}return {observations:history.concat(extra).slice(0,128),truncated,canvas:document.querySelectorAll('canvas').length,video:document.querySelectorAll('video').length}},
    stop(){clearInterval(timer);observer.disconnect()}
  };
})();'''
MOTION_READ = r'''() => window.__captureMotionObserver?.read() || {observations:[], unavailable:true}'''
