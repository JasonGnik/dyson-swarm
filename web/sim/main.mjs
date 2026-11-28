import {FlightView} from './flight-view.mjs';
import {DAY} from './physics.mjs';

const $=id=>document.getElementById(id);
const numbers=n=>n.toLocaleString('en-US',{maximumFractionDigits:1});
const sci=(v,unit)=>v.toExponential(3)+' '+unit;
function rows(id,entries){
  $(id).replaceChildren(...entries.map(([label,value])=>{
    const row=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');
    dt.textContent=label;dd.textContent=value;row.append(dt,dd);return row;
  }));
}
async function open(){
  const response=await fetch('data/parameters.json');if(!response.ok)throw Error('Could not load the simulation data.');
  const p=(await response.json()).values,share=key=>(100*p[key]/p.power_total_W).toFixed(2);
  const polar=share('power_polar_W'),planets=share('power_planets_W'),comets=share('power_shepherds_W');
  const scenes=[
    ['Sunlight','Catch the sunlight','Millions upon millions of collectors circle the Sun, catching sunlight on their broad panels.'],
    ['Power beams','Aim for the pole',`At full push, the swarm spends ${polar}% of the sunlight it collects on beams aimed at the Sun’s north pole.`],
    ['Exhaust','Let the gas escape','The beams heat a patch of the Sun, and hot gas shoots out like exhaust from a rocket.'],
    ['The push','Watch the Sun move','As gas shoots out one way, it pushes the Sun along the dotted path the other way.'],
    ['Planet orbits','Bring the planets along','The Sun’s gravity holds the planets in orbit while small powered helpers push each planet along and keep its orbit on track.'],
    ['Comets','Give comets a nudge','Far beyond the planets, small craft give comets gentle nudges to keep them from falling toward the Sun.'],
    ['Journey','A star on the move',`In this model the solar system travels ${p.target_ly.toFixed(2)} light-years in ${p.active.mission.clock_Myr.toFixed(2)} million years, including braking.`]
  ];
  const chapterButtons=scenes.slice(0,6).map(([label],i)=>{
    const button=document.createElement('button'),number=document.createElement('small');
    number.textContent=String(i+1).padStart(2,'0');button.append(number,label);button.onclick=()=>navigate(i,free);$('chapters').append(button);return button;
  });
  const allocation=$('allocation'),bar=document.createElement('div');bar.className='bar';bar.setAttribute('aria-hidden','true');
  for(const pct of [polar,planets,comets]){const segment=document.createElement('i');segment.style.flex=pct;bar.append(segment);}
  allocation.append(bar);
  const split=document.createElement('dl');
  for(const [label,value] of [['Polar beams',polar],['Planet helpers',planets],['Comet shepherds',comets],['Left for computing','0']]){
    const row=document.createElement('div'),dt=document.createElement('dt'),dd=document.createElement('dd');
    dt.textContent=label;dd.textContent=value+'%';row.append(dt,dd);split.append(row);
  }
  allocation.append(split);
  const view=new FlightView($('flightCanvas'),p),worker=new Worker('worker.mjs',{type:'module'});
  let scene=0,free=false,state,busy=true,messages=0,previous=performance.now(),pending=0,lastUI=0;
  const articles={
    collector:`The reference collector spans ${p.collector_span_m} m and has ${numbers(p.reference_collector_m2)} m² of projected collecting area. The swarm view enlarges one example.`,
    relay:`Relay heads route power around the Sun’s edge to the working pole at a wavelength of ${p.active.visuals.beam_wavelength_m*1e6} μm. Blue shows this invisible infrared light.`,
    receiver:'Receivers near the rocky planets exchange momentum with light. The giant planets use powered gas jets. The helpers shown here represent those distributed systems.',
    shepherd:`Each station is sized for a ${numbers(p.shepherd_unit_force_N)} N push on a reference comet. This close-up illustrates the correction and enlarges the change of path.`
  };
  const articleData={
    collector:[['Wet mass',numbers(p.collector_kg)+' kg'],['Collecting surface',numbers(p.collector_area_m2)+' m²'],['Maneuver reserve',numbers(p.margin_dv)+' m/s']],
    relay:[['Polar patch area',sci(p.active.visuals.footprint_m2,'m²')],['Optical delivery',numbers(p.polar_conversion.optical_delivery*100)+'%']],
    receiver:[['Earth ring radii',p.active.visuals.ring_radii_m.EMB.map(r=>numbers(r/1000)).join(' / ')+' km']],
    shepherd:[['Available stations',numbers(p.active.comet_defense.available_fleet)],['Survey observatories',numbers(p.active.comet_defense.guard_observatories)]]
  };
  $('article').onchange=()=>{
    const article=$('article').value;
    $('articleInfo').textContent=articles[article];rows('articleData',articleData[article]);
    $('articleModel').href='assets/'+article+'.glb';
  };
  $('article').onchange();
  rows('power',[['Collected sunlight',sci(p.power_total_W,'W')],['Polar beam system',sci(p.power_polar_W,'W')],['Planet control',sci(p.power_planets_W,'W')],['Comet shepherds',sci(p.power_shepherds_W,'W')],['Separate computer budget','0%']]);
  const emitted=p.power_polar_W*p.polar_conversion.concentrated_sun_to_DC*p.polar_conversion.DC_to_light;
  $('beamNote').textContent=`After conversion losses, the polar lasers emit ${sci(emitted,'W')} (${(100*emitted/p.power_total_W).toFixed(2)}% of collected sunlight). Installed capacity includes 5% reserve.`;
  function navigate(i,explore=false){
    const sameView=i===scene&&view.drawn&&view.settled;
    scene=i;free=explore;
    view.setStep(i);
    if(explore){
      if(sameView)view.explore();else view.freeOnArrival=true;
    }
    const [label,title,sentence]=scenes[i];
    $('title').textContent=free?'Explore freely':title;
    $('sentence').textContent=free?'Drag to turn the camera, scroll or pinch to zoom, or choose a scene below for a closer look.':sentence;
    $('counter').textContent=free?'Free camera':i===6?'Journey complete':'Scene '+String(i+1).padStart(2,'0')+' / 06';
    $('figure').textContent=free?'Free camera':i===6?'Overview':'Fig. '+String(i+1).padStart(2,'0');
    $('flightCanvas').setAttribute('aria-label',free?'Free camera around the live solar system':title+'. '+sentence);
    $('allocation').hidden=i!==1;$('detail').hidden=i!==4;$('back').disabled=i===0&&!free;
    $('next').replaceChildren(free?'Restart guide':i===6?'Explore freely':'Next',Object.assign(document.createElement('span'),{textContent:' →'}));
    chapterButtons.forEach((b,j)=>j===i?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current'));
    document.body.classList.toggle('free',free);document.body.dataset.scene=free?'free':String(i+1);
    $('article').value=['collector','relay','relay','relay','receiver','shepherd','collector'][i];$('article').onchange();
  }
  const back=()=>{if(free)navigate(6);else if(scene>0)navigate(scene-1);};
  const next=()=>{if(free)navigate(0);else if(scene===6)navigate(6,true);else navigate(scene+1);};
  $('back').onclick=back;$('next').onclick=next;
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey||e.target.closest('#engineers')||free)return;
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();(e.key==='ArrowRight'?next:back)();}
  });
  navigate(0);
  function instruments(){
    if(!state||!$('engineers').open)return;
    rows('telemetry',[['Thrust',sci(state.track.force,'N')],['Acceleration',sci(state.track.a,'m/s²')],['Travel speed',sci(state.track.v,'m/s')],['Distance traveled',numbers(state.track.meters/1000)+' km'],['Gas leaving the Sun',sci(state.track.flow,'kg/s')],['Exhaust speed',numbers(state.track.speed/1000)+' km/s']]);
    rows('forces',state.forces.slice(1).map((f,i)=>[p.planets[i].name,sci(Math.hypot(...f),'N')]));
  }
  $('engineers').addEventListener('toggle',instruments);
  worker.onmessage=({data})=>{state=data;busy=false;messages++;$('loading').hidden=true;};
  worker.onerror=e=>{$('loading').hidden=false;$('loading').textContent=e.message;};
  worker.postMessage({params:p});
  // Two simulated days per real second, in direct quarter-day batches.
  // Discard time spent in a background tab, preserving the live epoch.
  const quantum=DAY/4;
  document.addEventListener('visibilitychange',()=>{previous=performance.now();pending=0;});
  function frame(now){
    if(state&&!document.hidden){
      pending+=Math.max(0,now-previous)*2*DAY/1000;
      if(!busy&&pending>=quantum){
        const ticks=Math.floor(pending/quantum);pending-=ticks*quantum;busy=true;worker.postMessage({ticks});
      }
      view.draw(state,now);
      if(now-lastUI>500){instruments();lastUI=now;}
    }
    previous=now;requestAnimationFrame(frame);
  }
  window.swarmDebug={snapshot:()=>state&&({solar:state,messages}),visual:()=>({
    scene,free,settled:view.settled,stars:view.sky.userData.count,gravity:view.planets.filter(o=>view.planetGroup.visible&&o.gravity.visible).length,
    loaded:['collector','relay','receiver','shepherd'].filter(k=>view[k].children.length),
    eye:view.cam.position.toArray(),parcels:view.jet.jet.geometry.instanceCount,triangles:view.renderer.info.render.triangles
  })};
  requestAnimationFrame(frame);
}
open().catch(e=>{$('loading').textContent=e.message;console.error(e);});
