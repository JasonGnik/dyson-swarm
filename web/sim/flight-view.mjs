// One space for the guide and the orbit camera. Geometry is in display units.
// North is up here. Planet directions and radii come from the direct worker.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from '../collector/vendor/meshoptimizer/meshopt_decoder.module.js';
import {V,up,photosphere,background,textureError} from './optics.mjs';
import {studio} from './hardware.mjs';
import {CameraMove} from './camera.mjs';
import {Outflow} from './plume.mjs';
import {reportError} from './diagnostics.mjs';

const tau=2*Math.PI, gold=0xffc07b, blue=0x87dfef, rockTone=0x555352;
const ecliptic=([x,y,z])=>V(x,z,-y);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
function line(parent,points,color,opacity=1,dashed=false){
  const options={color,transparent:true,opacity,depthWrite:false};
  const mat=dashed?new T.LineDashedMaterial({...options,dashSize:.11,gapSize:.09}):new T.LineBasicMaterial(options);
  const obj=new T.Line(new T.BufferGeometry().setFromPoints(points),mat);
  if(dashed)obj.computeLineDistances();
  parent.add(obj);return obj;
}
function arrow(parent,color,width){
  const group=new T.Group(),mat=new T.MeshBasicMaterial({color});
  const stem=new T.Mesh(new T.CylinderGeometry(width,width,1,10),mat);
  const tip=new T.Mesh(new T.ConeGeometry(width*3.3,1,14),mat);
  group.add(stem,tip);parent.add(group);
  group.place=(a,b,head)=>{
    const dir=b.clone().sub(a),length=dir.length();
    group.position.copy(a);group.quaternion.setFromUnitVectors(up,dir.normalize());
    stem.scale.y=length-head;stem.position.y=stem.scale.y/2;
    tip.scale.y=head;tip.position.y=length-head/2;
  };
  return group;
}
const assets=new Map();
const markerGeometry=new T.OctahedronGeometry(.15);
const markerMaterial=new T.MeshBasicMaterial({color:0xf2c98a});
function model(parent,asset,level=0){
  const obj=new T.Group();parent.add(obj);
  const marker=new T.Mesh(markerGeometry,markerMaterial);obj.add(marker);
  if(!assets.has(asset))assets.set(asset,loader.loadAsync('assets/'+asset+'.glb'));
  assets.get(asset).then(({scenes})=>{
    const source=scenes[level]??scenes[0];
    if(!source)throw new Error('No scene in '+asset+'.glb');
    obj.add(source.clone());obj.remove(marker);obj.userData.loaded=true;
  }).catch(reportError);
  return obj;
}
function mesh(parent,geometry,material){
  const obj=new T.Mesh(geometry,material);parent.add(obj);return obj;
}
function makeSwarm(parent,p){
  const swarm=new T.Group();parent.add(swarm);
  const panels=new T.InstancedMesh(new T.BoxGeometry(.027,.006,.015),
    new T.MeshBasicMaterial({color:0xffffff}),4200);
  const axes=new Float32Array(panels.count*3),phase={value:0};
  const radiansPerSecond=Math.sqrt(p.GM_sun_m3_s2/(p.AU_m*p.active.visuals.collector_shell_AU)**3);
  swarm.userData.advance=seconds=>{phase.value=(seconds*radiansPerSecond)%tau;};
  panels.material.onBeforeCompile=shader=>{
    shader.uniforms.orbitPhase=phase;
    shader.vertexShader='attribute vec3 laneAxis;uniform float orbitPhase;\n'+shader.vertexShader.replace(
      '#include <project_vertex>',T.ShaderChunk.project_vertex.replace('mvPosition = instanceMatrix * mvPosition;',`
        mvPosition = instanceMatrix * mvPosition;
        vec3 v=mvPosition.xyz;
        mvPosition.xyz=v*cos(orbitPhase)+cross(laneAxis,v)*sin(orbitPhase)+laneAxis*dot(laneAxis,v)*(1.-cos(orbitPhase));
        vec3 centre=instanceMatrix[3].xyz;
        vec3 orbitCentre=centre*cos(orbitPhase)+cross(laneAxis,centre)*sin(orbitPhase);
        if(abs(normalize(orbitCentre).y)<${Math.sin(p.active.visuals.occupied_equatorial_exclusion_deg*Math.PI/180).toFixed(7)})
          mvPosition.xyz=vec3(0.);
      `));
  };
  const obj=new T.Object3D(),color=new T.Color();let k=0;
  for(let lane=0;lane<42;lane++){
    const tilt=.25+(lane%19)/19*1.32,node=lane*2.39996,rad=1.95+.46*(lane%11)/10;
    const normal=up.clone().applyAxisAngle(V(1,0,0),tilt).applyAxisAngle(up,node).negate();
    const pos=a=>V(Math.cos(a)*rad,0,Math.sin(a)*rad).applyAxisAngle(V(1,0,0),tilt).applyAxisAngle(up,node);
    if(lane%6===0)line(swarm,Array.from({length:129},(_,i)=>pos(i*tau/128)),0xc4ada1,.20);
    for(let j=0;j<100;j++){
      obj.position.copy(pos(tau*(j/100+lane*.013)));obj.lookAt(0,0,0);obj.updateMatrix();panels.setMatrixAt(k,obj.matrix);normal.toArray(axes,k*3);
      color.setHSL(.09+(k%7)*.009,.18+(k%5)*.08,.34+(k%17)/35);panels.setColorAt(k++,color);
    }
  }
  panels.geometry.setAttribute('laneAxis',new T.InstancedBufferAttribute(axes,3));
  swarm.add(panels);return swarm;
}
function rockyBody(parent){
  const g=new T.IcosahedronGeometry(.65,21),a=g.attributes.position;
  for(let i=0;i<a.count;i++){
    const x=a.getX(i),y=a.getY(i),z=a.getZ(i);
    const f=1+.15*Math.cos(6*x+4*y)*Math.sin(5*z-2*x)+.06*Math.sin(19*y+8*z)*Math.cos(17*x);
    a.setXYZ(i,x*f*1.28,y*f*.82,z*f*.92);
  }
  g.computeVertexNormals();
  // Mottling and pits follow the displaced surface through the turn.
  const colors=[];
  for(let i=0;i<a.count;i++){
    const x=a.getX(i),y=a.getY(i),z=a.getZ(i);
    const basin=Math.sin(12*x+7*z)*Math.cos(10*y-4*x);
    const grain=Math.sin(83*y+49*z)*Math.cos(67*x-17*z);
    const shade=.55+.22*basin+.19*grain;
    colors.push(shade*1.06,shade,shade*.96);
  }
  g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  return mesh(parent,g,new T.MeshStandardMaterial({color:rockTone,vertexColors:true,roughness:1}));
}
const cometPoint=u=>V(2.6-5.2*u,-.49+.22*u+1.35*Math.pow(Math.max(0,u-.18),2),.08*u);

