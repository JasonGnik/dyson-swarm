import {Sky,SUN_SCALE,TILE_SCALE,COLLECTOR_SCALE} from './scene.mjs';
import {DAY,YEAR,MYR,COLLECTORS,trajectory} from './physics.mjs';

const $=id=>document.getElementById(id);
const fmt=(n,d=2)=>n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const superscript=n=>String(n).split('').map(c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'['0123456789'.indexOf(c)]??'⁻').join('');
function sci(n,unit){
  if(!n)return '0 '+unit;
  const e=Math.floor(Math.log10(Math.abs(n)));
  return fmt(n/10**e,3)+' × 10'+superscript(e)+' '+unit;
}
function duration(t){return t>=MYR/100 ? fmt(t/MYR,3)+' Myr' : t>=2*YEAR ? fmt(t/YEAR)+' yr' : t>=DAY/100 ? fmt(t/DAY)+' d' : fmt(t,1)+' s';}
const statusNames=['Hovering','Falling','Drifting out','At photosphere'];

async function open(){
  const response=await fetch('data/parameters.json');
  if(!response.ok)throw Error('The parameter ledger could not be loaded.');
  const p=(await response.json()).values;
  let age='fresh', dry=p.aged_dry_ceiling_kg, view='system', selected=0, s, busy=false, generation=0;
  let running=!matchMedia('(prefers-reduced-motion: reduce)').matches;
  let localRate=5*DAY, missionRate=MYR, missionT=0, mission='push', frames=0, messages=0;
  let prev=performance.now(), pending=0, needsInspect=false, lastPaint=0, lastChartKey='', lastInfo='';
  const intervals=[], solves=[];
  $('glyphScale').textContent='Tile width ×'+fmt(TILE_SCALE/1e6,2)+' million. Collector span ×'+fmt(COLLECTOR_SCALE/1e6,0)+' million. Centre distances use AU. Impacts use the physical solar radius.';
  const sky=new Sky(p,pick), worker=new Worker('worker.mjs',{type:'module'});
  function pick(i){selected=i;needsInspect=true;sky.selected=i;sky.dirty=true;dispatch();}
  function send(body){busy=true;worker.postMessage({...body,generation,selected});}
  function dispatch(){
    if(!s||busy)return;
    const dt=view==='drift'?0:pending;
    if(!dt&&!needsInspect)return;
    pending=0;needsInspect=false;send({type:'step',dt});
  }
  function reset(){
    generation++;pending=0;missionT=0;s=null;lastChartKey='';prev=performance.now();selected=0;sky.selected=0;
    $('density').value=dry*1000/p.area_m2;$('densityValue').textContent=fmt(dry*1000/p.area_m2,4)+' g/m²';
    $('supportNote').textContent='The aged insertion ceiling is '+fmt(p.aged_dry_ceiling_kg)+' kg dry. Each operating ring takes enough ballast to balance light and gravity, up to '+fmt(p.CAD_removable_ballast_kg,0)+' kg. The vanes cancel lateral force within ±'+p.stop_deg+'°. Changing the design or optics starts a new trial.';
    send({type:'reset',params:p,config:{age,dry}});
  }
  worker.onmessage=({data})=>{
    if(data.generation!==generation)return;
    busy=false;s=data;messages++;sky.update(s);
    if(data.stepMs!==null){solves.push(data.stepMs);if(solves.length>240)solves.shift();}$('loading').hidden=true;
    if(data.beta||data.selected.i===selected && needsInspect===false && !running)paint();
    dispatch();
  };
  worker.onerror=event=>{$('loading').hidden=false;$('loading').textContent='Integration stopped. '+event.message;running=false;uiPlay();};
  function uiPlay(){
    $('play').textContent=running?'Ⅱ':'▶';$('play').setAttribute('aria-label',running?'Pause simulation':'Resume simulation');
    $('running').textContent=running?'● LIVE':'Ⅱ PAUSED';
  }
  function setView(next,rate){
    if(view!==next){
      pending=0;view=next;prev=performance.now();
      document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===next));
      $('sky').hidden=next==='drift';$('drift').hidden=next!=='drift';
      $('mode').textContent=next==='drift'?'Averaged thrust · particles paused':'Resolved particles';
      $('plateTitle').textContent=next==='engine'?'Polar mirror formation':'Solar assembly';
      $('plateTag').textContent=next==='engine'?'Solar north · 64 rings':'Heliocentric frame';
      if(next!=='drift'){sky.mode=next;sky.setColors();sky.resize();sky.reframe();}
    }
    if(rate!==undefined){if(view==='drift')missionRate=rate;else localRate=rate;}
    $('speed').value=String(view==='drift'?missionRate:localRate);
    if(s)paint();
  }
  function missionState(t=missionT){
    return trajectory(p,mission==='push'?s.force:s.narrow,mission==='brake',t);
  }
  function chart(state){
    const end=state.end, endpoint=missionState(end), maxY=Math.max(mission==='brake'?p.target_ly:1.2,endpoint.x);
    const project=t=>[57+527*t/end,194-155*missionState(t).x/maxY];
    const svg=$('chart'),key=[mission,end,maxY,age,s.force.toPrecision(6)].join('/');
    if(lastChartKey!==key){
      lastChartKey=key;svg.setAttribute('viewBox','0 0 615 236');svg.setAttribute('preserveAspectRatio','xMidYMid meet');
      let grid='',ticks='';
      for(let i=0;i<=4;i++){
        const x=57+i*527/4,y=194-i*155/4;
        grid+=`<path d="M57 ${y}H584M${x} 39V194"/>`;
        ticks+=`<text x="47" y="${y+4}" text-anchor="end">${fmt(i*maxY/4,2)}</text><text x="${x}" y="213" text-anchor="middle">${fmt(i*end/MYR/4,1)}</text>`;
      }
      let curve='';for(let i=0;i<=100;i++)curve+=(i?' L':'M')+project(end*i/100).join(' ');
      svg.innerHTML=`<defs><linearGradient id="wash" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#d9ab6f" stop-opacity=".24"/><stop offset="1" stop-color="#d9ab6f" stop-opacity=".015"/></linearGradient></defs>
        <g fill="none" stroke="#293943" stroke-width="1">${grid}</g>
        <g fill="#9db1b8" font-family="monospace" font-size="10">${ticks}<text x="56" y="21">DISPLACEMENT / LY</text><text x="582" y="233" text-anchor="end">TIME / MYR</text></g>
        <path d="${curve} L584 194H57Z" fill="url(#wash)"/><path d="${curve}" stroke="#e9bd7c" stroke-width="2.4" fill="none"/>
        ${mission==='brake'&&s.narrow>0?'<path d="M320.5 39V194" stroke="#8e9aa0" stroke-dasharray="4 5"/><text x="325" y="53" fill="#a4b5ba" font-size="10">Thrust reversal</text>':''}
        <path id="markerLine" stroke="#7cbdbb" stroke-dasharray="3 4"/><circle id="marker" r="4.5" fill="#a6e0d8" stroke="#0b1820"/>`;
    }
    const [x,y]=project(state.t);
    $('markerLine').setAttribute('d',`M${x} 194V${y}`);$('marker').setAttribute('cx',x);$('marker').setAttribute('cy',y);
    $('endpoint').textContent=(!s.narrow&&mission==='brake')?'No supported travel thrust':fmt(endpoint.x,3)+' ly / '+fmt(end/MYR,2)+' Myr';
    $('cursor').value=state.t/end*10000;$('missionTime').textContent=fmt(state.t/MYR,3)+' Myr';
    $('driftNote').textContent='Independent clock, from rest. '+(mission==='push'?'Extends the current supported-ring force.':'Uses the separately traced narrow cap and an instantaneous reversal halfway.')+' Particle integration pauses here. System view resumes the saved local epoch.';
  }
  function info(){
    const d=s.selected,col=!d.tile,num=col?d.i-s.count+1:d.i+1;
    $('inspectorTitle').textContent=view==='drift'?'Element inspector · local snapshot':'Element inspector';
    $('partName').textContent=(col?'Collector ':'Tile ')+String(num).padStart(4,'0');
    $('partType').value=col?'collector':'tile';$('badge').textContent=col?'Orbiting':statusNames[d.status];
    $('badge').style.color=d.status?'#eea385':'var(--cyan)';
    const rows=[
      [col?'Wet mass':'Dry + ballast',col?fmt(d.mass,1)+' kg':fmt(dry,1)+' + '+fmt(d.ballast,1)+' kg'],
      ['Planform area',fmt(d.area,0)+' m²'],
      ['Light / gravity · β',d.beta.toFixed(col?7:5)],
      [d.status===3?'Light at contact':'Light pressure force',fmt(d.light,col?5:3)+' N'],[d.status===3?'Gravity at contact':'Solar gravity',fmt(d.gravity,3)+' N'],
      [col?'Heliocentric radius':'Ring · radius',(col?'':(d.ring+1)+' / 64 · ')+fmt(d.radius,4)+' AU']
    ];
    const markup=rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    if(markup!==lastInfo){$('info').innerHTML=markup;lastInfo=markup;}
    $('station').hidden=!col;
    if(col)$('station').textContent='Station-keeping reserve '+fmt(p.margin_dv)+' m/s · '+fmt(p.required_dv,1)+' of '+fmt(p.available_dv,1)+' m/s budgeted.';
    $('cad').textContent=col?'Inspect collector CAD ↗':'Inspect mirror CAD ↗';$('cad').href=col?'../collector/':'../engine/';
    $('selectionNote').textContent=col?'Clear-lane station-keeping ledger: '+fmt(p.required_dv)+' m/s required of '+fmt(p.available_dv)+' m/s available. This run is free flight; no propellant is spent.':
      'Selected tile represents '+sci(d.weight,'physical tiles')+'. Its meridional vane command is '+fmt(d.vane,3)+'°. The trial assumes continuous ballast loading at release.';
  }
  function paint(){
    if(!s)return;
    const secular=view==='drift', track=secular?missionState():null;
    if(secular)chart(track);
    const t=secular?track.t:s.time, v=secular?track.v:s.velocity;
    const meters=secular?track.x*p.c_m_s*YEAR:s.distance;
    $('elapsed').textContent=duration(t);$('thrust').textContent=sci(secular?track.force:s.force,'N');
    $('accel').textContent=sci(secular?track.a:s.acceleration,'m/s²');
    $('velocity').textContent=Math.abs(v)>=.01?fmt(v,3)+' m/s':sci(v,'m/s');
    $('distance').textContent=secular ? fmt(track.x,4)+' ly' : Math.abs(meters)>=1000 ? fmt(meters/1000,2)+' km' : fmt(meters,3)+' m';
    $('event').hidden=!s.firstLoss;
    if(s.firstLoss) $('event').textContent='Tile lost hover at t = '+duration(s.firstLoss.time)+' · '+fmt(s.count-s.operating,0)+' / '+fmt(s.count,0)+' lost'+(s.impacted?' · '+fmt(s.impacted,0)+' impacted':'');
    $('population').textContent=fmt(COLLECTORS,0)+' cyan collectors fly individually at '+p.collector_orbit_AU+' AU, one spacecraft per mark. '+fmt(s.count,0)+' mirror samples cover '+fmt(p.rings.length,0)+' equal-area rings at '+p.radius_AU+' AU. Each ring represents 1/64 of the full tile inventory.';
    $('scaleNote').textContent='Centre distances share one scale. Sun diameter ×'+SUN_SCALE+', tile width ×'+fmt(TILE_SCALE/1e6,2)+' million, collector span ×'+fmt(COLLECTOR_SCALE/1e6,0)+' million. Earth is a circular orbit marker. The starfield and solar texture are illustrative.';
    $('debris').textContent=s.debrisPull>0 ? 'Current pull from falling or escaping tiles: '+sci(s.debrisPull,'N')+'.' : '';
    info();
  }
  document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));
  document.querySelectorAll('[data-age]').forEach(b=>b.onclick=()=>{
    if(age===b.dataset.age)return;
    age=b.dataset.age;document.querySelectorAll('[data-age]').forEach(el=>el.setAttribute('aria-pressed',el===b));reset();
  });
  $('design').onchange=()=>{
    dry=$('design').value==='cad'?p.cad_dry_kg:$('design').value==='compliant'?p.aged_dry_ceiling_kg:Number($('density').value)*p.area_m2/1000;reset();
  };
  $('density').oninput=()=>{$('design').value='custom';dry=Number($('density').value)*p.area_m2/1000;reset();};
  $('play').onclick=()=>{running=!running;prev=performance.now();uiPlay();};
  $('speed').onchange=()=>{const rate=Number($('speed').value);setView(rate>YEAR?'drift':view,rate);};
  $('mission').onchange=()=>{mission=$('mission').value;missionT=0;lastChartKey='';if(s)paint();};
  $('cursor').oninput=()=>{if(!s)return;missionT=missionState().end*Number($('cursor').value)/10000;paint();};
  $('map').onchange=()=>{sky.map=$('map').checked;sky.setColors();$('mapKey').hidden=!sky.map;};
  $('zoomIn').onclick=()=>sky.zoom(.85);$('zoomOut').onclick=()=>sky.zoom(1.16);$('reframe').onclick=()=>sky.reframe();
  $('restart').onclick=reset;
  $('partType').onchange=()=>{if(s)pick($('partType').value==='collector'?s.count:0);};
  for(const [id,dir] of [['prev',-1],['next',1]])$(id).onclick=()=>{
    if(!s)return;const tile=selected<s.count, offset=tile?0:s.count, n=tile?s.count:COLLECTORS;
    pick(offset+(selected-offset+dir+n)%n);
  };
  document.addEventListener('visibilitychange',()=>{prev=performance.now();pending=0;});
  function frame(now){
    const wall=Math.max(0,(now-prev)/1000);prev=now;frames++;
    if(wall){intervals.push(wall*1000);if(intervals.length>240)intervals.shift();}
    if(!document.hidden && running && s){
      if(view==='drift'){
        const end=missionState().end;missionT=Math.min(end,missionT+wall*missionRate);
        if(missionT===end){running=false;uiPlay();}
      }else{pending+=wall*localRate;dispatch();}
    }
    if(now-lastPaint>=125){paint();lastPaint=now;}
    sky.draw();requestAnimationFrame(frame);
  }
  window.swarmDebug={snapshot:()=>s&&({frames,messages,time:s.time,view,age,dry,operating:s.operating,impacted:s.impacted,
    tiles:s.count,collectors:COLLECTORS,force:s.force,acceleration:s.acceleration,debrisPull:s.debrisPull,firstLoss:s.firstLoss,selected:s.selected,
    mission:view==='drift'?missionState():null,frameMs:intervals.slice(),workerMs:solves.slice()})};
  uiPlay();reset();requestAnimationFrame(frame);
}
open().catch(error=>{$('loading').textContent='Could not start the simulation. '+error.message;console.error(error);});
