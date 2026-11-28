import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from '../collector/vendor/meshoptimizer/meshopt_decoder.module.js';
import {up,assetReady} from './optics.mjs';

const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),cache=new Map();
const smooth=T.MathUtils.smoothstep;
const vertex=new T.Vector3(),object=new T.Object3D(),clip=new T.Vector3(),vp=new T.Matrix4();
const tangent=new T.Vector3(),binormal=new T.Vector3(),basis=new T.Matrix4();
const color=new T.Color(),white=new T.Color(1,1,1);
// One sparse buffer per material per LOD. Matrix slots are compacted as
// articles enter/leave the frustum. Pixel coverage drives the overlap bands.
export class Population {
  constructor(parent,name,capacity,tone){
    this.name=name;this.capacity=capacity;this.group=new T.Group();parent.add(this.group);
    this.xyz=new Float32Array(capacity*3);this.fades=new Float32Array(capacity);
    this.diam=new Float32Array(capacity);this.cols=new Float32Array(capacity*3);
    this.tone=new T.Color(tone);this.levels=[];this.stats={near:0,mid:0,far:0};
    const g=new T.BufferGeometry();
    for(const [key,data,n] of [['position',this.xyz,3],['strength',this.fades,1],['diam',this.diam,1],['color',this.cols,3]])
      g.setAttribute(key,new T.BufferAttribute(data,n).setUsage(T.DynamicDrawUsage));
    this.points=new T.Points(g,new T.ShaderMaterial({transparent:true,vertexColors:true,depthWrite:false,blending:T.AdditiveBlending,
      vertexShader:`attribute float strength,diam;varying vec3 c;varying float a;void main(){c=color;a=strength;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=diam;}`,
      fragmentShader:`varying vec3 c;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c,a*exp(-3.*r*r)*(1.-smoothstep(.72,1.,r)));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`}));
    this.points.frustumCulled=false;this.group.add(this.points);g.setDrawRange(0,0);
  }
  load(){
    if(this.loading)return;
    if(!cache.has(this.name))cache.set(this.name,loader.loadAsync('assets/'+this.name+'.glb'));
    this.loading=cache.get(this.name).then(glb=>{
      this.levels=glb.scenes.map((root,level)=>{
        const items=[],limit=level===0?Math.min(this.capacity,this.name==='collector'?1:this.name==='tile'?2:4):this.capacity;
        const opacity=new T.InstancedBufferAttribute(new Float32Array(limit),1).setUsage(T.DynamicDrawUsage);
        root.traverse(node=>{
          if(!node.isMesh)return;
          const geometry=node.geometry.clone(),mat=node.material.clone();
          geometry.setAttribute('lodOpacity',opacity);
          // Screen-door coverage keeps the depth ordering of reflective films
          // and avoids sorting thousands of partially transparent instances.
          mat.onBeforeCompile=shader=>{
            // Tiny facets can interpolate opposite normals to zero. Keep a single
            // undefined half-float texel from contaminating the entire bloom pyramid.
            shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
              'if(any(isnan(outgoingLight))||any(isinf(outgoingLight)))outgoingLight=diffuseColor.rgb*.16;\n#include <opaque_fragment>');
            if(this.name==='tile'&&level===0&&/aluminium front|Steering mirror|selective emitter/i.test(mat.name)){
              // The tile mesh is one kilometre across. Integrate the 10 m
              // repeat over a fragment footprint as the folds recede from view.
              shader.vertexShader='varying vec2 bayPosition;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbayPosition=position.xz*100.;');
              shader.fragmentShader='varying vec2 bayPosition;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
                #include <color_fragment>
                vec2 footprint=max(fwidth(bayPosition),vec2(.001));
                vec2 dist=abs(fract(bayPosition+.5)-.5);
                vec2 joint=1.-smoothstep(vec2(.018),vec2(.018)+footprint*.6,dist);
                float resolved=1.-smoothstep(.42,1.25,max(footprint.x,footprint.y));
                float fold=sin(6.2831853*bayPosition.x)*.055;
                diffuseColor.rgb*=1.+resolved*(fold-.32*max(joint.x,joint.y));
              `);
            }
            shader.vertexShader='attribute float lodOpacity; varying float coverage;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncoverage=lodOpacity;');
            shader.fragmentShader='varying float coverage;\n'+shader.fragmentShader.replace('#include <alphatest_fragment>','#include <alphatest_fragment>\nif('+ (level===0?'':'1.0-') +'fract(dot(vec2(.754877666,.569840296),gl_FragCoord.xy))>coverage)discard;');
          };
          if(mat.name?.includes('atlas')||mat.map){mat.polygonOffset=true;mat.polygonOffsetFactor=-1;mat.polygonOffsetUnits=-1;}
          const mesh=new T.InstancedMesh(geometry,mat,limit);mesh.count=0;mesh.frustumCulled=false;
          mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);this.group.add(mesh);items.push(mesh);
        });
        return {items,opacity,limit,count:0};
      });
      this.ready=true;assetReady();
    });
  }
  update(camera,height,positions,first,count,span,{status,tint,directions,planeNormals,focus=first}={}){
    const group=this.group;
    group.updateWorldMatrix(true,false);
    vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(group.matrixWorld);
    const focal=height/(2*Math.tan(T.MathUtils.degToRad(camera.fov/2)));
    // Spend the near budget on the largest visible articles, irrespective of the
    // worker array order. No sorting of the full orbital sample is needed.
    const nearIDs=[],slots=this.levels[0]?.limit||0;
    if(slots)for(let j=0;j<count;j++){
      const i=first+j;if(status?.[i]===3)continue;
      vertex.fromArray(positions,3*i);
      const w=vertex.x*vp.elements[3]+vertex.y*vp.elements[7]+vertex.z*vp.elements[11]+vp.elements[15];
      if(w<=0||span*focal/w<40)continue;
      clip.copy(vertex).applyMatrix4(vp);if(Math.abs(clip.x)>1.08||Math.abs(clip.y)>1.08||Math.abs(clip.z)>1)continue;
      const priority=i===focus?0:w;
      if(nearIDs.length===slots&&priority>=nearIDs[slots-1].depth)continue;
      nearIDs.push({id:i,depth:priority});nearIDs.sort((a,b)=>a.depth-b.depth);nearIDs.length=Math.min(slots,nearIDs.length);
    }
    const detailed=new Set(nearIDs.map(x=>x.id));
    let far=0,focusLOD=null;
    for(const l of this.levels)l.count=0;
    for(let j=0;j<count;j++){
      const i=first+j;if(status?.[i]===3)continue;
      vertex.fromArray(positions,3*i);
      const depth=-(vertex.x*vp.elements[3]+vertex.y*vp.elements[7]+vertex.z*vp.elements[11]+vp.elements[15]);
      if(depth>=0)continue;
      clip.copy(vertex).applyMatrix4(vp);
      if(Math.abs(clip.x)>1.12||Math.abs(clip.y)>1.15||clip.z>1)continue;
      const pixels=span*focal/(-depth),high=smooth(pixels,40,88),mid=smooth(pixels,8,18);
      if(pixels>8&&!this.loading)this.load();
      const near=this.levels[0],medium=this.levels[1];
      const hi=detailed.has(i)?high:0,md=medium?mid*(1-hi):0;
      if(i===focus)focusLOD={near:hi,mid:md,far:1-hi-md,pixels};
      color.copy(this.tone);if(tint)tint(i,color);
      if(hi+md<.999){
        vertex.toArray(this.xyz,3*far);color.toArray(this.cols,3*far);
        this.fades[far]=(1-hi-md)*(.24+.52*((i*97%181)/181));
        this.diam[far]=Math.min(3.3,1.15+pixels*.36);far++;
      }
      if(!(hi||md))continue;
      const direction=directions?object.up.fromArray(directions,3*j):object.up.copy(vertex).negate();
      direction.normalize();
      if(planeNormals){
        // Y faces the Sun. X follows the prograde tangent in the launch plane.
        tangent.crossVectors(direction,planeNormals[j%planeNormals.length]).normalize();
        binormal.crossVectors(tangent,direction);
        object.quaternion.setFromRotationMatrix(basis.makeBasis(tangent,direction,binormal));
      }else object.quaternion.setFromUnitVectors(up,direction);
      object.position.copy(vertex);object.scale.setScalar(span);object.updateMatrix();
      for(const [level,alpha] of [[near,hi],[medium,md]]){
        if(!alpha)continue;
        const k=level.count++;level.opacity.setX(k,alpha);
        for(const mesh of level.items){
          mesh.setMatrixAt(k,object.matrix);
          if(tint||mesh.instanceColor)mesh.setColorAt(k,tint?color:white);
        }
      }
    }
    for(const level of this.levels){
      level.opacity.needsUpdate=true;
      for(const mesh of level.items){mesh.count=level.count;mesh.visible=!!level.count;mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;}
    }
    const g=this.points.geometry;g.setDrawRange(0,far);
    for(const a of Object.values(g.attributes))a.needsUpdate=true;
    this.stats={near:this.levels[0]?.count||0,mid:this.levels[1]?.count||0,far,focus:focusLOD};
  }
}

export function studio(scene){
  // Broad grazing reflections retain the contrast of dark PV glass and foil.
  const c=document.createElement('canvas');c.width=256;c.height=128;
  const ctx=c.getContext('2d'),g=ctx.createLinearGradient(0,0,0,128);
  for(const [y,col] of [[0,'#87838c'],[.28,'#50586a'],[.44,'#1a1c28'],[.49,'#c3b299'],[.53,'#6e5f52'],[.62,'#181b26'],[1,'#6d7383']])g.addColorStop(y,col);
  ctx.fillStyle=g;ctx.fillRect(0,0,256,128);ctx.fillStyle='#f9e7c4';ctx.fillRect(38,35,38,14);
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.mapping=T.EquirectangularReflectionMapping;
  scene.environment=tex;scene.environmentIntensity=.95;
  scene.add(new T.HemisphereLight(0xc0d5f7,0xd9aa74,1.35));
  const sun=new T.PointLight(0xffe4b2,2.3,0,0);scene.add(sun);return sun;
}
