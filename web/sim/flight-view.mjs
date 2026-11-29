import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {V,tau,line,makeSun,makeCraft,makeJet,stars,glow} from './atlas-art.mjs';
const R=1.23, up=V(0,1,0);
const palette=[0xacaaba,0xf2c287,0x74bada,0xe48d70,0xe3b591,0xe7c698,0x9edede,0x7498e6];
export const names={sun:'Sun',collector:'Sunlight collector',relay:'Polar relay',pole:'Heated pole',receiver:'Planet helper',shepherd:'Comet shepherd'};
const shots=[
  [[-2.70,1.40,4.28],[-1.12,-.02,.35]],[[.3,2.4,5.8],[-.45,.66,.12]],
  [[2.1,2.2,5.3],[0,1.79,0]],[[.45,1.05,8.25],[0,.16,0]],
  [[4.4,8,10.8],[0,0,0]],[[-.8,1.4,3.7],[0,0,0]],[[3.9,4.7,10.1],[0,.06,0]]
];
const clamp=T.MathUtils.clamp;
const nudged=x=>V(x,.12*x+.28*Math.max(0,x)**2,0);
function drawLine(obj,a,b){const pos=obj.geometry.attributes.position;pos.setXYZ(0,a.x,a.y,a.z);pos.setXYZ(1,b.x,b.y,b.z);pos.needsUpdate=true;obj.frustumCulled=false;}
function orbitPoint(a,r,tilt,node){
  return V(r*Math.cos(a),0,r*Math.sin(a)).applyAxisAngle(V(1,0,0),tilt).applyAxisAngle(up,node);
}
export class FlightView{
  constructor(canvas,p,select){
    this.canvas=canvas;this.p=p;
    const [ax,ay,az]=p.active.first_leg_sun_direction;
    this.north=new T.Quaternion().setFromUnitVectors(V(-ax,-az,ay).normalize(),up);this.select=select;this.scene=new T.Scene();
    this.renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'low-power'});
    this.renderer.setClearColor(0,0);
    this.cam=new T.PerspectiveCamera(36,1,.035,190);this.controls=new OrbitControls(this.cam,canvas);
    Object.assign(this.controls,{enablePan:false,minDistance:1.7,maxDistance:33,rotateSpeed:.56,zoomSpeed:.8});
    this.controls.addEventListener('start',()=>{this.transition=null;});
    this.scene.add(new T.HemisphereLight(0xfff8e4,0x53648c,1.75));const key=new T.DirectionalLight(0xffeed6,2.3);key.position.set(-3,5,4);this.scene.add(key);
    this.root=new T.Group();this.scene.add(this.root);stars(this.scene);
    this.objects=new Map();this.pickables=[];this.tags=new Map();this.highlights=[];this.focus=[];this.step=6;
    this.sun=makeSun(this.root,R);this.register('sun',this.sun,R);
    this.collector=this.craft('collector',[-1.83,-.25,.87],.86);
    this.relay=this.craft('relay',[-1.66,1.05,-.17],.52);
    this.craft('relay',[1.62,.91,-.17],.46,false);
    this.patch=new T.Mesh(new T.SphereGeometry(.135,24,12),new T.MeshBasicMaterial({color:0xffedac}));this.patch.scale.y=.32;this.patch.position.y=R;this.root.add(this.patch);this.register('pole',this.patch,.15);
    this.jet=makeJet(this.root,V(0,R,0));this.jet.traverse(o=>{if(o.isMesh){o.userData.pick='pole';this.pickables.push(o);}});
    this.makeSwarm();this.planets=this.makePlanets();
    this.comet=new T.Group();this.root.add(this.comet);this.comet.position.set(-5.55,.53,-1.6);
    const rock=new T.Mesh(new T.IcosahedronGeometry(.51,2),new T.MeshLambertMaterial({color:0xffffff,vertexColors:true,flatShading:true}));
    const v=rock.geometry.attributes.position;for(let i=0;i<v.count;i++){const x=v.getX(i),y=v.getY(i),z=v.getZ(i),f=1+.11*Math.sin(9*x+5*y)*Math.cos(11*z);v.setXYZ(i,x*f*1.44,y*f*.78,z*f);}rock.geometry.computeVertexNormals();
    const rockColors=[];for(let i=0;i<v.count;i+=3){const x=v.getX(i),y=v.getY(i),z=v.getZ(i);
      const shade=.23+.14*Math.cos(x*9+y*7)*Math.sin(z*11)+.075*Math.sin(y*21-z*13);
      for(let j=0;j<3;j++)rockColors.push(shade*.80,shade*.77,shade*.86);}
    rock.geometry.setAttribute('color',new T.Float32BufferAttribute(rockColors,3));
    rock.rotation.z=.18;this.comet.add(rock);
    const lobe=rock.clone();lobe.position.set(-.45,.19,-.06);lobe.scale.set(.64,.72,.72);lobe.rotation.set(.2,.5,-.44);
    lobe.userData.pick='shepherd';this.comet.add(lobe);this.pickables.push(lobe);rock.userData.pick='shepherd';this.pickables.push(rock);
    this.shepherd=makeCraft('shepherd');this.shepherd.scale.setScalar(.68);this.comet.add(this.shepherd);this.shepherd.position.set(.20,.31,.17);this.register('shepherd',this.shepherd,.29);
    this.cometOrigin=this.comet.position.clone();this.cometPaths=new T.Group();this.root.add(this.cometPaths);this.cometPaths.position.copy(this.cometOrigin);
    line(this.cometPaths,[V(-2,-.2,0),V(0,0,0),V(2.0,.24,0)],0xdf886e,.75,true);
    line(this.cometPaths,Array.from({length:60},(_,i)=>{return nudged(i/16-1.7);}),0xb7f292,.94);
    this.cometPaths.add(new T.ArrowHelper(nudged(1.82).sub(nudged(1.6)).normalize(),nudged(1.6),.26,0xb7f292,.15,.10));
    this.recoil=new T.Group();this.root.add(this.recoil);this.recoil.add(new T.ArrowHelper(V(0,-1,0),V(0,-R,0),1.52,0xc5f887,.28,.17));
    this.ruler=line(this.scene,[V(.53,-5,0),V(.53,-.95,0)],0xd8dea2,.69,true);
    this.gravityArrow=new T.ArrowHelper(V(1,0,0),V(),1,0x87d3d9,.18,.07);this.root.add(this.gravityArrow);
    this.paths=[];this.makeLink('sun','collector');this.makeLink('collector','relay');this.makeLink('relay','pole');
    for(const {name} of p.planets)this.makeLink('receiver',name);
    this.makeLink('relay','receiver');this.makeLink('collector','shepherd');
    this.ring=new T.Mesh(new T.RingGeometry(1,1.045,64),new T.MeshBasicMaterial({color:0x83f9e6,transparent:true,opacity:.9,side:T.DoubleSide,depthTest:false}));this.ring.renderOrder=3;this.scene.add(this.ring);this.ring.visible=false;
    this.trace=Array.from({length:6},()=>{const g=new T.Group();const b=glow(g,0xa4fbea,1);b.material.opacity=.43;this.scene.add(g);return g;});
    this.ray=new T.Raycaster();this.ray.params.Points.threshold=.03;
    this.resize=()=>{const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
      // Keep the large flight backdrop within a single-pass pixel budget. HUD text and CAD retain their own resolution.
      this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.15,Math.sqrt(1350000/(w*h))));
      this.renderer.setSize(w,h,false);this.cam.aspect=w/h;this.shift();};
    new ResizeObserver(this.resize).observe(canvas);this.resize();this.setShot(6,true);
    this.bindPicking();
  }
  register(id,obj,radius,primary=true){
    obj.traverse(o=>{if(o.isMesh){o.userData.pick=id;o.userData.pickRoot=obj;this.pickables.push(o);}});
    if(primary)this.objects.set(id,{obj,radius});
  }
  craft(id,at,size,primary=true){const g=makeCraft(id);g.position.set(...at);g.scale.setScalar(size);this.root.add(g);this.register(id,g,size*.6,primary);return g;}
  makeSwarm(){
    const placements=[];this.lanes=[];
    for(let i=0;i<9;i++){
      const rad=1.70+.072*i,tilt=[-.24,.24,-.72,.64,.16,.82,-.44,.33,-.53][i],node=i*.85;
      const pts=Array.from({length:145},(_,j)=>orbitPoint(tau*j/144,rad,tilt,node));
      line(this.root,pts,i%2?0xc5a186:0x8fadc1,i%2?.44:.34);
      for(let j=0;j<26;j++)placements.push({a:tau*(j/26+i*.017),rad,tilt,node});
    }
    this.samples=placements;
    const panels=new T.InstancedMesh(new T.BoxGeometry(.10,.016,.052),new T.MeshBasicMaterial({color:0xffffff}),placements.length);
    const colors=[0xaec7cb,0x8596b9,0xeeb77c,0x748d9a,0xe3cb96];
    placements.forEach((_,i)=>panels.setColorAt(i,new T.Color(colors[i%colors.length])));
    this.root.add(panels);panels.userData.pick='collector';this.pickables.push(panels);this.panels=panels;
  }
  makePlanets(){
    const tex=new T.TextureLoader();
    return this.p.planets.map(({name},i)=>{
      names[name]=name;const r=[.075,.126,.155,.096,.31,.246,.185,.175][i];
      const map=tex.load('assets/'+name.toLowerCase()+'.jpg');map.colorSpace=T.SRGBColorSpace;
      const body=new T.Mesh(new T.SphereGeometry(r,32,20),new T.MeshToonMaterial({color:new T.Color(palette[i]).lerp(new T.Color(0xffffff),.72),map}));
      this.root.add(body);if(i===5){const ring=new T.Mesh(new T.RingGeometry(r*1.24,r*1.92,64),new T.MeshBasicMaterial({color:0xc4ab9d,side:T.DoubleSide,transparent:true,opacity:.8}));ring.rotation.x=1.29;body.add(ring);}
      this.register(name,body,r);
      const helper=this.craft('receiver',[0,0,0],i===2?.30:.21,i===2);helper.userData.planet=name;helper.traverse(o=>o.userData.planet=name);
      const orbit=line(this.root,Array.from({length:145},()=>V()),i===2?0x75d8cf:palette[i],i===2?.48:.27);orbit.frustumCulled=false;
      return {name,body,orbit,helper,r};
    });
  }
  makeLink(a,b){
    const stroke=line(this.root,[V(),V()],0x9afbf0,.95);
    const beam=new T.Mesh(new T.CylinderGeometry(.011,.011,1,8),new T.MeshBasicMaterial({color:0x54e5df,transparent:true,opacity:.64,depthWrite:false}));this.root.add(beam);const bead=new T.Mesh(new T.SphereGeometry(.026,8,6),new T.MeshBasicMaterial({color:0xd0ffef}));this.root.add(bead);
    this.paths.push({a,b,stroke,bead,beam});
  }
  position(id){
    const pick=this.mode==='inspect'&&this.chosen;
    if(pick?.id===id){
      if(pick.instance!==undefined){
        const m=new T.Matrix4();this.panels.getMatrixAt(pick.instance,m);
        return V().setFromMatrixPosition(m).applyMatrix4(this.panels.matrixWorld);
      }
      if(pick.root)return pick.root.getWorldPosition(V());
    }
    return this.objects.get(id).obj.getWorldPosition(V());
  }
  shift(){const w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    const dx=this.inspecting&&w>720?w*.13:0,dy=this.inspecting&&w<=720?h*.30:0;
    this.cam.setViewOffset(w,h,dx,dy,w,h);this.cam.updateProjectionMatrix();}
  setShot(i,instant=false){
    this.step=i;this.settled=false;this.hover(null);this.entry=null;this.entryTime=null;
    const [eye,look]=shots[i].map(x=>V(...x));
    if(i===4&&this.lastEpoch){
      const earth=this.planets[2].body.position,side=earth.clone().normalize().cross(up);
      look.copy(earth).multiplyScalar(.53);eye.copy(look).addScaledVector(side,5.7).addScaledVector(earth.clone().normalize(),3.5);eye.y+=3.7;
    }
    if(i===5){eye.add(this.cometOrigin).x+=.40;look.add(this.cometOrigin).x+=.40;}
    if(this.cam.aspect<1){eye.sub(look).multiplyScalar(i===6?1.73:1.4).add(look);}
    this.fly(eye,look,instant);
  }
  fly(eye,look,instant=false){
    const newUp=this.step===3?V(-.94,.32,0).normalize():this.step===2?V(-.45,.90,0).normalize():up;
    this.transition={eye,look,newUp,oldUp:this.cam.up.clone(),from:this.cam.position.clone(),target:this.controls.target.clone(),start:performance.now(),duration:instant||matchMedia('(prefers-reduced-motion: reduce)').matches?0:760};
    if(!this.transition.duration)this.move(performance.now());
  }
  move(now){
    const m=this.transition;if(!m){this.settled=true;return;}
    let u=clamp((now-m.start)/(m.duration||1),0,1);if(!m.duration)u=1;
    const smooth=u*u*(3-2*u);this.cam.up.lerpVectors(m.oldUp,m.newUp,smooth).normalize();this.cam.position.lerpVectors(m.from,m.eye,smooth);this.controls.target.lerpVectors(m.target,m.look,smooth);
    if(u===1){this.transition=null;this.settled=true;}this.controls.update();
  }
  highlight(ids,mode='guide',planet='Earth'){
    this.focus=ids;this.mode=mode;this.planet=planet;this.inspecting=mode==='inspect';this.shift();
    this.highlightEdges=[];this.gravityArrow.visible=this.step===4;
    for(const path of this.paths){
      const on=ids.includes(path.a)&&ids.includes(path.b);
      path.stroke.visible=path.beam.visible=path.bead.visible=on;if(on)this.highlightEdges.push([path.a,path.b]);
    }
    // The polar close-ups isolate the inner machinery; the system shot restores all eight worlds.
    const inner=this.step<4;
    for(const {body,helper,orbit} of this.planets){body.visible=helper.visible=!inner;orbit.material.opacity=inner?.07:.30;}
    this.comet.visible=!inner;
    this.panels.material.transparent=true;this.panels.material.opacity=this.step===2||this.step===3?.30:1;
    this.recoil.visible=this.ruler.visible=this.step===3;
    this.cometPaths.visible=ids.includes('shepherd');
  }
  display(xyz){const [x,y,z]=xyz;const pos=V(x,z,-y).applyQuaternion(this.north),r=pos.length();return pos.multiplyScalar((2.32+1.43*Math.log1p(r*1.9))/r);}
  updatePositions(s){
    this.lastEpoch=s.track.t;
    const period=tau*Math.sqrt((this.p.active.visuals.collector_shell_AU*this.p.AU_m)**3/this.p.GM_sun_m3_s2);
    const phase=tau*(s.track.t/period%1),dummy=new T.Object3D();
    this.samples.forEach(({a,rad,tilt,node},i)=>{dummy.position.copy(orbitPoint(a+phase,rad,tilt,node));dummy.lookAt(0,0,0);
      // Leave the specified clear equatorial band in the sampled fleet.
      dummy.scale.setScalar(Math.abs(dummy.position.y)/rad<Math.sin(this.p.active.visuals.occupied_equatorial_exclusion_deg*Math.PI/180)?0:1);
      dummy.updateMatrix();this.panels.setMatrixAt(i,dummy.matrix);});this.panels.instanceMatrix.needsUpdate=true;this.panels.computeBoundingSphere();
    this.planets.forEach(({body,orbit,helper,r},i)=>{
      body.position.copy(this.display(s.planets[i]));helper.position.copy(body.position).add(V(r+.092,.098,.048));
      const o=s.orbits[i],pos=orbit.geometry.attributes.position;
      for(let j=0;j<pos.count;j++){
        const a=tau*j/(pos.count-1),x=o.a*(Math.cos(a)-o.e),y=o.a*Math.sqrt(1-o.e**2)*Math.sin(a);
        const point=this.display(o.P.map((v,k)=>v*x+o.Q[k]*y));pos.setXYZ(j,point.x,point.y,point.z);
      }pos.needsUpdate=true;
    });
  }
  draw(s,now){
    if(this.lastEpoch!==s.track.t)this.updatePositions(s);
    this.entry??=s.track.meters;this.entryTime??=s.track.t;
    this.comet.position.copy(this.cometOrigin);
    if(this.step===5){
      const days=Math.max(0,s.track.t-this.entryTime)/86400;
      this.comet.position.add(nudged(-.33+1.57*(1-Math.exp(-days/12))));
    }
    // A magnified displacement against a fixed dashed departure reference.
    this.root.position.y=this.step===3?-.66*(1-Math.exp(-Math.max(0,s.track.meters-this.entry)/30000)):0;
    this.sun.rotation.y=(s.track.t/86400/25%1)*tau;this.jet.userData.animate(now*.001);
    this.move(now);this.controls.update();this.root.updateMatrixWorld(true);
    const local=id=>{if(id==='receiver')return (this.planets.find(o=>o.name===this.planet)||this.planets[2]).helper.position.clone();return this.root.worldToLocal(this.position(id));};
    if(this.gravityArrow.visible){
      const body=this.planets.find(o=>o.name===this.planet)||this.planets[2],dir=body.body.position.clone().normalize().negate();
      this.gravityArrow.position.copy(body.body.position).addScaledVector(dir,body.r+.05);
      this.gravityArrow.setDirection(dir);this.gravityArrow.setLength(.97,.16,.08);}
    for(const {a,b,stroke,bead,beam} of this.paths){if(!stroke.visible)continue;const A=local(a),B=local(b);drawLine(stroke,A,B);
      const dir=B.clone().sub(A);beam.position.copy(A).lerp(B,.5);beam.scale.y=dir.length();beam.quaternion.setFromUnitVectors(up,dir.normalize());bead.position.lerpVectors(A,B,(now*.00048)%1);}
    this.trace.forEach((g,i)=>{const id=this.focus[i];g.visible=!!id&&this.mode!=='default';if(!g.visible)return;
      g.position.copy(local(id)).add(this.root.position);g.scale.setScalar(this.objects.get(id).radius*3.3+.12);});
    if(this.hovered){this.ring.position.copy(this.hoverPoint||this.position(this.hovered));this.ring.quaternion.copy(this.cam.quaternion);}
    this.renderer.render(this.scene,this.cam);this.drawn=true;this.renderLabels();
  }
  project(point){
    const q=point.clone().project(this.cam);return {x:(q.x+1)*this.canvas.clientWidth/2,y:(1-q.y)*this.canvas.clientHeight/2,z:q.z};
  }
  renderLabels(){
    const base=[['collector','sun'],['collector','relay','pole'],['pole','gas'],['recoil','gas','sun'],['Earth','receiver','gravity'],['shepherd','old','new'],['sun','collector','Earth','Saturn','shepherd']];
    let ids=this.mode==='inspect'||this.mode==='road'?this.focus:base[this.step];if(this.hovered)ids=[...new Set([this.hovered,...ids])];
    const bounds=[];const special={gravity:['Gravity pulls inward',this.gravityArrow.position.clone().multiplyScalar(.79)],gas:['Escaping gas',V(0,R+1.35,0),'pole'],recoil:['Sun moves this way',V(0,-R-1.5,0)],old:['Old path',this.cometOrigin.clone().add(V(1.52,.18,0))],new:['Nudged path',this.cometOrigin.clone().add(nudged(1.49))]};
    const visible=new Set();
    for(const id of ids){
      const spec=special[id],key=spec?spec[2]:id;
      const pos=this.hovered===id&&this.hoverPoint?this.hoverPoint:spec?spec[1].clone().add(this.root.position):id==='receiver'&&this.planet?this.planets.find(p=>p.name===this.planet)?.helper.getWorldPosition(V())||this.position(id):this.position(id);
      const {x,y,z}=this.project(pos),w=this.canvas.clientWidth,h=this.canvas.clientHeight;
      // A body behind the solar disk has no visible surface to label.
      const to=pos.clone().sub(this.cam.position),len=to.length();to.normalize();
      const sunCenter=this.position('sun').sub(this.cam.position),along=sunCenter.dot(to);
      if(!['sun','pole','gas','recoil'].includes(id)&&along>0&&along<len&&sunCenter.lengthSq()-along*along<R*R*.98)continue;
      if(z<0||z>1||x<3||y<4||x>w-4||y>h-5)continue;
      if(!this.tags.has(id)){
        const el=document.createElement(key?'button':'span'),leader=document.createElement('i');
        el.className='tag'+(key?'':' caption');el.dataset.kind=key||id;el.textContent=spec?spec[0]:names[id];leader.className='leader';
        if(key){el.onclick=()=>this.select(key,id==='receiver'?this.planet:undefined);el.onpointerenter=e=>this.hover(key,null,e);el.onpointerleave=()=>this.hover(null);}
        document.querySelector('#labels').append(leader,el);this.tags.set(id,{el,leader});
      }
      const {el,leader}=this.tags.get(id);visible.add(id);if(el.hidden){el.hidden=false;leader.hidden=false;}
      const ow=el.offsetWidth,oh=el.offsetHeight;
      const leftSide=['collector','shepherd','recoil','relay'].includes(id);
      let nx=clamp(x+(leftSide?-ow-27:24),8,w-ow-8),ny=clamp(y+(id==='sun'?28:id==='old'?18:-34),8,h-oh-8);
      for(const b of bounds)if(nx<b.x+b.w+6&&nx+ow>b.x-6&&ny<b.y+b.h+5&&ny+oh>b.y-5)ny=clamp(b.y+b.h+7,5,h-oh-6);
      bounds.push({x:nx,y:ny,w:ow,h:oh});el.style.transform='translate('+Math.round(nx)+'px,'+Math.round(ny)+'px)';
      const dx=clamp(x,nx,nx+ow)-x,dy=clamp(y,ny,ny+oh)-y;leader.style.width=Math.hypot(dx,dy)+'px';leader.style.transform='translate('+x+'px,'+y+'px) rotate('+Math.atan2(dy,dx)+'rad)';
    }
    for(const [id,{el,leader}] of this.tags)if(!visible.has(id)&&!el.hidden){el.hidden=true;leader.hidden=true;}
  }
  hover(id,hit=null,event=null){
    this.hovered=id;this.hoverPoint=null;this.ring.visible=!!id;this.canvas.style.cursor=id?'pointer':'grab';
    const hint=document.querySelector('#pickHint');hint.hidden=!id||!event||event.pointerType==='touch';
    if(!id)return;
    let r=this.objects.get(id).radius;
    if(hit){const o=hit.object;
      if(o===this.panels){const matrix=new T.Matrix4();o.getMatrixAt(hit.instanceId,matrix);this.hoverPoint=V().setFromMatrixPosition(matrix).applyMatrix4(o.matrixWorld);r=.09;}
      else if(o.userData.planet){this.hoverPoint=this.planets.find(p=>p.name===o.userData.planet).helper.getWorldPosition(V());r=.14;}
      else if(id==='relay'||id==='pole'||id==='shepherd'){this.hoverPoint=hit.point;r=id==='pole'?.14:.22;}
    }
    this.ring.scale.setScalar(r*1.12);
    if(event){hint.style.left=clamp(event.clientX+13,6,innerWidth-124)+'px';hint.style.top=clamp(event.clientY+18,5,innerHeight-32)+'px';}
  }
  bindPicking(){
    const c=this.canvas;let down;
    const hit=e=>{const b=c.getBoundingClientRect();this.ray.setFromCamera(new T.Vector2((e.clientX-b.x)/b.width*2-1,1-(e.clientY-b.y)/b.height*2),this.cam);return this.ray.intersectObjects(this.pickables,false).find(h=>{
        for(let o=h.object;o;o=o.parent)if(!o.visible)return false;
        return true;
      });};
    c.addEventListener('pointermove',e=>{if(e.buttons)return;const h=hit(e);this.hover(h?.object.userData.pick||null,h,e);});
    c.addEventListener('pointerleave',()=>this.hover(null));
    c.addEventListener('pointerdown',e=>{if(!e.isPrimary){down=null;return;}down=[e.clientX,e.clientY];});
    c.addEventListener('pointercancel',()=>{down=null;});
    c.addEventListener('pointerup',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<6){const h=hit(e);if(h){const id=h.object.userData.pick;
       this.select(id,h.object.userData.planet,{id,root:h.object.userData.pickRoot,instance:h.object===this.panels?h.instanceId:undefined});}}down=null;});
  }
}
