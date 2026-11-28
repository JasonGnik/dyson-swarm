// Run D in the inertial axes translated by the signed dispatch displacement.
// Orbital coordinates are AU and days. Dispatch and the public instruments use SI.
import {SolarSystem, mutualGravity, keplerState} from './solar.mjs';
import {DAY} from './physics.mjs';

export function dispatchAt(profile,t){
  const law=profile.planetary_control,events=profile.events;
  let v=0,d=0,impulse=0,a=0,absSlope=0;
  for(let j=1;j<events.length;j++){
    const start=events[j-1],stop=events[j],span=stop.t_s-start.t_s;
    const h=Math.min(span,Math.max(0,t-start.t_s));
    const f=start.signed_acceleration_m_s2,g=stop.signed_acceleration_m_s2;
    const slope=(g-f)/span;
    d+=v*h+f*h*h/2+slope*h**3/6;
    v+=f*h+slope*h*h/2;
    absSlope=(Math.abs(g)-Math.abs(f))/span;
    impulse+=Math.abs(f)*h+absSlope*h*h/2;
    a=f+slope*h;
    if(t<stop.t_s)break;
  }
  if(t>=profile.mission.arrival_s){a=0;absSlope=0;}
  const u=law.projected_flow_speed_m_s,x=Math.exp(-impulse/u),k=Math.cbrt(x);
  const kd=-k*Math.abs(a)/(3*u),kdd=kd*kd/k-k*absSlope/(3*u);
  const free=profile.mission.initial_sun_kg-law.natural_solar_loss_kg_s*t;
  return {a,x,k,kd:kd*DAY,kdd:kdd*DAY**2,free,sun:free*x,v,d};
}

function gravity(body,lightSpeed){
  const {r,v,acc,mu}=body;
  acc.fill(0);mutualGravity(r,mu,acc);
  // Leading solar 1PN term and its reflex, as in the Run D reference evaluator.
  for(let i=1;i<9;i++){
    const j=i*3;
    let rr=0,vv=0,rv=0;
    for(let k=0;k<3;k++){
      const x=r[j+k]-r[k],w=v[j+k]-v[k];
      rr+=x*x;vv+=w*w;rv+=x*w;
    }
    const radius=Math.sqrt(rr),f=mu[0]/(lightSpeed**2*rr*radius);
    for(let k=0;k<3;k++){
      const corr=f*((4*mu[0]/radius-vv)*(r[j+k]-r[k])+4*rv*(v[j+k]-v[k]));
      acc[j+k]+=corr;acc[k]-=corr*mu[i]/mu[0];
    }
  }
}

function kick(body,h){for(let j=0;j<27;j++)body.v[j]+=h*body.acc[j];}
function drift(body,h){for(let j=0;j<27;j++)body.r[j]+=h*body.v[j];}

