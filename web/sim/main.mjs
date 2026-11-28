import {Sky} from './scene.mjs';
import {dispatchAt} from './outflow.mjs';
import {FlightView} from './flight-view.mjs';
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

async function open(){
  const response=await fetch('data/parameters.json');
  if(!response.ok)throw Error('Could not load the parameter ledger');
  const p=(await response.json()).values;
  const worker=new Worker('worker.mjs',{type:'module'}), flight=new FlightView($('flightCanvas'),p);
  let shot='overview',sky,local,s,view='solar',age='fresh',ladder='v2',mission='brake',selected=0,busy=false,generation=0;
  let running=!matchMedia('(prefers-reduced-motion: reduce)').matches,solarRate=YEAR,localRate=5*DAY;
  let pending=0,seek,refresh=false,prev=performance.now(),lastPaint=0,messages=0,lastInfo='';
  const currentRate=()=>view==='solar'?solarRate:localRate;
  function send(data){
    busy=true;worker.postMessage({...data,selected,generation,age,ladder,mission,view});
  }
  function dispatch(){
    if(!s||busy||(!pending&&!refresh&&seek===undefined))return;
    const averaged=currentRate()>YEAR;
    const dt=Math.min(pending,view==='solar'?Infinity:8*DAY);
    pending-=dt;refresh=false;send({type:'step',dt,averaged,seek});seek=undefined;
  }
  function reset(){
    generation++;s=null;pending=0;seek=undefined;selected=0;refresh=false;
    if(sky)sky.selected=0;
    flight.reset();prev=performance.now();
    send({type:'reset',params:p});
  }
  worker.onmessage=({data})=>{
    if(data.generation!==generation)return;
    busy=false;s=data;messages++;
    if(data.positions){
      local=data;
      if(sky)sky.update(data);
    }
    if(view==='solar'&&s.solar.track.t===s.solar.track.end&&running&&seek===undefined){
      running=false;pending=0;uiPlay();
    }
    $('loading').hidden=true;
    if(!running||data.beta)paint();
    dispatch();
  };
  worker.onerror=e=>{running=false;uiPlay();$('loading').hidden=false;$('loading').textContent=e.message;};
  function uiPlay(){
    $('play').textContent=running?'Ⅱ':'▶';$('play').setAttribute('aria-label',running?'Pause simulation':'Resume simulation');
    $('running').textContent=running?'● LIVE':'Ⅱ PAUSED';
  }
  function pick(i){selected=i;sky.selected=i;sky.dirty=true;refresh=true;dispatch();}
  function instruments(){
    const active=ladder==='v2'&&view==='solar';
    $('activeInstruments').hidden=!active;$('optics').hidden=active;
    $('mirrorMission').hidden=active;$('plumeView').hidden=!active;
    $('forceLabel').textContent=active?'Solar material recoil · axial':'Engine thrust · axial';
    $('accelLabel').textContent=active?'Sun common acceleration':'Sun acceleration · engine only';
    if(view==='solar'){
      $('speedLabel').textContent=active?'System travel speed':'Barycentre speed';
      $('distanceLabel').textContent=active?'Solar-axis distance traveled':'Barycentre distance traveled';
    }
    $('targetLabel').textContent=active?'Solar-axis journey · 4.37 ly':'Alpha Centauri · 4.37 ly at launch';
    $('targetNote').textContent=active?'remaining along the thrust axis':'remaining to the fixed benchmark';
    $('plumeView').textContent=flight.close?'Return to planets ↙':'Inspect solar pole ↗';
    $('plumeView').setAttribute('aria-pressed',flight.close);
  }
  function setView(next){
    const solar=next==='solar';
    pending=0;view=next;prev=performance.now();
    for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===next);
    $('flight').hidden=!solar;$('sky').hidden=solar;$('localControls').hidden=solar;$('missionControls').hidden=!solar;
    $('panelTitle').textContent=solar?'Mission profile':'Mirror configuration';
    $('speed').value=String(currentRate());
    $('legend1').textContent=solar?'Sun & eight planets':'Dyson collectors';
    $('legend1').style.color=solar?'':'var(--cyan)';
    $('legend2').textContent=solar?'Engine push':'Mirror thruster';
    $('speedLabel').textContent=solar?'Barycentre speed':'Sun axial speed · local model';
    $('distanceLabel').textContent=solar?'Barycentre distance traveled':'Sun axial displacement · local model';
    if(!solar){
      if(!sky){sky=new Sky(p,pick);if(local)sky.update(local);}
      sky.mode=next;sky.setColors();sky.resize();sky.reframe();
      $('plateTitle').textContent=next==='engine'?'Polar mirror formation':'Whole-Sun swarm';
      $('plateTag').textContent=next==='engine'?'Solar north · 75° cap':'48 orbital planes';
    }
    instruments();
    if(s)paint();
  }
  function info(){
    const d=s.selected,col=!d.tile,num=col?d.i-s.count+1:d.i+1;
    $('inspectorTitle').textContent='Element inspector';
    $('partName').textContent=(col?'Collector ':'Tile ')+String(num).padStart(4,'0');
    $('partType').value=col?'collector':'tile';$('badge').textContent=col?'Orbiting':'Hovering';
    $('badge').style.color=d.status?'#eea385':'var(--cyan)';
    const rows=[
      [col?'Wet mass':'Dry + ballast',col?fmt(d.mass,1)+' kg':fmt(p.aged_dry_ceiling_kg,1)+' + '+fmt(d.ballast,1)+' kg'],
      ['Planform area',fmt(d.area,0)+' m²'],
      ['Light / gravity · β',d.beta.toFixed(col?7:5)],
      [d.status===3?'Light at contact':'Light pressure force',fmt(d.light,col?5:3)+' N'],[d.status===3?'Gravity at contact':'Solar gravity',fmt(d.gravity,3)+' N'],
      [col?'Heliocentric radius':'Ring · radius',(col?'':(d.ring+1)+' / 64 · ')+fmt(d.radius,4)+' AU']
    ];
    const markup=rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    if(markup!==lastInfo){$('info').innerHTML=markup;lastInfo=markup;}
    $('station').hidden=!col;
    if(col)$('station').textContent='v2 reference at 0.65 AU · reserve '+fmt(p.margin_dv)+' m/s · '+fmt(p.required_dv,1)+' of '+fmt(p.available_dv,1)+' m/s budgeted.';
    $('cad').textContent=col?'Inspect collector CAD ↗':'Inspect mirror CAD ↗';$('cad').href=col?'../collector/':'../engine/';
  }
  function paint(){
    if(!s)return;
    const solar=view==='solar',state=s.solar,t=state.track;
    const time=solar?t.t:s.time,meters=solar?t.meters:s.distance,v=solar?t.v:s.velocity;
    $('elapsed').textContent=duration(time);
    $('thrust').textContent=sci(solar?t.force:s.force,'N');
    $('accel').textContent=sci(solar?t.a:s.force*p.G_m3_kg_s2/p.GM_sun_m3_s2,'m/s²');
    $('comAccel').textContent=solar?'System drift '+sci(t.comA,'m/s²'):'';
    $('velocity').textContent=Math.abs(v)>=.01?fmt(v,3)+' m/s':sci(v,'m/s');
    const dist=(n,d)=>n>0&&(n<10**(-d)||n>=1e9)?n.toExponential(2):fmt(n,d);
    const km=dist(meters/1000,3)+' km',au=dist(meters/p.AU_m,3)+' AU',ly=dist(meters/(p.c_m_s*YEAR),4)+' ly';
    $('distance').textContent=meters>=.01*p.c_m_s*YEAR?ly:meters>=p.AU_m?au:km;
    $('distanceUnits').textContent=[km,au,ly].filter(v=>v!==$('distance').textContent).join(' · ');
    if(solar){
      
      $('solver').textContent=state.hybrid?(t.active?'Hybrid · Kepler twin + ideal orbital tracking':'Hybrid · Kepler orbits + barycentre drift'):'Nine-body integration · J2000 start';
      $('mode').textContent=state.hybrid?(t.active?'Hybrid · ideal trim':'Hybrid · fixed ellipses'):'Sun + 8 · mutual gravity';
      $('flightTitle').textContent=t.active&&flight.close?'Polar plume':flight.follow?({travel:'Planets traveling',receiver:'Planetary receiver',shepherd:'Comet shepherd'}[shot]||'The Solar System'):'Launch frame';
      if($('chartDetails').open){
        const progress=t.t/t.end;
        const fraction=u=>t.active?dispatchAt(p.active,u*t.end).d/p.active.mission.distance_m:t.brake?(u<.5?2*u*u:1-2*(1-u)**2):u*u;
        $('reversal').style.display=t.brake?'':'none';
        $('profileCurve').setAttribute('d',Array.from({length:61},(_,i)=>{
          const u=i/60;return (i?'L':'M')+(12+236*u)+' '+(70-61*fraction(u));
        }).join(' '));
        $('profilePoint').setAttribute('cx',12+236*progress);
        $('profilePoint').setAttribute('cy',70-61*fraction(progress));
        const endLy=t.brake?p.target_ly:.5*Math.abs(t.comA)*t.end**2/(p.c_m_s*YEAR);
        $('profileEnd').textContent=fmt(endLy,2)+' ly / '+fmt(t.end/MYR,2)+' Myr';
      }
      $('remaining').textContent=fmt(t.axisRemaining??t.remaining,3)+' ly';
      $('cursor').value=Math.round(t.t/t.end*10000);
      $('missionTime').textContent=duration(t.t);
      const reference=t.active?null:trajectory(p,p[age+'_'+mission+'_N'],t.brake,10*MYR);
      if(t.active){
        $('benchmark').textContent='FUTURE-TECH · 1.190 Myr with braking. Solar exposure, climate, force transfer and comet coverage remain open.';
        $('massFlow').textContent=t.flow.toExponential(2)+' kg/s';
        $('exhaust').textContent=fmt(t.speed/1000,0)+' km/s';
        if($('forces').open)$('forceRows').innerHTML=state.forces.slice(1).map((f,i)=>'<div><dt>'+p.planets[i].name+'</dt><dd>'+Math.hypot(...f).toExponential(2)+' N</dd></div>').join('');
        const cloud=p.active.comet_defense;
        $('cloudStats').textContent=(cloud.available_fleet/1e9)+' billion stations budgeted for '+((cloud.reference_inventory+cloud.additional_Kuiper_inventory)/1e9)+' billion nuclei. '+cloud.guard_observatories.toLocaleString('en-US')+' survey observatories. Actual coverage remains unmeasured.';
      }else $('benchmark').textContent=t.brake?
        'Reverse thrust halfway. Including planetary mass, arrival takes '+fmt(t.end/MYR)+' Myr. The v5 Sun-only benchmark is '+fmt(reference.end/MYR)+' Myr.':
        'Push along solar north. At 10 Myr, v5 gives '+fmt(reference.x,3)+' ly of travel. Alpha Centauri lies off this axis.';
    }else{
      $('mode').textContent='Individual particles · solar frame';
      info();
    }
  }
  function choose(key,tab=null){
    shot=key;
    const next=tab||(key==='swarm'?'system':key==='mirror'?'engine':'solar');
    if(next!==view||tab)setView(next);
    if(next==='solar')flight.setPreset(key);
    else if(key==='swarm'||key==='mirror'){
      if(local)pick(key==='swarm'?(selected>=local.count?selected:local.count):(selected<local.count?selected:0));
      sky.preset(key);
      $('plateTitle').textContent=key==='swarm'?'Swarm close-up':'Mirror cap';
      $('plateTag').textContent=key==='swarm'?'V2 collector · installed assembly':'V1 thruster · kilometre tile';
    }
    for(const b of document.querySelectorAll('[data-shot]'))b.setAttribute('aria-pressed',b.dataset.shot===key);
    $('flightScale').textContent=key==='polar'?'Polar outflow':key==='travel'?'Following Earth':'Solar system';
    $('flightNote').textContent=key==='polar'?'0.20 AU shell compressed · relays enlarged':key==='travel'?'Bodies enlarged · fixed star benchmark':key==='shepherd'?'Representative station · placement illustrative':key==='receiver'?'Receiver enlarged · offset illustrative':'Compressed orbits · bodies enlarged';
    instruments();paint();
  }
  document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>choose(b.dataset.view==='solar'?'overview':'wide',b.dataset.view));
  document.querySelectorAll('[data-shot]').forEach(b=>b.onclick=()=>choose(b.dataset.shot));
  $('forces').ontoggle=()=>{flight.dirty=true;};
  $('seeReceiver').onclick=()=>choose('receiver');$('seeShepherd').onclick=()=>choose('shepherd');
  $('fold').onclick=()=>{const folded=$('panelBody').hidden=!$('panelBody').hidden;$('fold').closest('.layout').classList.toggle('folded',folded);$('fold').textContent=folded?'+':'−';$('fold').setAttribute('aria-expanded',!folded);$('fold').setAttribute('aria-label',folded?'Expand instruments':'Collapse instruments');};
  document.querySelectorAll('[data-age]').forEach(b=>b.onclick=()=>{
    if(age===b.dataset.age)return;
    age=b.dataset.age;document.querySelectorAll('[data-age]').forEach(el=>el.setAttribute('aria-pressed',el===b));reset();
  });
  $('play').onclick=()=>{running=!running;pending=0;prev=performance.now();uiPlay();};
  $('restart').onclick=reset;
  $('speed').onchange=()=>{
    const rate=Number($('speed').value);
    pending=0;prev=performance.now();
    if(view==='solar'||rate>YEAR){solarRate=rate;if(view!=='solar')choose('overview');}
    else localRate=rate;
  };
  $('ladder').onchange=()=>{ladder=$('ladder').value;choose('overview');document.querySelector('[data-shot=polar]').disabled=ladder==='v1';reset();};
  $('plumeView').onclick=()=>{choose(flight.close?'overview':'polar');};
  $('mission').onchange=()=>{mission=$('mission').value;reset();};
  $('cursor').oninput=()=>{
    seek=Number($('cursor').value)/10000;pending=0;dispatch();
  };
  $('follow').onchange=()=>{flight.follow=$('follow').checked;flight.dirty=true;paint();};
  $('map').onchange=()=>{sky.map=$('map').checked;sky.setColors();$('mapKey').hidden=!sky.map;};
  $('zoomIn').onclick=()=>sky.zoom(.85);$('zoomOut').onclick=()=>sky.zoom(1.16);$('reframe').onclick=()=>sky.reframe();
  $('partType').onchange=()=>{if(s)pick($('partType').value==='collector'?s.count:0);};
  for(const [id,dir] of [['prev',-1],['next',1]])$(id).onclick=()=>{
    if(!s)return;const tile=selected<s.count,offset=tile?0:s.count,n=tile?s.count:COLLECTORS;
    pick(offset+(selected-offset+dir+n)%n);
  };
  document.addEventListener('visibilitychange',()=>{prev=performance.now();pending=0;});
  function frame(now){
    const wall=Math.max(0,(now-prev)/1000);prev=now;
    if(!document.hidden && running && s){pending+=wall*currentRate();dispatch();}
    if(now-lastPaint>=110){paint();lastPaint=now;}
    if(!document.hidden&&s){if(view==='solar')flight.draw(s.solar,now,running);else sky.draw(now,running);}
    requestAnimationFrame(frame);
  }
  window.swarmDebug={visual:()=>{const v=view==='solar'?flight:sky;return {shot,view,settled:performance.now()>=v.move.end,quality:v.exposure.report(),textures:flight.textures,stars:v.background.userData.count,hardware:Object.fromEntries((view==='solar'?[flight.relay,flight.receiver,flight.shepherd]:[sky.tiles,sky.collectors]).map(p=>[p.name,{loaded:!!p.ready,...p.stats}]))};},snapshot:()=>s&&({view,age,ladder,mission,messages,localTime:s.time,selected:s.selected,
    tiles:s.count,operating:s.operating,collectors:COLLECTORS,solar:s.solar})};
  uiPlay();setView('solar');reset();requestAnimationFrame(frame);
}
open().catch(e=>{$('loading').textContent='Could not start the simulation. '+e.message;console.error(e);});
