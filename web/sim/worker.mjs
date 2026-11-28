// One direct integration, shared by every camera. Begin when the departure
// ramp reaches its plateau so the exhibit opens on an operating engine.
import {DAY} from './physics.mjs';
import {OutflowSystem} from './outflow.mjs';

// A Worker error event on the window can omit the originating stack.
self.addEventListener('error',event=>{
  const error=event.error instanceof Error ? event.error : new Error(event.message+' at '+event.filename+':'+event.lineno);
  self.postMessage({type:'error',error});
  event.preventDefault();
});

let system;
self.onmessage=({data})=>{
  if(data.params){
    system=new OutflowSystem(data.params);
    system.advance(system.profile.events[1].t_s);
  }else if(system&&Number.isSafeInteger(data.ticks)&&data.ticks>0){
    // A slow renderer can send several ticks together. Keep each tick identical.
    for(let i=0;i<data.ticks;i++)system.advance(DAY/4);
  }else{throw new Error('Expected simulation parameters before positive integer ticks');}
  self.postMessage(system.snapshot());
};
