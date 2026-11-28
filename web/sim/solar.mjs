// Ecliptic J2000 coordinates. Internal orbital units are AU and Julian days.
// Keep the light-year translation separate from the AU-scale Float64 state.
import {DAY, YEAR, MYR} from './physics.mjs';

const TAU=2*Math.PI, RAD=Math.PI/180;
export const dot=(a,b)=>a.reduce((sum,v,k)=>sum+v*b[k],0);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const length=a=>Math.hypot(...a);
const scale=(a,s)=>a.map(v=>v*s);
const unit=a=>scale(a,1/length(a));
const combine=(a,b,x,y)=>a.map((v,k)=>x*v+y*b[k]);

function j2000(elements,mu){
  const [a,e,inc,L,peri,node]=elements;
  const c=Math.cos(node*RAD),s=Math.sin(node*RAD),i=inc*RAD,w=(peri-node)*RAD;
  const line=[c,s,0], across=[-s*Math.cos(i),c*Math.cos(i),Math.sin(i)];
  return {a,e,P:combine(line,across,Math.cos(w),Math.sin(w)),
    Q:combine(line,across,-Math.sin(w),Math.cos(w)),M:(L-peri)*RAD,n:Math.sqrt(mu/a**3)};
}

export function keplerState(orbit,days){
  const {a,e,P,Q,n}=orbit, M=(orbit.M+n*(days%(TAU/n)))%TAU;
  let E=M;
  for(let k=0;k<8;k++){
    const d=(E-e*Math.sin(E)-M)/(1-e*Math.cos(E));
    E-=d;if(Math.abs(d)<1e-14)break;
  }
  const c=Math.cos(E),s=Math.sin(E),b=Math.sqrt(1-e*e),rate=n/(1-e*c);
  return [combine(P,Q,a*(c-e),a*b*s),combine(P,Q,-a*s*rate,a*b*c*rate)];
}

export function osculating(r,v,mu){
  const radius=length(r),h=cross(r,v),a=1/(2/radius-dot(v,v)/mu);
  const ev=combine(cross(v,h),r,1/mu,-1/radius),e=length(ev);
  const P=e>1e-12?unit(ev):unit(r), Q=cross(unit(h),P);
  const E=Math.atan2(dot(r,Q)/(a*Math.sqrt(1-e*e)),dot(r,P)/a+e);
  return {a,e,P,Q,M:E-e*Math.sin(E),n:Math.sqrt(mu/a**3)};
}

export function mutualGravity(r,mu,a){
    for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
      const u=3*i,w=3*j,x=r[w]-r[u],y=r[w+1]-r[u+1],z=r[w+2]-r[u+2];
      const rr=x*x+y*y+z*z,inv=1/(rr*Math.sqrt(rr));
      const g=mu[j]*inv,b=mu[i]*inv;
      a[u]+=g*x;a[u+1]+=g*y;a[u+2]+=g*z;
      a[w]-=b*x;a[w+1]-=b*y;a[w+2]-=b*z;
    }
}

