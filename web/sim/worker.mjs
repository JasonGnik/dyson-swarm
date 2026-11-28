import {Experiment, DAY, toLocal} from './physics.mjs';
import {SolarSystem} from './solar.mjs';

import {OutflowSystem} from './outflow.mjs';

const missionSystem=(p,data)=>data.ladder==='v2'?new OutflowSystem(p):new SolarSystem(p,data.age,data.mission);

let run,solar,localPlanets,selected=0;

// Direct minus indirect planetary gravity on each collector in solar axes.
// Supported mirrors use ideal feed-forward cancellation of these small tides.
function tideKick(seconds){
  const p=run.p, au=p.AU_m, s=run.state;
  for(let j=0;j<8;j++){
    const planet=toLocal(p.solar_axis,localPlanets.relative(j+1)[0]);
    const [x,y,z]=planet, inv=1/Math.hypot(x,y,z)**3;
    const kick=seconds*p.planets[j].gm_km3_s2*1e9/au**2;
    for(let i=run.n;i<run.count;i++){
      const k=i*6, dx=x-s[k]/au,dy=y-s[k+1]/au,dz=z-s[k+2]/au;
      const rr=dx*dx+dy*dy+dz*dz, f=1/(rr*Math.sqrt(rr));
      s[k+3]+=kick*(dx*f-x*inv);
      s[k+4]+=kick*(dy*f-y*inv);
      s[k+5]+=kick*(dz*f-z*inv);
    }
  }
}

self.onmessage=({data})=>{
  const reset=data.type==='reset';
  if(reset){
    run=new Experiment(data.params,{age:data.age});
    solar=missionSystem(data.params,data);
    localPlanets=new SolarSystem(data.params,data.age,'push');
  }
  selected=Math.max(0,Math.min(data.selected??0,run.count-1));
  const start=performance.now();
  if(data.view==='solar'){
    if(data.seek!==undefined){
      solar=missionSystem(run.p,data);
      solar.advance(data.seek*solar.end,true);
    }else if(data.dt>0)solar.advance(data.dt,data.averaged);
  }else{
    let left=data.dt??0;
    while(left>0){
      const h=Math.min(DAY,left);
      tideKick(h/2);run.advance(h,true);localPlanets.advance(h);tideKick(h/2);
      left-=h;
    }
  }
  const solarState=solar.snapshot(), positions=(reset||data.view!=='solar')?run.positions():null;
  self.postMessage({generation:data.generation,stepMs:performance.now()-start,solar:solarState,positions,
    selected:run.inspect(selected),count:run.n,operating:run.operating,impacted:run.impacted,
    force:run.force,acceleration:run.acceleration,time:run.time,distance:run.distance,velocity:run.velocity,
    ...(positions?{status:run.status}:{}),
    ...(reset?{beta:run.tiles.map(t=>run.rings[t.ring].beta)}:{})},positions?[positions.buffer]:[]);
};