export class OutflowSystem extends SolarSystem{
  constructor(p,{control=true}={}){
    super(p);
    this.profile=p.active;this.law=this.profile.planetary_control;
    this.end=this.profile.mission.arrival_s;this.axis=this.profile.first_leg_sun_direction;
    this.twin=new SolarSystem(p);this.control=control;
    this.nativeMu=[p.GM_sun_m3_s2,...this.law.planet_system_GM_m3_s2].map(g=>g*DAY**2/p.AU_m**3);
    this.massUnit=this.profile.mission.initial_sun_kg/this.nativeMu[0];
    this.lightSpeed=p.c_m_s*DAY/p.AU_m;this.accUnit=p.AU_m/DAY**2;
    this.omega=this.law.omega_rad_s_for_eight_systems.map(w=>w*DAY);
    this.limit=this.law.trim_rating_m_s2.map(a=>a/this.accUnit);
    this.targetR=new Float64Array(27);this.targetV=new Float64Array(27);this.targetA=new Float64Array(27);
    this.commands=new Float64Array(27);
    this.evaluate(0);
  }
  masses(s){
    const natural=s.free/this.profile.mission.initial_sun_kg;
    for(let i=0;i<9;i++){
      this.twin.mu[i]=this.nativeMu[i]*(i===0?natural:1);
      this.mu[i]=this.twin.mu[i]*(i===0||i>=5?s.x:1);
    }
    this.total=this.mu.reduce((a,b)=>a+b);
    this.twin.total=this.twin.mu.reduce((a,b)=>a+b);
  }
  targets(s){
    const {k,kd,kdd}=s,{r,v,acc}=this.twin;
    for(let j=0;j<27;j++){
      this.targetR[j]=k*r[j];this.targetV[j]=k*v[j]+kd*r[j];
      this.targetA[j]=k*acc[j]+2*kd*v[j]+kdd*r[j];
    }
    const b=k-k**-2,bd=kd*(1+2/k**3),bdd=kdd*(1+2/k**3)-6*kd**2/k**4;
    const gamma=this.law.natural_solar_loss_kg_s*DAY/s.free;
    for(let dim=0;dim<3;dim++){
      let cr=0,cv=0,ca=0;
      for(let i=1;i<=4;i++){
        const w=this.mu[i]/this.twin.mu[0],j=3*i+dim;
        cr+=w*r[j];cv+=w*v[j];ca+=w*acc[j];
      }
      cv+=gamma*cr;ca+=2*gamma*cv;
      this.targetR[dim]+=b*cr;this.targetV[dim]+=b*cv+bd*cr;
      this.targetA[dim]+=b*ca+2*bd*cv+bdd*cr;
    }
  }
  evaluate(time){
    const s=dispatchAt(this.profile,time);
    this.masses(s);
    gravity(this.twin,this.lightSpeed);gravity(this,this.lightSpeed);
    this.targets(s);
    for(let i=0;i<9;i++){
      const j=3*i,w=this.omega[i];
      let norm=0;
      for(let k=j;k<j+3;k++){
        const trim=this.targetA[k]-this.acc[k]-2*w*(this.v[k]-this.targetV[k])-w*w*(this.r[k]-this.targetR[k]);
        this.commands[k]=trim;norm+=trim*trim;
      }
      const clip=Math.min(1,this.limit[i]/(Math.sqrt(norm)||1e-300));
      for(let dim=0;dim<3;dim++){
        const k=j+dim,common=s.a*this.axis[dim]/this.accUnit;
        // Subtract the frame acceleration once. Rocky optical counterimpulse is
        // already subtracted from the material recoil in the Sun's common term.
        const external=this.control?common+clip*this.commands[k]:i===0?common:0;
        this.commands[k]=external;this.acc[k]+=external-common;
      }
    }
    this.dispatch=s;
  }
  direct(to){
    let time=this.t;
    while(time<to){
      const seconds=Math.min(DAY,to-time),h=seconds/DAY;
      this.evaluate(time);
      for(const body of [this,this.twin]){kick(body,h/2);drift(body,h);}
      time+=seconds;this.evaluate(time);
      kick(this,h/2);kick(this.twin,h/2);
    }
    this.evaluate(to);
  }
  advance(seconds,averaged=false){
    const elapsed=seconds+this.clockRemainder,to=Math.min(this.end,this.t+elapsed);
    this.clockRemainder=to===this.end?0:elapsed-(to-this.t);
    if(to<=this.t)return;
    if(averaged){
      // Carry the unforced ellipses from the entry state. Ideal trim follows
      // their mass-scaled targets on warp. Secular evolution is unresolved.
      if(!this.control)throw Error('Passive diagnostics require direct integration');
      this.hybrid??={start:this.t,orbits:this.twin.elements()};
      const s=dispatchAt(this.profile,to);this.masses(s);
      this.twin.loadRelative(this.hybrid.orbits.map(o=>keplerState(o,(to-this.hybrid.start)/DAY)));
      gravity(this.twin,this.lightSpeed);this.targets(s);
      this.r.set(this.targetR);this.v.set(this.targetV);this.evaluate(to);
    }else{this.hybrid=null;this.direct(to);}
    this.t=to;
  }
  drift(){
    const s=this.dispatch,rock=this.mu.slice(1,5).reduce((a,b)=>a+b)*this.massUnit;
    const flow=s.sun*Math.abs(s.a)/this.law.projected_flow_speed_m_s;
    const speed=this.law.projected_flow_speed_m_s*(1+rock/s.sun)/Math.cos(this.profile.visuals.plume_envelope_half_angle_deg*Math.PI/180);
    const x=s.d/this.ly;
    const remaining=Math.hypot(...this.p.mission_axis.map((z,k)=>z*this.p.target_ly-this.axis[k]*x));
    return {active:true,t:this.t,end:this.end,x,meters:s.d,v:s.v,a:s.a,sign:Math.sign(s.a),
      force:(s.sun+rock)*s.a,netSun:s.sun*s.a,comA:s.a,flow,speed,sunMass:s.sun,
      massFraction:s.x,remaining,axisRemaining:this.p.target_ly-x,brake:true,axis:this.axis};
  }
  snapshot(){
    const orbits=this.elements(),reference=this.twin.elements();
    const c=this.p.active_climate;
    // Annual mean inverse-square flux for each osculating orbit.
    const flux=(o)=>1/(o.a**2*Math.sqrt(1-o.e**2));
    const geometry=flux(orbits[2])/flux(reference[2]),s=this.dispatch;
    const low=s.x**3.5*geometry-(c.relaxed_uncompensated_flux-c.lower_before_trim);
    const high=geometry+c.upper_before_trim-c.unrelaxed_uncompensated_flux;
    const climate=this.control?[Math.min(1,low+c.supplement_capacity)-c.tracking_bound,
      Math.max(1,high-c.shade_capacity)+c.tracking_bound]:[low,high];
    const forces=this.mu.map((mu,i)=>Array.from(this.commands.slice(3*i,3*i+3),a=>a*this.accUnit*mu*this.massUnit));
    return {track:this.drift(),hybrid:!!this.hybrid,sun:Array.from(this.r.slice(0,3)),
      planets:orbits.map((_,i)=>this.relative(i+1)[0]),orbits,forces,climate,
      neptuneDeltaE:Math.hypot(...orbits[7].P.map((v,k)=>v*orbits[7].e-reference[7].P[k]*reference[7].e))};
  }
}
