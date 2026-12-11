/* Authored documentation runtime. No source handlers, dynamic code or network. */
(() => {
  'use strict';
  const data=JSON.parse(document.getElementById('ds-motion-data').textContent);
  const entries=[],errors=[],media=matchMedia('(prefers-reduced-motion: reduce)');
  let reduced=media.matches;
  const allowed=new Set(['opacity','transform','translate','rotate','scale','color','backgroundColor','borderRadius','borderColor','filter','clipPath','boxShadow','textShadow','letterSpacing','offsetDistance','strokeDashoffset']);
  // Captured CSS can contain other animations. The example controls only its authored replay.
  document.getAnimations().forEach(a=>a.cancel());
  for(const row of (data.effects||[]).slice(0,128)){
    try{
      if(!/^\[data-ds-motion-target="t\d+"\]$/.test(row.target))throw Error('Invalid target');
      const nodes=document.querySelectorAll(row.target);if(nodes.length!==1)throw Error('Ambiguous target');
      const target=nodes[0],frames=row.keyframes.slice(0,120).map(f=>Object.fromEntries(Object.entries(f).filter(([k,v])=>(allowed.has(k)||['offset','easing'].includes(k))&&['number','string'].includes(typeof v))));
      const timing={...row.timing,iterations:row.timing.iterations==='infinite'?Infinity:row.timing.iterations,pseudoElement:row.pseudo||null};
      const animation=target.animate(frames,timing);animation.cancel();
      entries.push({row,target,animation});
    }catch(error){errors.push(String(error));}
  }
  function rest(){for(const e of entries){e.animation.pause();const end=(e.row.timing.duration||0)*(e.row.timing.iterations==='infinite'?1-1e-6:1);e.animation.currentTime=Math.max(0,e.row.timing.delay||0)+end;if(getComputedStyle(e.target,e.row.pseudo||null).opacity==='0')e.target.style.opacity='1';}}
  function command(name){
    if(name==='reduce'){reduced=true;rest();return;}
    if(name==='pause'){entries.forEach(e=>{const time=e.animation.currentTime;e.animation.pause();e.animation.currentTime=time;});return;}
    if(name==='play'||name==='replay'){
      reduced=media.matches;if(reduced){rest();return;}
      for(const e of entries){if(name==='replay'||['idle','finished'].includes(e.animation.playState))e.animation.currentTime=0;e.animation.play();}
    }
  }
  document.querySelectorAll('[data-motion-command]').forEach(button=>button.addEventListener('click',()=>command(button.dataset.motionCommand)));
  const sample=()=>entries.map(e=>({id:e.row.id,time:e.animation.currentTime,playState:e.animation.playState,values:Object.fromEntries([...new Set(e.row.keyframes.flatMap(f=>Object.keys(f)))].filter(k=>allowed.has(k)).map(k=>[k,getComputedStyle(e.target,e.row.pseudo||null)[k]]))}));
  window.__dsMotion={command,sample,entries,errors,get reduced(){return reduced}};
  media.addEventListener('change',e=>{reduced=e.matches;if(reduced)rest();});
  if(reduced)rest();
})();
