import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {galleryLight} from '../collector/gallery-light.mjs';
import {MeshoptDecoder} from '../collector/vendor/meshoptimizer/meshopt_decoder.module.js';

const $=id=>document.getElementById(id);
const names={polar_relay:'Polar relay',planet_trim:'Planetary trim receiver',comet_shepherd:'Comet shepherd head'};
const notes={
  polar_relay:'A four-metre segmented optic redirects a share of the propulsion swarm’s light to the active solar pole. Gas escapes directly from the Sun.',
  planet_trim:'Six-metre optical receivers ride on orbiting ballast. Their gravitational pull trims a planet’s path. Giant planets also use independent atmospheric thrusters.',
  comet_shepherd:'This head anchors to a surveyed nucleus. Metered native ice supplies the reaction mass for small, sustained trajectory corrections.'};
const canvas=$('model'),scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.001,1e4);
const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
const frameLight=galleryLight(renderer,scene,()=>draw());
const controls=new OrbitControls(camera,canvas);
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),assets=new Map();
const ray=new T.Raycaster(),pointer=new T.Vector2(),bounds=new T.Box3();
const highlight=new T.Mesh(undefined,new T.MeshBasicMaterial({color:0xffc779,opacity:.48,transparent:true,depthWrite:false,
  polygonOffset:true,polygonOffsetFactor:-3,side:T.DoubleSide}));
highlight.matrixAutoUpdate=false;highlight.visible=false;scene.add(highlight);
let root,objects=[],positions=[],offsets=[],selected,exploded=false,request=0;
const name=o=>o.userData.name||(o===root?names[o.userData.subsystem]:null)||o.name.replaceAll('_',' ');
const draw=()=>renderer.render(scene,camera);
controls.addEventListener('change',draw);
function inspect(o){
  const m=o.userData;$('part').textContent=name(o);$('caption').textContent=m.function;
  $('sub').textContent=m.subsystem.replaceAll('_',' ');$('mat').textContent=m.material;
  $('mass').textContent=m.mass_kg.toLocaleString('en-US',{maximumFractionDigits:2})+' kg';
  $('readiness').textContent=m.readiness;
  highlight.visible=o.isMesh===true;
  if(highlight.visible){highlight.geometry=o.geometry;highlight.matrix.copy(o.matrixWorld);highlight.matrixWorldNeedsUpdate=true;}
  draw();
}
function frame(){
  if(!root)return;
  const box=bounds.setFromObject(root,true),size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
  const extent=Math.max(size.x,size.y,size.z);
  frameLight(center,size.length()/2);
  const eye=new T.Vector3(.42,.77,1).normalize();
  const distance=extent*1.90/Math.min(camera.aspect,1);
  camera.near=extent*.0001;camera.far=extent*80;camera.position.copy(center).addScaledVector(eye,distance);
  controls.target.copy(center);controls.minDistance=extent*.06;controls.maxDistance=extent*32;
  camera.updateProjectionMatrix();controls.update();draw();
}
function resize(){
  const w=canvas.clientWidth,h=canvas.clientHeight;
  if(!w||!h)return;
  renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();draw();
}
new ResizeObserver(resize).observe($('viewport'));
async function open(key){
  const ticket=++request,active=!!names[key],file=active?'active_control':'caplan_modules';
  $('loading').hidden=false;$('loading').textContent='Opening CAD…';
  if(!assets.has(file))assets.set(file,loader.loadAsync(file+'.glb'));
  const [gltf,pose]=await Promise.all([assets.get(file),active?null:fetch('exploded_'+key+'.json').then(r=>r.json())]);
  if(ticket!==request)return;
  if(root)scene.remove(root);
  const index=active?Object.keys(names).indexOf(key):['reactor','primary','return'].indexOf(key);
  root=gltf.scenes[index].children[0].clone(true);scene.add(root);root.updateMatrixWorld(true);
  exploded=false;selected=root;
  objects=[];root.traverse(o=>{if(o.isMesh&&o.userData.id){o.castShadow=o.receiveShadow=true;objects.push(o); }});
  const lookup=new Map(pose?.parts.map(row=>[row.id,row.delta_m])||[]);
  positions=objects.map(o=>o.position.clone());
  offsets=objects.map(o=>{
    if(!active)return new T.Vector3(...(lookup.get(o.userData.id)||[0,0,0]));
    // Inspection offsets in native CAD parent axes. Fan sectors radially and
    // separate concentric hardware by axial level to reveal the mounting stack.
    const v=o.position.clone();
    v.x*=.46;v.y*=.46;v.z*=2.6;
    return v;
  });
  $('parts').replaceChildren(...[root,...objects].map((o,i)=>new Option(name(o)+' · '+o.userData.id.split('/').pop(),i)));
  for(const b of document.querySelectorAll('[data-scene]'))b.setAttribute('aria-pressed',b.dataset.scene===key);
  $('article-plates').hidden=!active;
  if(active){
    $('branch').value='';
    const [file,title]={polar_relay:['station_or_receiver','Relay'],planet_trim:['planet_control','Receiver'],comet_shepherd:['comet_shepherd','Shepherd']}[key];
    const base='../../design/engine/caplan/renders/'+file;
    $('article-photo').href=base+'_photo.png';$('article-diagram').href=base+'.png';
    $('article-photo').textContent=title+' photograph ↗';
    $('article-diagram').textContent='Labeled '+title.toLowerCase()+' diagram ↗';
  }
  $('legend').textContent=(active?'RUN D  /  ':'FUSION STUDY  /  ')+objects.length+' CAD parts';
  $('context').textContent=notes[key]||'Separate Caplan station study. The exported inspection pose preserves component identities.';
  $('explode').setAttribute('aria-pressed',false);$('loading').hidden=true;$('hover').hidden=true;
  frame();inspect(root);$('viewport').classList.add('model-ready');
}
function choose(o){selected=o;$('parts').value=o===root?0:objects.indexOf(o)+1;inspect(o);}
function hit(e){
  const b=canvas.getBoundingClientRect();pointer.set(2*(e.clientX-b.x)/b.width-1,1-2*(e.clientY-b.y)/b.height);
  ray.setFromCamera(pointer,camera);return ray.intersectObjects(objects,false)[0]?.object;
}
let down;
canvas.onpointerdown=e=>down=[e.clientX,e.clientY];
canvas.onpointerup=e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<5)choose(hit(e)||root);down=null;};
canvas.onpointermove=e=>{
  if(!root||e.buttons)return;
  const o=hit(e);$('hover').hidden=!o;
  if(o)$('hover').textContent=name(o);
  inspect(o||selected);
};
canvas.onpointerleave=()=>{if(root){$('hover').hidden=true;inspect(selected);}};
$('parts').onchange=()=>choose(objects[Number($('parts').value)-1]||root);
$('explode').onclick=()=>{
  if(!root)return;
  exploded=!exploded;objects.forEach((o,i)=>o.position.copy(positions[i]).addScaledVector(offsets[i],exploded?1:0));
  root.updateMatrixWorld(true);$('explode').setAttribute('aria-pressed',exploded);frame();inspect(selected);
};
$('reset').onclick=frame;
function load(key){open(key).catch(e=>{$('loading').hidden=false;$('loading').textContent='CAD unavailable. '+e.message;console.error(e);});}
for(const b of document.querySelectorAll('[data-scene]'))b.onclick=()=>load(b.dataset.scene);
$('branch').onchange=()=>{if($('branch').value)load($('branch').value);};
resize();load('polar_relay');
