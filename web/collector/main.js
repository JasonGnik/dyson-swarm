import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import {galleryLight} from './gallery-light.mjs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/meshoptimizer/meshopt_decoder.module.js';

const $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
const stage = $('stage');
const camera = new THREE.PerspectiveCamera(30, 1, .01, 500);
const scene = new THREE.Scene();
const layer = new THREE.Group();
scene.add(layer);
const ray = new THREE.Raycaster();
const pointer = new THREE.Vector2();
const directions = [[.48,1.70,1.15],[.42,1.12,.76],[.62,.76,1.27],[.72,.82,1.6]];
const descriptions = [
  'Four collecting wings send electricity through a protected cable to a computer on the two radiator leaves.',
  'Each cassette carries rows of silicon cells under thin glass covers. Copper bridges join the cells into strings.',
  'Each windowed card carries four packages. Copper landings conduct their heat into the white radiator tile.',
  'The shoulder pin lets the wing deploy. A separate hollow journal turns the wing toward the Sun.'
];
let frameLight, renderer, controls, gltf, poses, guides;
const sphere = new THREE.Sphere();
let view = 0, exploded = false, filter = '', selected, hovered;
let entries = [], batches = [], targets = new Map();
const highlight = new THREE.Mesh(undefined, new THREE.MeshBasicMaterial({
  color:0xffb963, opacity:.41, transparent:true, depthWrite:false,
  polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2, side:THREE.DoubleSide
}));
highlight.visible = false;
highlight.matrixAutoUpdate = false;
scene.add(highlight);

function render() {
  if (sphere.radius>0) {
    // Keep depth precision at the 0.17 mm cell-to-carrier spacing in the wide view.
    const distance=camera.position.distanceTo(sphere.center);
    camera.near=Math.max(sphere.radius*.00001,distance-1.04*sphere.radius);
    camera.far=Math.max(camera.near*1.1,distance+1.04*sphere.radius);
    camera.updateProjectionMatrix();
  }
  renderer.render(scene,camera);
  stage.dataset.drawCalls = renderer.info.render.calls;
  // Report installed geometry independently of the optional shadow-map pass.
  stage.dataset.triangles = batches.reduce((sum,b)=>sum+(b.visible?b.geometry.index.count/3:0),0);
}
function resize() {
  renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
  camera.aspect = canvas.clientWidth / Math.max(1,canvas.clientHeight);
  camera.updateProjectionMatrix();
  render();
}
function frame() {
  const bounds = new THREE.Box3().setFromObject(layer);
  if (bounds.isEmpty()) return;
  bounds.getBoundingSphere(sphere);
  frameLight(sphere.center,sphere.radius);
  const centre = bounds.getCenter(new THREE.Vector3());
  const direction = new THREE.Vector3(...directions[view]).normalize();
  camera.position.copy(centre).add(direction);
  camera.lookAt(centre);
  camera.updateMatrixWorld();
  const right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld,0);
  const up = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld,1);
  // Fit actual occurrences so the empty corners of a spacecraft's box do not set its scale.
  let distance = 0;
  const corner = new THREE.Vector3();
  const tangent = Math.tan(THREE.MathUtils.degToRad(camera.fov/2));
  for (const batch of batches) {
    if (!batch.visible) continue;
    const p = batch.geometry.attributes.position;
    for (let i=0; i<p.count; i++) {
      corner.fromBufferAttribute(p,i).add(batch.position).sub(centre);
      const projected = Math.max(Math.abs(corner.dot(up)),Math.abs(corner.dot(right))/camera.aspect);
      distance = Math.max(distance, corner.dot(direction) + 1.14 * projected/tangent);
    }
  }
  controls.target.copy(centre);
  camera.position.copy(centre).addScaledVector(direction,distance);
  controls.minDistance = distance*.006;
  controls.maxDistance = distance*6;
  camera.near = distance*.00035;
  camera.far = distance*12;
  camera.updateProjectionMatrix();
  controls.update();
  render();
}