export class FlightView{
  constructor(canvas,p){
    this.canvas=canvas;this.p=p;this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(38,1,.025,160);
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'low-power'});
    this.renderer.debug.onShaderError=(gl,program,vertex,fragment)=>{
      reportError(new Error([gl.getProgramInfoLog(program),gl.getShaderInfoLog(vertex),
        gl.getShaderInfoLog(fragment)].filter(Boolean).join('\n') || 'Shader program failed to link'));
    };
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.25));this.renderer.toneMapping=T.ACESFilmicToneMapping;
    this.sky=background(this.scene);this.root=new T.Group();this.scene.add(this.root);
    studio(this.scene);const key=new T.DirectionalLight(0xffeed4,2.6);key.position.set(-3,5,6);this.scene.add(key);
    this.sun=photosphere();this.root.add(this.sun);this.swarm=makeSwarm(this.root,p);
    this.collector=model(this.root,'collector');this.collector.position.set(1.28,-.38,2.24);
    this.collector.rotation.set(.87,.18,-.36);this.collector.scale.setScalar(1.5);
    this.jet=new Outflow(this.root,p.active,p.R_sun_m);
    this.relays=new T.Group();this.root.add(this.relays);
    this.relayUnits=this.jet.emitters.map(v=>{
      const unit=new T.Group();unit.position.copy(v);unit.scale.setScalar(.21);unit.quaternion.setFromUnitVectors(up,V(0,1,0).sub(v).normalize());this.relays.add(unit);return unit;
    });
    this.relay=model(this.relayUnits[0],'relay');
    this.relayUnits.slice(1).forEach(unit=>model(unit,'relay',1));
    // Show one complete route, from a collecting panel via a limb relay.
    this.feed=new T.Group();this.root.add(this.feed);
    const end=this.relayUnits[4].position,start=end.clone().add(V(-.12,-.94,.57));
    this.feeder=new T.Group();this.feeder.position.copy(start);this.feeder.rotation.set(1.05,.22,-.5);
    this.feeder.scale.setScalar(.65);this.feed.add(this.feeder);
    model(this.feeder,'collector');
    const path=end.clone().sub(start);
    for(const [radius,opacity] of [[.028,.12],[.014,.24],[.005,.76]]){
      const shaft=mesh(this.feed,new T.CylinderGeometry(radius,radius,path.length(),10),
        new T.MeshBasicMaterial({color:blue,transparent:true,opacity,blending:T.AdditiveBlending,depthWrite:false}));
      shaft.position.copy(start).lerp(end,.5);shaft.quaternion.setFromUnitVectors(up,path.clone().normalize());
    }
    this.patch=mesh(this.root,new T.SphereGeometry(.105,24,16),new T.MeshBasicMaterial({color:0xffe2a1}));
    this.patch.scale.set(1,.41,1);this.patch.position.y=1.018;
    this.thrust=arrow(this.root,gold,.048);this.thrust.place(V(0,-1.04,0),V(0,-2.9,0),.40);
    this.route=line(this.scene,[V(0,-9,-.12),V(0,7,-.12)],gold,.68,true);
    this.ticks=new T.Group();this.scene.add(this.ticks);
    for(let i=-14;i<10;i++)line(this.ticks,[V(-.12,i*.63,-.12),V(.12,i*.63,-.12)],gold,.6);
    this.northRotation=new T.Quaternion().setFromUnitVectors(ecliptic(p.active.first_leg_sun_direction).normalize().negate(),up);
    this.inset=new T.Scene();this.inset.background=new T.Color(0x191c20);
    studio(this.inset);const fill=new T.DirectionalLight(0xffe6c2,2.2);fill.position.set(-1,3,2);this.inset.add(fill);
    this.insetCam=new T.PerspectiveCamera(35,1,.01,10);this.insetCam.position.set(.6,1.18,1.04);this.insetCam.lookAt(0,-.045,0);
    this.planets=this.makePlanets();this.comets=this.makeComets();
    this.target=V();this.move=new CameraMove();this.step=0;this.free=false;this.tags=new Map();
    this.controls=new OrbitControls(this.cam,canvas);this.controls.enabled=false;
    this.controls.minDistance=.7;this.controls.maxDistance=60;
    const resize=()=>{
      const w=canvas.clientWidth,h=canvas.clientHeight;
      if(w&&h){this.renderer.setSize(w,h,false);this.cam.aspect=w/h;this.cam.updateProjectionMatrix();}
    };
    resize();this.resize=new ResizeObserver(resize);this.resize.observe(canvas);
  }
  display(xyz){
    const v=ecliptic(xyz).applyQuaternion(this.northRotation),r=v.length();
    // Leave room around the inner worlds while fitting Neptune on the plate.
    return v.multiplyScalar((1.35+2.7*Math.log1p(r*1.6))/r);
  }
  makePlanets(){
    const texture=new T.TextureLoader(),group=new T.Group();this.root.add(group);
    const sizes=[.13,.22,.24,.16,.49,.43,.32,.31];
    const objects=this.p.planets.map(({name},i)=>{
      const material=new T.MeshStandardMaterial({roughness:1});
      const url='assets/'+name.toLowerCase()+'.jpg';
      texture.load(url,map=>{map.colorSpace=T.SRGBColorSpace;material.map=map;material.needsUpdate=true;},undefined,textureError(url));
      const body=mesh(group,new T.SphereGeometry(sizes[i],40,28),material);
      if(name==='Saturn'){
        const ring=mesh(body,new T.RingGeometry(.55,.90,64),new T.MeshBasicMaterial({color:0xc8aa82,side:T.DoubleSide,transparent:true,opacity:.73}));
        ring.rotation.x=1.17;
      }
      const orbit=line(group,Array.from({length:121},()=>V()),0xaaa9ac,.31);
      return {body,orbit,gravity:arrow(group,blue,.037),receiver:new T.Group()};
    });
    this.receiver=model(objects[2].receiver,'receiver');
    model(this.inset,'receiver');
    objects.forEach((o,i)=>{if(i!==2)model(o.receiver,'receiver',1);});
    objects.forEach(({receiver})=>{receiver.scale.setScalar(.51);receiver.rotation.x=.55;group.add(receiver);});
    this.planetGroup=group;return objects;
  }
  makeComets(){
    const region=new T.Group();region.position.set(24,.6,1);this.root.add(region);
    const assembly=new T.Group();region.add(assembly);const rock=rockyBody(assembly);
    this.shepherd=model(assembly,'shepherd');this.shepherd.position.set(.20,-.33,.57);
    this.shepherd.scale.setScalar(.82);this.shepherd.rotation.set(.92,-.28,.2);
    const spare=new T.Group();spare.position.set(1.85,.86,-1.3);spare.scale.setScalar(.35);
    region.add(spare);rockyBody(spare);
    const helper=model(spare,'shepherd',1);helper.position.set(.25,-.4,.3);helper.scale.setScalar(.58);
    line(region,Array.from({length:96},(_,i)=>cometPoint(i/95)),blue,.87);
    line(region,[cometPoint(.18),V(-2.9,-.26,.05)],0xe0b893,.8,true);
    const nudge=arrow(assembly,blue,.025);nudge.place(V(-.22,.40,0),V(-.22,1.05,0),.19);
    return {region,assembly,rock,nudge};
  }
  setStep(step){
    if(this.drawn)this.move.begin(this.cam.position,this.free?this.controls.target:this.target);
    this.controls.enabled=false;this.free=false;this.freeOnArrival=false;this.step=step;this.entry=null;this.settled=false;
  }
  explore(){
    this.free=true;this.controls.target.copy(this.target);this.controls.enabled=true;this.controls.update();
  }
  updatePlanets(s){
    this.planets.forEach(({body,orbit,gravity,receiver},i)=>{
      body.position.copy(this.display(s.planets[i]));
      const radial=body.position.clone().normalize();
      gravity.place(body.position.clone().addScaledVector(radial,-.50),radial.clone().multiplyScalar(1.17+.07*i),.36);
      receiver.position.copy(body.position).add(V(.34,.32,.18));
      const o=s.orbits[i],pos=orbit.geometry.attributes.position;
      for(let j=0;j<pos.count;j++){
        const f=tau*j/(pos.count-1),x=o.a*(Math.cos(f)-o.e),y=o.a*Math.sqrt(1-o.e**2)*Math.sin(f);
        const v=this.display(o.P.map((n,k)=>n*x+o.Q[k]*y));pos.setXYZ(j,v.x,v.y,v.z);
      }
      pos.needsUpdate=true;orbit.frustumCulled=false;
    });
  }
  label(name,point,dx,dy,color,occupied){
    if(!this.tags.has(name)){
      const tag=document.createElement('span'),leader=document.createElement('i');
      tag.hidden=leader.hidden=true;tag.className='tag';tag.textContent=name;tag.dataset.color=color;leader.className='leader';
      document.querySelector('#labels').append(leader,tag);this.tags.set(name,{tag,leader});
    }
    const {tag,leader}=this.tags.get(name),q=point.clone().project(this.cam),w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    const x=(1+q.x)*w/2,y=(1-q.y)*h/2;
    if(q.z< -1||q.z>1||x<3||x>w-3||y<3||y>h-3)return;
    tag.hidden=leader.hidden=false;
    const tw=tag.offsetWidth,th=tag.offsetHeight,factor=w<550?.50:1;
    const left=T.MathUtils.clamp(x+dx*factor-(dx<0?tw:0),5,w-tw-5);
    let top=T.MathUtils.clamp(y+dy*factor-th/2,30,h-th-10);
    for(const box of occupied){
      if(left<box.x+box.w+5&&left+tw+5>box.x&&top<box.y+box.h+3&&top+th+3>box.y)
        top=T.MathUtils.clamp(box.y+(dy<0?-th-6:box.h+6),6,h-th-6);
    }
    occupied.push({x:left,y:top,w:tw,h:th});
    const endX=T.MathUtils.clamp(x,left,left+tw),endY=T.MathUtils.clamp(y,top,top+th);
    tag.style.transform='translate('+Math.round(left)+'px,'+Math.round(top)+'px)';
    leader.style.width=Math.hypot(endX-x,endY-y)+'px';
    leader.style.transform='translate('+x+'px,'+y+'px) rotate('+Math.atan2(endY-y,endX-x)+'rad)';
  }
  draw(s,now){
    const step=this.step,small=this.cam.aspect<1.35;
    this.entry??={t:s.track.t,d:s.track.meters};
    const wide=step===4||step===6,overview=this.free&&step===6;
    this.swarm.visible=step===0||step===1||overview||step===6;
    this.swarm.userData.advance(s.track.t);
    this.collector.visible=step===0||overview;
    this.relays.visible=step===1||step===2||overview;this.feed.visible=step===1||overview;
    this.jet.update(s.track,up,1,'medium');
    // A slow illustrative parcel cadence makes the direction of escape legible.
    this.jet.uniforms.phase.value=now*.00021*this.jet.uniforms.velocityRatio.value%1;
    this.jet.root.visible=step===1||step===2||step===3||overview;
    this.jet.jet.visible=step!==1;this.jet.beams.visible=step!==3;
    this.patch.visible=this.jet.root.visible;
    this.thrust.visible=step===3||overview;
    this.route.visible=this.ticks.visible=step===3;
    this.planetGroup.visible=wide;
    if(wide&&this.lastPlanetTime!==s.track.t){this.updatePlanets(s);this.lastPlanetTime=s.track.t;}
    this.planets.forEach(o=>{o.gravity.visible=step===4||overview;});
    this.comets.region.visible=step===5||overview;
    const u=.20+.60*((s.track.t/86400/26)%1);
    this.comets.assembly.position.copy(cometPoint(u));
    this.sun.userData.time.value=now*.0003;
    // A fixed launch-frame ruler slides by as the camera tracks an increasing
    // fraction of the actual displacement since entering the recoil close-up.
    const distance=step===3?(s.track.meters-this.entry.d)/34000:0;
    const follow=Math.max(0,distance-.85);
    this.root.position.y=-distance;
    this.route.position.y=this.ticks.position.y=-Math.floor(follow/.63)*.63;
    const station=this.comets.region.position;
    const shots=[
      [V(.56,1.30,small?8.9:6.8),V(.26,.03,.45)],
      [V(1.25,2.05,small?7.8:6.1),V(0,.68,0)],
      [V(2.5,1.94,small?7.5:6.9),V(0,1.50,0)],
      [V(0,.48,small?12:10.2),V(0,-.28,0)],
      [V(4,small?32:26,small?22:19),V(0,0,0)],
      [station.clone().add(V(.15,1.55,small?6.7:5.00)),station.clone().add(V(0,.09,0))],
      [V(7,small?25:18,small?23:17),V(0,0,0)]
    ];
    if(!this.free){
      const [eye,look]=shots[step];eye.y-=follow;look.y-=follow;
      const desired=step===3?V(-.98,.22,0):step===2?V(-.51,.86,0):V(-.13,1,0);
      this.cam.up.lerp(desired.normalize(),this.drawn?1-Math.exp(-Math.min(now-this.lastFrame,500)/180):1).normalize();
      this.move.apply(this.cam,this.target,eye,look,now);
    }else this.controls.update();
    if(this.freeOnArrival&&now>=this.move.end){this.explore();this.freeOnArrival=false;}
    this.lastFrame=now;this.sky.position.copy(this.cam.position);this.scene.updateMatrixWorld(true);
    this.renderer.render(this.scene,this.cam);
    if(step===4&&!this.insetFailed){
      const el=document.getElementById('detail'),w=el.clientWidth,h=el.clientHeight;
      const x=el.offsetLeft+1,y=this.canvas.clientHeight-el.offsetTop-h-1;
      this.renderer.setViewport(x,y,w,h);this.renderer.setScissor(x,y,w,h);this.renderer.setScissorTest(true);
      try{
        this.renderer.render(this.inset,this.insetCam);
      }catch(error){
        this.insetFailed=true;el.hidden=true;reportError(error);
      }finally{
        this.renderer.setScissorTest(false);
        this.renderer.setViewport(0,0,this.canvas.clientWidth,this.canvas.clientHeight);
      }
    }
    this.drawn=true;this.settled=now>=this.move.end;
    for(const {tag,leader} of this.tags.values())tag.hidden=leader.hidden=true;
    const boxes=[],mark=(label,pt,x,y,color='gold')=>this.label(label,pt,x,y,color,boxes);
    const local=pt=>this.root.localToWorld(pt.clone());
    if(step===0){mark('Sunlight collector',local(this.collector.position),44,52);
      const ring=this.swarm.children[0],dot=V().fromBufferAttribute(ring.geometry.attributes.position,59);
      mark('Swarm around the Sun',ring.localToWorld(dot),-26,-52);}
    if(step===1||step===2||overview){mark('Heated north pole',local(this.patch.position),34,-67);if(step!==2){
        mark('Polar relay',local(this.relayUnits[4].position),-23,-43,'blue');
        mark('Sunlight collector',local(this.feeder.position),-27,39);
      }}
    if(step===2||step===3||overview)mark('Escaping gas',local(V(0,2.55,0)),32,-48,'blue');
    if(step===3||overview)mark('Push on the Sun',local(V(0,-2.75,0)),-28,47);
    if(step===4||overview){
      const earth=this.planets[2];mark('Orbit helper · Earth',local(earth.receiver.position),42,-47);
      const j=this.planets[4].body.position;mark('Gravity pulls inward',local(j.clone().multiplyScalar(.65)),34,55,'blue');
    }
    if(step===5||overview){
      mark('Comet shepherd',this.shepherd.getWorldPosition(V()),32,48,'blue');
      mark('Comet',this.comets.rock.getWorldPosition(V()),-66,-76);
      mark('Nudged path',this.comets.region.localToWorld(cometPoint(.97)),-8,-38,'blue');
      mark('Old path',this.comets.region.localToWorld(V(-2.42,-.27,.05)),-8,34);
    }
    if(step===6&&!this.free)mark('Our solar system',local(V(0,0,0)),55,-55);
  }
}
