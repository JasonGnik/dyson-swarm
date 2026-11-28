import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {galleryLight} from '../collector/gallery-light.mjs';
import {MeshoptDecoder} from '../collector/vendor/meshoptimizer/meshopt_decoder.module.js';
import {science} from './science.js';

const $=id=>document.getElementById(id), canvas=$('model'),stage=$('stage');
const source='../../design/engine/exhibit/exports/';
const views={
  cap:['cap',0,[.34,-.13,1],'Choose a ring to enter its patch'],
  ring:['ring',0,[.34,.81,1],'Choose a tile to enter its structure'],
  bay:['bay',0,[.41,.85,1],'Choose film, a vane or an edge station'],
  cell:['detail',0,[.32,.36,1],'Ten-metre cell · drag to orbit'],
  edge:['detail',1,[.55,.61,1],'Temporary tether terminal'],
  station:['detail',2,[.75,-.8,1],'Parked tool · external support required'],
  four:['ring',1,[.45,.81,1],'Four-point service · external support required'],
  pair:['ring',2,[.9,.62,.31],'Two terminals across a 100 m slot'],
  drive:['detail',4,[.41,.72,1],'Steering drive and encoder'],
  hub:['detail',5,[.57,.62,1],'Control, power and ballast']
};
const scene=new T.Scene(),camera=new T.PerspectiveCamera(30,1,.01,1500),layer=new T.Group();
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const ray=new T.Raycaster(),v2=new T.Vector2(),reduced=matchMedia('(prefers-reduced-motion: reduce)');
const highlight=new T.Mesh(undefined,new T.MeshBasicMaterial({color:0xffbb60,transparent:true,opacity:.63,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,side:T.DoubleSide}));
highlight.matrixAutoUpdate=false;highlight.visible=false;scene.add(layer,highlight);
let frameLight,renderer,controls,star,root,activeAsset,data={},view='cap',ring=1,azimuth=0,tile='',revision=0,exploded=false;
let entries=[],batches=[],poseRows=[],hovered=null,selected=null,flight=0,assetName='',lastBounds;
const status=stage.dataset;
const V=(a,b,c)=>new T.Vector3(a,b,c);
const radians=T.MathUtils.degToRad;
const clean=s=>s.replaceAll('_',' ');
function draw(){
  if(!renderer)return;
  if(lastBounds){
    const dist=camera.position.distanceTo(lastBounds.center);
    camera.near=Math.max(lastBounds.radius*1e-5,dist-lastBounds.radius*1.04);
    camera.far=Math.max(camera.near*1.1,dist+lastBounds.radius*1.1);camera.updateProjectionMatrix();
  }
  renderer.render(scene,camera);
  status.calls=renderer.info.render.calls;status.triangles=renderer.info.render.triangles;
}
function solar(){
  const group=new T.Group(),tex=document.createElement('canvas');tex.width=tex.height=256;
  const ctx=tex.getContext('2d'),g=ctx.createRadialGradient(128,128,0,128,128,128);
  for(const [t,c] of [[0,'#fff6c9'],[.16,'#ffe49a'],[.235,'#ffc06e'],[.25,'#ee983d'],[.257,'rgba(255,162,79,.65)'],[.35,'rgba(251,149,57,.20)'],[.65,'rgba(242,118,35,.043)'],[1,'rgba(245,123,60,0)']])g.addColorStop(t,c);
  ctx.fillStyle=g;ctx.fillRect(0,0,256,256);
  // Resolve the radiating disk separately from its broad, optically thin halo.
  const pixels=ctx.getImageData(0,0,256,256);
  for(let y=96;y<160;y++)for(let x=96;x<160;x++){
    const rr=((x-127.5)**2+(y-127.5)**2)/(31.8**2);
    if(rr>=1)continue;
    const mu=Math.sqrt(1-rr);
    const granule=Math.sin(x*.82+Math.cos(y*.28))*Math.sin(y*.62)+.65*Math.sin(x*.23+y*.31);
    const i=(y*256+x)*4;
    pixels.data[i]=255;pixels.data[i+1]=164+65*mu+8*granule;pixels.data[i+2]=76+78*mu+10*granule;
  }
  ctx.putImageData(pixels,0,0);
  const map=new T.CanvasTexture(tex);map.colorSpace=T.SRGBColorSpace;
  const sprite=new T.Sprite(new T.SpriteMaterial({map,transparent:true,depthWrite:false,toneMapped:false}));
  sprite.scale.setScalar(.6957*16*8);group.add(sprite);return group;
}
function nameOf(o){return o.userData.name || o.userData.definition || clean(o.name);}
function show(o){
  const m=o.userData;
  $('part').textContent=nameOf(o);$('caption').textContent=m.function;$('sub').textContent=m.subsystem;
  $('mat').textContent=m.material;
  $('masslabel').textContent=view==='cap'?(m.ring?'Fresh / sector':'Supported · fresh'):(m.mass_basis==='per instance'?'Mass / instance':'Shown mass');
  $('mass').textContent=(m.mass_kg>=1e7?m.mass_kg.toExponential(3):m.mass_kg.toLocaleString('en-US',{maximumSignificantDigits:5}))+' kg';
}
function updatePose(){
  if(!root)return;
  for(const {obj,row,bank} of poseRows){
    const m=new T.Matrix4().fromArray(row.installed_matrix);
    if(view==='bay'){
      const mu=data.optical_cases.fresh.rings.cos_colatitude[ring-1];
      const bias=.020*Math.sqrt(1-mu*mu)/Math.sin(radians(75));
      m.premultiply(new T.Matrix4().makeRotationX(radians(bias-data.lod.near.design_bias_deg)));
      if(bank?.axis_native==='X'){
        const [x,y,z]=bank.pivot_m;
        const command=data.optical_cases[$('age').value].rings.vane_deg[ring-1];
        m.multiply(new T.Matrix4().makeTranslation(x,y,z)).multiply(new T.Matrix4().makeRotationX(radians(command))).multiply(new T.Matrix4().makeTranslation(-x,-y,-z));
      }
    }
    if(exploded){const v=row.offset_m;m.elements[12]+=v[0];m.elements[13]+=v[1];m.elements[14]+=v[2];}
    obj.matrixAutoUpdate=false;obj.matrix.copy(m);obj.matrixWorldNeedsUpdate=true;
  }
  root.updateMatrixWorld(true);
  for(const b of batches){
    let idx=0;
    for(const e of b.userData.entries){
      const o=e.obj,tmp=new T.Matrix4();
      for(let k=0;k<e.count;k++){
        if(o.isInstancedMesh){o.getMatrixAt(k,tmp);tmp.premultiply(o.matrixWorld);}
        else tmp.copy(o.matrixWorld);
        b.setMatrixAt(idx++,tmp);
      }
    }
    b.instanceMatrix.needsUpdate=true;b.computeBoundingSphere();b.computeBoundingBox();
  }
  status.exploded=String(exploded);status.poseIds=poseRows.length;
  highlight.visible=false;draw();
}
function bind(){
  const groups=new Map(), scheme=view==='bay'?data.exploded_bay:view==='edge'?data.exploded_edge_joint:null;
  poseRows=[];entries=[];selected=null;clearHover();
  for(const b of batches){layer.remove(b);b.dispose();}batches=[];
  const rows=new Map((scheme?.nodes??[]).map(n=>[n.id,n]));
  root.traverse(obj=>{
    const meta=obj.userData;
    if(rows.has(meta.id))poseRows.push({obj,row:rows.get(meta.id),bank:Object.values(data.lod.near.rotating_banks).find(b=>b.node===meta.id)});
    if(!obj.isMesh || !meta.subsystem)return;
    // The exposed front face hides buried nanometre layers at the cell scale.
    if(view==='cell' && /^(Structural aluminium|Renewable aluminium)/.test(nameOf(obj)))return;
    const key=obj.geometry.uuid+obj.material.uuid;
    if(!groups.has(key))groups.set(key,[]);
    const e={obj,count:obj.isInstancedMesh?obj.count:1};
    groups.get(key).push(e);entries.push(e);
  });
  for(const group of groups.values()){
    const o=group[0].obj,b=new T.InstancedMesh(o.geometry,o.material,group.reduce((s,e)=>s+e.count,0));
    b.castShadow=b.receiveShadow=true;
    b.userData.entries=group;let start=0;
    for(const e of group){e.start=start;e.batch=b;start+=e.count;}
    batches.push(b);layer.add(b);
  }
  updatePose();
  const seen=new Set();
  $('parts').replaceChildren(new Option(nameOf(root),'-1'));
  for(const [i,e] of entries.entries()){
    const title=nameOf(e.obj);
    if(!seen.has(title)){seen.add(title);$('parts').add(new Option(title,String(i)));}
  }
  const geoms=new Set(batches.map(b=>b.geometry)), buffers=new Set();
  for(const g of geoms)for(const a of [...Object.values(g.attributes),g.index].filter(Boolean))buffers.add((a.data??a).array.buffer);
  status.bufferBytes=[...buffers].reduce((s,a)=>s+a.byteLength,0)+batches.reduce((s,b)=>s+b.instanceMatrix.array.byteLength,0);
  show(root);
}
function frame(animate=false){
  if(!root)return;
  const box=new T.Box3().setFromObject(layer);
  if(view==='cap'){box.expandByPoint(V(0,-12,0));}
  if(view==='station'){box.min.set(-.85,-.67,-.65);box.max.set(.85,.24,.65);}
  const sphere=box.getBoundingSphere(new T.Sphere()),dir=new T.Vector3(...views[view][2]).normalize();
  // Use the selected azimuth and tangent basis to orient the patch entry camera.
  if(view==='ring'){
    const basis=data.lod.mid.ring_frames[ring-1].solar_from_local_basis;
    const solarEye=V(.34,1,-.13).applyAxisAngle(V(0,0,1),-azimuth);
    const local=new T.Matrix3().set(...basis.flat()).transpose();
    solarEye.applyMatrix3(local);
    dir.set(solarEye.x,Math.max(.68,Math.abs(solarEye.z)),-solarEye.y).normalize();
  }
  const center=box.getCenter(new T.Vector3());
  camera.position.copy(center).add(dir);camera.lookAt(center);camera.updateMatrixWorld();
  const right=V(0,0,0).setFromMatrixColumn(camera.matrixWorld,0),up=V(0,0,0).setFromMatrixColumn(camera.matrixWorld,1);
  const tan=Math.tan(radians(camera.fov/2));
  let dist=0;
  // Project real instance bounding boxes for the cap. A single global AABB wastes the corners.
  const include=p=>{const v=p.clone().sub(center);dist=Math.max(dist,v.dot(dir)+1.08*Math.max(Math.abs(v.dot(up)),Math.abs(v.dot(right))/camera.aspect)/tan);};
  function corners(b,mat){for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z])include(V(x,y,z).applyMatrix4(mat));}
  if(view==='cap'){
    const matrix=new T.Matrix4();
    for(const b of batches){b.geometry.computeBoundingBox();for(let i=0;i<b.count;i+=2){b.getMatrixAt(i,matrix);corners(b.geometry.boundingBox,matrix);}}
    include(V(0,-12,0));
  }else corners(box,new T.Matrix4());
  lastBounds=view==='station'?new T.Box3().setFromObject(layer).getBoundingSphere(new T.Sphere()):sphere;
  frameLight(sphere.center,sphere.radius);
  controls.target.copy(center);controls.minDistance=sphere.radius*.005;controls.maxDistance=sphere.radius*18;
  camera.position.copy(center).addScaledVector(dir,dist);controls.update();draw();
  if(animate&&!reduced.matches){
    const start=performance.now(),id=++flight;
    function tick(t){
      if(id!==flight)return;
      const f=Math.min(1,(t-start)/390);
      camera.position.copy(center).addScaledVector(dir,dist*(1+.36*(1-f)**3));controls.update();draw();
      if(f<1)requestAnimationFrame(tick);
    }requestAnimationFrame(tick);
  }
}
function disposeAsset(gltf){
  const gs=new Set(),ms=new Set();
  for(const s of gltf?.scenes??[])s.traverse(o=>{if(o.isMesh){gs.add(o.geometry);ms.add(o.material);if(o.isInstancedMesh)o.dispose();}});
  for(const g of gs)g.dispose();for(const m of ms)m.dispose();
}
function legend(){
  if(view==='cap')return 'Oblique solar north · Sun diameter ×16 · slots enlarged';
  const place='Ring '+ring+' · '+T.MathUtils.radToDeg(azimuth).toFixed(1)+'° azimuth';
  return view==='ring'?place+' · 1,100 m pitch':view==='bay'?place+(tile?' · '+tile:'')+' · 1 km tile':
    view==='four'?'Four neighbouring corner crops · 4 lines · 3,159 kg short':
    view==='station'?'Externally supported · 100 kg tool + 10 kg feed':views[view][3]+' · local metres';
}
async function go(next,animate=true){
  if(!views[next])return;
  const id=++revision;++flight;status.ready='false';$('loading').hidden=false;$('loading').textContent='Opening '+next+'…';
  try{
    const [asset,idx]=views[next];
    let gltf=assetName===asset?activeAsset:await loader.loadAsync('engine_'+asset+'.glb');
    if(id!==revision){if(gltf!==activeAsset)disposeAsset(gltf);return;}
    if(gltf!==activeAsset)disposeAsset(activeAsset);
    activeAsset=gltf;assetName=asset;view=next;root=gltf.scenes[idx].children[0];exploded=false;
    star.visible=view==='cap';bind();$('detail').value=[...$('detail').options].some(o=>o.value===next)?next:'';
    for(const b of document.querySelectorAll('[data-view]'))b.setAttribute('aria-pressed',b.dataset.view===view);
    $('hint').textContent=views[view][3];$('legend').textContent=legend();
    $('explode').hidden=!poseRows.length;$('explode').setAttribute('aria-pressed','false');$('loading').hidden=true;
    science(data,ring);frame(animate);
    const photo=view==='cap'?'engine_over_sun':view==='bay'||view==='cell'?'bay_closeup':null;
    const labeled=photo||({edge:'edge_joint_exploded',station:'carriage',four:'carriage',pair:'edge_joint_exploded',ring:'engine_over_sun',drive:'bay_closeup',hub:'bay_closeup'}[view]);
    $('photo-link').hidden=!photo;
    if(photo)$('photo-link').href='../../design/engine/exhibit/renders/'+photo+'_photo.png';
    $('diagram-link').href='../../design/engine/exhibit/renders/'+labeled+'.png';
    $('viewport').classList.add('model-ready');status.view=view;status.ready='true';
  }catch(err){failure(err);}
}
function failure(err){$('loading').hidden=false;$('loading').innerHTML='The 3D view could not open. <a href="../../design/engine/exhibit/renders/engine_over_sun_photo.png">Open the photograph ↗</a>';console.error(err);}
function hit(ev){
  const r=canvas.getBoundingClientRect();v2.set((ev.clientX-r.left)/r.width*2-1,1-(ev.clientY-r.top)/r.height*2);
  ray.setFromCamera(v2,camera);const h=ray.intersectObjects(batches,false)[0];
  if(!h)return null;
  const e=h.object.userData.entries.find(e=>h.instanceId>=e.start&&h.instanceId<e.start+e.count);
  return {e,i:h.instanceId,point:h.point};
}
function paint(h){
  highlight.visible=!!h;
  if(h){highlight.geometry=h.e.batch.geometry;h.e.batch.getMatrixAt(h.i,highlight.matrix);highlight.matrixWorldNeedsUpdate=true;}
  draw();
}
function clearHover(){hovered=null;$('hover').hidden=true;paint(selected);}
let down=null,hoverFrame=0;
canvas.addEventListener('pointerdown',ev=>{++flight;down=[ev.clientX,ev.clientY];});
canvas.addEventListener('pointermove',ev=>{
  if(down||status.ready!=='true')return;cancelAnimationFrame(hoverFrame);
  hoverFrame=requestAnimationFrame(()=>{hovered=hit(ev);$('hover').hidden=!hovered;
    if(hovered)$('hover').textContent=nameOf(hovered.e.obj);paint(hovered??selected);});
});
canvas.addEventListener('pointerleave',()=>{cancelAnimationFrame(hoverFrame);clearHover();});
canvas.addEventListener('pointercancel',()=>{down=null;});
canvas.addEventListener('pointerup',async ev=>{
  if(!down)return;const click=Math.hypot(ev.clientX-down[0],ev.clientY-down[1])<6;down=null;
  if(!click||status.ready!=='true')return;const h=hit(ev);if(!h)return;
  selected=h;paint(h);show(h.e.obj);
  let next;
  if(view==='cap'){ring=h.e.obj.userData.ring;azimuth=(Math.atan2(-h.point.z,h.point.x)+Math.PI*2)%(Math.PI*2);tile='';next='ring';}
  if(view==='ring'){
    const nearest=n=>data.lod.mid.physical_tile_centres_x_y_m.reduce((a,b)=>Math.abs(n-a)<Math.abs(n-b)?a:b);
    tile='tile ('+nearest(h.point.x)+', '+nearest(-h.point.z)+') m';next='bay';
  }
  if(view==='bay'){
    let o=h.e.obj,ids=[];while(o){ids.push(o.userData.id??'');o=o.parent;}
    next=ids.some(s=>s.includes('service station'))?'station':ids.some(s=>s.includes('adopted sparse'))?'hub':'cell';
  }
  if(next){
    const id=++flight,rev=revision,target=controls.target.clone(),pos=camera.position.clone(),start=performance.now();
    function dive(t){
      if(rev!==revision||id!==flight)return;
      const f=reduced.matches?1:Math.min(1,(t-start)/240);
      controls.target.lerpVectors(target,h.point,.7*f);camera.position.lerpVectors(pos,h.point,.42*f*f);controls.update();draw();
      if(f<1)requestAnimationFrame(dive);else go(next);
    }requestAnimationFrame(dive);
  }
});
async function start(){
  const names=['lod','optical_cases','mission_trace','exploded_bay','exploded_edge_joint','photon_flow'];
  const records=Promise.all(names.map(async n=>{const r=await fetch(source+n+'.json');if(!r.ok)throw Error(n);return [n,await r.json()];}));
  renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  controls=new OrbitControls(camera,canvas);controls.addEventListener('change',draw);
  frameLight=galleryLight(renderer,scene,draw);
  star=solar();scene.add(star);
  new ResizeObserver(()=>{renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);camera.aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight);camera.updateProjectionMatrix();if(root)frame();}).observe(canvas);
  data=Object.fromEntries(await records);
  document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view));
  $('detail').onchange=()=>go($('detail').value);
  $('parts').onchange=()=>{const e=entries[Number($('parts').value)];selected=e?{e,i:e.start}:null;show(e?.obj??root);paint(selected);};
  $('explode').onclick=()=>{exploded=!exploded;$('explode').setAttribute('aria-pressed',exploded);updatePose();frame();};
  $('reset').onclick=()=>{++flight;frame();};
  $('age').onchange=()=>{updatePose();science(data,ring);};
  for(const key of ['clock','shade'])$(key).oninput=()=>science(data,ring);
  function overlay(open){$('flow').hidden=!open;$('push').setAttribute('aria-pressed',open);}
  $('push').onclick=()=>overlay($('flow').hidden);$('close').onclick=()=>overlay(false);
  document.addEventListener('keydown',e=>{if(e.key==='Escape')overlay(false);});
  await go('cap',false);status.readyMs=performance.now().toFixed(1);
}
start().catch(failure);
