// Bake installed CAD transforms once. Whole articles can then be instanced per material.
// Retain the source triangles, PBR materials and UV atlases in the near release.
import fs from 'node:fs';
import {Matrix4, Matrix3, Vector3, Quaternion, Box3} from '../../../web/collector/vendor/three/runtime/three.core.js';
import meshopt from '../../swarm/satellite/v2/cad/node_modules/meshoptimizer/index.js';
const {MeshoptDecoder:decoder,MeshoptEncoder:encoder}=meshopt;
await Promise.all([decoder.ready,encoder.ready]);
const web=new URL('../../../web/',import.meta.url);
function read(path) {
  const file=fs.readFileSync(new URL(path,web)), length=file.readUInt32LE(12);
  const doc=JSON.parse(file.subarray(20,20+length)),bin=file.subarray(28+length);
  const views=doc.bufferViews.map(v=>{
    const e=v.extensions?.EXT_meshopt_compression;
    if(!e)return bin.subarray(v.byteOffset,v.byteOffset+v.byteLength);
    const data=new Uint8Array(v.byteLength);
    decoder.decodeGltfBuffer(data,e.count,e.byteStride,bin.subarray(e.byteOffset,e.byteOffset+e.byteLength),e.mode,e.filter);
    return data;
  });
  const access=doc.accessors.map(a=>{
    const view=doc.bufferViews[a.bufferView],data=views[a.bufferView];
    const ArrayType=({5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array,5121:Uint8Array})[a.componentType];
    const raw=new ArrayType(data.buffer,data.byteOffset+(a.byteOffset||0),Math.floor((data.byteLength-(a.byteOffset||0))/ArrayType.BYTES_PER_ELEMENT));
    const n=({VEC2:2,VEC3:3,VEC4:4,SCALAR:1})[a.type],stride=(view.byteStride||n*ArrayType.BYTES_PER_ELEMENT)/ArrayType.BYTES_PER_ELEMENT;
    return Array.from({length:a.count*n},(_,k)=>raw[Math.floor(k/n)*stride+k%n]/(a.normalized?(a.componentType===5122?32767:65535):1));
  });
  return {doc,views,access};
}
function bake(src,sceneIndex,name){
  const {doc,views,access}=src, parts=new Map(),bounds=new Box3();
  const pos=new Vector3(),normal=new Vector3();
  function append(p,m){
    if(!parts.has(p.material))parts.set(p.material,{position:[],normal:[],uv:[],index:[]});
    const part=parts.get(p.material),base=part.position.length/3, nm=new Matrix3().getNormalMatrix(m);
    const xyz=access[p.attributes.POSITION],norm=access[p.attributes.NORMAL],uv=access[p.attributes.TEXCOORD_0];
    for(let j=0;j<xyz.length;j+=3){
      pos.fromArray(xyz,j).applyMatrix4(m);bounds.expandByPoint(pos);
      part.position.push(pos.x,pos.y,pos.z);normal.fromArray(norm,j).applyMatrix3(nm).normalize();part.normal.push(normal.x,normal.y,normal.z);
      if(uv)part.uv.push(uv[j/3*2],uv[j/3*2+1]);
    }
    for(const i of access[p.indices])part.index.push(i+base);
  }
  function visit(index,parent){
    const node=doc.nodes[index],world=parent.clone();
    if(node.matrix)world.multiply(new Matrix4().fromArray(node.matrix));
    if(node.mesh!==undefined){
      const attrs=node.extensions?.EXT_mesh_gpu_instancing?.attributes;
      const mesh=doc.meshes[node.mesh];
      if(attrs){
        const tr=access[attrs.TRANSLATION],rot=access[attrs.ROTATION],scale=access[attrs.SCALE];
        for(let i=0;i<tr.length/3;i++){
          const m=new Matrix4().compose(new Vector3().fromArray(tr,3*i),new Quaternion().fromArray(rot,4*i),new Vector3().fromArray(scale,3*i)).premultiply(world);
          for(const p of mesh.primitives)append(p,m);
        }
      }else for(const p of mesh.primitives)append(p,world);
    }
    for(const ch of node.children||[])visit(ch,world);
  }
  for(const n of doc.scenes[sceneIndex].nodes)visit(n,new Matrix4());
  const center=bounds.getCenter(new Vector3()).toArray(),size=bounds.getSize(new Vector3()).toArray(),span=Math.max(...size);
  for(const p of parts.values())for(let k=0;k<p.position.length;k++)p.position[k]=(p.position[k]-center[k%3])/span;
  const extension='EXT_meshopt_compression';
  const g={asset:{version:'2.0',generator:'Installed CAD render LOD',extras:{source:doc.asset.generator,size_m:size}},extensionsUsed:[extension],extensionsRequired:[extension],
    scenes:[],nodes:[],meshes:[],materials:doc.materials,bufferViews:[],accessors:[]};
  const chunks=[];let bytes=0,fallback=0;
  function store(data){const off=bytes;chunks.push(data);bytes+=data.byteLength;const pad=(4-bytes%4)%4;chunks.push(Buffer.alloc(pad));bytes+=pad;return off;}
  if(doc.images){
    g.textures=doc.textures;g.samplers=doc.samplers;
    g.images=doc.images.map(im=>{const data=views[im.bufferView];return {...im,bufferView:g.bufferViews.push({buffer:0,byteOffset:store(data),byteLength:data.length})-1};});
  }
  function attribute(list,n,index=false,position=false){
    const array=index?Uint32Array.from(list):Float32Array.from(list);
    const count=array.length/n,stride=n*4,mode=index?'TRIANGLES':'ATTRIBUTES';
    const data=encoder.encodeGltfBuffer(new Uint8Array(array.buffer),count,stride,mode);
    const v={buffer:1,byteOffset:fallback,byteLength:array.byteLength,extensions:{[extension]:{buffer:0,byteOffset:store(data),byteLength:data.byteLength,byteStride:stride,count,mode}}};
    fallback+=array.byteLength;
    const a={bufferView:g.bufferViews.push(v)-1,componentType:index?5125:5126,count,type:['','SCALAR','VEC2','VEC3'][n]};
    if(position){a.min=[Infinity,Infinity,Infinity];a.max=[-Infinity,-Infinity,-Infinity];for(let k=0;k<list.length;k++){const j=k%3;a.min[j]=Math.min(a.min[j],array[k]);a.max[j]=Math.max(a.max[j],array[k]);}}
    return g.accessors.push(a)-1;
  }
  for(const lod of ['Near','Mid']){
    const primitives=[];
    for(const [material,source] of parts){
      const p=lod==='Near'?source:cluster(source,name==='tile'?7:12);
      if(!p.index.length)continue;
      const attributes={POSITION:attribute(p.position,3,false,true),NORMAL:attribute(p.normal,3)};
      if(p.uv.length)attributes.TEXCOORD_0=attribute(p.uv,2);
      primitives.push({material,attributes,indices:attribute(p.index,1,true)});
    }
    const mesh=g.meshes.push({name:name+lod,primitives})-1;
    g.scenes.push({name:lod,nodes:[g.nodes.push({mesh})-1]});
  }
  g.buffers=[{byteLength:bytes},{byteLength:fallback,extensions:{[extension]:{fallback:true}}}];
  const json=Buffer.from(JSON.stringify(g)),len=(json.length+3)&~3,header=Buffer.alloc(20),bh=Buffer.alloc(8);
  [0x46546c67,2,28+len+bytes,len,0x4e4f534a].forEach((v,i)=>header.writeUInt32LE(v,i*4));bh.writeUInt32LE(bytes);bh.writeUInt32LE(0x004e4942,4);
  fs.writeFileSync(new URL('sim/assets/'+name+'.glb',web),Buffer.concat([header,json,Buffer.alloc(len-json.length,32),bh,...chunks]));
  console.log(name,size,bytes,g.meshes.map(m=>m.primitives.reduce((n,p)=>n+g.accessors[p.indices].count/3,0)));
}
// Collapse subpixel groups by material while preserving the occupied surface.
function cluster(p,resolution){
  const result={position:[],normal:[],uv:[],index:[]},remap=[],cells=new Map(),counts=[],triangles=new Set();
  for(let k=0;k<p.position.length;k+=3){
    const key=p.position.slice(k,k+3).map(v=>Math.round(v*resolution)).join('/');
    if(!cells.has(key)){cells.set(key,counts.length);counts.push(0);result.position.push(0,0,0);result.normal.push(0,0,0);if(p.uv.length)result.uv.push(0,0);}
    const id=cells.get(key);counts[id]++;remap.push(id);
    for(let j=0;j<3;j++){result.position[id*3+j]+=p.position[k+j];result.normal[id*3+j]+=p.normal[k+j];}
    if(p.uv.length)for(let j=0;j<2;j++)result.uv[2*id+j]+=p.uv[k/3*2+j];
  }
  counts.forEach((n,i)=>{const l=Math.hypot(...result.normal.slice(3*i,3*i+3))||1;for(let j=0;j<3;j++){result.position[3*i+j]/=n;result.normal[3*i+j]/=l;}if(result.uv.length)for(let j=0;j<2;j++)result.uv[2*i+j]/=n;});
  for(let k=0;k<p.index.length;k+=3){
    const ids=p.index.slice(k,k+3).map(i=>remap[i]),key=ids.join('/');
    if(new Set(ids).size===3&&!triangles.has(key)){result.index.push(...ids);triangles.add(key);}
  }
  return result;
}
bake(read('collector/collector_v2_light.glb'),0,'collector');
bake(read('engine/engine_bay.glb'),0,'tile');
const active=read('caplan/active_control.glb');
['relay','receiver','shepherd'].forEach((name,i)=>bake(active,i,name));
