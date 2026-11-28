// Reopen the served buffer and validate GPU instance streams which the Khronos validator skips.
const fs=require('fs'),path=require('path');
const base=path.resolve(__dirname,'..','exports');
const {MeshoptDecoder}=require(path.resolve(base,'../../../swarm/satellite/v2/cad/node_modules/meshoptimizer'));
async function run(){
 await MeshoptDecoder.ready;
 let all={};
 for(const file of ['engine_cap','engine_ring','engine_bay','engine_detail']){
  const bytes=fs.readFileSync(path.join(base,file+'.glb')),size=bytes.readUInt32LE(12);
  const g=JSON.parse(bytes.subarray(20,20+size)), payload=bytes.subarray(28+size);
  function floats(id){
   const a=g.accessors[id],v=g.bufferViews[a.bufferView],e=v.extensions.EXT_meshopt_compression;
   if(a.componentType!==5126)throw Error('expected float transform');
   const decoded=new Uint8Array(v.byteLength);
   MeshoptDecoder.decodeGltfBuffer(decoded,e.count,e.byteStride,payload.subarray(e.byteOffset,e.byteOffset+e.byteLength),e.mode);
   return new Float32Array(decoded.buffer);
  }
  let count=0,detMin=Infinity,quatError=0,maxCapRadiusError=0,inner=Infinity,outer=-Infinity;
  for(const node of g.nodes){
   const ext=node.extensions?.EXT_mesh_gpu_instancing;
   if(!ext)continue;
   const tr=floats(ext.attributes.TRANSLATION),rot=floats(ext.attributes.ROTATION),sc=floats(ext.attributes.SCALE);
   const n=tr.length/3;
   if(n!==node.extras.occurrences || rot.length!==4*n || sc.length!==3*n)throw Error('instance counts '+node.name);
   for(let i=0;i<n;i++){
    const v=Array.from(tr.slice(i*3,i*3+3)),q=Array.from(rot.slice(i*4,i*4+4)),s=Array.from(sc.slice(i*3,i*3+3));
    if(![...v,...q,...s].every(Number.isFinite)||s.some(x=>x<=0))throw Error('bad transform '+node.name);
    detMin=Math.min(detMin,s[0]*s[1]*s[2]);quatError=Math.max(quatError,Math.abs(Math.hypot(...q)-1));
    if(file==='engine_cap'){
     const rad=Math.hypot(...v);
     maxCapRadiusError=Math.max(maxCapRadiusError,Math.abs(rad-.688*149.5978707));
     if(v[2]<0)throw Error('sector south of equator');
    }
    if(file==='engine_bay' && node.name.startsWith('Front dielectric')){
     // The film rotates about X only at the outer product level. Local fold half-width projects onto X.
     const w=Math.abs((1-2*(q[1]**2+q[2]**2))*s[0]);
     inner=Math.min(inner,v[0]-w);outer=Math.max(outer,v[0]+w);
    }
   }
   count+=n;
  }
  all[file]={gpu_instances:count,largest_quaternion_norm_error:quatError,minimum_scale_determinant:count?detMin:null,
   cap_max_sector_centre_radius_error_model_m:maxCapRadiusError,film_x_span_m:Number.isFinite(outer)?outer-inner:null};
 }
 process.stdout.write(JSON.stringify(all));
}
run().catch(e=>{console.error(e);process.exit(1)});
