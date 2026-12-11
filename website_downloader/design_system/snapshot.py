"""In-browser measurement of what a local copy shows. JavaScript of the page stays off.

Everything here runs through page.evaluate and CDP on the inert copies served by the
inspector; nothing touches the network or the source capture.
"""

UI_SCRIPT = r"""({limit})=>{
 const vw=innerWidth,vh=innerHeight,doc=document.documentElement;
 const alpha=c=>{const m=/rgba?\(([^)]+)\)/.exec(c||'');if(!m)return 0;const p=m[1].split(/[,/ ]+/).filter(Boolean);return p.length>3?parseFloat(p[3]):1};
 // The inspected copies are inert; hit testing ignores inert content, so measure without it.
 document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));
 const body=document.body;
 const text=(body?body.innerText:'').replace(/\s+/g,' ').trim();
 const uses=new Map();
 const add=(property,value,role,weight,inter)=>{if(!value)return;const k=property+'\u0001'+value+'\u0001'+role;let e=uses.get(k);
   if(!e){e={property,value,role,area:0,count:0,interactive:0};uses.set(k,e)}e.area+=weight;e.count+=1;if(inter)e.interactive+=1};
 const INTER=new Set(['A','BUTTON','INPUT','SELECT','TEXTAREA','SUMMARY']);
 const SKIP=new Set(['SCRIPT','STYLE','HEAD','META','LINK','TITLE','NOSCRIPT','TEMPLATE']);
 const sides=['top','right','bottom','left'];
 for(const e of [...document.querySelectorAll('*')].slice(0,limit)){
  if(SKIP.has(e.tagName))continue;
  const r=e.getBoundingClientRect(),cs=getComputedStyle(e);
  if(cs.display==='none'||cs.visibility==='hidden'||Number(cs.opacity)===0||r.width<1||r.height<1)continue;
  const inter=INTER.has(e.tagName)||['button','tab','link','menuitem'].includes(e.getAttribute('role'))||cs.cursor==='pointer';
  const area=Math.round(Math.min(r.width,vw*2)*Math.min(r.height,vh*8));
  const chars=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.replace(/\s+/g,' ').trim()).join(' ').length;
  if(chars){
   add('color',cs.color,e.tagName==='A'?'link-text':inter?'control-text':'text',chars,inter);
   add('font-size',cs.fontSize,'type',chars,false);add('font-weight',cs.fontWeight,'type',chars,false);add('font-family',cs.fontFamily,'type',chars,false);
   if(cs.lineHeight!=='normal')add('line-height',cs.lineHeight,'type',chars,false);
   if(cs.letterSpacing!=='normal'&&cs.letterSpacing!=='0px')add('letter-spacing',cs.letterSpacing,'type',chars,false);
  }
  if(alpha(cs.backgroundColor)>=.05)add('background-color',cs.backgroundColor,inter?'control-bg':'bg',area,inter);
  for(const s of sides){
   if(parseFloat(cs.getPropertyValue('border-'+s+'-width'))>0&&cs.getPropertyValue('border-'+s+'-style')!=='none'){
    const c=cs.getPropertyValue('border-'+s+'-color');if(alpha(c)>=.05)add('border-color',c,inter?'control-border':'border',1,inter);
    add('border-width',cs.getPropertyValue('border-'+s+'-width'),'border-width',1,false);}
   for(const k of ['padding','margin']){const v=cs.getPropertyValue(k+'-'+s);if(parseFloat(v)>0)add('space',v,'space',1,false)}
  }
  for(const k of ['row-gap','column-gap']){const v=cs.getPropertyValue(k);if(parseFloat(v)>0)add('space',v,'space',1,false)}
  for(const k of ['top-left','top-right','bottom-right','bottom-left']){const v=cs.getPropertyValue('border-'+k+'-radius');if(v&&v!=='0px')add('border-radius',v.split(' ')[0],'radius',1,false)}
  if(cs.boxShadow!=='none')add('box-shadow',cs.boxShadow,'shadow',1,false);
  const durations=cs.transitionDuration.split(',').map(x=>x.trim()),easings=cs.transitionTimingFunction.split(/,(?![^(]*\))/).map(x=>x.trim());
  durations.forEach((d,i)=>{if(parseFloat(d)>0){add('transition-duration',d,'motion',1,false);add('transition-timing-function',easings[i%easings.length],'motion',1,false)}});
 }
 // Paint: what is really behind each sample point, ignoring fixed/sticky chrome.
 const docH=Math.max(doc.scrollHeight,vh),stops=[];
 for(let y=0;y<docH&&stops.length<12;y+=vh)stops.push(y);
 const paint=new Map();let total=0;
 for(const y of stops){
  scrollTo(0,y);
  for(let gx=0;gx<5;gx++)for(let gy=0;gy<5;gy++){
   const list=document.elementsFromPoint((gx+.5)/5*vw,(gy+.5)/5*vh);let color=null,image=null;
   for(const e of list){
    const cs=getComputedStyle(e);if(cs.position==='fixed'||cs.position==='sticky')continue;
    if(!image&&cs.backgroundImage!=='none'&&e!==doc&&e!==body&&alpha(cs.backgroundColor)<.95)image=/gradient/.test(cs.backgroundImage)?'gradient':'image';
    if(alpha(cs.backgroundColor)>=.95){color=cs.backgroundColor;break}
   }
   const key=(image||'element')+'\u0001'+(color||'rgb(255, 255, 255)');paint.set(key,(paint.get(key)||0)+1);total++;
  }
 }
 scrollTo(0,0);
 const frames=[...document.querySelectorAll('iframe')].map(f=>{const r=f.getBoundingClientRect();
   return {src:f.src,cover:Math.min(1,Math.max(0,(Math.min(r.right,vw)-Math.max(r.left,0))*(Math.min(r.bottom,vh)-Math.max(r.top,0))/(vw*vh)))}});
 return {content:{text_chars:text.length,doc_height:docH,doc_width:doc.scrollWidth},
  paint:{total,surfaces:[...paint].map(([k,n])=>{const [source,color]=k.split('\u0001');return {source,color,area:n}})},
  uses:[...uses.values()].sort((a,b)=>b.area+b.count-a.area-a.count).slice(0,8000),frames};
}"""

