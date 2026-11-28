// Lossless meshopt encode after per-axis signed-16 position quantization.
// Decode and compare every compressed buffer view before publishing the GLB.
const fs=require('fs'), path=require('path');
const {MeshoptEncoder:E,MeshoptDecoder:D}=require('meshoptimizer');
const validator=require('gltf-validator');
async function main(){
 await Promise.all([E.ready,D.ready]);
 const dir=process.argv[2],file=process.argv[3];
 const g=JSON.parse(fs.readFileSync(path.join(dir,'web.json'))), raw=fs.readFileSync(path.join(dir,'web.bin'));
 const chunks=[];let used=0, fallback=0;
 function append(data){let off=used;chunks.push(data);used+=data.length;let p=(4-used%4)%4;if(p){chunks.push(Buffer.alloc(p));used+=p;}return off;}
 const access=new Map(g.accessors.map(a=>[a.bufferView,a]));
 for(const [id,v] of g.bufferViews.entries()){
  const src=raw.subarray(v.byteOffset,v.byteOffset+v.byteLength),a=access.get(id);
  if(!a){v.byteOffset=append(src);continue;}
  let s=v.byteStride||(a.componentType===5123?2:4);
  let mode=v.target===34963?'TRIANGLES':'ATTRIBUTES';
  const enc=E.encodeGltfBuffer(src,a.count,s,mode);
  const result=new Uint8Array(src.length);D.decodeGltfBuffer(result,a.count,s,enc,mode);
  if(mode==='ATTRIBUTES' && Buffer.compare(src,result))throw Error('attribute decode '+id);
  if(mode==='TRIANGLES'){
   // Triangle codec permits cyclic rotations. Winding and ordered triangle sequence must agree.
   const T=s===2?Uint16Array:Uint32Array;
   const original=new T(Uint8Array.from(src).buffer),out=new T(result.buffer);
   for(let j=0;j<out.length;j+=3){
    if(![0,1,2].some(k=>[0,1,2].every(n=>original[j+(n+k)%3]===out[j+n])))throw Error('index decode '+id);
   }
  }
  v.extensions={EXT_meshopt_compression:{buffer:0,byteOffset:append(enc),byteLength:enc.length,byteStride:s,count:a.count,mode}};
  v.buffer=1;v.byteOffset=fallback;fallback+=(v.byteLength+3)&~3;
 }
 g.extensionsUsed.push('EXT_meshopt_compression');g.extensionsRequired.push('EXT_meshopt_compression');
 g.buffers=[{byteLength:used},{byteLength:fallback,extensions:{EXT_meshopt_compression:{fallback:true}}}];
 const json=Buffer.from(JSON.stringify(g));const jslen=(json.length+3)&~3;
 const hdr=Buffer.alloc(20);hdr.writeUInt32LE(0x46546c67,0);hdr.writeUInt32LE(2,4);hdr.writeUInt32LE(28+jslen+used,8);
 hdr.writeUInt32LE(jslen,12);hdr.writeUInt32LE(0x4e4f534a,16);
 const bin=Buffer.alloc(8);bin.writeUInt32LE(used,0);bin.writeUInt32LE(0x004e4942,4);
 const glb=Buffer.concat([hdr,json,Buffer.alloc(jslen-json.length,32),bin,...chunks]);fs.writeFileSync(file,glb);
 // Reopen the published file, decode its actual compressed views, then validate decoded accessors.
 const saved=fs.readFileSync(file),jsonLength=saved.readUInt32LE(12);
 const logical=JSON.parse(saved.subarray(20,20+jsonLength));
 const payload=saved.subarray(28+jsonLength);
 const pieces=[];let logicalSize=0;
 for(const view of logical.bufferViews){
  const ext=view.extensions?.EXT_meshopt_compression;
  let data;
  if(ext){
   data=Buffer.alloc(view.byteLength);
   D.decodeGltfBuffer(data,ext.count,ext.byteStride,payload.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength),ext.mode);
   delete view.extensions;
  }else data=payload.subarray(view.byteOffset,view.byteOffset+view.byteLength);
  view.buffer=0;view.byteOffset=logicalSize;pieces.push(data);logicalSize+=data.length;
  const align=(4-logicalSize%4)%4;pieces.push(Buffer.alloc(align));logicalSize+=align;
 }
 logical.buffers=[{byteLength:logicalSize,uri:'geometry.bin'}];
 for(const key of ['extensionsUsed','extensionsRequired'])logical[key]=logical[key].filter(k=>k!=='EXT_meshopt_compression');
 const decoded=Buffer.concat(pieces);
 const v=await validator.validateString(JSON.stringify(logical),{maxIssues:40,externalResourceFunction:()=>Promise.resolve(new Uint8Array(decoded))});
 fs.writeFileSync(file.replace('.glb','_validation.json'),JSON.stringify({decodedMeshoptViews:access.size,logicalAccessorIssues:v.issues},null,2));
 if(v.issues.numErrors)throw Error(JSON.stringify(v.issues.messages.slice(0,4)));
}
main().catch(e=>{console.error(e);process.exit(1)});
