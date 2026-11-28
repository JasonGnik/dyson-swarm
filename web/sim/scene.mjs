import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {COLLECTORS,collectorPlane,LANES} from './physics.mjs';

export const SUN_SCALE=18, TILE_SCALE=1750000, COLLECTOR_SCALE=52000000;
const TAU=2*Math.PI;
const $=id=>document.getElementById(id);

function starField(scene){
  let seed=8317;
  const rand=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
  const points=[],colors=[],sizes=[];
  for(let i=0;i<4900;i++){
    const y=rand()*2-1,r=Math.sqrt(1-y*y),a=TAU*rand();
    points.push(25*r*Math.cos(a),25*y,25*r*Math.sin(a));
    const v=.36+rand()*.62;
    colors.push(v*.92,v*.97,v); sizes.push(.75+rand()**5*1.8);
  }
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(points,3));
  geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  geo.setAttribute('size',new THREE.Float32BufferAttribute(sizes,1));
  scene.add(new THREE.Points(geo,new THREE.ShaderMaterial({vertexColors:true,transparent:true,depthWrite:false,
    vertexShader:'attribute float size; varying vec3 col; void main(){col=color;gl_PointSize=size;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'varying vec3 col;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(col,(1.-smoothstep(.1,1.,d))*.72);}' })));
}

function sun(scene,p){
  const r=p.R_sun_m/p.AU_m*SUN_SCALE;
  const material=new THREE.ShaderMaterial({
    vertexShader:'varying vec3 n; varying vec3 v; varying vec3 local;void main(){local=normalize(position);n=normalMatrix*normal;vec4 eye=modelViewMatrix*vec4(position,1.);v=-eye.xyz;gl_Position=projectionMatrix*eye;}',
    fragmentShader:`varying vec3 n;varying vec3 v;varying vec3 local;
      float h(vec3 q){q=fract(q*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.x+q.y)*q.z);}
      float noise3(vec3 p){vec3 q=floor(p),f=fract(p);f=f*f*(3.-2.*f);
        return mix(mix(mix(h(q),h(q+vec3(1,0,0)),f.x),mix(h(q+vec3(0,1,0)),h(q+vec3(1,1,0)),f.x),f.y),
        mix(mix(h(q+vec3(0,0,1)),h(q+vec3(1,0,1)),f.x),mix(h(q+vec3(0,1,1)),h(q+vec3(1)),f.x),f.y),f.z);}
      void main(){float m=max(0.,dot(normalize(n),normalize(v)));float g=.38*noise3(local*9.)+.62*noise3(local*36.);
        vec3 c=mix(vec3(.94,.39,.12),vec3(1.,.94,.65),.25+.53*pow(m,.45)+.32*g);
        c+=.11*smoothstep(.53,.75,g);gl_FragColor=vec4(c,1.);}`});
  const star=new THREE.Mesh(new THREE.SphereGeometry(r,64,40),material);scene.add(star);
  const glow=document.createElement('canvas');glow.width=glow.height=256;
  const ctx=glow.getContext('2d'),grad=ctx.createRadialGradient(128,128,0,128,128,128);
  for(const [s,c] of [[0,'rgba(255,220,153,.7)'],[.18,'rgba(255,192,91,.7)'],[.205,'rgba(255,163,63,.45)'],[.27,'rgba(249,143,45,.18)'],[.45,'rgba(235,121,36,.065)'],[1,'rgba(230,134,60,0)']])grad.addColorStop(s,c);
  ctx.fillStyle=grad;ctx.fillRect(0,0,256,256);
  const light=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(glow),blending:THREE.AdditiveBlending,depthWrite:false}));
  light.scale.setScalar(r*10);scene.add(light);
}

function line(scene,points,color,opacity,dashed=false){
  const mat=dashed ? new THREE.LineDashedMaterial({color,transparent:true,opacity,dashSize:.011,gapSize:.012}) :
                     new THREE.LineBasicMaterial({color,transparent:true,opacity});
  const geo=new THREE.BufferGeometry().setFromPoints(points);
  const l=new THREE.Line(geo,mat);if(dashed)l.computeLineDistances();scene.add(l);return l;
}

