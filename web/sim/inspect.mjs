import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from '../collector/vendor/meshoptimizer/meshopt_decoder.module.js';
import {galleryLight} from '../collector/gallery-light.mjs';
const $=id=>document.getElementById(id),V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const svgNS='http://www.w3.org/2000/svg';
const models={
 collector:['../collector/collector_v2_light.glb',0,'article',[
  ['wing-1-1','Collecting wing'],['bus','Central service bus'],['leaf1','Radiator leaf'],['pod1','Steering pod'],['vane110','Steering vane']]],
 relay:['../caplan/active_control.glb',0,'polar_relay',[['optic1','Dish sector'],['glass','Aiming lens'],['motor','Turning motor'],['leaf2','Radiator']]],
 receiver:['../caplan/active_control.glb',1,'planet_trim',[['optic1','Receiving dish'],['glass','Aiming lens'],['hub','Mount to ballast'],['leaf2','Radiator']]],
 shepherd:['../caplan/active_control.glb',2,'comet_shepherd',[['nozzle','Exhaust nozzle'],['bowl','Ice hopper'],['drum','Receiver film spool'],['pad2','Anchor foot'],['blade4','Radiator blade']]]
};
const collectorDetails=[
 ['Whole craft',...models.collector.slice(1)],
 ['Wing cassette',1,'Cassette inspection',[['film','Thin backing'],['row-00','Solar cells'],['return-4','Copper link']]],
 ['Computer tile',2,'Compute tile inspection',[['plate','Cooling plate'],['card-1-1','Computer card'],['bolt11','Captive bolt']]],
 ['Wing hinge',3,'Hinge inspection',[['pin','Hinge pin'],['shaft','Rotating axle'],['pinion','Drive gear'],['brake','Brake disc']]]
];
export const cutaway=`<svg viewBox="0 0 460 295" role="img" aria-label="Cutaway through the heated solar pole. Incoming light heats the surface. Gas escapes upward."><defs>
 <linearGradient id="layer" x2=".3" y2="1"><stop stop-color="#ffd26a"/><stop offset=".33" stop-color="#f68d36"/><stop offset="1" stop-color="#ad4837"/></linearGradient>
 <linearGradient id="jetFill" x2="0" y2="1"><stop stop-color="#ba96fb" stop-opacity=".1"/><stop offset=".7" stop-color="#ffbc81" stop-opacity=".85"/><stop offset="1" stop-color="#fff3b5"/></linearGradient>
 </defs><path d="M-12 268 Q219 90 476 260V320H-12Z" fill="url(#layer)" stroke="#ffd887" stroke-width="2"/>
 <path d="M-5 286 Q219 126 473 280M-5 309 Q219 145 473 302" fill="none" stroke="#f4b059" stroke-width="2"/>
 <path d="M215 187 Q206 93 188 18 Q218 38 232 12 Q240 41 260 13 Q250 90 233 187Z" fill="url(#jetFill)"/>
 <path d="M219 178Q216 112 206 57M228 178Q232 101 243 43" fill="none" stroke="#ffd4a5" stroke-dasharray="8 6" stroke-width="2"/>
 <path d="M28 72L224 182L429 66" stroke="#67d9e6" stroke-width="3" fill="none"/><path d="M91 104l14 12-18-6m281-11-16 7 11-13" fill="#c9ffff"/>
 <ellipse cx="224" cy="180" rx="22" ry="5" fill="#fff4bd"/><g fill="#f4f1e8" font-size="13" font-family="Plex,monospace">
 <text x="21" y="55">Incoming light</text><text x="276" y="43">Escaping gas</text><text x="296" y="175">Heated patch</text><text x="115" y="264" fill="#33202a">Solar atmosphere</text></g>
 <g fill="none" stroke="#c1bacb"><path d="M271 40h-16l-15 30"/><path d="M290 170h-20l-36 10"/></g></svg>`;
