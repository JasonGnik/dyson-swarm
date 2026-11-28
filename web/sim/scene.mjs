import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {COLLECTORS,collectorPlane,LANES} from './physics.mjs';
import {Exposure,background,photosphere,V,up,assetRevision} from './optics.mjs';
import {Population,studio} from './hardware.mjs';
import {CameraMove} from './camera.mjs';

export const SUN_SCALE=18,TILE_SCALE=1750000,COLLECTOR_SCALE=52000000;
const $=id=>document.getElementById(id);
export class Sky {
  constructor(p,onPick){
    this.p=p;this.onPick=onPick;this.el=$('sky');this.canvas=$('scene');
    this.scene=new T.Scene();this.cam=new T.PerspectiveCamera(39,1,.0001,185);
    this.exposure=new Exposure(this.canvas,this.scene,this.cam);
    this.background=background(this.scene,p.solar_axis);this.sun=photosphere();this.sun.scale.setScalar(p.R_sun_m/p.AU_m*SUN_SCALE);
    this.scene.add(this.sun);studio(this.scene);
    this.tiles=new Population(this.scene,'tile',2300,0xe4bc8e);
    this.collectors=new Population(this.scene,'collector',COLLECTORS,0xb3cbd6);
    this.planeNormals=Array.from({length:LANES},(_,i)=>{
      const {u,v}=collectorPlane(p,i);return V(...u).cross(V(...v)).normalize();
    });
    this.lanes=new T.Group();this.scene.add(this.lanes);
    for(let i=0;i<LANES;i+=8){
      const {r,u,v}=collectorPlane(p,i),pts=Array.from({length:145},(_,k)=>{
        const a=k*Math.PI/72;return V(...u.map((x,j)=>r*(x*Math.cos(a)+v[j]*Math.sin(a))));
      });
      this.lanes.add(new T.Line(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color:0x839398,opacity:.12,transparent:true})));
    }
    this.controls=new OrbitControls(this.cam,this.canvas);this.controls.enablePan=false;
    this.controls.minDistance=.007;this.controls.maxDistance=6;
    this.controls.addEventListener('change',()=>this.dirty=true);
    this.controls.addEventListener('start',()=>{this.move.end=0;this.locked=false;});
    this.move=new CameraMove();this.selected=0;this.mode='system';this.map=false;this.dirty=true;this.hero=null;
    this.canvas.addEventListener('pointerdown',e=>this.down=[e.clientX,e.clientY]);
    this.canvas.addEventListener('pointerup',e=>{
      if(this.down&&Math.hypot(e.clientX-this.down[0],e.clientY-this.down[1])<5)this.pick(e);this.down=null;
    });
    this.observer=new ResizeObserver(()=>this.resize());this.observer.observe(this.el);
  }
  setColors(){this.dirty=true;}
  update(s){this.state=s;if(s.beta)this.beta=s.beta;this.dirty=true;}
  resize(){this.exposure.resize(this.el.clientWidth,this.el.clientHeight);this.dirty=true;}
  reframe(){
    this.hero=null;this.locked=false;this.move.end=0;this.heroLast=null;
    const mirror=this.mode==='engine';this.controls.target.set(0,mirror?.3:0,0);
    this.cam.position.set(mirror?1.15:2.6,mirror?.62:.83,mirror?1.23:2.75).multiplyScalar(Math.max(1,1.24/this.cam.aspect));
    this.cam.up.copy(up);this.controls.update();this.dirty=true;this.el.classList.remove('close-shot');
  }
  preset(key){
    this.hero=key;this.heroLast=null;this.locked=true;this.move.begin(this.cam.position,this.controls.target);
    this.el.classList.add('close-shot');this.dirty=true;
  }
  zoom(factor){this.locked=false;this.move.end=0;this.cam.position.sub(this.controls.target).multiplyScalar(factor).add(this.controls.target);this.controls.update();this.dirty=true;}
  pick(event){
    if(!this.state)return;
    const box=this.canvas.getBoundingClientRect(),x=event.clientX-box.left,y=event.clientY-box.top;
    const vec=V(),s=this.state;let closest=64,index=-1;
    for(let i=0;i<s.positions.length/3;i++){
      if(s.status[i]===3)continue;vec.fromArray(s.positions,3*i).project(this.cam);
      if(Math.abs(vec.z)>1)continue;
      const d=((vec.x+1)*box.width/2-x)**2+((1-vec.y)*box.height/2-y)**2;
      if(d<closest){closest=d;index=i;}
    }if(index>=0)this.onPick(index);
  }
  draw(now=performance.now(),running=true){
    const s=this.state,h=this.exposure.height,w=this.exposure.width;
    if(!w||!s||this.el.hidden)return;
    if(!running&&!this.dirty&&this.settled&&now>=this.move.end&&this.revision===assetRevision){this.lastDraw=0;return;}
    this.settled=now>=this.move.end;this.revision=assetRevision;this.dirty=false;
    if(this.lastDraw)this.exposure.observe(now-this.lastDraw);this.lastDraw=now;
    if(this.hero){
      const collector=this.hero==='swarm',index=collector?Math.max(s.count,this.selected):Math.min(s.count-1,this.selected);
      const article=V().fromArray(s.positions,3*index),rad=article.clone().normalize(),side=V().crossVectors(up,rad).normalize(),cross=V().crossVectors(rad,side).normalize();
      if(this.locked){
        this.cam.up.copy(up).applyAxisAngle(rad,collector?.52:-.26);
        const width=(collector?62*COLLECTOR_SCALE:this.p.panel_m*TILE_SCALE)/this.p.AU_m;
        const k=width*(this.cam.aspect<1?2.5:1.63);
        let eye,look;
        if(collector){
          const narrow=this.cam.aspect<1.5;
          eye=article.clone().addScaledVector(rad,k*(narrow?1.55:1.05)).addScaledVector(side,k*(narrow?.44:.74)).addScaledVector(cross,k*.23);
          const toCraft=article.clone().sub(eye).normalize(),toSun=eye.clone().negate().normalize();
          const forward=toCraft.clone().addScaledVector(toSun,.85).normalize();
          const screenRight=toSun.clone().sub(toCraft).normalize();
          this.cam.up.crossVectors(screenRight,forward).normalize().applyAxisAngle(forward,.09);
          look=eye.clone().addScaledVector(forward,eye.distanceTo(article));

        }else{
          eye=article.clone().addScaledVector(rad,-k*.69).addScaledVector(side,k*.64).addScaledVector(cross,-k*.78);
          look=article.clone().addScaledVector(cross,k*.15).addScaledVector(side,-k*.14);
          this.cam.up.copy(rad).negate().applyAxisAngle(look.clone().sub(eye).normalize(),.18);
        }
        this.move.apply(this.cam,this.controls.target,eye,look,now);
        if(now>=this.move.end)this.controls.update();
      }else if(this.heroLast){
        const delta=article.clone().sub(this.heroLast);this.cam.position.add(delta);this.controls.target.add(delta);this.controls.update();
      }
      this.heroLast=article;
    }
    this.cam.updateMatrixWorld();this.background.position.copy(this.cam.position);
    this.lanes.visible=!this.hero;this.sun.userData.time.value=running?now*.001:this.sun.userData.time.value;
    const tint=this.map?(i,c)=>{c.setHex(0xffcc7d).lerp(new T.Color(this.beta[i]<1?0xe27a58:0x879fe5),Math.min(1,Math.sqrt(Math.abs(this.beta[i]-1)/.35)));}:null;
    this.tiles.update(this.cam,h,s.positions,0,s.count,this.p.panel_m*TILE_SCALE/this.p.AU_m,{status:s.status,tint,focus:this.selected});
    // The CAD extremity is 62 m across, including appendages. The 52.1 m PV span has the same scale factor.
    this.collectors.update(this.cam,h,s.positions,s.count,COLLECTORS,62*COLLECTOR_SCALE/this.p.AU_m,{status:s.status,planeNormals:this.planeNormals,focus:this.selected});
    this.exposure.render();
    const v=V().fromArray(s.positions,3*this.selected).project(this.cam),target=$('selection');
    target.hidden=!!this.hero||s.status[this.selected]===3||Math.abs(v.x)>1||Math.abs(v.y)>1||Math.abs(v.z)>1;
    target.style.left=((v.x+1)*w*.5)+'px';target.style.top=((1-v.y)*h*.5)+'px';
    const distance=this.cam.position.distanceTo(this.controls.target);
    const pxPerAU=h/(2*distance*Math.tan(this.cam.fov*Math.PI/360));
    const unit=[.0001,.0002,.0005,.001,.002,.005,.01,.02,.05,.1,.2].filter(u=>u*pxPerAU<115).pop()||.0001;
    $('scaleRule').style.width=(unit*pxPerAU)+'px';
    $('scaleRule').nextElementSibling.textContent=unit+' AU';
  }
}