function glyph(tile){
  const pos=[],color=[];
  function quad(x0,y0,x1,y1,z,tone){
    const rgb=new THREE.Color(tone);
    for(const [x,y] of [[x0,y0],[x1,y0],[x1,y1],[x0,y0],[x1,y1],[x0,y1]]){
      pos.push(x,y,z);color.push(rgb.r,rgb.g,rgb.b);
    }
  }
  if(tile){quad(-.5,-.5,-.025,.5,0,0xffffff);quad(.025,-.5,.5,.5,.012,0xdacbad);}
  else{
    quad(-.5,-.10,-.045,.10,0,0xe4ffff);quad(.045,-.10,.5,.10,0,0xccffff);
    quad(-.095,-.42,.095,.42,.01,0xc1eeea);quad(-.10,-.12,.10,.12,.02,0xffffff);
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute('color',new THREE.Float32BufferAttribute(color,3));return g;
}

export class Sky {
  constructor(p,onPick){
    this.p=p;this.onPick=onPick;this.el=$('sky');this.canvas=$('scene');
    this.renderer=new THREE.WebGLRenderer({canvas:this.canvas,alpha:true,antialias:true,powerPreference:'low-power'});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));this.renderer.setClearColor(0,0);
    this.scene=new THREE.Scene();this.cam=new THREE.PerspectiveCamera(42,1,.012,75);
    this.controls=new OrbitControls(this.cam,this.canvas);
    this.controls.minDistance=.35;this.controls.maxDistance=5;this.controls.enablePan=false;
    this.mode='system';this.map=false;this.dirty=true;this.selected=0;this.vec=new THREE.Vector3();
    this.controls.addEventListener('change',()=>this.dirty=true);
    this.el.style.background='radial-gradient(ellipse at 45% 62%,#152126 0%,#0b1822 35%,#08121b 75%)';
    starField(this.scene);sun(this.scene,p);
    const v=(x,y,z)=>new THREE.Vector3(x,y,z);
    this.lanes=[];
    for(let lane=0;lane<LANES;lane+=4){
      const {r,u,v:across}=collectorPlane(p,lane);
      const pts=Array.from({length:193},(_,j)=>{
        const t=TAU*j/192;
        return v(...u.map((x,k)=>r*(x*Math.cos(t)+across[k]*Math.sin(t))));
      });
      this.lanes.push(line(this.scene,pts,0x68bfc1,.21));
    }
    line(this.scene,[v(0,-.32,0),v(0,.83,0)],0xc5b898,.4,true);
    this.scene.add(new THREE.ArrowHelper(v(0,1,0),v(0,.80,0),.045,0xc5b898,.024,.014));
    this.pointer=new THREE.Vector2();this.ray=new THREE.Raycaster();
    this.canvas.addEventListener('pointerdown',e=>this.down=[e.clientX,e.clientY]);
    this.canvas.addEventListener('pointerup',e=>{
      if(this.down && Math.hypot(e.clientX-this.down[0],e.clientY-this.down[1])<5)this.pick(e);
      this.down=null;
    });
    this.observer=new ResizeObserver(()=>this.resize());this.observer.observe(this.el);
    this.reframe();
  }
  resize(){
    const w=this.el.clientWidth,h=this.el.clientHeight;if(!w||!h)return;
    this.w=w;this.h=h;this.cam.aspect=w/h;this.cam.updateProjectionMatrix();this.renderer.setSize(w,h,false);this.dirty=true;
  }
  reframe(){
    const wide=this.el.clientWidth/Math.max(1,this.el.clientHeight);
    const engine=this.mode==='engine';
    this.controls.target.set(0,engine ? .30 : 0,0);
    this.cam.position.set(engine ? 1.14 : 2.65,engine ? .67 : .82,engine ? 1.23 : 2.85)
      .sub(this.controls.target).multiplyScalar(Math.max(1,1.38/wide)).add(this.controls.target);
    this.controls.update();this.dirty=true;
  }
  zoom(factor){this.cam.position.sub(this.controls.target).multiplyScalar(factor).add(this.controls.target);this.controls.update();}
  makeMesh(tile,count){
    const mesh=new THREE.InstancedMesh(glyph(tile),new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide}),count);
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);mesh.frustumCulled=false;
    mesh.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1);
    this.scene.add(mesh);return mesh;
  }
  setColors(){
    if(!this.tiles)return;
    const color=new THREE.Color(),balanced=new THREE.Color(0xffcc7d);
    const falling=new THREE.Color(0xe27a58),escaping=new THREE.Color(0x879fe5);
    for(let i=0;i<this.tiles.count;i++){
      const b=this.beta[i];
      if(this.map){
        const t=Math.min(1,Math.sqrt(Math.abs(b-1)/.35));
        color.copy(balanced).lerp(b<1?falling:escaping,t);
      }else color.setHex(this.state.status[i] ? 0xec9670 : 0xf0c78d);
      color.multiplyScalar(.60+.48*((i*137%211)/210));
      this.tiles.setColorAt(i,color);
    }
    for(let i=0;i<COLLECTORS;i++)this.collectors.setColorAt(i,color.setHex(0x8cdddf).multiplyScalar((this.mode==='engine' ? .18 : 1)*(.7+.6*((i*57%101)/100))));
    this.tiles.instanceColor.needsUpdate=this.collectors.instanceColor.needsUpdate=true;this.dirty=true;
  }
  update(s){
    const previous=this.state;
    this.state=s;
    // At real-time speed a full step can move every mark by less than a
    // thousandth of a screen pixel. Keep integrating and reuse the GPU frame.
    if(!s.beta && this.uploaded && previous.impacted===s.impacted){
      let moved=false;
      for(let i=0;i<s.positions.length;i++){
        if(Math.abs(s.positions[i]-this.uploaded[i])>1e-6){moved=true;break;}
      }
      if(!moved)return;
    }
    this.uploaded=s.positions;
    if(!this.tiles){this.tiles=this.makeMesh(true,s.count);this.collectors=this.makeMesh(false,COLLECTORS);}
    if(s.beta){
      this.beta=s.beta;this.setColors();
    }
    const a=s.positions,tilesize=this.p.panel_m*TILE_SCALE/this.p.AU_m,collsize=this.p.collector_span_m*COLLECTOR_SCALE/this.p.AU_m;
    let maxMirror=0,maxCollector=0;
    for(let i=0;i<a.length/3;i++){
      const tile=i<s.count,mesh=tile?this.tiles:this.collectors,side=tile?tilesize:collsize;
      const j=3*i,x=a[j],y=a[j+1],z=a[j+2], inv=1/(Math.sqrt(x*x+y*y+z*z)||1);
      const norm2=x*x+y*y+z*z;
      if(tile)maxMirror=Math.max(maxMirror,norm2);else maxCollector=Math.max(maxCollector,norm2);
      const nx=x*inv,ny=y*inv,nz=z*inv, planar=Math.sqrt(nx*nx+nz*nz)||1;
      const ex=-nz/planar,ez=nx/planar, scale=s.status[i]===3 ? 0 : side;
      const k=(tile?i:i-s.count)*16,m=mesh.instanceMatrix.array;
      m[k]=scale*ex;m[k+1]=0;m[k+2]=scale*ez;m[k+3]=0;
      m[k+4]=scale*ny*ez;m[k+5]=-scale*planar;m[k+6]=-scale*ny*ex;m[k+7]=0;
      m[k+8]=scale*nx;m[k+9]=scale*ny;m[k+10]=scale*nz;m[k+11]=0;
      m[k+12]=x;m[k+13]=y;m[k+14]=z;m[k+15]=1;
    }
    this.tiles.boundingSphere.radius=Math.sqrt(maxMirror)+tilesize;
    this.collectors.boundingSphere.radius=Math.sqrt(maxCollector)+collsize;
    this.tiles.instanceMatrix.needsUpdate=this.collectors.instanceMatrix.needsUpdate=true;
    this.dirty=true;
  }
  pick(event){
    if(!this.state)return;
    const box=this.canvas.getBoundingClientRect();
    const x=event.clientX-box.left,y=event.clientY-box.top;
    this.pointer.set(2*x/box.width-1,1-2*y/box.height);this.ray.setFromCamera(this.pointer,this.cam);
    const hit=this.ray.intersectObjects([this.tiles,this.collectors])[0];
    if(hit){this.onPick(hit.instanceId+(hit.object===this.collectors?this.state.count:0));return;}
    // A small acquisition radius also makes sub-pixel, edge-on foils selectable.
    let closest=49,index=-1;const a=this.state.positions;
    for(let i=0;i<a.length/3;i++){
      if(this.state.status[i]===3)continue;
      this.vec.fromArray(a,3*i).project(this.cam);
      const d=((this.vec.x+1)*box.width/2-x)**2+((1-this.vec.y)*box.height/2-y)**2;
      if(d<closest){closest=d;index=i;}
    }if(index>=0)this.onPick(index);
  }
  draw(){
    if(!this.dirty||!this.w||!this.state||this.el.hidden)return;
    this.renderer.render(this.scene,this.cam);this.dirty=false;
    const i=this.selected;
    const target=$('selection');
    this.vec.fromArray(this.state.positions,3*i).project(this.cam);
    target.hidden=this.state.status[i]===3 || Math.abs(this.vec.x)>1 || Math.abs(this.vec.y)>1;
    target.style.left=((this.vec.x+1)*this.w/2)+'px';
    target.style.top=((1-this.vec.y)*this.h/2)+'px';
    const px=.2*this.h/(2*this.cam.position.distanceTo(this.controls.target)*Math.tan(this.cam.fov*Math.PI/360));
    $('scaleRule').style.width=px+'px';
  }
}
