import {Experiment} from './physics.mjs';
let run, selected=0;
self.onmessage=({data})=>{
  if(data.type==='reset') {run=new Experiment(data.params,data.config); selected=0;}
  if(data.selected!==undefined) selected=Math.max(0,Math.min(data.selected,run.count-1));
  const start=performance.now();
  if(data.dt>0) run.advance(data.dt);
  const stepMs=data.dt>0 ? performance.now()-start : null;
  const positions=run.positions();
  self.postMessage({stepMs, generation:data.generation, positions, status:run.status, selected:run.inspect(selected),
    count:run.n, operating:run.operating, impacted:run.impacted, totalReal:run.totalReal,
    firstLoss:run.firstLoss, force:run.force, debrisPull:run.debrisPull, acceleration:run.acceleration, time:run.time,
    velocity:run.velocity, distance:run.distance, narrow:run.narrowForce(),
    ...(data.type==='reset' ? {beta:run.tiles.map(t=>run.rings[t.ring].beta)} : {})},[positions.buffer]);
};
