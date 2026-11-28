import {reportError} from './diagnostics.mjs';
import {DAY} from './physics.mjs';

const $=id=>document.getElementById(id);
function eventError(e){
  if(e.error)return e.error;
  const location=e.filename?' at '+e.filename+':'+e.lineno+':'+e.colno:'';
  return new Error((e.message||'Script failed to load')+location);
}
window.addEventListener('error',e=>reportError(eventError(e)));
window.addEventListener('unhandledrejection',e=>reportError(e.reason));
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
  const canvas=$('flightCanvas'),still=$('still'),live=document.querySelector('#stage .live');
  let view,worker,contextLost=false;
  const failedScenes=new Set();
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
  function showStill(){
    const src='assets/story-'+(scene+1)+'.jpg';
    if(still.getAttribute('src')!==src)still.src=src;
    still.alt=scenes[scene][2];still.hidden=false;live.hidden=true;
  }
  function cameraAvailable(){return !!view&&!!state&&!contextLost&&!failedScenes.has(scene);}
  function nextLabel(){
    let label='Next';
    if(free||scene===6)label=!free&&cameraAvailable()?'Explore freely':'Restart guide';
    $('next').replaceChildren(label,Object.assign(document.createElement('span'),{textContent:' →'}));
  }
  function navigate(i,explore=false){
    const sameView=i===scene&&view?.drawn&&view.settled;
    scene=i;free=explore&&cameraAvailable();
    view?.setStep(i);
    if(!still.hidden||!cameraAvailable())showStill();
    if(free){
      if(sameView)view.explore();else view.freeOnArrival=true;
    }
    const [label,title,sentence]=scenes[i];
    $('title').textContent=free?'Explore freely':title;
    $('sentence').textContent=free?'Drag to turn the camera, scroll or pinch to zoom, or choose a scene below for a closer look.':sentence;
    $('counter').textContent=free?'Free camera':i===6?'Journey complete':'Scene '+String(i+1).padStart(2,'0')+' / 06';
    $('figure').textContent=free?'Free camera':i===6?'Overview':'Fig. '+String(i+1).padStart(2,'0');
    $('flightCanvas').setAttribute('aria-label',free?'Free camera around the live solar system':title+'. '+sentence);
    $('allocation').hidden=i!==1;$('detail').hidden=i!==4||!!view?.insetFailed;$('back').disabled=i===0&&!free;
    nextLabel();
    chapterButtons.forEach((b,j)=>j===i?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current'));
    document.body.classList.toggle('free',free);document.body.dataset.scene=free?'free':String(i+1);
    $('article').value=['collector','relay','relay','relay','receiver','shepherd','collector'][i];$('article').onchange();
  }
  const back=()=>{if(free)navigate(6);else if(scene>0)navigate(scene-1);};
  const next=()=>{
    if(free||scene===6&&!cameraAvailable())navigate(0);
    else if(scene===6)navigate(6,true);
    else navigate(scene+1);
  };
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
  function stopWorker(error){
    worker?.terminate();worker=null;live.hidden=true;$('loading').hidden=true;
    reportError(error);nextLabel();
  }
  try{
    // The preceding release used the bare URL and an incompatible reset message.
    worker=new Worker(new URL('./worker.mjs?story=1',import.meta.url),{type:'module'});
    worker.onmessage=({data})=>{
      if(data?.type==='error'){stopWorker(data.error);return;}
      const n=p.planets.length;
      if(!data?.track||data.planets?.length!==n||data.orbits?.length!==n||data.forces?.length!==n+1){
        stopWorker(new Error('Incompatible story worker response'));return;
      }
      state=data;busy=false;messages++;$('loading').hidden=true;
      if(messages===1)nextLabel();
    };
    worker.onerror=e=>{e.preventDefault();stopWorker(eventError(e));};
    worker.postMessage({params:p});
  }catch(error){stopWorker(error);}
  try{
    const {FlightView}=await import('./flight-view.mjs');
    view=new FlightView(canvas,p);view.setStep(scene);nextLabel();
  }catch(error){reportError(error);$('loading').hidden=true;}
  canvas.addEventListener('webglcontextlost',()=>{
    contextLost=true;showStill();nextLabel();reportError(new Error('WebGL context lost'));
  });
  canvas.addEventListener('webglcontextrestored',()=>{contextLost=false;failedScenes.clear();nextLabel();});
  // Two simulated days per real second, in direct quarter-day batches.
  // Discard time spent in a background tab, preserving the live epoch.
  const quantum=DAY/4;
  document.addEventListener('visibilitychange',()=>{previous=performance.now();pending=0;});
  function frame(now){
    if(state&&!document.hidden){
      pending+=Math.max(0,now-previous)*2*DAY/1000;
      if(worker&&!busy&&pending>=quantum){
        const ticks=Math.floor(pending/quantum);pending-=ticks*quantum;busy=true;worker.postMessage({ticks});
      }
      if(cameraAvailable()){
        try{
          view.draw(state,now);still.hidden=true;live.hidden=!worker;
        }catch(error){
          failedScenes.add(scene);navigate(scene);reportError(error);
        }
      }
      if(now-lastUI>500){instruments();lastUI=now;}
    }
    previous=now;requestAnimationFrame(frame);
  }
  window.swarmDebug={snapshot:()=>state&&({solar:state,messages}),visual:()=>view?({
    scene,free,fallback:!still.hidden,settled:view.settled,stars:view.sky.userData.count,gravity:view.planets.filter(o=>view.planetGroup.visible&&o.gravity.visible).length,
    loaded:['collector','relay','receiver','shepherd'].filter(k=>view[k].userData.loaded),
    eye:view.cam.position.toArray(),parcels:view.jet.jet.geometry.instanceCount,triangles:view.renderer.info.render.triangles
  }):({scene,free,fallback:true})};
  requestAnimationFrame(frame);
}
open().catch(error=>{$('loading').hidden=true;reportError(error);});