export class Inspector{
 constructor(){
  this.canvas=$('cadCanvas');this.box=$('modelViewport');this.scene=new T.Scene();
  this.cam=new T.PerspectiveCamera(33,1,.001,1000);
  this.renderer=new T.WebGLRenderer({canvas:this.canvas,antialias:true,alpha:true});
  this.renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));this.frameLight=galleryLight(this.renderer,this.scene,()=>this.draw());
  this.controls=new OrbitControls(this.cam,this.canvas);this.controls.addEventListener('change',()=>this.draw());
  this.loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);this.cache=new Map();this.globes=new Map();this.anchors=[];this.ticket=0;
  new ResizeObserver(()=>{if(this.box.clientWidth&&this.root){this.resize();this.draw();}}).observe(this.box);
  $('fitModel').onclick=()=>this.frame();
 }
 resize(){const w=this.box.clientWidth,h=this.box.clientHeight;if(!w||!h)return;
  this.renderer.setSize(w,h,false);this.cam.aspect=w/h;this.cam.updateProjectionMatrix();}
 async globe(id){
  if(this.globes.has(id))return this.globes.get(id);
  const sun=id==='sun',tex=new T.TextureLoader(),map=await tex.loadAsync('assets/'+(sun?'solar-surface':id.toLowerCase())+'.jpg');
  map.colorSpace=T.SRGBColorSpace;
  const g=new T.Group();const material=sun?new T.MeshBasicMaterial({map,toneMapped:false}):new T.MeshStandardMaterial({map,roughness:.92});
  g.add(new T.Mesh(new T.SphereGeometry(1,80,48),material));
  const add=(name,v)=>{const node=new T.Object3D();node.name=name;node.position.copy(v);g.add(node);};
  add('North pole',V(0,1,0));add(sun?'Visible surface':id==='Earth'?'Surface':['Jupiter','Saturn','Neptune','Uranus','Venus'].includes(id)?'Cloud tops':'Rocky surface',V(.44,-.2,.875));
  add('Equator',V(-.57,0,.82));
  if(id==='Earth'){const clouds=await tex.loadAsync('assets/earth_clouds.jpg');const shell=new T.Mesh(new T.SphereGeometry(1.008,64,32),new T.MeshStandardMaterial({alphaMap:clouds,transparent:true,opacity:.54,depthWrite:false}));g.add(shell);add('Cloud layer',V(.30,.7,.665));}
  if(id==='Saturn'){const ring=new T.Mesh(new T.RingGeometry(1.25,1.95,100),new T.MeshStandardMaterial({color:0xbba991,side:T.DoubleSide,roughness:1}));ring.rotation.x=Math.PI/2;g.add(ring);add('Rings',V(1.48,0,.28));}
  if(sun)add('South pole',V(0,-1,0));
  this.globes.set(id,g);return g;
 }
 clear(){this.ticket++;if(this.root)this.scene.remove(this.root);this.root=null;this.bounds=null;this.anchors=[];
  $('leaders').replaceChildren();$('hotspots').replaceChildren();this.box.dataset.loaded='';this.box.dataset.nodes='';}
 async show(id,detail=0){
  this.clear();const ticket=this.ticket;this.id=id;
  $('collectorViews').hidden=id!=='collector';
  if(id==='collector')$('collectorViews').replaceChildren(...collectorDetails.map(([name],i)=>{
    const b=document.createElement('button');b.textContent=name;b.setAttribute('aria-pressed',detail===i);b.onclick=()=>this.show(id,i);return b;}));
  $('cutaway').hidden=id!=='pole';this.canvas.hidden=id==='pole';$('fitModel').hidden=id==='pole';
  $('modelHint').textContent=id==='pole'?'Cross-section through the north pole':'Drag to rotate · Scroll or pinch to zoom';
  $('modelStatus').textContent='';
  if(id==='pole'){$('cutaway').innerHTML=cutaway;this.box.dataset.loaded='cutaway';return;}
  $('modelStatus').textContent='Opening model…';this.resize();
  try{
   let root,anchors;
   if(models[id]){
    const [url]=models[id], [,index,group,pins]=id==='collector'?collectorDetails[detail]:models[id];
    if(!this.cache.has(url))this.cache.set(url,this.loader.loadAsync(url).catch(error=>{this.cache.delete(url);throw error;}));
    const file=await this.cache.get(url);if(ticket!==this.ticket)return;
    root=file.scenes[index];root.updateMatrixWorld(true);
    const indexById=new Map();root.traverse(o=>{if(o.userData.id)indexById.set(o.userData.id,o);if(o.isMesh)o.receiveShadow=o.castShadow=true;});
    anchors=pins.map(([key,label])=>{
      const node=indexById.get(group+'/'+key);if(!node)throw Error('Missing CAD node '+group+'/'+key);
      return [node,label,new T.Box3().setFromObject(node,true).getCenter(V())];
    });
   }else{
    root=await this.globe(id);if(ticket!==this.ticket)return;
    anchors=root.children.filter(o=>o.name).map(o=>[o,o.name,o.position.clone()]);
   }
   this.root=root;this.scene.add(root);this.anchors=anchors.map(([node,label,at])=>{
    const el=document.createElement('button');el.className='hotspot';el.textContent=label;el.dataset.node=node.userData.id||node.name;
    el.title='Look closer at '+label.toLowerCase();
    el.onclick=()=>this.focusPart(node,at);
    const path=document.createElementNS(svgNS,'path'),dot=document.createElementNS(svgNS,'circle');
    path.setAttribute('fill','none');path.setAttribute('stroke','#94acb9');dot.setAttribute('fill','#c3f6e9');dot.setAttribute('r','2');
    $('hotspots').append(el);$('leaders').append(path,dot);return {el,path,dot,at};
   });
   this.frame();this.box.dataset.loaded=models[id]?'cad':'globe';this.box.dataset.nodes=String(anchors.length);$('modelStatus').textContent='';
  }catch(error){if(ticket!==this.ticket)return;$('modelStatus').textContent='Model unavailable. Close and reopen to retry.';throw error;}
 }
 focusPart(node,at){
  const direction=this.cam.position.clone().sub(this.controls.target).normalize();
  const span=node.isMesh||node.children.length?new T.Box3().setFromObject(node,true).getSize(V()).length():0;
  const distance=Math.max(this.bounds.radius*.065,Math.min(this.bounds.radius*1.4,span*1.65));
  this.controls.minDistance=Math.min(this.controls.minDistance,distance*.2);
  this.cam.position.copy(at).addScaledVector(direction,distance);this.controls.target.copy(at);this.controls.update();
  $('modelHint').textContent='Close-up · Drag to rotate';this.draw();
 }
 frame(){
  if(!this.root)return;this.resize();$('modelHint').textContent='Drag to rotate · Select a label to look closer';
  const bounds=new T.Box3().setFromObject(this.root,true),center=bounds.getCenter(V()),size=bounds.getSize(V());
  this.bounds=bounds.getBoundingSphere(new T.Sphere());
  const dir=this.id==='collector'?V(.5,1.65,1.1):this.id==='receiver'?V(.60,-.52,1):this.id==='shepherd'?V(.50,.45,1):models[this.id]?V(.43,.86,1):V(.35,.27,1);
  this.cam.position.copy(center).add(dir.normalize());this.cam.lookAt(center);this.cam.updateMatrixWorld();
  const right=V().setFromMatrixColumn(this.cam.matrixWorld,0),up=V().setFromMatrixColumn(this.cam.matrixWorld,1);
  const tangent=Math.tan(this.cam.fov*Math.PI/360);
  let distance=0;
  // Fit the visible meshes in both axes. Include margin for the label rails.
  this.root.traverse(o=>{if(!o.isMesh)return;const b=new T.Box3().setFromObject(o,true);
    for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z]){
     const q=V(x,y,z).sub(center);distance=Math.max(distance,q.dot(dir)+Math.max(Math.abs(q.dot(right))/this.cam.aspect,Math.abs(q.dot(up)))*1.12/tangent);}
  });
  if(!models[this.id]&&this.id!=='Saturn')distance=3.9;
  this.controls.target.copy(center);this.controls.minDistance=size.length()*.022;this.controls.maxDistance=distance*5;
  this.cam.position.copy(center).addScaledVector(dir,distance);this.cam.near=size.length()*.0001;this.cam.far=distance*12;
  this.frameLight(center,size.length()/2);this.cam.updateProjectionMatrix();this.controls.update();this.draw();
 }
 draw(){
  if(!this.root||!$('inspect').open)return;
  if(this.bounds){
   const distance=this.bounds.center.clone().sub(this.cam.position).dot(this.cam.getWorldDirection(V())),r=this.bounds.radius*1.04;
   this.cam.near=Math.max(r*.000015,distance-r);this.cam.far=Math.max(this.cam.near*1.1,distance+r);
   this.cam.updateProjectionMatrix();
  }
  this.renderer.render(this.scene,this.cam);
  this.box.dataset.triangles=this.renderer.info.render.triangles;this.box.dataset.hdr=String(!!this.scene.environment);
  const w=this.box.clientWidth,h=this.box.clientHeight,pins=[];
  this.anchors.forEach(({el,path,dot,at},i)=>{
   const q=at.clone().project(this.cam),x=(q.x+1)*w/2,y=(1-q.y)*h/2;
   const visible=q.z>=-1&&q.z<=1&&x>=0&&x<=w&&y>=0&&y<=h;
   el.hidden=!visible;path.style.display=dot.style.display=visible?'':'none';if(!visible)return;
   pins.push({el,path,dot,x,y});
  });
  pins.sort((a,b)=>a.x-b.x);const half=Math.ceil(pins.length/2);
  [pins.slice(0,half),pins.slice(half)].forEach((group,side)=>group.sort((a,b)=>a.y-b.y).forEach(({el,path,dot,x,y},i)=>{
   const left=side?w-el.offsetWidth-8:8;
   const top=group.length===1?h*.46:14+(h-49)*i/(group.length-1);
   el.style.transform='translate('+left+'px,'+top+'px)';const end=side?left:left+el.offsetWidth,yy=top+el.offsetHeight/2;
   path.setAttribute('d','M'+x+' '+y+' L'+(end+(side?-8:8))+' '+yy+' H'+end);
   dot.setAttribute('cx',x);dot.setAttribute('cy',y);
  }));
 }
}