# Visual properties kept per element; defaults and inherited repeats are dropped.
NODES_SCRIPT = r"""({maxNodes,perFamily,maxElements,maxDepth})=>{
 const vw=innerWidth,vh=innerHeight;
 const alpha=c=>{const m=/rgba?\(([^)]+)\)/.exec(c||'');if(!m)return 0;const p=m[1].split(/[,/ ]+/).filter(Boolean);return p.length>3?parseFloat(p[3]):1};
 const SIDES=['top','right','bottom','left'];
 const STYLE=['color','background-color','background-image','box-shadow','font-family','font-size','font-weight','font-style','line-height','letter-spacing','text-transform','text-decoration-line','text-align','white-space','cursor','list-style-type','display','flex-direction','flex-wrap','justify-content','align-items','row-gap','column-gap','grid-template-columns','opacity','overflow-x','object-fit','fill','stroke','stroke-width','position','top','right','bottom','left',
  ...SIDES.flatMap(s=>['border-'+s+'-width','border-'+s+'-style','border-'+s+'-color','padding-'+s,'margin-'+s]),'border-top-left-radius','border-top-right-radius','border-bottom-right-radius','border-bottom-left-radius'];
 const STATE=['color','background-color','background-image','box-shadow','opacity','text-decoration-line','transform','filter','outline-style','outline-width','outline-color','outline-offset','cursor',...SIDES.flatMap(s=>['border-'+s+'-color','border-'+s+'-width','border-'+s+'-style']),'border-top-left-radius','border-top-right-radius','border-bottom-right-radius','border-bottom-left-radius'];
 const INHERITED=new Set(['list-style-type','color','font-family','font-size','font-weight','font-style','line-height','letter-spacing','text-transform','text-align','cursor','white-space','fill','stroke']);
 const BLOCK=new Set(['div','p','h1','h2','h3','h4','h5','h6','section','article','aside','header','footer','main','nav','ul','ol','form','fieldset','figure','blockquote','pre','table','details','dialog','address']);
 const INLINE=new Set(['span','a','strong','em','b','i','small','label','code','abbr','sub','sup','u','s','mark','cite','time','q']);
 const DEFAULTS={'background-color':'rgba(0, 0, 0, 0)','background-image':'none','box-shadow':'none','font-style':'normal','letter-spacing':'normal','text-transform':'none','text-decoration-line':'none','text-align':'start','white-space':'normal','cursor':'auto','flex-direction':'row','flex-wrap':'nowrap','justify-content':'normal','align-items':'normal','row-gap':'normal','column-gap':'normal','grid-template-columns':'none','opacity':'1','overflow-x':'visible','object-fit':'fill','position':'static','top':'auto','right':'auto','bottom':'auto','left':'auto','stroke-width':'1px'};
 const SKIP_TAGS=new Set(['script','style','noscript','template','link','meta','head','title','source','track','param','iframe','object','embed','canvas','video','audio']);
 const ATTRS=['type','role','alt','placeholder','checked','disabled','colspan','rowspan','viewBox','aria-label','aria-checked','aria-selected','aria-expanded','aria-current','aria-disabled','aria-hidden','aria-haspopup','aria-controls','aria-valuenow','aria-valuemax','open'];
 const overlays=new Set();
 for(const e of document.querySelectorAll('*')){
  const cs=getComputedStyle(e);
  if(e.matches('dialog:not([open]),[role=dialog],[role=alertdialog]')){overlays.add(e);continue}
  if(cs.position==='fixed'||cs.position==='sticky'){
   const r=e.getBoundingClientRect();
   const nav=e.matches('nav,header,[role=navigation]')||e.querySelector('nav,[role=navigation]');
   if(!nav&&r.width*r.height>0)overlays.add(e);
  }
 }
 for(const e of overlays)e.setAttribute('data-ds-overlay','');
 const inOverlay=e=>!!e.closest('[data-ds-overlay]')||!!e.closest('svg:not(:root)')&&e.tagName.toLowerCase()!=='svg';
 const interactive=(e,cs)=>['A','BUTTON','INPUT','SELECT','TEXTAREA','SUMMARY'].includes(e.tagName)||['button','tab','link','menuitem','switch'].includes(e.getAttribute('role'))||cs.cursor==='pointer';
 const borders=cs=>SIDES.some(s=>parseFloat(cs.getPropertyValue('border-'+s+'-width'))>0&&cs.getPropertyValue('border-'+s+'-style')!=='none'&&alpha(cs.getPropertyValue('border-'+s+'-color'))>0);
 const family=(e,cs,r)=>{
  const tag=e.tagName.toLowerCase(),role=e.getAttribute('role');
  const bg=alpha(cs.backgroundColor),bw=borders(cs),surface=bg>=.05||bw||cs.boxShadow!=='none';
  const text=(e.innerText||'').trim(),pad=Math.max(...SIDES.map(s=>parseFloat(cs.getPropertyValue('padding-'+s))||0));
  if(tag==='button'||role==='button'||(tag==='input'&&['button','submit','reset'].includes(e.type)))return 'button';
  if(tag==='a')return((bg>=.5||bw)&&pad>=6&&text&&text.length<=40)?'button':'link';
  if(tag==='input')return ['checkbox','radio'].includes(e.type)?'choice':e.type==='hidden'?null:'field';
  if(tag==='textarea'||tag==='select')return 'field';
  if(role==='switch')return 'choice';
  if(tag==='nav'||role==='navigation')return 'nav';
  if(tag==='table')return 'table';
  if(role==='tablist')return 'tabs';
  if(tag==='details')return 'accordion';
  if(tag==='progress'||role==='progressbar')return 'progress';
  if((tag==='ul'||tag==='ol')&&e.querySelectorAll(':scope > li').length>=3)return 'list';
  if(surface&&text&&text.length<=24&&r.height<=32&&e.children.length<=2&&!interactive(e,cs))return 'badge';
  if(surface&&r.width>=140&&r.height>=80&&!(r.width>=vw*.9&&r.height>=vh*.5)&&(e.children.length>=2||(e.children.length>=1&&text.length>20)))return 'card';
  return null;
 };
 const rel=u=>{try{const x=new URL(u,location.href);if(x.origin===location.origin)return x.pathname.replace(/^\//,'');if(x.protocol==='data:'&&u.length<150000&&/^data:image\//.test(u))return u}catch(_){}return null};
 const els=[];
 const pathOf=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
  const a=[];for(let x=e;x&&x!==document.documentElement;x=x.parentElement)a.unshift(x.localName+':nth-child('+([...x.parentNode.children].indexOf(x)+1)+')');return 'html > '+a.join(' > ')};
 const styleOf=(e,cs,pcs,root)=>{
  const tag=e.tagName.toLowerCase(),out={};
  for(const p of STYLE){
   let v=cs.getPropertyValue(p);if(v===''||v==null)continue;
   if(p in DEFAULTS&&v===DEFAULTS[p])continue;
   if(/^(padding|margin|top|right|bottom|left)/.test(p)&&(v==='0px'||(v==='auto'&&p.length<7)))continue;
   if(/-radius$/.test(p)&&v==='0px')continue;
   if(/^border-(top|right|bottom|left)-(width|style|color)$/.test(p)){const s=p.split('-')[1];
     if(parseFloat(cs.getPropertyValue('border-'+s+'-width'))===0||cs.getPropertyValue('border-'+s+'-style')==='none'){if(p.endsWith('-width')||p.endsWith('-style')||true)continue}}
   if(p==='display'){const d=BLOCK.has(tag)?'block':tag==='li'?'list-item':INLINE.has(tag)?'inline':null;if(v===d)continue}
   if((p==='fill'||p==='stroke'||p==='stroke-width')&&tag!=='svg'&&!e.closest('svg'))continue;
   if(p==='stroke'&&v==='none')continue;
   if(!root&&INHERITED.has(p)&&pcs&&pcs.getPropertyValue(p)===v)continue;
   if(root&&/^margin/.test(p))continue;
   if(/^(top|right|bottom|left)$/.test(p)&&cs.position==='static')continue;
   out[p]=v;
  }
  return out;
 };
 const clean=s=>s.replace(/\s+/g,' ').trim();
 const build=(e,pcs,depth,root,state)=>{
  const tag=e.tagName.toLowerCase();
  if(SKIP_TAGS.has(tag))return null;
  const cs=getComputedStyle(e);
  if(cs.display==='none')return null;
  const r=e.getBoundingClientRect();
  if(r.width===0&&r.height===0&&!clean(e.textContent||''))return null;
  if(state.count>=maxElements||depth>maxDepth){state.issue='complexity_limit';return null}
  state.count++;state.els.push(e);
  const node={tag,attrs:{},style:styleOf(e,cs,pcs,root),children:[]};
  // An empty element with a box (an icon placeholder, a web component without its script, a spacer) keeps that box.
  if(!e.firstChild&&!['img','svg','input','select','textarea','br','hr'].includes(tag)&&r.width>0&&r.height>0){node.style.width=Math.round(r.width)+'px';node.style.height=Math.round(r.height)+'px';node.style['flex-shrink']='0'}
  for(const a of ATTRS){if(e.hasAttribute(a)){const v=e.getAttribute(a);node.attrs[a]=v}}
  if(tag==='img'){const s=rel(e.currentSrc||e.src||'');if(s)node.attrs.src=s;const w=Math.round(r.width),h=Math.round(r.height);node.style.width=w+'px';node.style.height=h+'px'}
  if(['input','select','textarea'].includes(tag)){node.style.width=Math.round(r.width)+'px';node.style.height=Math.round(r.height)+'px'}
  if(tag==='svg'){node.svg=e.outerHTML.length<60000?e.outerHTML:'';node.style.width=Math.round(r.width)+'px';node.style.height=Math.round(r.height)+'px';return node}
  // An empty pseudo-element still counts when it takes room or paints (icons and shapes drawn by CSS).
  const drawn=p=>!['none','normal'].includes(p.content)&&(p.content!=='""'||(parseFloat(p.width)>0&&parseFloat(p.height)>0)||alpha(p.backgroundColor)>0||p.backgroundImage!=='none'||parseFloat(p.borderTopWidth)>0);
  for(const pseudo of ['::before','::after']){const p=getComputedStyle(e,pseudo);if(drawn(p)){const ps=styleOf(e,p,cs,false);ps.content=p.content;node[pseudo==='::before'?'before':'after']=ps}}
  for(const c of e.childNodes){
   if(c.nodeType===3){const t=clean(c.textContent);if(t)node.children.push(t.slice(0,300))}
   else if(c.nodeType===1){const k=build(c,cs,depth+1,false,state);if(k)node.children.push(k)}
  }
  return node;
 };
 const nodes=[],sigs=new Map(),perFam={};
 window.__dsEls=[];
 for(const e of document.querySelectorAll('body *')){
  if(nodes.length>=maxNodes)break;
  if(SKIP_TAGS.has(e.tagName.toLowerCase())||inOverlay(e))continue;
  const cs=getComputedStyle(e);
  if(cs.display==='none'||cs.visibility==='hidden'||Number(cs.opacity)===0)continue;
  const r=e.getBoundingClientRect();
  if(r.width<8||r.height<8||r.width>2600||r.height>1800)continue;
  const fam=family(e,cs,r);
  if(!fam||(perFam[fam]||0)>=perFamily)continue;
  const sig=[fam,cs.backgroundColor,cs.color,cs.borderTopLeftRadius,cs.borderTopWidth,cs.borderTopColor,cs.boxShadow==='none'?'':cs.boxShadow,cs.fontSize,cs.fontWeight,cs.textDecorationLine,Math.round(r.height/8)].join('|');
  const seen=sigs.get(sig)||0;sigs.set(sig,seen+1);
  if(seen>=2)continue;
  const state={count:0,issue:null,els:[]};
  const tree=build(e,e.parentElement?getComputedStyle(e.parentElement):null,0,true,state);
  if(!tree)continue;
  if(!['button','badge','link','choice'].includes(fam))tree.style['max-width']=Math.round(r.width)+'px';
  else if(r.height<parseFloat(cs.lineHeight||'24')*1.6||cs.lineHeight==='normal')tree.style['white-space']='nowrap';
  // A control laid out as a block fills its container; alone in the sample it would shrink to its text.
  if(['button','link','badge','choice'].includes(fam)&&/^(block|flex|grid|list-item|table)/.test(cs.display))tree.style.width=Math.round(r.width)+'px';
  perFam[fam]=(perFam[fam]||0)+1;
  const index=nodes.length;
  e.setAttribute('data-ds-n',String(index));
  for(let a=e.parentElement;a&&a!==document.body;a=a.parentElement){const old=a.getAttribute('data-ds-a');a.setAttribute('data-ds-a',(old?old+' ':'')+index)}
  let stage=null;
  for(let a=e.parentElement;a;a=a.parentElement){const c=getComputedStyle(a).backgroundColor;if(alpha(c)>=.95){stage=c;break}}
  const region=e.closest('nav,header,[role=navigation],[role=banner]')?'nav':e.closest('footer,[role=contentinfo]')?'footer':'content';
  window.__dsEls.push(state.els);
  nodes.push({index,family:fam,tag:e.tagName.toLowerCase(),role:e.getAttribute('role'),region,rect:{w:Math.round(r.width),h:Math.round(r.height)},
   stage,selector:pathOf(e),capture_ref:e.getAttribute('data-capture-node'),interactive:interactive(e,cs),tree,sig,issue:state.issue,elements:state.count,repeats:1});
 }
 for(const n of nodes)n.repeats=sigs.get(n.sig);
 window.__dsRead=i=>window.__dsEls[i].map(e=>{const cs=getComputedStyle(e);return Object.fromEntries(STATE.map(p=>[p,cs.getPropertyValue(p)]))});
 return nodes;
}"""