export class SolarSystem {
  constructor(p,age='fresh',mission='brake'){
    this.p=p;this.mission=mission;this.age=age;
    const factor=DAY**2/p.AU_m**3;
    this.mu=[p.GM_sun_m3_s2,...p.planets.map(b=>b.gm_km3_s2*1e9)].map(g=>g*factor);
    this.total=this.mu.reduce((a,b)=>a+b);
    this.force=p[age+'_'+(mission==='brake'?'brake':'push')+'_N'];
    this.axis=unit(mission==='brake'?p.mission_axis:p.solar_axis);
    this.sunA=this.force*p.G_m3_kg_s2/p.GM_sun_m3_s2;
    this.comA=this.sunA*this.mu[0]/this.total;
    this.ly=p.c_m_s*YEAR;
    this.end=mission==='brake'?2*Math.sqrt(p.target_ly*this.ly/this.comA):100*MYR;
    this.t=0;this.clockRemainder=0;this.hybrid=null;
    this.r=new Float64Array(27);this.v=new Float64Array(27);this.acc=new Float64Array(27);
    this.initial=p.planets.map((b,i)=>j2000(b.elements,this.mu[0]+this.mu[i+1]));
    this.loadRelative(this.initial.map(o=>keplerState(o,0)));
  }
  loadRelative(states){
    this.r.fill(0);this.v.fill(0);
    states.forEach(([r,v],i)=>{this.r.set(r,3*i+3);this.v.set(v,3*i+3);});
    for(const field of [this.r,this.v]){
      for(let k=0;k<3;k++){
        let com=0;
        for(let i=1;i<9;i++)com+=field[3*i+k]*this.mu[i]/this.total;
        for(let i=0;i<9;i++)field[3*i+k]-=com;
      }
    }
  }
  relative(i){
    const relative=field=>[0,1,2].map(k=>field[3*i+k]-field[k]);
    return [relative(this.r),relative(this.v)];
  }
  elements(){
    return this.mu.slice(1).map((m,j)=>osculating(...this.relative(j+1),this.mu[0]+m));
  }
  gravity(sign){
    const r=this.r,a=this.acc,mu=this.mu;
    const ext=sign*this.sunA*DAY**2/this.p.AU_m;
    for(let i=0;i<9;i++){
      const drive=ext*((i===0?1:0)-mu[0]/this.total);
      for(let k=0;k<3;k++)a[3*i+k]=drive*this.axis[k];
    }
    mutualGravity(r,mu,a);
  }
  resolve(seconds,sign){
    const steps=Math.ceil(seconds/DAY),h=seconds/(DAY*steps);
    this.gravity(sign);
    for(let j=0;j<steps;j++){
      for(let k=0;k<27;k++){this.v[k]+=.5*h*this.acc[k];this.r[k]+=h*this.v[k];}
      this.gravity(sign);
      for(let k=0;k<27;k++)this.v[k]+=.5*h*this.acc[k];
    }
  }
  advance(seconds,averaged=false){
    // Carry sub-ULP frame intervals when returning to 1× after millions of years.
    const elapsed=seconds+this.clockRemainder;
    const to=Math.min(this.end,this.t+elapsed);
    this.clockRemainder=to===this.end?0:elapsed-(to-this.t);
    if(to<=this.t)return;
    if(averaged){
      this.hybrid??={start:this.t,orbits:this.elements()};
      this.loadRelative(this.hybrid.orbits.map(o=>keplerState(o,(to-this.hybrid.start)/DAY)));
    }else{
      this.hybrid=null;
      const half=this.mission==='brake'?this.end/2:Infinity;
      if(this.t<half)this.resolve(Math.min(half,to)-this.t,1);
      if(to>half)this.resolve(to-Math.max(half,this.t),-1);
    }
    this.t=to;
  }
  drift(){
    const brake=this.mission==='brake',half=this.end/2,back=brake&&this.t>=half;
    const a=this.comA,t=this.t;
    const x=back?a*(half*half-.5*(this.end-t)**2):.5*a*t*t;
    const v=a*(back?this.end-t:t),sign=t===this.end&&brake?0:back?-1:1;
    const destination=scale(unit(this.p.mission_axis),this.p.target_ly);
    const remaining=length(combine(destination,this.axis,1,-x/this.ly));
    return {t,end:this.end,x:x/this.ly,meters:x,v,sign,force:sign*this.force,a:sign*this.sunA,
      comA:sign*a,remaining,brake,axis:this.axis};
  }
  snapshot(){
    return {track:this.drift(),hybrid:!!this.hybrid,sun:Array.from(this.r.slice(0,3)),
      planets:this.mu.slice(1).map((m,i)=>this.relative(i+1)[0]),orbits:this.hybrid?.orbits??this.elements()};
  }
}
