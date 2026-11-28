import {readFileSync} from 'node:fs';
import {SolarSystem,dot} from '../../../../web/sim/solar.mjs';
import {DAY,YEAR,MYR,Experiment,collectorPlane,LANES,COLLECTORS} from '../../../../web/sim/physics.mjs';
const p=JSON.parse(readFileSync(new URL('../../../../web/sim/data/parameters.json',import.meta.url))).values;

// Compare internal energy in the translating frame, including engine potential.
// Compute the same kinetic energy from strictly heliocentric velocities by
// subtracting their centre-of-mass kinetic energy.
function invariants(system){
  const {mu,total,sunA,axis}=system;
  const momentum=[0,0,0],helioMomentum=[0,0,0];let energy=0;
  for(let i=0;i<9;i++){
    const [,v]=system.relative(i);
    energy+=.5*mu[i]*dot(v,v);
    for(let k=0;k<3;k++){
      momentum[k]+=mu[i]*system.v[3*i+k];
      helioMomentum[k]+=mu[i]*v[k];
    }
    for(let j=0;j<i;j++){
      const delta=[0,1,2].map(k=>system.r[3*i+k]-system.r[3*j+k]);
      energy-=mu[i]*mu[j]/Math.hypot(...delta);
    }
  }
  energy-=dot(helioMomentum,helioMomentum)/(2*total);
  energy-=mu[0]*sunA*DAY**2/p.AU_m*dot(Array.from(system.r.slice(0,3)),axis);
  return {energy,momentum:Math.hypot(...momentum)};
}

const system=new SolarSystem(p,'fresh','push'),control=new SolarSystem(p,'fresh','push');
control.sunA=control.comA=0;
system.gravity(1);
const launchAcc=Array.from(system.acc),launchPos=Array.from(system.r);
const start=system.elements(),e0=invariants(system).energy;
let maxDa=0,maxDe=0,maxEnergy=0,maxMomentum=0;
for(let k=0;k<100;k++){
  system.advance(100*YEAR);
  const now=system.elements(),{energy,momentum}=invariants(system);
  maxEnergy=Math.max(maxEnergy,Math.abs(energy/e0-1));
  maxMomentum=Math.max(maxMomentum,momentum);
  now.forEach((o,i)=>{
    maxDa=Math.max(maxDa,Math.abs(o.a/start[i].a-1));
    maxDe=Math.max(maxDe,Math.abs(o.e-start[i].e));
  });
}
// Short-arc independent test can detect omitted or misdirected Sun-only kick.
const short=new SolarSystem(p,'fresh','push');short.advance(20*DAY);control.advance(20*DAY);
const forcedMercury=short.relative(1)[0],freeMercury=control.relative(1)[0];
const delta=forcedMercury.map((x,k)=>(x-freeMercury[k])*p.AU_m);
const hybridStart=system.elements();
let hybridDa=0,hybridDe=0;
for(let k=0;k<50;k++){
  system.advance(MYR,true);
  system.elements().forEach((o,i)=>{
    hybridDa=Math.max(hybridDa,Math.abs(o.a/hybridStart[i].a-1));
    hybridDe=Math.max(hybridDe,Math.abs(o.e-hybridStart[i].e));
  });
}
const beforeResume=system.relative(3)[0];system.advance(1);
const resumeJump=Math.hypot(...system.relative(3)[0].map((x,k)=>x-beforeResume[k]))*p.AU_m;
const profiles={};
for(const age of ['fresh','aged'])for(const mode of ['brake','push']){
  const mission=new SolarSystem(p,age,mode);
  mission.advance(mode==='brake'?mission.end/2:10*MYR,true);
  const mid=mission.drift();
  mission.advance(mode==='brake'?mission.end/2:40*MYR,true);
  profiles[age+mode]={mid,end:mission.drift(),massFraction:mission.mu[0]/mission.total};
}
const run=new Experiment(p),bins=Array(12).fill(0);
let maxLatitude=0,minR=Infinity;
for(let j=0;j<COLLECTORS;j++){
  const k=6*(run.n+j),radius=run.rad[run.n+j];
  const lat=Math.asin(run.state[k+1]/radius)*180/Math.PI;
  bins[Math.floor((lat+90)/15)]++;maxLatitude=Math.max(maxLatitude,Math.abs(lat));
  minR=Math.min(minR,radius/p.AU_m);
}
const lanes=Array.from({length:LANES},(_,j)=>collectorPlane(p,j));
const maxPlane=Math.max(...lanes.map(({u,v})=>Math.asin(Math.hypot(u[1],v[1]))*180/Math.PI));
console.log(JSON.stringify({launchAcc,launchPos,maxDa,maxDe,maxEnergy,maxMomentum,hybridDa,hybridDe,resumeJump,
  delta,profiles,bins,maxLatitude,minR,maxPlane,lanes:lanes.map(({r,inc,node})=>[r,inc,node]),
  twentyDays:short.mu.map((_,i)=>short.relative(i))}));
