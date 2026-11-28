import * as T from 'three';
import {Exposure,background,photosphere,V,up,assetRevision} from './optics.mjs';
import {Outflow} from './plume.mjs';
import {Population,studio} from './hardware.mjs';
import {CameraMove} from './camera.mjs';

const TAU=2*Math.PI,assetNames=['mercury','venus','earth','mars','jupiter','saturn','uranus','neptune'];
const radii=[.105,.21,.25,.14,.91,.78,.51,.49], tilts=[.03,177.4,23.44,25.2,3.1,26.73,97.8,28.3];
const ecliptic=([x,y,z])=>V(x,z,-y);
const compress=v=>v.multiplyScalar(4.65*Math.log1p(v.length()*2.1)/(v.length()||1));
function line(scene,color,n,opacity){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3));
  const l=new T.Line(g,new T.LineBasicMaterial({color,transparent:true,opacity,depthWrite:false}));
  l.frustumCulled=false;scene.add(l);return l;
}
function projectedBearing(camera,direction){
  const v=direction.clone().applyQuaternion(camera.quaternion.clone().invert());
  return ['→','↗','↑','↖','←','↙','↓','↘'][(Math.round(Math.atan2(v.y,v.x)*4/Math.PI)+8)%8];
}
function tag(text,cls=''){
  const el=document.createElement('span');el.className='sky-tag '+cls;el.textContent=text;document.querySelector('#flightLabels').append(el);return el;
}
function atmosphere(mesh,i,source){
  const material=new T.ShaderMaterial({uniforms:{source:{value:source},tint:{value:new T.Color(i===2?0x81bdf6:i===1?0xf1d7a6:0xcac5b8)}},
    transparent:true,depthWrite:false,blending:T.AdditiveBlending,
    vertexShader:'uniform vec3 source;varying vec3 n,v,lit;void main(){vec4 eye=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-eye.xyz;lit=(viewMatrix*vec4(source,1.)-eye).xyz;gl_Position=projectionMatrix*eye;}',
    fragmentShader:`uniform vec3 tint;varying vec3 n,v,lit;void main(){float m=clamp(dot(normalize(n),normalize(v)),0.,1.);float s=dot(normalize(n),normalize(lit));gl_FragColor=vec4(tint,.35*pow(1.-m,4.)*smoothstep(-.18,.65,s));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }`});
  const a=new T.Mesh(mesh.geometry,material);a.scale.setScalar(1.014);mesh.add(a);
}
export class FlightView {
  constructor(canvas,p){
    this.canvas=canvas;this.p=p;this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(39,1,.015,185);
    this.exposure=new Exposure(canvas,this.scene,this.cam);this.background=background(this.scene);
    this.system=new T.Group();this.scene.add(this.system);this.sun=photosphere();this.system.add(this.sun);
    this.light=studio(this.scene);this.light.intensity=3.3;this.light.decay=0;
    this.scene.children.find(x=>x.isHemisphereLight).intensity=.13;
    this.scene.environmentIntensity=.6;
    this.jet=new Outflow(this.system,p.active,p.R_sun_m);
    this.relay=new Population(this.system,'relay',28,0xe8cb97);
    this.receiver=new Population(this.system,'receiver',8,0xa9c9cc);
    this.shepherd=new Population(this.system,'shepherd',14,0xe4c0a2);
    this.relays=new Float32Array(84);this.receivers=new Float32Array(24);this.shepherds=new Float32Array(42);
    this.normals=new Float32Array(24);this.relayAim=new Float32Array(84);
    const loader=new T.TextureLoader();this.textures=0;
    this.planets=assetNames.map((name,i)=>{
      const globe=new T.Mesh(new T.SphereGeometry(radii[i],64,40),new T.MeshStandardMaterial({roughness:1,metalness:0,envMapIntensity:.035}));
      globe.rotation.z=tilts[i]*Math.PI/180;
      const surface=globe.material;loader.load('assets/'+name+'.jpg',tex=>{tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;surface.map=tex;surface.needsUpdate=true;this.textures++;});
      if(i===2){
        const cloudMap=loader.load('assets/earth_clouds.jpg');
        const clouds=new T.Mesh(globe.geometry,new T.MeshStandardMaterial({alphaMap:cloudMap,transparent:true,depthWrite:false,color:0xffffff,roughness:1,envMapIntensity:.035,opacity:.95}));
        clouds.scale.setScalar(1.006);globe.add(clouds);
      }
      if(i===1||i===2||i>=4)atmosphere(globe,i,this.system.position);
      if(i===5){
        const g=new T.RingGeometry(radii[i]*1.22,radii[i]*2.29,160,1),uv=g.attributes.uv;
        const pos=g.attributes.position;
        for(let j=0;j<pos.count;j++)uv.setXY(j,(Math.hypot(pos.getX(j),pos.getY(j))/radii[i]-1.22)/1.07,.5);
        g.rotateX(-Math.PI/2);
        const map=loader.load('assets/saturn_rings.png');map.colorSpace=T.SRGBColorSpace;
        const ring=new T.Mesh(g,new T.ShaderMaterial({transparent:true,side:T.DoubleSide,depthWrite:false,uniforms:{source:{value:this.system.position},ringMap:{value:map},radius:{value:radii[i]}},
          vertexShader:'uniform vec3 source;varying vec2 st;varying vec3 local,toSun;void main(){st=uv;local=position;vec3 c=modelMatrix[3].xyz;toSun=(source-c)*mat3(modelMatrix);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
          fragmentShader:`uniform sampler2D ringMap;uniform float radius;varying vec2 st;varying vec3 local,toSun;
          void main(){vec4 dust=texture2D(ringMap,st);vec3 sun=normalize(toSun);float along=dot(-local,sun);
          float shadow=along>0.?smoothstep(.94*radius,1.04*radius,length(local+sun*along)):1.;
          vec3 scattered=pow(dust.rgb,vec3(.58))*vec3(1.12,1.02,.90)*(.11+.89*shadow);
          gl_FragColor=vec4(scattered,dust.a*.9);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          }`}));
        
        // Ray from a surface fragment to the Sun through the ring plane.
        // Its optical depth is sampled from the same radial opacity map as the ring.
        surface.onBeforeCompile=shader=>{
          shader.uniforms.rings={value:map};shader.uniforms.source={value:this.system.position};
          shader.vertexShader='varying vec3 ringLocal,ringSun;uniform vec3 source;\n'+shader.vertexShader.replace('#include <begin_vertex>',
            '#include <begin_vertex>\nringLocal=position;ringSun=(source-modelMatrix[3].xyz)*mat3(modelMatrix);');
          shader.fragmentShader='varying vec3 ringLocal,ringSun;uniform sampler2D rings;\n'+shader.fragmentShader.replace('#include <lights_fragment_end>',
            `#include <lights_fragment_end>
            vec3 ray=normalize(ringSun);float t=-ringLocal.y/(abs(ray.y)>.0001?ray.y:.0001);
            float u=(length((ringLocal+t*ray).xz)/.78-1.22)/1.07;
            if(t>0.&&u>0.&&u<1.)reflectedLight.directDiffuse*=1.-.78*texture2D(rings,vec2(u,.5)).a;`);
        };
        globe.add(ring);
      }
      const label=tag(i===2?'Earth':p.planets[i].name),orbit=line(this.system,0x8d8380,145,.18);
      this.system.add(globe);return {globe,label,orbit};
    });
    this.alpha=tag('α Centauri','alpha');this.sunLabel=tag('Sun');this.launchLabel=tag('Launch');this.pushLabel=tag('Push');
    this.trailLine=line(this.scene,0xd8a65c,360,.68);
    this.push=new T.ArrowHelper(up,V(),2,0xd6ae76,.22,.10);this.system.add(this.push);
    this.forces=this.planets.map(()=>{const a=new T.ArrowHelper(up,V(),1,0x83bbad,.11,.065);this.system.add(a);return a;});
    this.follow=true;this.close=false;this.preset='overview';this.move=new CameraMove();this.target=V();
    this.drawn=false;this.reset();
    this.observer=new ResizeObserver(()=>{this.exposure.resize(canvas.clientWidth,canvas.clientHeight);this.dirty=true;});this.observer.observe(canvas);
  }
  reset(){this.trail=[];this.lastEpoch=-Infinity;this.lastOrbit=-Infinity;this.dirty=true;}
  setPreset(key){if(this.drawn)this.move.begin(this.cam.position,this.target);this.preset=key;this.close=key==='polar';this.dirty=true;}
  setTag(el,world,dx,dy,allow=true){
    const q=world.clone().project(this.cam),x=(q.x*.5+.5)*this.exposure.width+dx,y=(.5-q.y*.5)*this.exposure.height+dy;
    el.hidden=!allow||q.z>1||q.z< -1||x<12||x>this.exposure.width-48||y<18||y>this.exposure.height-38;
    if(!el.hidden)el.style.transform='translate('+Math.round(x)+'px,'+Math.round(y)+'px)';
    return [x,y];
  }
  draw(state,now=performance.now(),running=true){
    if(!this.exposure.width||!state)return;
    const t=state.track,polar=this.close&&t.active,travel=this.preset==='travel',compact=this.exposure.width<600;
    if(!running&&this.drawn&&!this.dirty&&this.lastState===state&&this.settled&&now>=this.move.end&&this.revision===assetRevision){this.lastDraw=0;return;}
    this.settled=now>=this.move.end;this.revision=assetRevision;
    this.dirty=false;this.lastState=state;
    if(this.lastDraw)this.exposure.observe(now-this.lastDraw);this.lastDraw=now;
    const r=polar?1:.93,axis=ecliptic(t.axis).normalize(),pole=axis.clone().multiplyScalar(-(t.sign||(t.t<t.end/2?1:-1)));
    // This translation has its own display units, independent of local log-AU spacing.
    const drift=axis.clone().multiplyScalar(4.5*t.x/Math.max(4.37,t.x));
    this.system.position.copy(drift).addScaledVector(ecliptic(state.sun),2);
    const origin=this.system.position;this.light.position.copy(origin);
    this.sun.scale.setScalar(r);if(running)this.sun.userData.time.value=now*.001;
    const positions=this.planets.map(({globe},i)=>{globe.position.copy(compress(ecliptic(state.planets[i])));globe.rotation.y=.35+i+.00002*(t.t/86400%314159);return globe.position;});
    if(now-this.lastOrbit>650||t.t<this.lastEpoch||this.lastOrbit<0){
      this.planets.forEach(({orbit},i)=>{
        const {a,e,P,Q}=state.orbits[i],g=orbit.geometry.attributes.position;
        for(let j=0;j<g.count;j++){const u=TAU*j/(g.count-1),c=a*(Math.cos(u)-e),s=a*Math.sqrt(1-e*e)*Math.sin(u);
          const v=compress(ecliptic(P.map((p,k)=>c*p+s*Q[k])));g.setXYZ(j,v.x,v.y,v.z);}
        g.needsUpdate=true;
      });this.lastOrbit=now;
    }
    if(t.t<this.lastEpoch)this.trail=[];if(t.t!==this.lastEpoch){this.trail.push(origin.clone());if(this.trail.length>360)this.trail=this.trail.filter((_,i)=>!(i%2)||i===360);}
    this.lastEpoch=t.t;
    this.trail.forEach((v,i)=>this.trailLine.geometry.attributes.position.setXYZ(i,v.x,v.y,v.z));
    this.trailLine.geometry.setDrawRange(0,this.trail.length);this.trailLine.geometry.attributes.position.needsUpdate=true;
    this.trailLine.visible=!polar;
    this.canvas.dataset.parcels=this.jet.update(t,pole,r,this.exposure.level);
    this.jet.emitters.forEach((v,i)=>{
      const q=v.clone().applyQuaternion(this.jet.root.quaternion).multiplyScalar(r);q.toArray(this.relays,3*i);
      pole.clone().multiplyScalar(r).sub(q).normalize().toArray(this.relayAim,3*i);
    });
    positions.forEach((v,i)=>{
      const away=v.clone().normalize(),force=state.forces?ecliptic(state.forces[i+1]).normalize():away;
      v.clone().addScaledVector(force,radii[i]*1.85).toArray(this.receivers,3*i);away.negate().toArray(this.normals,3*i);
      const arrow=this.forces[i];arrow.visible=!!t.active&&!polar&&document.querySelector('#forces').open;
      if(arrow.visible){arrow.position.copy(v).addScaledVector(force,radii[i]*1.07);arrow.setDirection(force);arrow.setLength(.85,.16,.07);}
    });
    for(let i=0;i<14;i++){const a=i*2.39996;V(Math.cos(a)*23,Math.sin(3*a)*2,Math.sin(a)*23).toArray(this.shepherds,i*3);}
    this.push.visible=!polar&&!!t.sign;this.push.position.copy(axis).multiplyScalar(r*1.09*t.sign);
    if(t.sign)this.push.setDirection(axis.clone().multiplyScalar(t.sign));
    this.pushLabel.textContent=t.sign<0?'Braking':'Push';
    const target=this.background.userData.alpha||ecliptic(this.p.mission_axis).normalize();
    this.background.userData.placeCentauri?.(axis,t.x,this.p.target_ly);
    const direction=target.clone().multiplyScalar(this.p.target_ly).addScaledVector(axis,-t.x).normalize();
    let eye,look;const anchor=this.follow?origin:V();
    this.cam.up.copy(up);
    if(!this.follow&&!polar){
      eye=V(15,compact?31:24,compact?54:43);look=V();
    }else if(polar){
      const quat=this.jet.root.quaternion;
      eye=V(3.90,1.72,1.90).applyQuaternion(quat);look=V(-.28,.70,-.18).applyQuaternion(quat);
      this.cam.up.copy(V(.30,1,-.37).applyQuaternion(quat)).normalize();
      if(compact)eye.multiplyScalar(1.32);
     }else if(this.preset==='shepherd'||this.preset==='receiver'){
      const shepherd=this.preset==='shepherd',q=shepherd?V().fromArray(this.shepherds):V().fromArray(this.receivers,6);
      const rad=q.clone().normalize(),side=V().crossVectors(rad,up).normalize();
      const width=shepherd?.14:.06;
      eye=q.clone().addScaledVector(rad,-1.9*width).addScaledVector(side,.93*width).addScaledVector(up,.72*width);
      look=q.clone().addScaledVector(side,-.28*width);
    }else if(travel){
      const earth=positions[2],side=V().crossVectors(direction,up).normalize();
      eye=earth.clone().addScaledVector(direction,compact?-1.65:-1.18).addScaledVector(side,.56);
      look=eye.clone().addScaledVector(direction,3).addScaledVector(side,-.64).addScaledVector(up,.10);
    }else{
      const sat=positions[5],rad=sat.clone().normalize(),side=V().crossVectors(up,rad).normalize();
      eye=sat.clone().addScaledVector(rad,compact?8.6:3).addScaledVector(side,compact?-2.45:-5.5).addScaledVector(up,compact?2.8:2.15);
      const towardsSat=sat.clone().sub(eye).normalize(),towardsSun=eye.clone().negate().normalize();
      look=eye.clone().addScaledVector(towardsSat,4.6).addScaledVector(towardsSun,compact?6.7:5.6);
    }
    eye.add(anchor);look.add(anchor);
    this.move.apply(this.cam,this.target,eye,look,now);this.background.position.copy(this.cam.position);this.system.updateMatrixWorld(true);
    for(const pop of [this.relay,this.receiver,this.shepherd])pop.group.visible=!!t.active;
    if(t.active){
      this.relay.update(this.cam,this.exposure.height,this.relays,0,this.jet.emitters.length,polar?.22:.075,{directions:this.relayAim});
      this.receiver.update(this.cam,this.exposure.height,this.receivers,0,8,.06,{directions:this.normals});
      this.shepherd.update(this.cam,this.exposure.height,this.shepherds,0,14,.14);
    }
    const tagged=[];
    this.planets.forEach(({label,globe},i)=>{
      const edge=globe.position.clone().add(origin).addScaledVector(V().setFromMatrixColumn(this.cam.matrixWorld,1),radii[i]*1.08);
      const [x,y]=this.setTag(label,edge,6,-12,!polar);
      if(!label.hidden&&tagged.some(([a,b])=>Math.abs(a-x)<45&&Math.abs(b-y)<15))label.hidden=true;
      if(!label.hidden)tagged.push([x,y]);
    });
    if(polar)for(const pop of [this.receiver,this.shepherd])pop.group.visible=false;
    this.setTag(this.launchLabel,V(),4,14,!polar&&!this.follow&&t.x>.08);
    this.setTag(this.sunLabel,origin.clone().addScaledVector(up,r),8,-20,!polar);
    this.setTag(this.pushLabel,origin.clone().addScaledVector(axis,t.sign*(r+1.9)),6,0,this.push.visible);
    this.setTag(this.alpha,this.cam.position.clone().addScaledVector(direction,60),8,-12,!polar&&direction.lengthSq()>.000001);
    if(!polar&&this.alpha.hidden&&t.remaining>1e-8){this.alpha.hidden=false;this.alpha.style.transform='';this.alpha.classList.add('bearing');this.alpha.textContent=(projectedBearing(this.cam,direction))+'  α Centauri · '+t.remaining.toFixed(2)+' ly';}
    else {this.alpha.classList.remove('bearing');this.alpha.textContent='✧  α Centauri · '+t.remaining.toFixed(2)+' ly';}
    for(const {globe,orbit} of this.planets){globe.visible=!polar;orbit.visible=!polar&&!travel;}
    this.exposure.render();this.drawn=true;
  }
}
