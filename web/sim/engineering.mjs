const $=id=>document.getElementById(id);
const node=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el;};
function details(title,body){const d=document.createElement('details');d.append(node('summary',title),body);return d;}
export function engineering(telemetry){
 let data,tab='sun',history=[],request=0;const volumes=new Map();
 const content=$('engContent'),nav=$('engNav');
 function reset(){content.scrollTop=0;content.replaceChildren();++request;}
 function back(){const b=node('button','← Back to reading');b.onclick=()=>{const prev=history.pop();prev?record(prev.id,prev.heading,false):section(tab);};return b;}
 function link(id,title,heading=''){const a=node('a',title);a.href='#record-'+id;a.dataset.record=id;a.dataset.heading=heading;return a;}
 function values(obj){
  const block=node('div',''),list=node('dl','');block.append(list);
  for(const [key,value] of Object.entries(obj)){
   if(value!==null&&typeof value==='object'){block.append(ledger(key,value));continue;}
   const row=node('div','');row.append(node('dt',key.replaceAll('_',' ')),node('dd',String(value)));list.append(row);
  }
  return block;
 }
 function ledger(title,obj){
  const body=node('div',''),d=details(title.replaceAll('_',' '),body);
  d.addEventListener('toggle',()=>{if(d.open&&!body.hasChildNodes())body.append(values(obj));});return d;
 }
 function section(key){
  reset();history=[];tab=key;content.dataset.section=key;delete content.dataset.record;
  for(const b of nav.children)b.setAttribute('aria-current',b.dataset.key===key);
  const entry=data.sections.find(o=>o.key===key);
  if(entry){
   content.append(node('h2',entry.title),node('p',entry.summary));
   const eq=document.createElementNS('http://www.w3.org/1998/Math/MathML','math');eq.setAttribute('display','block');eq.innerHTML='<mrow>'+entry.equation+'</mrow>';
   const figures=node('dl','');figures.className='eng-figures';
   for(const [label,value] of entry.figures){const item=node('div','');item.append(node('dt',label),node('dd',value));figures.append(item);}
   content.append(eq,node('p',entry.meaning),figures,node('h3','Derivations & evidence'));
   const ul=node('ul','');for(const [id,title,heading] of entry.readings){const li=node('li','');li.append(link(id,title,heading));ul.append(li);}
   content.append(ul,node('h3','Design ledgers'));
   for(const [name,value] of Object.entries(entry.ledgers))content.append(ledger(name,value));
  }else if(key==='live'){
   content.append(node('h2','Live forces & power'),node('p','The departure profile runs at two simulated days per second. These readings come from the same worker that moves the planets.'));
   for(const [key,title] of [['liveFields','Sun and exhaust'],['liveForces','Planet control forces'],['livePower','Collected sunlight at full thrust']]){
    const dl=node('dl','');dl.id=key;content.append(node('h3',title),dl);}
   refresh();
  }else if(key==='sources'){
   content.append(node('h2','Sources & assumptions'),node('p','The original papers, recorded assumptions and open checks are available here.'));
   for(const [k,title] of [['papers','Original papers and laboratory comparisons'],['assumptions','Full assumption register'],['physics','Physical bounds and derivations']]){const row=node('p','');row.append(link(data.index[k],title));content.append(row);}
   content.append(ledger('Run D assumption data',data.register),ledger('Engineering gate and open questions',data.gate),ledger('Source of each simulation parameter',data.provenance));
  }else{
   content.append(node('h2','Reference library'));
   for(const [id,doc] of Object.entries(data.documents)){const row=node('p','');row.append(link(id,doc.title));content.append(row);}
  }
 }
 async function record(id,heading,push=true){
  if(push&&content.dataset.record)history.push({id:content.dataset.record,heading:''});
  reset();const ticket=request;
  let doc=data.documents[id];
  if(!doc){const group=id[0];if(!volumes.has(group))volumes.set(group,fetch('data/reading-'+group+'.json').then(r=>{if(!r.ok)throw Error('Reading unavailable');return r.json();}).catch(e=>{volumes.delete(group);throw e;}));
   doc=(await volumes.get(group))[id];}
  if(ticket!==request)return;content.dataset.record=id;const body=node('div','');body.innerHTML=doc.html;content.append(back(),body);
  if(heading){const anchor=body.querySelector('#'+CSS.escape(decodeURIComponent(heading)));anchor?.scrollIntoView({block:'start'});}
 }
 content.onclick=async e=>{
  const a=e.target.closest('a');if(!a)return;
  if(a.dataset.record){e.preventDefault();await record(a.dataset.record,a.dataset.heading);return;}
  if(!a.dataset.file)return;e.preventDefault();
  if(content.dataset.record)history.push({id:content.dataset.record,heading:''});
  reset();const ticket=request;delete content.dataset.record;const path=a.dataset.file;
  content.append(back(),node('h2',a.textContent),node('p',decodeURI(path)));
  const r=await fetch('../../'+path);if(ticket!==request)return;
  if(!r.ok){content.append(node('p','This source file is unavailable in this copy.'));return;}
  const text=await r.text();if(ticket===request)content.append(path.endsWith('.json')?values(JSON.parse(text)):node('pre',text));
 };
 function refresh(){
  if(tab!=='live'||!$('liveFields'))return;const {p,state}=telemetry();if(!state)return;
  const value=(v,unit)=>v.toExponential(3)+' '+unit;
  function fill(id,entries){$(id).replaceChildren(...entries.map(([k,v])=>{const row=node('div','');row.append(node('dt',k),node('dd',v));return row;}));}
  fill('liveFields',[['Thrust',value(state.track.force,'N')],['Acceleration',value(state.track.a,'m/s²')],['Speed',value(state.track.v,'m/s')],['Distance',value(state.track.meters,'m')],['Mass flow',value(state.track.flow,'kg/s')],['Exhaust speed',value(state.track.speed,'m/s')]]);
  fill('liveForces',p.planets.map(({name},i)=>[name,value(Math.hypot(...state.forces[i+1]),'N')]));
  fill('livePower',[['Total','total'],['Polar beams','polar'],['Planet helpers','planets'],['Comet shepherds','shepherds']].map(([name,key])=>{const w=p['power_'+key+'_W'];return [name,value(w,'W')+' · '+(100*w/p.power_total_W).toFixed(2)+'%'];}));
 }
 return {refresh,async open(key){if(data){if(key)section(key);return;}const r=await fetch('data/engineering.json');if(!r.ok)throw Error('Engineering reader unavailable');data=await r.json();
  for(const {key,title} of [...data.sections,{key:'live',title:'Live forces & power'},{key:'sources',title:'Sources & assumptions'},{key:'library',title:'Reference library'}]){
   const b=node('button',title);b.dataset.key=key;b.onclick=()=>section(key);nav.append(b);}
  section(key||tab);}};
}