# Layout, icons and brand: what the page shows, measured once per content context (US4).
LAYOUT_SCRIPT = r"""({maxCompositions,maxIcons})=>{
 const vw=innerWidth,vh=innerHeight;
 document.querySelectorAll('[inert]').forEach(e=>e.removeAttribute('inert'));
 const visible=(e,cs,r)=>cs.display!=='none'&&cs.visibility!=='hidden'&&Number(cs.opacity)!==0&&r.width>=1&&r.height>=1;
 const pathOf=e=>{if(e.id&&document.querySelectorAll('#'+CSS.escape(e.id)).length===1)return '#'+CSS.escape(e.id);
  const a=[];for(let x=e;x&&x!==document.documentElement;x=x.parentElement)a.unshift(x.localName+':nth-child('+([...x.parentNode.children].indexOf(x)+1)+')');return 'html > '+a.join(' > ')};
 const rel=u=>{try{const x=new URL(u,location.href);if(x.origin===location.origin)return x.pathname.replace(/^\//,'')}catch(_){}return null};
 const clean=s=>(s||'').replace(/\s+/g,' ').trim();
 const all=[...document.querySelectorAll('body *')].slice(0,6000);
 // Container: the centred width that most blocks share.
 const widths=new Map(),declared=new Map();
 for(const e of all){
  if(!e.children.length)continue;
  const cs=getComputedStyle(e),r=e.getBoundingClientRect();
  if(!visible(e,cs,r)||r.width<vw*.3||r.width>=vw*.99)continue;
  if(Math.abs(r.left-(vw-r.right))>3)continue;
  // A centred block that stops at its own max-width is the container; the rest only share its width by accident.
  if(/^\d+(\.\d+)?px$/.test(cs.maxWidth)&&Math.abs(parseFloat(cs.maxWidth)-r.width)<=1){const m=Math.round(parseFloat(cs.maxWidth));declared.set(m,(declared.get(m)||0)+1)}
  if(r.height<40)continue;
  const w=Math.round(r.width);widths.set(w,(widths.get(w)||0)+1);
 }
 const byCount=(a,b)=>b[1]-a[1]||b[0]-a[0];
 const top=[...declared].sort(byCount)[0],common=[...widths].sort(byCount)[0];
 const container=top?{width:top[0],max_width:top[0]+'px',count:top[1],window:vw}:(common&&common[1]>=2?{width:common[0],max_width:null,count:common[1],window:vw}:null);
 // Compositions: rows of columns inside page-level sections.
 const rowOf=(root)=>{
  const queue=[[root,0]];
  while(queue.length){
   const [e,d]=queue.shift();
   const kids=[...e.children].filter(k=>{const cs=getComputedStyle(k),r=k.getBoundingClientRect();return visible(k,cs,r)&&r.width>=60&&r.height>=24&&cs.position!=='absolute'&&cs.position!=='fixed'});
   if(kids.length>=2){
    const first=kids[0].getBoundingClientRect();
    const row=kids.filter(k=>Math.abs(k.getBoundingClientRect().top-first.top)<=8);
    if(row.length>=2)return row;
   }
   if(d<3)for(const k of e.children)queue.push([k,d+1]);
  }
  return null;
 };
 const sections=[];
 const seenEl=new Set();
 const pick=e=>{if(!seenEl.has(e)){seenEl.add(e);sections.push(e)}};
 for(const e of document.querySelectorAll('body > *, main > *, main > * > *, body > * > *')){
  const cs=getComputedStyle(e),r=e.getBoundingClientRect();
  if(['SCRIPT','STYLE','LINK','TEMPLATE'].includes(e.tagName)||!visible(e,cs,r)||r.height<80||r.width<vw*.5)continue;
  if(cs.position==='fixed'||cs.position==='sticky')continue;
  pick(e);
 }
 const compositions=[],seenKind=new Set();
 for(const e of sections){
  const r=e.getBoundingClientRect(),tag=e.tagName.toLowerCase();
  const row=rowOf(e);
  let kind,columns=row?row.length:1,ratio=null;
  const footer=tag==='footer'||e.getAttribute('role')==='contentinfo'||!!e.querySelector(':scope > footer');
  const head=tag==='header'||tag==='nav'||e.getAttribute('role')==='banner';
  if(footer)kind='footer';
  else if(head)kind='header';
  else if(row){
   const ws=row.map(k=>k.getBoundingClientRect().width);
   if(columns>=3&&Math.max(...ws)/Math.min(...ws)<=1.35)kind='grid';
   else if(columns===2){kind='split';ratio=Math.round(Math.max(...ws)/Math.min(...ws)*10)/10}
   else kind='grid';
  }else kind=e.querySelector('h1')?'hero':'stack';
  const key=kind+':'+columns;
  if(seenKind.has(key))continue;
  seenKind.add(key);
  const base=row?row[0].parentElement.getBoundingClientRect():r;
  const boxes=(row||[...e.children].slice(0,6)).map(k=>{const b=k.getBoundingClientRect();return {x:(b.left-base.left)/Math.max(1,base.width),y:(b.top-base.top)/Math.max(1,base.height),w:b.width/Math.max(1,base.width),h:b.height/Math.max(1,base.height)}});
  e.setAttribute('data-ds-comp',String(compositions.length));
  compositions.push({kind,columns,ratio,selector:pathOf(e),width:Math.round(r.width),height:Math.round(r.height),children:boxes,text:clean(e.innerText).slice(0,160),index:compositions.length,
   box:{x:Math.max(0,r.left+scrollX),y:Math.max(0,r.top+scrollY),w:r.width,h:r.height}});
  if(compositions.length>=maxCompositions)break;
 }
 // Icons and brand: drawings and small images, separate from components.
 const icons=new Map(),images=[];
 const region=e=>!!e.closest('header,nav,[role=banner]');
 let brandDone=false;
 for(const e of all){
  const tag=e.tagName.toLowerCase();
  if(tag!=='svg'&&tag!=='img')continue;
  if(e.closest('svg:not(:root)')&&tag==='svg'&&e.parentElement.closest('svg'))continue;
  const cs=getComputedStyle(e),r=e.getBoundingClientRect();
  if(!visible(e,cs,r))continue;
  const brand=!brandDone&&region(e)&&r.top<220&&r.width>=24&&r.width<=320;
  if(brand)brandDone=true;
  if(tag==='img'){
   const s=rel(e.currentSrc||e.src||'');
   const logo=/logo|marca|brand/i.test((e.alt||'')+' '+(e.title||''));
   if(s&&(brand||logo)&&r.width<=360&&r.height<=200)images.push({src:s,alt:e.alt||'',w:Math.round(r.width),h:Math.round(r.height),selector:pathOf(e)});
   continue;
  }
  if(!brand&&(r.width>128||r.height>128||r.width<8||r.height<8))continue;
  const markup=e.outerHTML;
  if(markup.length>12000)continue;
  const key=markup.replace(/\s+/g,' ');
  const entry=icons.get(key)||{svg:markup,w:Math.round(r.width),h:Math.round(r.height),color:cs.color,fill:cs.fill,stroke:cs.stroke,stroke_width:cs.strokeWidth,count:0,brand,selector:pathOf(e)};
  entry.count++;icons.set(key,entry);
 }
 return {container,compositions,icons:[...icons.values()].slice(0,maxIcons*3),images:images.slice(0,6)};
}"""


