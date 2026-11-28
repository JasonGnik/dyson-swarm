// SI units throughout. Web coordinates use +Y solar north.
export const DAY = 86400, YEAR = 365.25 * DAY, MYR = 1e6 * YEAR;
export const COLLECTORS = 3072;
const TAU = 2 * Math.PI, DEG = Math.PI / 180;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

// Outward momentum per incident flux/c and per physical area. Opposed folds
// cancel eastward momentum. Lambertian diffuse reflection has mean cosine 2/3.
export function sailRadial(mu, specular, diffuse = 0) {
  return mu * (1 - specular + 2 * specular * mu * mu + 2 / 3 * diffuse * mu);
}

function ringOptics(p, age, i) {
  const field = name => p[age + '_' + name];
  const z = field('cos_colatitude')[i];
  const stop = p.stop_deg;
  const nominal = field('vane_deg')[i];
  const residual = field('residual_lateral_over_bare')[i];
  // Local interpolation to the reviewed collective stop on the correcting side.
  const end = residual > 0 ? -stop : stop;
  const limit = field(residual > 0 ? 'minus_stop_over_bare' : 'plus_stop_over_bare')[i];
  const vane = clamp(nominal - residual * (end - nominal) / (limit - residual), -stop, stop);
  const bias = field('rim_bias') * DEG * Math.sqrt(1-z*z) / Math.sin(p.rim_deg * DEG);
  const fold = Math.tan(p.fold_deg * DEG);
  const facet = angle => sailRadial(1 / Math.sqrt(1 + fold*fold + Math.tan(angle)**2), field('rho'));
  const fraction = field('vane');
  const radial = (p.reference_coated_fraction - fraction) * facet(bias)
               + fraction * facet(bias + vane * DEG) + field('transport_correction')[i];
  return {z, vane, radial, trimmed: residual * limit <= 0 && Math.abs(vane) <= stop};
}

export function effectiveMass(p, support, dry) {
  return dry + clamp(support - dry, 0, p.CAD_removable_ballast_kg);
}

// Inverse-square kick–drift–kick in a translating heliocentric frame. During
// close approaches limit the step by both local dynamical and crossing times.
export function advanceBody(s, k, mu, elapsed, sunA = 0, surface = 0, maxStep = DAY/4, recoil = null, weightedGM = 0, massFraction = 0) {
  let x=s[k], y=s[k+1], z=s[k+2], vx=s[k+3], vy=s[k+4], vz=s[k+5];
  let r=Math.sqrt(x*x+y*y+z*z), left=elapsed;
  while (left > 0 && r > surface) {
    let dt=Math.min(left, maxStep, 0.025*Math.sqrt(r**3 / (Math.abs(mu)||1)),
                     0.04*r/(Math.sqrt(vx*vx+vy*vy+vz*vz)||1));
    const invCube=1/(r*r*r), a=-mu*invCube, initialY=y;
    const ax=a*x, ay=a*y-sunA, az=a*z;
    let hit=false;
    if(surface && r<1.06*surface){
      // Locate the first contact on this leapfrog drift before absorbing it.
      const radiusAt=t=>Math.hypot(x+t*(vx+t*ax/2),y+t*(vy+t*ay/2),z+t*(vz+t*az/2));
      if(radiusAt(dt)<=surface){
        let lo=0,hi=dt;
        for(let j=0;j<32;j++){
          const mid=(lo+hi)/2;
          if(radiusAt(mid)>surface)lo=mid;else hi=mid;
        }
        dt=hi;hit=true;
      }
    }
    const h=dt/2;
    vx+=h*ax; vy+=h*ay; vz+=h*az;
    x+=dt*vx; y+=dt*vy; z+=dt*vz;
    r=Math.sqrt(x*x+y*y+z*z);
    const invNext=1/(r*r*r), b=-mu*invNext;
    vx+=h*b*x; vy+=h*(b*y-sunA); vz+=h*b*z;
    left-=dt;
    if(recoil){
      // Conjugate kicks on the Sun. Each sample can have its own substep,
      // so retain the first time moment of its impulse across the whole frame.
      const a0=weightedGM*initialY*invCube, a1=weightedGM*y*invNext;
      const dv=h*(a0+a1)+(hit ? massFraction*vy : 0);
      recoil.dv+=dv;
      recoil.dx+=dt*h*a0+left*dv;
    }
    if(hit){r=surface;break;}
  }
  s[k]=x; s[k+1]=y; s[k+2]=z; s[k+3]=vx; s[k+4]=vy; s[k+5]=vz;
  return r;
}

