/* Authored offline runtime: declarative data only, without source code or network. */
(() => {
  const rows = JSON.parse(document.getElementById('capture-motion-data').textContent);
  const entries = [], errors = [], media = matchMedia('(prefers-reduced-motion: reduce)');
  const opacityFallback = new Map(); let reduced = media.matches;
  const properties = row => new Set(row.keyframes.flatMap(f=>Object.keys(f).filter(k=>!['offset','easing','computedOffset'].includes(k))));
  // Native transitions stay on, except while a replayed transition drives the target.
  const muted = new Map();
  function mute(target){
    if(!muted.has(target))muted.set(target,[target.style.getPropertyValue('transition'),target.style.getPropertyPriority('transition')]);
    target.style.setProperty('transition','none','important');
  }
  function unmute(target){
    if(!muted.has(target)||entries.some(e=>e.target===target&&e.active))return;
    const [value,priority]=muted.get(target);muted.delete(target);
    if(value)target.style.setProperty('transition',value,priority);else target.style.removeProperty('transition');
  }
  function stop(entry){entry.animation.cancel();entry.active=false;unmute(entry.target);}
  // True when the copy already rests on the last keyframe, so holding it would only block :hover.
  function restsOnEnd(entry){
    const read=()=>[...entry.properties].map(k=>{const v=getComputedStyle(entry.target,entry.row.pseudo||null)[k];return v==='matrix(1, 0, 0, 1, 0, 0)'?'none':v;}).join('|');
    entry.animation.pause();entry.animation.currentTime=Math.max(0,entry.row.timing.delay)+entry.row.timing.duration;
    const end=read();entry.animation.cancel();return end===read();
  }
  for (const row of rows) {
    try {
      const target = document.querySelector(row.target); if (!target) continue;
      // Only a replayed CSS animation duplicates a native one.
      if(row.kind==='css-animation')target.style.setProperty('animation','none','important');
      if(row.pseudo){const style=document.createElement('style');style.textContent=row.target+row.pseudo+'{animation:none!important;transition:none!important}';document.head.append(style);}
      const timing = {...row.timing,pseudoElement:row.pseudo||null,fill:row.kind==='css-transition'?'both':row.timing.fill,iterations:row.timing.iterations==='infinite'?Infinity:row.timing.iterations};
      const animation = target.animate(row.keyframes,timing);animation.cancel();
      const entry={row,target,animation,properties:properties(row),triggered:false,active:false,releasable:false};entries.push(entry);
      if(row.kind==='css-transition'){
        entry.releasable=restsOnEnd(entry);
        animation.onfinish=()=>{if(entry.releasable&&!reduced&&animation.playState==='finished')stop(entry);};
      }
      entry.start=()=>{
        entry.triggered=true;if(reduced)return;
        for(const other of entries)if(other!==entry && other.target===target && [...entry.properties].some(p=>other.properties.has(p)))stop(other);
        entry.active=true;if(row.kind==='css-transition')mute(target);animation.currentTime=0;animation.play();
      };
      const triggerTarget=row.trigger.element_ref?document.querySelector(`[data-capture-node="${row.trigger.element_ref}"]`):target;
      entry.triggerTarget=triggerTarget;
      if(row.trigger.type==='hover')triggerTarget?.addEventListener('mouseenter',entry.start);
      if(row.trigger.type==='focus')triggerTarget?.addEventListener('focus',entry.start);
      if(row.trigger.type==='click')triggerTarget?.addEventListener('click',entry.start);
      if(row.trigger.type==='scroll'){
        const root=row.trigger.container==='root'?document.scrollingElement:document.querySelector(`[data-capture-scroll="${row.trigger.container}"]`);
        if(root)(root===document.scrollingElement?document:root).addEventListener('scroll',()=>{
          const reached=row.trigger.direction==='up'?root.scrollTop<=row.trigger.position:root.scrollTop>=row.trigger.position;
          if(!entry.triggered && reached)entry.start();
        },{passive:true});
      }
    }catch(error){errors.push({id:row.id,message:String(error)});}
  }
  function final(entry){
    if(entry.releasable&&getComputedStyle(entry.target).opacity!=='0'){stop(entry);return;}
    if(entry.row.kind==='css-transition')mute(entry.target);
    entry.animation.pause();entry.animation.currentTime=Math.max(0,entry.row.timing.delay)+entry.row.timing.duration*(entry.row.timing.iterations==='infinite'?1-1e-6:1);
    if(getComputedStyle(entry.target).opacity==='0'){
      if(!opacityFallback.has(entry.target))opacityFallback.set(entry.target,[entry.target.style.getPropertyValue('opacity'),entry.target.style.getPropertyPriority('opacity')]);
      entry.target.style.setProperty('opacity','1','important');
    }
  }
  function command(name){
    if(name==='reduce'){reduced=true;entries.forEach(final);return;}
    if(name==='pause'){entries.filter(e=>e.active).forEach(e=>e.animation.pause());return;}
    if(name==='play'||name==='replay'){
      reduced=media.matches;if(reduced){entries.forEach(final);return;}
      for(const [target,[value,priority]] of opacityFallback)if(value)target.style.setProperty('opacity',value,priority);else target.style.removeProperty('opacity');
      opacityFallback.clear();
      if(name==='replay'){
        entries.forEach(e=>{stop(e);e.triggered=false;});
        entries.filter(e=>e.row.trigger.type==='load').forEach(e=>e.start());
      }else entries.filter(e=>e.active).forEach(e=>e.animation.play());
    }
  }
  function sample(){return entries.map(e=>({id:e.row.id,time:e.animation.currentTime,playState:e.animation.playState,
    values:Object.fromEntries([...e.properties].map(k=>[k,getComputedStyle(e.target)[k]]))}));}
  window.__captureMotion={command,sample,entries,errors};
  // Load effects start after every entry was measured against the resting style.
  for(const entry of entries)if(entry.row.trigger.type==='load')try{entry.start();}catch(error){errors.push({id:entry.row.id,message:String(error)});}
  if(reduced)entries.forEach(final);
  media.addEventListener('change',e=>{reduced=e.matches;if(reduced)entries.forEach(final);else command('replay');});
})();
