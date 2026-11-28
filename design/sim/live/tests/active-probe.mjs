// Exercise the worker's two production propagators directly at visitor clock rates.
import fs from 'node:fs';
import {OutflowSystem} from '../../../../web/sim/outflow.mjs';
import {SolarSystem} from '../../../../web/sim/solar.mjs';
import {YEAR} from '../../../../web/sim/physics.mjs';
const p=JSON.parse(fs.readFileSync(new URL('../../../../web/sim/data/parameters.json',import.meta.url))).values;
const s=new OutflowSystem(p),passive=new OutflowSystem(p,{control:false}),mirror=new SolarSystem(p);
let maxDe=0,passiveDe=0,climate=[1,1],allBound=true,passiveWindow,hybridDe=0;
function check(state){
  maxDe=Math.max(maxDe,state.neptuneDeltaE);
  allBound&&=state.orbits.every(o=>o.e>=0&&o.e<1&&o.a>0);
  climate=[Math.min(climate[0],state.climate[0]),Math.max(climate[1],state.climate[1])];
}
for(let i=0;i<240;i++){
  s.advance(100*YEAR);passive.advance(100*YEAR);
  check(s.snapshot());let off=passive.snapshot();
  passiveDe=Math.max(off.neptuneDeltaE,passiveDe);
  if(off.neptuneDeltaE>.007&&!passiveWindow)passiveWindow=off.track.t/YEAR;
}
const direct=s.snapshot();
const checkpoints=[];
for(const event of p.active.events){
  const run=new OutflowSystem(p);run.advance(event.t_s,true);
  checkpoints.push(run.snapshot().track);
}
const halfStep=s.end/100;
while(s.t<s.end){
  s.advance(halfStep,true);const output=s.snapshot();check(output);
  hybridDe=Math.max(hybridDe,output.neptuneDeltaE);
}
const exit=new OutflowSystem(p);exit.advance(s.end-180*YEAR,true);
const before=exit.relative(3)[0];exit.advance(1,false);const after=exit.relative(3)[0];
const resumeM=Math.hypot(...before.map((v,i)=>v-after[i]))*p.AU_m;
for(let j=0;j<180;j++){exit.advance(YEAR,false);check(exit.snapshot());}
const mirrorAt=new SolarSystem(p);mirrorAt.advance(mirror.end*.25,true);
const fast=new OutflowSystem(p);fast.advance(fast.end*.25,true);
const meanRatio=(fast.drift().meters/fast.t)/(mirrorAt.drift().meters/mirrorAt.t);
const oracle=new OutflowSystem(p);oracle.advance(.6*oracle.end,true);
oracle.r[6]+=70/p.AU_m;oracle.v[24]+=.03*86400/p.AU_m;
oracle.evaluate(oracle.t);
const siState=body=>Array.from({length:9},(_,i)=>[
  ...Array.from(body.r.slice(3*i,3*i+3),v=>v*p.AU_m),
  ...Array.from(body.v.slice(3*i,3*i+3),v=>v*p.AU_m/86400)]);
const comparison={t:oracle.t,ref:siState(oracle.twin),actual:siState(oracle),
  commands:Array.from(oracle.commands,a=>a*oracle.accUnit),
  total:Array.from(oracle.acc,a=>a*oracle.accUnit)};
const commands=direct.forces, axis=direct.track.axis;
const parallel=commands.map(f=>f.reduce((acc,v,k)=>acc+v*axis[k],0));
console.log(JSON.stringify({maxDe,passiveDe,passiveWindow,climate,comparison,passiveClimate:passive.snapshot().climate,
  allBound,checkpoints,hybridDe,resumeM,meanRatio,mirrorMyr:mirror.end/(YEAR*1e6),
  forces:commands,parallel,directTrack:direct.track,arrived:s.drift()}));