HIDE_TEXT = ("body *{color:transparent!important;text-shadow:none!important}"
             "button,a,input,select,textarea,nav{visibility:hidden!important}")
STILL = ("*,*::before,*::after{transition:none!important;caret-color:transparent!important}"
         "[data-ds-overlay]{visibility:hidden!important}")
STATE_FAMILIES = {"button", "link", "field", "choice", "card", "nav", "tabs", "accordion"}
STATES = (("hover", ("hover",), ("hover",)), ("active", ("active", "hover"), ("active", "hover")),
          ("focus", ("focus", "focus-visible"), ("focus-within",)))


async def inject(page, css):
    """Stylesheet by evaluate: page.add_style_tag never resolves while page scripts are off."""
    await page.evaluate("css => { const s = document.createElement('style'); s.textContent = css; document.head.append(s) }", css)


async def collect_ui(page, limit):
    """Measure content, paint, usage and child frames of the page in view."""
    return await page.evaluate(UI_SCRIPT, {"limit": limit})


async def settle(page):
    """Park every running animation at a fixed moment, keeping the rest of the stylesheet: two readings of one page must agree.

    The pause is declarative (play-state paused) and the time is set afterwards, so nothing depends on a frame being
    drawn in between; a pause requested through the API would still run until the next frame.
    """
    await inject(page, "*,*::before,*::after{animation-play-state:paused!important}")
    await page.evaluate("""() => {
        document.getAnimations().forEach(a => { try { a.finish() } catch (_) { a.currentTime = 0 } });
        document.querySelectorAll("svg").forEach(s => { try { s.pauseAnimations(); s.setCurrentTime(0) } catch (_) {} }) }""")  # SMIL is not in getAnimations()