function bindOccurrences() {
  const root = gltf.scenes[view].children[0];
  root.updateMatrixWorld(true);
  const sceneName = gltf.parser.json.scenes[view].name;
  const motion = new Map(poses.poses.filter(p=>p.scene===sceneName)
    .flatMap(p=>p.offsets.map(o=>[o.id,o.delta_parent_m])));
  const resolved = new Set();
  entries=[]; targets=new Map();
  function visit(object, owner, carried) {
    const meta = object.userData;
    if (meta.id) {
      owner=meta;
      if (motion.has(meta.id)) {
        resolved.add(meta.id);
        // Only the parent's linear transform acts on a displacement.
        const d = new THREE.Vector3(...motion.get(meta.id));
        d.applyMatrix3(new THREE.Matrix3().setFromMatrix4(object.parent.matrixWorld));
        carried = carried.clone().add(d);
      }
    }
    if (object.isMesh) {
      const entry={object, owner, delta:carried};
      entries.push(entry);
      // Baked cell/card faces pick their procured parent assembly.
      if (!targets.has(owner.id) || !meta.id) targets.set(owner.id, entry);
    }
    for (const child of object.children) visit(child, owner, carried);
  }
  visit(root, root.userData, new THREE.Vector3());
  if (resolved.size!==motion.size) throw new Error('Service pose contains an unknown part');
  $('explode').disabled = motion.size===0;
  stage.dataset.poseIds = resolved.size;
  return root.userData;
}

