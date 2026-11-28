// Run the production ES module in Node, with no rendering or worker timing.
import {readFileSync} from 'node:fs';
import {Experiment,advanceBody,trajectory,sailRadial,DAY,YEAR,MYR} from '../../../../web/sim/physics.mjs';
const p=JSON.parse(readFileSync(new URL('../../../../web/sim/data/parameters.json',import.meta.url))).values;
const results={};
const gm=p.GM_sun_m3_s2,au=p.AU_m, ecc=.23;
const initial=[au*(1-ecc),0,0,0,Math.sqrt(gm/au*(1+ecc)/(1-ecc)),0];
const energy=s=>.5*(s[3]**2+s[4]**2+s[5]**2)-gm/Math.hypot(...s.slice(0,3));
const angular=s=>s[0]*s[4]-s[1]*s[3];
for(const divisor of [4,8]){
  const s=Float64Array.from(initial),step=DAY/divisor;
  let de=0,dh=0;
  for(let i=0;i<365*4*divisor;i++){
    advanceBody(s,0,gm,step,0,0,step);
    de=Math.max(de,Math.abs(energy(s)/energy(initial)-1));
    dh=Math.max(dh,Math.abs(angular(s)/angular(initial)-1));
  }
  results['orbit'+divisor]={s:[...s],de,dh,initial,elapsed:4*365*DAY};
}
for(const age of ['fresh','aged']){
  const run=new Experiment(p,{age});
  const n=run.n, start=[...run.state.slice(0,6)];
  const force=run.force,a=run.acceleration;
  const push=trajectory(p,force,false,10*MYR);
  const travelEnd=trajectory(p,run.narrowForce(),true,Infinity);
  const mid=trajectory(p,run.narrowForce(),true,travelEnd.end/2);
  const seconds=60*DAY;
  run.advance(seconds);
  const col=run.inspect(n);
  results[age]={n,operating:run.operating,a,force,push,travelEnd,mid,start,end:[...run.state.slice(0,6)],
    col,seconds,drift:Math.max(...run.rad.slice(0,n).map(r=>Math.abs(r-run.radius))),
    collectorEnd:[...run.state.slice(n*6,n*6+6)],distance:run.distance,velocity:run.velocity};
}
const fall=new Experiment(p,{age:'aged',dry:p.cad_dry_kg});
const start=[...fall.state.slice(0,6)];
fall.advance(20*DAY);
results.fall={start,end:[...fall.state.slice(0,6)],sample:fall.inspect(0),force:fall.force,
  loss:fall.firstLoss,operating:fall.operating,localAcceleration:fall.acceleration,pull:fall.debrisPull,distance:fall.distance,velocity:fall.velocity};
fall.advance(21.3423*DAY);
results.oddity={at:fall.time,acceleration:fall.acceleration,force:fall.force,debrisPull:fall.debrisPull};
fall.advance((80-41.3423)*DAY);
results.impact={n:fall.n,impacted:fall.impacted,velocity:fall.velocity,acceleration:fall.acceleration,finite:fall.state.every(Number.isFinite)};
const mixed=new Experiment(p,{age:'aged',dry:1360});
results.mixed={n:mixed.n,operating:mixed.operating,force:mixed.force};
const light=new Experiment(p,{dry:1100});
results.ballastLimit=light.inspect(0);
results.optics=[sailRadial(1,1),sailRadial(1,0),sailRadial(1,0,1),sailRadial(0,1)];
results.foldCheck=new Experiment({...p,fold_deg:12},{dry:p.cad_dry_kg}).inspect(0).beta;
results.nominalBeta=new Experiment(p,{dry:p.cad_dry_kg}).inspect(0).beta;
results.doubleAreaBeta=new Experiment({...p,pv_projected_m2:2*p.pv_projected_m2}).collectorBeta;
console.log(JSON.stringify(results));