async def freeze(page):
    """Stable reading: finish finite animations, rewind infinite ones, stop transitions."""
    await page.evaluate("""() => document.getAnimations().forEach(a => {
        try { a.finish() } catch (_) { a.currentTime = 0 } a.pause() })""")
    await inject(page, STILL)


def diff(rest, state):
    return {i: {k: v for k, v in after.items() if before.get(k) != v}
            for i, (before, after) in enumerate(zip(rest, state))
            if any(before.get(k) != v for k, v in after.items())}


async def read_states(page, cdp, root_id, node):
    """Force pseudo-classes on the node and its ancestors, as a real pointer would."""
    index = node["index"]
    rest = await page.evaluate("i => window.__dsRead(i)", index)
    target = (await cdp.send("DOM.querySelector", {"nodeId": root_id, "selector": f'[data-ds-n="{index}"]'}))["nodeId"]
    ancestors = (await cdp.send("DOM.querySelectorAll", {"nodeId": root_id, "selector": f'[data-ds-a~="{index}"]'}))["nodeIds"][-8:]
    found = {}
    for name, on_target, on_ancestor in STATES:
        try:
            for nid in ancestors:
                await cdp.send("CSS.forcePseudoState", {"nodeId": nid, "forcedPseudoClasses": list(on_ancestor)})
            await cdp.send("CSS.forcePseudoState", {"nodeId": target, "forcedPseudoClasses": list(on_target)})
            changed = diff(rest, await page.evaluate("i => window.__dsRead(i)", index))
        finally:
            for nid in (*ancestors, target):
                await cdp.send("CSS.forcePseudoState", {"nodeId": nid, "forcedPseudoClasses": []})
        if name == "focus":
            # The browser's own focus ring (outline-style: auto) is not a declaration of the site.
            changed = {i: {k: v for k, v in props.items() if not (k.startswith("outline") and props.get("outline-style") == "auto")}
                       for i, props in changed.items()}
            changed = {i: props for i, props in changed.items() if props}
        if changed:
            found[name] = changed
    return found


