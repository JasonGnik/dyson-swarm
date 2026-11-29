// Geometric silhouettes for the flight view. Detailed hardware is loaded on inspection.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const tau=2*Math.PI;
const solid=(color,lit=false)=>lit?new T.MeshLambertMaterial({color,flatShading:true}):new T.MeshBasicMaterial({color});
function mesh(root,geometry,color,lit=false){
  const obj=new T.Mesh(geometry,solid(color,lit));root.add(obj);return obj;
}
function box(root,x,y,z,w,h,d,color){
  const part=mesh(root,new T.BoxGeometry(w,h,d),color,true);part.position.set(x,y,z);return part;
}
export function line(root,points,color,opacity=1,dashed=false){
  const opt={color,transparent:true,opacity,depthWrite:false};
  const mat=dashed?new T.LineDashedMaterial({...opt,dashSize:.09,gapSize:.065}):new T.LineBasicMaterial(opt);
  const obj=new T.Line(new T.BufferGeometry().setFromPoints(points),mat);
  if(dashed)obj.computeLineDistances();root.add(obj);return obj;
}
export function glow(root,color,diameter){
  const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d');
  const g=ctx.createRadialGradient(64,64,0,64,64,64);
  for(const [x,a] of [[0,1],[.29,.6],[.48,.19],[.73,.048],[1,0]])g.addColorStop(x,'rgba(255,255,255,'+a+')');
  ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
  const s=new T.Sprite(new T.SpriteMaterial({color,map:new T.CanvasTexture(c),transparent:true,blending:T.AdditiveBlending,depthWrite:false}));
  s.scale.setScalar(diameter);root.add(s);return s;
}
export function makeSun(root,r){
  const texture=new T.TextureLoader().load('assets/sun-ink.jpg');texture.colorSpace=T.SRGBColorSpace;
  const geo=new T.SphereGeometry(r,64,40);
  const face=new T.Mesh(geo,new T.ShaderMaterial({uniforms:{pigment:{value:texture}},
    vertexShader:'varying vec2 tex; varying vec3 n; void main(){tex=uv; n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D pigment; varying vec2 tex; varying vec3 n; void main(){
      vec3 N=normalize(n);float light=dot(N,normalize(vec3(-.52,.67,.76)));
      float wash=smoothstep(-.68,.96,light);
      vec3 col=texture2D(pigment,tex).rgb*mix(vec3(.59,.34,.33),vec3(1.23,1.24,1.04),wash);
      col+=vec3(.55,.19,.032)*pow(1.-max(N.z,0.),4.);
      gl_FragColor=vec4(col,1.);
      #include <colorspace_fragment>
    }`}));
  root.add(face);glow(root,0xff8633,r*6.4);
  // Arched prominences break the rim with a handful of tapered loops.
  for(let j=0;j<13;j++){
    const phi=j*2.39996,lat=Math.sin(j*1.4)*.88;
    const n=V(Math.cos(phi)*Math.cos(lat),Math.sin(lat),Math.sin(phi)*Math.cos(lat));
    const t=V(-Math.sin(phi),0,Math.cos(phi));
    const pts=Array.from({length:32},(_,i)=>{const a=Math.PI*i/31;
      return n.clone().multiplyScalar(r*(.975+(.07+.055*(j%3))*Math.sin(a))).addScaledVector(t,r*.13*Math.cos(a));});
    line(root,pts,0xffa943,.73);
  }
  return face;
}
const craftLibrary=new Map();
function batchCraft(group){
  // These fixed painted panels share a single light response. Bake their local
  // transforms once, preserving the articulated CAD exclusively for inspection.
  const solids=[],wires=[],result=new T.Group();
  for(const piece of group.children){
    piece.updateMatrix();
    if(piece.isLine){const points=piece.geometry.attributes.position;
      for(let i=0;i<points.count;i++){const q=V().fromBufferAttribute(points,i).applyMatrix4(piece.matrix);wires.push(q.x,q.y,q.z);}
    }else{
      const geom=piece.geometry.index?piece.geometry.toNonIndexed():piece.geometry.clone();
      geom.applyMatrix4(piece.matrix);geom.deleteAttribute('uv');
      const colors=new Float32Array(geom.attributes.position.count*3);
      for(let i=0;i<colors.length;i+=3)piece.material.color.toArray(colors,i);
      geom.setAttribute('color',new T.BufferAttribute(colors,3));solids.push(geom);
    }
    piece.geometry.dispose();piece.material.dispose();
  }
  result.add(new T.Mesh(mergeGeometries(solids),new T.MeshLambertMaterial({vertexColors:true,flatShading:true})));
  for(const geom of solids)geom.dispose();
  if(wires.length){const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute(wires,3));
    result.add(new T.LineSegments(geom,new T.LineBasicMaterial({color:0xe1eef5})));}
  result.rotation.copy(group.rotation);return result;
}
export function makeCraft(kind){
  if(craftLibrary.has(kind))return craftLibrary.get(kind).clone();
  const g=new T.Group();
  if(kind==='collector'){
    box(g,0,0,0,.22,.18,.31,0xc6a56b);
    for(const s of [-1,1]){
      box(g,0,0,s*.26,.185,.055,.22,0xf0e4c1);
      for(const z of [-.17,.17]){
        box(g,s*.44,0,z,.63,.036,.211,0xd1ac70);
        for(let i=0;i<5;i++)box(g,s*(.20+i*.119),.024,z,.108,.018,.184,i%2?0x3767a2:0x4078ab);
      }
    }
    g.rotation.set(.54,.12,-.33);
  }else if(kind==='shepherd'){
    mesh(g,new T.CylinderGeometry(.12,.17,.48,8),0xdac5a5,true);
    for(let i=0;i<6;i++){const a=i*tau/6,blade=box(g,.26*Math.cos(a),-.08,.26*Math.sin(a),.42,.065,.12,0x98b8ba);blade.rotation.y=-a;}
    const head=mesh(g,new T.ConeGeometry(.12,.18,9),0xffb96d,true);head.position.y=.29;
  }else{
    const dish=mesh(g,new T.CylinderGeometry(.42,.23,.13,16),kind==='relay'?0x7ac7d3:0xaf9fd3,true);
    const lip=mesh(g,new T.TorusGeometry(.4,.022,5,24),0xf2d5a0);lip.rotation.x=Math.PI/2;lip.position.y=.08;
    box(g,0,-.11,0,.31,.16,.27,0xc6b388);
    for(let i=0;i<4;i++){const a=i*tau/4;line(g,[V(.36*Math.cos(a),.08,.36*Math.sin(a)),V(0,.29,0)],0xe1eef5);}
    dish.rotation.y=.2;g.rotation.z=-.4;
  }
  const template=batchCraft(g);craftLibrary.set(kind,template);return template.clone();
}
export function makeJet(root,base){
  const jet=new T.Group();root.add(jet);jet.position.copy(base);
  // Nested, open ribbons preserve the luminous core and the diverging gas streamlines.
  for(const [radius,length,color,opacity] of [[.28,2.45,0xa38bf5,.15],[.17,2.12,0xffa05e,.28],[.065,1.64,0xffdc9b,.64]]){
    const geo=new T.BufferGeometry(),pts=[],colors=[];
    for(let i=0;i<=28;i++){
      const u=i/28;const r=.055*(1-u)+radius*u;const a=(1-u)**1.6;
      for(let j=0;j<12;j++){const v=tau*j/12;
        pts.push(Math.cos(v)*r,length*u,Math.sin(v)*r);colors.push(a,a,a);}
    }
    const indices=[];for(let i=0;i<28;i++)for(let j=0;j<12;j++){
      const a=i*12+j,b=i*12+(j+1)%12;indices.push(a,b,a+12,b,b+12,a+12);}
    geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.setIndex(indices);
    jet.add(new T.Mesh(geo,new T.MeshBasicMaterial({color,vertexColors:true,side:T.DoubleSide,transparent:true,opacity,depthWrite:false,blending:T.AdditiveBlending})));
  }
  // Narrow, irregular streamlines and spaced knots make the gas distinct from the straight light beams.
  for(let k=0;k<17;k++){
    const pts=Array.from({length:38},(_,i)=>{const u=i/37,a=k*2.4+.62*Math.sin(u*5+k),r=(.025+.23*u)*(.4+.6*(k%7)/6);
      return V(r*Math.cos(a)+.024*Math.sin(u*9),u*(1.45+.93*(k%5)/4),r*Math.sin(a));});
    line(jet,pts,k%3?0xe5a478:0xe0bdff,.35,true);
  }
  const particles=new Float32Array(96*3);
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(particles,3));
  const dots=new T.Points(geo,new T.PointsMaterial({color:0xffcb90,size:.026,transparent:true,opacity:.82}));dots.frustumCulled=false;jet.add(dots);
  jet.userData.animate=t=>{
    for(let i=0;i<96;i++){const u=(i*.618034+t*.2)%1,a=i*2.39996,r=(.023+.22*u)*(.35+.65*((i*17%23)/23));
      particles.set([Math.cos(a)*r,2.38*u,Math.sin(a)*r],i*3);}
    geo.attributes.position.needsUpdate=true;
  };return jet;
}
export function stars(root){
  let seed=8234;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  for(const [count,size,opacity] of [[1600,.085,.5],[370,.14,.8],[60,.23,.85]]){
    const p=[],c=[];for(let i=0;i<count;i++){
      const a=rand()*tau,y=rand()*2-1,r=Math.sqrt(1-y*y);p.push(70*r*Math.cos(a),70*y,70*r*Math.sin(a));
      const color=new T.Color().setHSL(rand()>.28?.61:.10,.27,.57+rand()*.34);c.push(color.r,color.g,color.b);
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));
    root.add(new T.Points(g,new T.PointsMaterial({vertexColors:true,size,opacity,transparent:true,depthWrite:false})));
  }
}