// Merge triangles by material, subsystem and common service displacement. The sorted
// triangle intervals preserve each occurrence for hit testing at either end of travel.
function batchParts() {
  for (const b of batches) b.geometry.dispose();
  layer.clear();
  batches=[];
  const groups=new Map();
  for (const e of entries) {
    const k=[e.object.material.uuid,e.owner.subsystem,...e.delta.toArray()].join('|');
    if (!groups.has(k)) groups.set(k,[]);
    groups.get(k).push(e);
  }
  let bufferBytes=0;
  const vec=new THREE.Vector3(), normalMatrix=new THREE.Matrix3();
  for (const group of groups.values()) {
    const first=group[0];
    let vertices=0, indices=0;
    for (const {object} of group) {
      vertices+=object.geometry.attributes.position.count;
      indices+=object.geometry.index.count;
    }
    const pos=new Float32Array(vertices*3), nor=new Float32Array(vertices*3);
    const tex=first.object.material.map ? new Float32Array(vertices*2) : null;
    const ids= vertices>65535 ? new Uint32Array(indices) : new Uint16Array(indices);
    let base=0, offset=0;
    const ranges=[];
    for (const entry of group) {
      const {geometry, matrixWorld}=entry.object;
      const {position,normal,uv}=geometry.attributes;
      normalMatrix.getNormalMatrix(matrixWorld);
      for (let j=0; j<position.count; j++) {
        vec.fromBufferAttribute(position,j).applyMatrix4(matrixWorld).toArray(pos,(base+j)*3);
        vec.fromBufferAttribute(normal,j).applyNormalMatrix(normalMatrix).toArray(nor,(base+j)*3);
        if (tex && uv) {tex[(base+j)*2]=uv.getX(j);tex[(base+j)*2+1]=uv.getY(j);}
      }
      for (let j=0; j<geometry.index.count; j++) ids[offset++]=base+geometry.index.getX(j);
      ranges.push({end:offset/3,entry});
      base+=position.count;
    }
    const geom=new THREE.BufferGeometry();
    geom.setAttribute('position',new THREE.BufferAttribute(pos,3));
    geom.setAttribute('normal',new THREE.BufferAttribute(nor,3));
    if (tex) geom.setAttribute('uv',new THREE.BufferAttribute(tex,2));
    geom.setIndex(new THREE.BufferAttribute(ids,1));
    geom.computeBoundingBox();geom.computeBoundingSphere();
    bufferBytes+=pos.byteLength+nor.byteLength+ids.byteLength+(tex?.byteLength||0);
    const mesh=new THREE.Mesh(geom,first.object.material);
    mesh.castShadow=mesh.receiveShadow=true;
    mesh.userData={ranges,delta:first.delta,subsystem:first.owner.subsystem};
    batches.push(mesh);layer.add(mesh);
  }
  stage.dataset.geometryBytes=bufferBytes;
}
function updateHighlight() {
  const e=hovered || selected;
  highlight.visible=Boolean(e);
  if (e) {
    highlight.geometry=e.object.geometry;
    highlight.matrix.copy(e.object.matrixWorld);
    if (exploded) {
      const a=highlight.matrix.elements;
      a[12]+=e.delta.x;a[13]+=e.delta.y;a[14]+=e.delta.z;
    }
    highlight.matrixWorldNeedsUpdate=true;
  }
  render();
}
function updatePose() {
  for (const b of batches) b.position.copy(b.userData.delta).multiplyScalar(Number(exploded));
  layer.updateMatrixWorld(true);
  $('explode').setAttribute('aria-pressed',exploded);
  updateHighlight();
}
function showPart(meta, entry=null) {
  selected=entry;
  const isRoot = meta===gltf.scenes[view].children[0].userData;
  $('part').textContent=isRoot ? ['Collector assembly','Blanket cassette','Compute tile','Wing root joint'][view] : meta.definition;
  $('caption').textContent=isRoot ? descriptions[view] : (guides.subsystems[meta.subsystem]?.[0] || meta.definition)+'.';
  $('sub').textContent=meta.subsystem;
  $('mat').textContent=meta.material;
  const grams=meta.mass_kg*1000;
  $('mass').textContent=meta.mass_kg>=1 ? new Intl.NumberFormat('en',{maximumFractionDigits:3}).format(meta.mass_kg)+' kg'
    : grams>=.01 ? +grams.toPrecision(4)+' g' : +(grams*1000).toPrecision(4)+' mg';
  stage.dataset.selectedId=meta.id;
  $('parts').value=$('parts').querySelector('option[value="'+CSS.escape(meta.id)+'"]') ? meta.id : '';
  updateHighlight();
}
function chooseFilter(next) {
  renderer.shadowMap.needsUpdate=true;
  filter=next;selected=null;hovered=null;$('hover').hidden=true;
  const root=gltf.scenes[view].children[0].userData;
  for (const b of batches) b.visible=!next || b.userData.subsystem===next;
  for (const b of $('filters').children) b.setAttribute('aria-pressed',b.dataset.sub===next);
  const picker=$('parts');picker.replaceChildren(new Option('Choose a part…',''));
  // One representative per repeated definition keeps the keyboard list navigable.
  // A pointer pick still reports the precise occurrence, including repeated coupons.
  const definitions=new Set();
  const reps=[...targets.values()].filter(e=>!next || e.owner.subsystem===next)
    .sort((a,b)=>a.owner.definition.localeCompare(b.owner.definition));
  for (const {owner} of reps) {
    if (definitions.has(owner.definition)) continue;
    definitions.add(owner.definition);picker.add(new Option(owner.definition,owner.id));
  }
  showPart(root);
}
function changeView(index) {
  view=index;exploded=false;hovered=null;selected=null;
  const meta=bindOccurrences();
  batchParts();
  $('filters').replaceChildren();
  for (const name of ['',...new Set(entries.map(e=>e.owner.subsystem).sort())]) {
    const button=document.createElement('button');
    button.textContent=name || 'All subsystems';button.dataset.sub=name;
    button.onclick=()=>chooseFilter(name);$('filters').append(button);
  }
  updatePose();chooseFilter('');frame();
  for (const b of $('views').children) b.setAttribute('aria-pressed',Number(b.dataset.scene)===index);
  stage.dataset.scene=String(view);
  stage.dataset.rootId=meta.id;
  const photo=['overview',null,'compute_cutaway','exploded_hinge'][index];
  const labeled=photo||'detail_pv';
  $('photo-link').hidden=!photo;
  if(photo)$('photo-link').href='../../design/swarm/satellite/v2/renders/'+photo+'_photo.png';
  $('diagram-link').href='../../design/swarm/satellite/v2/renders/'+labeled+'.png';
}
function pick(event) {
  const rect=canvas.getBoundingClientRect();
  pointer.set((event.clientX-rect.left)/rect.width*2-1,1-(event.clientY-rect.top)/rect.height*2);
  ray.setFromCamera(pointer,camera);
  const hit=ray.intersectObjects(batches.filter(b=>b.visible),false)[0];
  if (!hit) return null;
  return hit.object.userData.ranges.find(r=>hit.faceIndex<r.end)?.entry;
}
let down, hoverFrame;
canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];});
canvas.addEventListener('pointerup',e=>{
  if (gltf && down && Math.hypot(e.clientX-down[0],e.clientY-down[1])<5) {
    const entry=pick(e);
    if (entry) showPart(entry.owner,entry);
  }
  down=null;
});
function clearHover() {cancelAnimationFrame(hoverFrame);hovered=null;$('hover').hidden=true;if (gltf) updateHighlight();}
canvas.addEventListener('pointerleave',clearHover);
canvas.addEventListener('pointercancel',()=>{down=null;clearHover();});
canvas.addEventListener('pointermove',e=>{
  if (!gltf || down || e.pointerType==='touch') return;
  cancelAnimationFrame(hoverFrame);
  hoverFrame=requestAnimationFrame(()=>{
    hovered=pick(e);$('hover').hidden=!hovered;
    if (hovered) $('hover').textContent=hovered.owner.definition;
    canvas.style.cursor=hovered?'pointer':'grab';updateHighlight();
  });
});
async function asset(url) {
  const response=await fetch(url);
  if (!response.ok) throw new Error('Could not open '+url);
  return response;
}
async function modelBytes() {
  if (!('DecompressionStream' in window)) return (await asset('./collector_v2_light.glb')).arrayBuffer();
  const bytes=await (await asset('./collector_v2_light.glb.gz')).arrayBuffer();
  if (new Uint8Array(bytes)[0]!==0x1f) return bytes; // Some hosts decode gzip at HTTP level.
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
async function open() {
  renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'low-power'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  frameLight=galleryLight(renderer,scene,render);
  controls=new OrbitControls(camera,canvas);controls.addEventListener('change',render);
  const dataPath='../../design/swarm/satellite/v2/out/';
  const [bytes,transforms,paths]=await Promise.all([modelBytes(),asset(dataPath+'exploded_transforms.json').then(r=>r.json()),asset(dataPath+'inspection_paths.json').then(r=>r.json())]);
  const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  gltf=await loader.parseAsync(bytes,'./');poses=transforms;guides=paths;
  if (poses.step_sha256!==gltf.parser.json.asset.extras.STEP_SHA256 || guides.step_sha256!==poses.step_sha256) throw new Error('Collector and inspection drawings have different revisions');
  for (const obj of gltf.scenes) obj.traverse(m=>{
    if (m.isMesh && m.material.map) {
      m.material.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
      // Only pitch-baked faces receive a depth bias. Their physical carrier can sit
      // 0.17 mm below them in the deployed scene, below some WebGL depth buffers.
      m.material.polygonOffset=true;
      m.material.polygonOffsetFactor=-1;
      m.material.polygonOffsetUnits=-12;
    }
  });
  resize();changeView(0);
  new ResizeObserver(resize).observe($('viewport'));
  $('viewport').classList.add('model-ready');$('loading').hidden=true;stage.dataset.ready='true';performance.mark('collector-ready');
  $('views').onclick=e=>{if(e.target.matches('button'))changeView(Number(e.target.dataset.scene));};
  $('explode').onclick=()=>{exploded=!exploded;updatePose();frame();};
  $('reset').onclick=frame;
  $('parts').onchange=e=>{
    const entry=targets.get(e.target.value);
    showPart(entry?.owner || gltf.scenes[view].children[0].userData,entry);
  };
}
open().catch(error=>{
  stage.dataset.ready='error';$('loading').textContent='The 3D view could not open. The illustrated plate is available below.';
  console.error(error);
});