async def collect_nodes(page, options, shots=None):
    """Component trees with rest style and forced states; page must already be loaded."""
    await freeze(page)
    nodes = await page.evaluate(NODES_SCRIPT, {"maxNodes": 120, "perFamily": 30, "maxElements": 160, "maxDepth": 12})
    cdp = await page.context.new_cdp_session(page)
    try:
        await cdp.send("DOM.enable")
        await cdp.send("CSS.enable")
        root = (await cdp.send("DOM.getDocument", {"depth": 0}))["root"]["nodeId"]
        for node in nodes:
            node["states"] = {}
            if node["family"] in STATE_FAMILIES:
                try:
                    node["states"] = await read_states(page, cdp, root, node)
                except Exception as error:  # a node that cannot be forced still has its rest style
                    node["issue"] = node.get("issue") or "state_unavailable: " + str(error)[:120]
    finally:
        await cdp.detach()
    if shots:
        folder, prefix = shots
        folder.mkdir(parents=True, exist_ok=True)
        for node in nodes:
            node["shot"] = None
            try:
                target = folder / (prefix + "-" + str(node["index"]) + ".png")
                await page.locator('[data-ds-n="%d"]' % node["index"]).screenshot(path=str(target), animations="disabled", timeout=2500)
                node["shot"] = ".ds-tmp/" + target.name
            except Exception:
                pass
    return nodes


async def backdrop(page, path):
    """Viewport photo with text and controls hidden: the composition without words."""
    await inject(page, HIDE_TEXT)
    await page.screenshot(path=str(path), animations="disabled", timeout=8000)


async def collect_layout(page, package, prefix):
    """Container, recurring compositions (with a picture of each), icons and brand. Page must already be loaded."""
    from pathlib import Path
    layout = await page.evaluate(LAYOUT_SCRIPT, {"maxCompositions": 6, "maxIcons": 48})
    await page.evaluate("() => document.querySelectorAll('img[loading]').forEach(i => { i.loading = 'eager' })")
    for item in layout["compositions"]:
        box, item["image"] = item.pop("box"), None
        name = "ds-assets/layout-%s-%d.jpg" % (prefix, item["index"])
        try:
            target = Path(package) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            await page.screenshot(path=str(target), type="jpeg", quality=70, animations="disabled", full_page=True, timeout=5000,
                                  clip={"x": box["x"], "y": box["y"], "width": max(1, min(box["w"], 2600)), "height": max(1, min(box["h"], 1000))})
            item["image"] = name
        except Exception:
            pass
    return layout