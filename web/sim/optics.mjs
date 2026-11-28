// Display optics, shared by the local AU scene and the compressed flight scene.
import * as T from 'three';
import {reportError} from './diagnostics.mjs';
import {toLocal} from './physics.mjs';
import {EffectComposer} from './vendor/postprocessing/EffectComposer.js';
import {UnrealBloomPass} from './vendor/postprocessing/UnrealBloomPass.js';
import {RenderPass} from './vendor/postprocessing/RenderPass.js';
import {OutputPass} from './vendor/postprocessing/OutputPass.js';

// Wake a paused plate when an asynchronous texture or LOD becomes available.
export let assetRevision=0;
export function assetReady(){assetRevision++;}
T.DefaultLoadingManager.onLoad=assetReady;
export function textureError(url){
  return ()=>reportError(new Error('Could not load '+url));
}
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const up=V(0,1,0);
const endShader=`
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
const noise=`
float hash(vec3 p){p=fract(p*.3183099+vec3(.11,.27,.53));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+1.),f.x),f.y),f.z);}
float fbm(vec3 p){return .52*noise3(p)+.27*noise3(p*2.04)+.14*noise3(p*4.1)+.07*noise3(p*8.3);}
`;
export class Exposure {
  constructor(canvas,scene,camera){
    const q=new URLSearchParams(location.search).get('quality');
    this.fixed=q==='high';this.level=q==='test'||q==='low'?'low':'high';
    this.r=new T.WebGLRenderer({canvas,antialias:this.level==='high',powerPreference:'high-performance'});
    this.r.toneMapping=T.ACESFilmicToneMapping;this.r.info.autoReset=false;
    this.r.setClearColor(0x07090f);this.scene=scene;this.camera=camera;
    this.samples=[];this.slow=0;this.width=0;
    if(this.level==='high'){
      this.composer=new EffectComposer(this.r);
      this.composer.addPass(new RenderPass(scene,camera));
      this.bloom=new UnrealBloomPass(new T.Vector2(1,1),.20,.62,1.04);
      this.composer.addPass(this.bloom);this.composer.addPass(new OutputPass());
    }
  }
  resize(w,h){
    if(!w||!h)return;
    this.width=w;this.height=h;
    const dpr=this.level==='high'?Math.min(devicePixelRatio,1.5):this.level==='medium'?Math.min(.9,devicePixelRatio):Math.min(.8,devicePixelRatio);
    this.r.setPixelRatio(dpr);this.r.setSize(w,h,false);
    if(this.composer){this.composer.setPixelRatio(dpr);this.composer.setSize(w,h);}
    this.camera.aspect=w/h;this.camera.updateProjectionMatrix();
  }
  observe(ms){
    if(ms<=0||ms>1500)return;
    this.samples.push(ms);if(this.samples.length>180)this.samples.shift();
    this.slow=ms>26?this.slow+1:Math.max(0,this.slow-2);
    if(!this.fixed&&this.slow>=20&&this.level!=='low'){
      this.level=this.level==='high'?'medium':'low';this.slow=0;
      if(this.level==='low'&&this.composer){
        for(const pass of this.composer.passes)pass.dispose?.();this.composer.dispose();this.composer=null;
      }
      this.resize(this.width,this.height);
    }
  }
  render(){this.r.info.reset();if(this.composer)this.composer.render();else this.r.render(this.scene,this.camera);}
  report(){
    const v=this.samples.slice().sort((a,b)=>a-b);
    return {level:this.level,dpr:this.r.getPixelRatio(),bloom:!!this.composer,frames:v.length,medianMs:v[Math.floor(v.length*.5)],p95Ms:v[Math.floor(v.length*.95)],calls:this.r.info.render.calls,triangles:this.r.info.render.triangles};
  }
}

let activity;
export function photosphere(){
  activity??=new T.TextureLoader().load('assets/solar_activity.jpg',undefined,undefined,textureError('assets/solar_activity.jpg'));
  const root=new T.Group(),time={value:0};
  const surface=new T.Mesh(new T.SphereGeometry(1,80,56),new T.ShaderMaterial({
    uniforms:{time,activity:{value:activity}},vertexShader:`varying vec2 st; varying vec3 sph,n,eye;void main(){st=uv;sph=position;n=normalMatrix*normal;vec4 v=modelViewMatrix*vec4(position,1.);eye=-v.xyz;gl_Position=projectionMatrix*v;}`,
    fragmentShader:noise+`uniform float time;uniform sampler2D activity;varying vec2 st;varying vec3 sph,n,eye;
    void main(){vec3 p=normalize(sph);float mu=max(0.,dot(normalize(n),normalize(eye)));
    vec3 drift=vec3(time*.028,0.,time*.013);
    float supercell=fbm(p*11.+drift);
    vec3 curl=vec3(supercell,noise3(p*13.+drift),noise3(p*10.-drift));
    vec3 field=p*100.+curl*3.2+drift;
    float lane=abs(noise3(field)-.5);
    float granule=smoothstep(.018,.23,lane);
    float mottling=.14+.57*supercell+.41*granule+.15*noise3(p*360.+drift);
    vec3 spotAxis=normalize(vec3(.71,.25,.52));float spots=0.;
    for(int i=0;i<4;i++){vec3 region=normalize(spotAxis+vec3(float(i)*.22,-float(i)*.20,.03));
      float d=distance(p,region)+.038*fbm(p*135.);spots+=1.-smoothstep(.028,.057,d);}
    float region=texture2D(activity,st+.001*curl.xy).r;
    float knots=fbm(p*29.+supercell);spots+=smoothstep(.61,.73,supercell)*(1.-smoothstep(.36,.46,knots))*1.16;
    float limb=.15+.85*pow(mu,.62);
    vec3 hot=mix(vec3(.57,.15,.033),vec3(1.93,1.20,.57),smoothstep(.22,1.,mottling));
    vec3 col=hot*limb*(.21+.88*mottling)*(.48+.86*region)*(1.-.82*clamp(spots,0.,1.));
    col+=vec3(.65,.085,.012)*pow(1.-mu,12.);gl_FragColor=vec4(col,1.);
    `+endShader}));
  root.add(surface);
  // Screen-facing optically thin integral. Long equatorial streamers and narrow
  // polar plumes share a continuous angular noise field without a polar seam.
  const halo=new T.Mesh(new T.PlaneGeometry(12,12),new T.ShaderMaterial({
    uniforms:{time},transparent:true,blending:T.AdditiveBlending,depthWrite:false,
    vertexShader:`varying vec2 p;void main(){p=position.xy;vec4 v=modelViewMatrix*vec4(0.,0.,0.,1.);v.xy+=p*length(modelMatrix[0].xyz);gl_Position=projectionMatrix*v;}`,
    fragmentShader:noise+`uniform float time;varying vec2 p;void main(){float r=length(p);float d=max(0.,r-1.);vec2 unit=p/max(.0001,r);
    vec3 flow=vec3(unit*3.3,d*.88+time*.016);float sheet=fbm(flow);
    float fil=fbm(vec3(unit*(38.+3.*d),d*4.)+sheet*3.);
    float radial=.48+1.38*pow(abs(unit.x*.88+unit.y*.47),4.);
    float outer=exp(-d*(2.6-sheet*1.1)/radial)*pow(.14+sheet,3.)*(.72+.40*fil);
    float strands=pow(fil,4.)*exp(-d*2.)*.85;
    vec3 c=vec3(1.,.49,.19)*(.30*exp(-d*12.)+.14*outer)+vec3(.78,.65,.53)*(outer*.33+strands*.37)+vec3(1.,.13,.026)*exp(-d*50.)*.55;
    float a=smoothstep(.88,1.,r)*(1.-smoothstep(4.,5.9,r));gl_FragColor=vec4(c,a);
    `+endShader}));
  halo.frustumCulled=false;halo.renderOrder=-2;root.add(halo);
  // Narrow strands curve back into the chromosphere at both footpoints.
  for(const [az,lat,height] of [[.3,.35,.17],[2.3,-.36,.09],[4.7,.64,.13],[5.4,-.22,.08],[1.7,.1,.12]]){
    const a=V(Math.cos(az)*Math.cos(lat),Math.sin(lat),Math.sin(az)*Math.cos(lat)),tan=V(-Math.sin(az),.28,Math.cos(az)).normalize();
    for(let j=0;j<3;j++){
      const path=[];
      for(let k=0;k<=24;k++){const t=k/24;path.push(a.clone().multiplyScalar(.992+(height+j*.007)*Math.sin(Math.PI*t)**.75).addScaledVector(tan,(t-.5)*height*(1.5+j*.13)));}
      root.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(path),24,.0017+j*.00045,4,false),
        new T.MeshBasicMaterial({color:new T.Color(2.7,.30,.052),transparent:true,opacity:.45+j*.12})));
    }
  }
  root.userData.time=time;return root;
}

let catalog;
export function background(scene,localAxis=null){
  const root=new T.Group();scene.add(root);
  const sky=new T.Mesh(new T.SphereGeometry(85,48,24),new T.MeshBasicMaterial({side:T.BackSide,depthWrite:false,color:0x06080c}));
  root.add(sky);sky.renderOrder=-8;
  new T.TextureLoader().load('assets/sky.jpg',tex=>{
    // Apply a display stretch to the low-surface-brightness Galactic panorama.
    const mat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{map:{value:tex}},
      vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:`varying vec2 st;uniform sampler2D map;void main(){vec3 c=texture2D(map,st).rgb;gl_FragColor=vec4(vec3(.002,.0025,.0044)+pow(c,vec3(1.35))*vec3(.92,.78,.79),1.);`+endShader});
    sky.material.dispose();sky.material=mat;
  },undefined,textureError('assets/sky.jpg'));
  const direction=(ra,dec)=>{
    const a=ra*Math.PI/12,d=dec*Math.PI/180,eps=23.4392911*Math.PI/180;
    const x=Math.cos(a)*Math.cos(d),y=Math.sin(a)*Math.cos(d),z=Math.sin(d);
    const e=[x,Math.cos(eps)*y+Math.sin(eps)*z,-Math.sin(eps)*y+Math.cos(eps)*z];
    return localAxis?V(...toLocal(localAxis,e)):V(e[0],e[2],-e[1]);
  };
  // Panorama centre and upper pole, ICRS Galactic centre and Galactic north.
  const gc=direction(17.7603,-28.9362),gn=direction(12.8573,27.1283);
  sky.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(gc,gn,V().crossVectors(gc,gn).normalize()));
  catalog??=fetch('assets/hyg-bright.json').then(r=>{
    if(!r.ok)throw new Error('assets/hyg-bright.json returned HTTP '+r.status);
    return r.json();
  });
  root.userData.ready=catalog.then(rows=>{
    const xyz=[],rgb=[],sizes=[],binary=[];let alpha;
    for(const [ra,dec,mag,ci,hip] of rows){
      const v=direction(ra,dec);xyz.push(...v.multiplyScalar(72).toArray());
      const c=new T.Color(ci<0?0xaecbff:ci<.45?0xd6e3ff:ci<.85?0xfff2d9:ci<1.3?0xffdbaf:0xffb791);
      const weight=Math.min(2.6,.21+1.3*Math.pow(10,-.26*(mag-2)));
      rgb.push(c.r*weight,c.g*weight,c.b*weight);sizes.push(Math.min(8,1.4+Math.pow(10,-.18*(mag-3))));
      if(hip===71683||hip===71681){
        binary.push({index:sizes.length-1,direction:v.clone().normalize()});
        if(hip===71683){alpha=v.clone().normalize();sizes[sizes.length-1]+=2;}
      }
    }
    const g=new T.BufferGeometry();
    for(const [key,array,n] of [['position',xyz,3],['color',rgb,3],['size',sizes,1]])g.setAttribute(key,new T.Float32BufferAttribute(array,n));
    const stars=new T.Points(g,new T.ShaderMaterial({vertexColors:true,transparent:true,depthWrite:false,blending:T.AdditiveBlending,
      vertexShader:`attribute float size;varying vec3 c;void main(){c=color;gl_PointSize=size;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader:`varying vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c,exp(-3.8*d*d)*(1.-smoothstep(.7,1.,d)));`+endShader}));
    stars.renderOrder=-6;root.add(stars);
    let lastDisplacement=NaN;
    root.userData.placeCentauri=(axis,displacement,range)=>{
      if(Math.abs(lastDisplacement-displacement)<1e-7)return;
      lastDisplacement=displacement;
      const attr=g.attributes.position;
      for(const star of binary){
        const apparent=star.direction.clone().multiplyScalar(range).addScaledVector(axis,-displacement).normalize().multiplyScalar(72);
        attr.setXYZ(star.index,apparent.x,apparent.y,apparent.z);
        attr.addUpdateRange(star.index*3,3);
      }
      attr.needsUpdate=true;
    };
    root.userData.alpha=alpha;root.userData.count=rows.length;assetReady();
  }).catch(reportError);
  return root;
}
