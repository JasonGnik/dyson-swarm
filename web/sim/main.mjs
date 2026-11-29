import {DAY} from './physics.mjs';
import {reportError} from './diagnostics.mjs';
import {guide,roadmap,overview,articles} from './story.mjs';
const $=id=>document.getElementById(id);
const errorOf=e=>e.error||new Error(e.message||'A script could not load.');
window.addEventListener('error',e=>reportError(errorOf(e)));
window.addEventListener('unhandledrejection',e=>reportError(e.reason));
function element(tag,text){const el=document.createElement(tag);el.textContent=text;return el;}
function rows(target,entries){target.replaceChildren(...entries.map(([key,value])=>{
 const row=document.createElement('div');row.append(element('dt',key),element('dd',value));return row;
}));}
async function open(){
 const response=await fetch('data/parameters.json');if(!response.ok)throw Error('Simulation data unavailable');
 const {values:p,provenance}=await response.json(),parts=articles(p);
 let view,worker,inspector,state,messages=0,step=-1,road=-1,selected=null,host='Earth',savedCamera;
 let failedScene=null,lost=false,reading=false,version=0;
 const canvas=$('flightCanvas'),mobile=matchMedia('(max-width:720px)');
 function right(open){$('contextBody').hidden=!open;$('contextToggle').setAttribute('aria-expanded',open);
  $('contextToggle').querySelector('.toggle-mark').textContent=open?'−':'+';}
 if(matchMedia('(pointer: coarse)').matches)$('viewHint').textContent='Drag to orbit · Tap to inspect';
 right(!mobile.matches);$('contextToggle').onclick=()=>right($('contextBody').hidden);
 function buttons(target,ids){target.replaceChildren(...ids.map(id=>{const b=element('button',id==='sun'?'Sun':parts[id].title);b.dataset.inspect=id;
   b.onclick=()=>inspect(id);return b;}));}
 buttons($('partButtons'),Object.keys(parts));
 function active(){
  if(selected){const a=parts[selected];return [a.shot,a.ids.map(k=>k==='Earth'&&selected==='receiver'?host:k),'inspect'];}
  if(road>=0)return [roadmap[road][2],roadmap[road][3],'road'];
  if(step>=0&&step<6)return [step,guide[step][4],'guide'];
  return [6,['collector','relay','pole'],'default'];
 }
 function updateCamera(){
  const [shot,ids,mode]=active();
  $('space').dataset.mode=mode;$('space').dataset.highlight=ids.join(' ');$('space').dataset.shot=shot;
  const still='assets/story-'+(shot+1)+'.jpg';if(!$('still').hidden&&$('still').getAttribute('src')!==still)$('still').src=still;
  view?.setShot(shot,!view.drawn);view?.highlight(ids,mode,selected==='receiver'?host:p.planets.some(x=>x.name===selected)?selected:'Earth');
  if(view&&mode==='inspect'&&view.chosen&&(view.chosen.instance!==undefined||
     (selected==='relay'&&view.chosen.root!==view.relay))){
   const pos=view.position(selected),look=pos.clone().multiplyScalar(.56),eye=pos.clone().normalize().multiplyScalar(5.8);
   eye.y+=2.1;view.fly(eye,look);
  }
  if(view&&mode==='inspect'&&['receiver',...p.planets.map(o=>o.name)].includes(selected)&&state){
   const planet=selected==='receiver'?host:selected,look=view.position(planet);
   const eye=look.clone().add(view.cam.position.clone().sub(view.controls.target).normalize().multiplyScalar(mobile.matches?3.7:2.8));
   view.fly(eye,look);
  }
  failedScene=null;
 }
 function updateStory(){
  const running=step>=0;
  $('guide').hidden=!running||road>=0;$('start').lastElementChild.textContent=running?'End guide':'Start guide';
  let facts=overview;
  if(step>=0&&step<6){const [title,sentence,why,explain,ids]=guide[step];
   $('counter').textContent='Guide · '+(step+1)+' / 6';$('title').textContent=title;$('sentence').textContent=sentence;
   facts=[why,explain,ids];}
  if(step===6){$('counter').textContent='Guide complete';$('title').textContent='A solar system on the move';$('sentence').textContent='The swarm supplies the light, the Sun supplies the gas, and the helpers keep the family of orbits together. To brake, the same engine works at the opposite pole.';}
  $('progress').replaceChildren(...guide.map((_,i)=>{const mark=document.createElement('i');if(i<=step)mark.className='done';return mark;}));
  $('back').disabled=step<=0;$('next').textContent=step===6?'Explore':step===5?'Finish →':'Next →';
  if(road>=0)facts=[roadmap[road][0],roadmap[road][1],roadmap[road][3]];
  $('nowTitle').textContent=facts[0];$('nowText').textContent=facts[1];buttons($('connectedParts'),facts[2]);
  updateCamera();
 }
 function setStep(i){step=i;road=-1;$('roadmap').hidden=true;$('roadBtn').setAttribute('aria-expanded','false');
  if(mobile.matches)right(false);updateStory();}
 const next=()=>setStep(step===6?-1:Math.min(step+1,6)),back=()=>{if(step>0)setStep(step-1);};
 $('next').onclick=next;$('back').onclick=back;$('start').onclick=()=>setStep(step<0?0:-1);$('endGuide').onclick=()=>setStep(-1);
 function roadStep(i){road=i;$('roadmap').hidden=i<0;$('roadBtn').setAttribute('aria-expanded',i>=0);
  [...$('roadSteps').children].forEach((b,j)=>{b.setAttribute('aria-pressed',j===i);b.lastChild.hidden=j!==i;});updateStory();}
 $('roadSteps').replaceChildren(...roadmap.map(([title,words],i)=>{const b=element('button',title);b.append(element('small',words));b.onclick=()=>roadStep(i);return b;}));
 $('roadBtn').onclick=()=>{if(mobile.matches)right(false);roadStep(road<0?0:-1);};$('closeRoad').onclick=()=>roadStep(-1);
 $('reset').onclick=updateCamera;
 document.addEventListener('keydown',e=>{
  if($('inspect').open||$('engineering').open||e.altKey||e.metaKey||e.ctrlKey)return;
  if(e.key==='Escape'){if(road>=0)roadStep(-1);else if(step>=0)setStep(-1);return;}
  if(road<0&&step>=0&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();(e.key==='ArrowRight'?next:back)();}
 });
 // Keep the studio viewer out of the initial module and texture requests.
 async function inspect(id,planet='Earth',pick=null){
  const a=parts[id];if(!a)return;
  const ticket=++version;host=planet||'Earth';
  if(!selected&&view)savedCamera=[view.cam.position.clone(),view.controls.target.clone()];
  if(view)view.chosen=pick;selected=id;updateCamera();view?.hover(null);$('pickHint').hidden=true;
  $('inspectKind').textContent=a.kind;$('inspectTitle').textContent=a.title;$('inspectText').textContent=a.what;
  $('inspectConnection').textContent=id==='receiver'?a.connection.replace(/planet$/,host):a.connection;
  $('reasoning').replaceChildren(...[['Why this design',a.why],['How it gets there',a.build],['What it means for us',a.us]].flatMap(([title,body])=>[element('h3',title),element('p',body)]));
  let stats=a.stats;
  if(id==='receiver'&&host!=='Earth'){
   const rings=p.active.visuals.ring_radii_m[host],field='active.visuals.ring_radii_m.'+host;
   stats=[['Inner '+host+' ring',Math.round(rings[0]/1000).toLocaleString('en-US')+' km',field+'.0'],['Local rings',rings.length,field]];
  }
  rows($('inspectStats'),stats);$('inspectSources').replaceChildren(...stats.map(([label,,key])=>{
   const [field,...rest]=key.split('.'),s=provenance[field];return element('p',label+' · '+s.file+' · '+[s.key,...rest].join('.'));}));
  $('inspectSources').parentElement.open=false;
  if(!$('inspect').open)$('inspect').showModal();$('inspect').scrollTop=0;$('closeInspect').focus({preventScroll:true});
  $('modelStatus').textContent='Opening model…';$('modelViewport').dataset.loaded='';
  try{const {Inspector,cutaway}=await import('./inspect.mjs');if(ticket!==version)return;
   if(id==='pole'&&!inspector){$('cutaway').innerHTML=cutaway;$('cutaway').hidden=false;$('cadCanvas').hidden=true;$('fitModel').hidden=true;
    $('modelHint').textContent='Cross-section through the north pole';$('modelViewport').dataset.loaded='cutaway';$('modelStatus').textContent='';return;}
   inspector??=new Inspector();await inspector.show(id);
  }catch(error){if(ticket===version){$('modelStatus').textContent='Model unavailable. Close and reopen to retry.';reportError(error);}}
 }
 $('closeInspect').onclick=()=>$('inspect').close();
 $('inspect').addEventListener('close',()=>{if($('inspect').open)return;version++;inspector?.clear();selected=null;updateCamera();if(savedCamera)view?.fly(...savedCamera);savedCamera=null;});
 let engineering;
 async function openEngineering(key){if(!$('engineering').open)$('engineering').showModal();reading=true;
  try{engineering??=(await import('./engineering.mjs')).engineering(()=>({p,state}));await engineering.open(key);}catch(e){reportError(e);}}
 $('engineeringBtn').onclick=()=>openEngineering();
 $('inspectEngineering').onclick=()=>openEngineering(p.planets.some(o=>o.name===selected)?'planets':selected);
 $('closeEngineering').onclick=()=>$('engineering').close();$('engineering').addEventListener('close',()=>{reading=false;});
 updateStory();
 let busy=true,previous=performance.now(),pending=0,lastDraw=0,lastUI=0;
 function stopWorker(e){worker?.terminate();worker=null;reportError(e);}
 try{worker=new Worker(new URL('./worker.mjs?story=2',import.meta.url),{type:'module'});
  worker.onmessage=({data})=>{
   if(data?.type==='error'){stopWorker(data.error);return;}
   if(!data?.track||data.planets?.length!==8||data.orbits?.length!==8||data.forces?.length!==9){stopWorker(new Error('Incompatible story worker response'));return;}
   state=data;messages++;busy=false;
  };
  worker.onerror=e=>{e.preventDefault();stopWorker(errorOf(e));};worker.postMessage({params:p});
 }catch(e){stopWorker(e);}
 try{const {FlightView}=await import('./flight-view.mjs');view=new FlightView(canvas,p,inspect);updateCamera();}
 catch(e){reportError(e);}
 function fallback(){$('still').src='assets/story-'+(active()[0]+1)+'.jpg';canvas.hidden=true;$('labels').hidden=true;$('still').hidden=false;}
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true;fallback();reportError(new Error('WebGL context lost'));});
 canvas.addEventListener('webglcontextrestored',()=>{lost=false;failedScene=null;});
 document.addEventListener('visibilitychange',()=>{previous=performance.now();pending=0;});
 const quantum=DAY/4;
 function frame(now){
  if(!document.hidden&&state){
   pending+=Math.max(0,now-previous)*2*DAY/1000;
   if(worker&&!busy&&pending>=quantum){const ticks=Math.floor(pending/quantum);pending-=ticks*quantum;busy=true;worker.postMessage({ticks});}
   if(view&&!lost&&!reading&&failedScene===null&&now-lastDraw>=(selected?65:32)){
    try{canvas.hidden=false;$('labels').hidden=false;view.draw(state,now);$('still').hidden=true;lastDraw=now;}
    catch(e){failedScene=view.step;fallback();reportError(e);}
   }
   if(reading&&now-lastUI>500){engineering?.refresh();lastUI=now;}
  }
  previous=now;requestAnimationFrame(frame);
 }
 window.swarmDebug={snapshot:()=>state&&({solar:state,messages}),visual:()=>({
  step,shot:view?.step,road,selected,mode:$('space').dataset.mode,focus:view?.focus,edges:view?.highlightEdges,
  settled:!!view?.settled,fallback:!$('still').hidden,triangles:view?.renderer.info.render.triangles||0,
  calls:view?.renderer.info.render.calls||0,pixelRatio:view?.renderer.getPixelRatio(),eye:view?.cam.position.toArray()}),
  screenPoint:id=>view?.project(view.position(id))};
 requestAnimationFrame(frame);
}
open().catch(reportError);
