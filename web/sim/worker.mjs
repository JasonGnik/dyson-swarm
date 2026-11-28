// One direct integration, shared by every camera. Begin when the departure
// ramp reaches its plateau so the exhibit opens on an operating engine.
import {DAY} from './physics.mjs';
import {OutflowSystem} from './outflow.mjs';

let system;
self.onmessage=({data})=>{
  if(data.params){
    system=new OutflowSystem(data.params);
    system.advance(system.profile.events[1].t_s);
  }else{
    // A slow renderer can send several ticks together. Keep each tick identical.
    for(let i=0;i<data.ticks;i++)system.advance(DAY/4);
  }
  self.postMessage(system.snapshot());
};