// One circular radius per plane. The inner twelve use the cap-on service
// band. Exterior high-inclination lanes illustrate the standalone expansion.
export const LANES=48;
export function collectorPlane(p,lane){
  const inner=lane<12, f=inner?lane/11:(lane-12)/35;
  const r=inner?.82+.12*f:1.08+.22*f;
  const inc=(inner?2+10*f:16+68*f)*DEG;
  let node=lane*2.399963229728653;
  const ct=p.solar_axis[2],st=Math.sqrt(1-ct*ct);
  // Select the opposite node if this plane enters the solar polar corridor.
  if(ct*Math.cos(inc)+st*Math.sin(inc)*Math.cos(node)<Math.cos(84*DEG))node+=Math.PI;
  const cn=Math.cos(node),sn=Math.sin(node),ci=Math.cos(inc),si=Math.sin(inc);
  const rotate=(x,y,z)=>[x,-st*y+ct*z,ct*y+st*z];
  return {r,inc,node,u:rotate(cn,sn,0),v:rotate(-sn*ci,cn*ci,si)};
}

// Project ecliptic J2000 points into the local +Y solar-north exhibit frame.
export function toLocal(axis,[x,y,z]){
  const [a,b,c]=axis, h=Math.hypot(a,b);
  return [(-b*x+a*y)/h,a*x+b*y+c*z,(-c*a*x-c*b*y)/h+h*z];
}
export class Experiment {
  constructor(p, {age='fresh', dry=p.aged_dry_ceiling_kg}={}) {
    this.p=p; this.age=age; this.dry=dry;
    this.time=0; this.velocity=0; this.distance=0; this.firstLoss=null;
    this.radius=p.radius_AU*p.AU_m; this.sunMass=p.GM_sun_m3_s2/p.G_m3_kg_s2;
    const bare=p.L_sun_W/(4*Math.PI*this.radius**2*p.c_m_s);
    const gravity=p.GM_sun_m3_s2/this.radius**2;
    const represented=TAU*this.radius**2*(1-Math.cos(p.rim_deg*DEG))/p.slot_pitch_m**2;
    this.tiles=[]; this.rings=[]; this.totalReal=represented;
    for (const [i, row] of p.rings.entries()) {
      const optics=ringOptics(p,age,i);
      const support=bare*optics.radial*p.area_m2/gravity;
      const mass=effectiveMass(p,support,dry), beta=support/mass;
      const count=Math.ceil(row.sectors/2);
      const ring={...optics, support, mass, beta, count, weight:represented/p.rings.length/count};
      this.rings.push(ring);
      for (let j=0;j<count;j++) {
        const phi=TAU*(2*j)/row.sectors + row.stagger_deg*DEG;
        this.tiles.push({ring:i, phi});
      }
    }
    this.n=this.tiles.length; this.count=this.n+COLLECTORS;
    this.state=new Float64Array(this.count*6);
    this.mus=new Float64Array(this.count);
    this.status=new Uint8Array(this.count); // 0 operating, 1 sinking, 2 drifting out, 3 impacted
    this.rad=new Float64Array(this.count);
    this.tiles.forEach(({ring,phi}, i) => {
      const data=this.rings[ring], planar=Math.sqrt(1-data.z**2);
      this.state.set([Math.cos(phi)*planar*this.radius,data.z*this.radius,Math.sin(phi)*planar*this.radius],6*i);
      this.mus[i]=p.GM_sun_m3_s2*(1-data.beta); this.rad[i]=this.radius;
      if (Math.abs(data.beta-1)>1e-10 || !data.trimmed) {
        this.status[i]=data.beta<1 ? 1 : 2;
        this.firstLoss ??= {i,time:0};
      }
    });
    // The v2 budget includes wing cant, radiator/MPPT forces and vane bias.
    // Extract its effective coefficient from the projected PV area and grown
    // mass. Reapply flux, area and the actual installed wet mass to every body.
    const cr=p.collector_orbit_AU*p.AU_m, g=p.GM_sun_m3_s2/cr**2;
    const pressure=p.L_sun_W/(4*Math.PI*cr**2*p.c_m_s);
    const coeff=p.collector_pressure_coefficient;
    this.collectorBeta=pressure*p.pv_projected_m2*coeff/(g*p.collector_kg);
    for(let lane=0;lane<LANES;lane++){
      const {r,u,v}=collectorPlane(p,lane), radius=r*p.AU_m;
      const mu=p.GM_sun_m3_s2*(1-this.collectorBeta), speed=Math.sqrt(mu/radius);
      for(let slot=0;slot<COLLECTORS/LANES;slot++){
        const i=this.n+slot*LANES+lane;
        const phi=TAU*(slot/(COLLECTORS/LANES)+lane*.38196601125);
        const c=Math.cos(phi),s=Math.sin(phi);
        for(let k=0;k<3;k++){
          this.state[6*i+k]=radius*(u[k]*c+v[k]*s);
          this.state[6*i+k+3]=speed*(-u[k]*s+v[k]*c);
        }
        this.mus[i]=mu;this.rad[i]=radius;
      }
    }
    this.updateThrust();
  }
  updateThrust() {
    let force=0, debrisPull=0, real=0, operating=0, impacted=0;
    for(let i=0;i<this.n;i++){
      if(this.status[i]===3){impacted++;continue;}
      const ring=this.rings[this.tiles[i].ring], r=this.rad[i];
      const pull=this.p.GM_sun_m3_s2*ring.mass*ring.weight*this.state[6*i+1]/r**3;
      if(this.status[i]){debrisPull+=pull;continue;}
      force+=pull;
      real+=ring.weight; operating++;
    }
    this.directCorrection=this.p[this.age+'_solar_recoil_correction_N']*real/this.totalReal;
    this.force=force+this.directCorrection;
    this.debrisPull=debrisPull;
    this.acceleration=(this.force+debrisPull)/this.sunMass;
    this.operating=operating; this.impacted=impacted;
  }
  advance(dt, steadyTrim=false) {
    const initialA=this.acceleration, directA=this.directCorrection/this.sunMass;
    const recoil={dv:0,dx:0};
    for(let i=0;i<this.count;i++){
      if(this.status[i]===3) continue;
      const ring=i<this.n ? this.rings[this.tiles[i].ring] : null;
      const fraction=ring ? ring.mass*ring.weight/this.sunMass : 0;
      const r=advanceBody(this.state,6*i,this.mus[i],dt,steadyTrim && ring && !this.status[i] ? 0 : initialA,this.p.R_sun_m,DAY/4,
        ring ? recoil : null,this.p.GM_sun_m3_s2*fraction,fraction);
      this.rad[i]=r;
      if(r<=this.p.R_sun_m) this.status[i]=3;
    }
    this.updateThrust();
    this.distance+=this.velocity*dt+0.5*directA*dt*dt+recoil.dx;
    this.velocity+=directA*dt+recoil.dv; this.time+=dt;
  }
  inspect(i) {
    const tile=i<this.n, ring=tile ? this.rings[this.tiles[i].ring] : null;
    const mass=tile ? ring.mass : this.p.collector_kg;
    const beta=tile ? ring.beta : this.collectorBeta;
    const gravity=this.p.GM_sun_m3_s2*mass/this.rad[i]**2;
    return {i, tile, ring:tile ? this.tiles[i].ring : null, mass, beta, gravity,
      light:gravity*beta, radius:this.rad[i]/this.p.AU_m, status:this.status[i],
      area:tile ? this.p.area_m2 : this.p.collector_area_m2, weight:tile ? ring.weight : 1,
      vane:ring?.vane, ballast:tile ? mass-this.dry : 0};
  }
  positions() {
    const xyz=new Float32Array(this.count*3);
    for(let i=0;i<this.count;i++) for(let j=0;j<3;j++)
      xyz[3*i+j]=this.state[6*i+j]/this.p.AU_m;
    return xyz;
  }
  narrowForce() {
    const load=this.p[this.age+'_narrow_loading'], z=this.p[this.age+'_narrow_cos'];
    let supported=0, total=0;
    load.forEach((v,i)=>{
      const kg=v*this.p.area_m2/1000, w=kg*z[i];
      total+=w;
      if(Math.abs(effectiveMass(this.p,kg,this.dry)-kg)<1e-8) supported+=w;
    });
    return this.p[this.age+'_brake_N']*supported/total;
  }
}

export function trajectory(p, force, brake, time) {
  const a=force*p.G_m3_kg_s2/p.GM_sun_m3_s2, ly=p.c_m_s*YEAR;
  const end=brake && a>0 ? 2*Math.sqrt(p.target_ly*ly/a) : 10*MYR;
  const t=clamp(time,0,end), reversing=brake && t>end/2;
  const coast=end-t;
  return {end, t, a:reversing ? -a : a, force:reversing ? -force : force,
    x:reversing ? (a*(end/2)**2-0.5*a*coast**2)/ly : 0.5*a*t*t/ly,
    v:a*(reversing ? coast : t)};
}
