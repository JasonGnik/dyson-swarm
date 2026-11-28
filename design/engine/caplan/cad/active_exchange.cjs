// Append D inspection scenes to the historical exchanges. Revalidate decoded arrays.
const fs = require('fs');
const path = require('path');
const {execFileSync} = require('child_process');
const supplier = path.resolve(__dirname, '../../../swarm/satellite/v2/cad');
const {MeshoptDecoder} = require(path.join(supplier, 'node_modules/meshoptimizer'));
const ex = path.resolve(__dirname, '../exports');

function read(name) {
    const bytes = fs.readFileSync(name);
    const n = bytes.readUInt32LE(12);
    return [JSON.parse(bytes.subarray(20,20+n)), bytes.subarray(28+n)];
}

async function append(name) {
    const [d, oldBin] = read(path.join(ex,'run_C',name+'.glb'));
    const [newDoc, newBin] = read(path.join(ex,'active_control.glb'));
    const nodeBase=d.nodes.length, viewBase=d.bufferViews.length, meshBase=d.meshes.length;
    const accessorBase=d.accessors.length, materialBase=d.materials.length;
    const chunks=[];
    let offset=0;
    for (const [source,bin] of [[d,oldBin],[newDoc,newBin]]) {
        for (const view of source.bufferViews) {
            const ext=view.extensions.EXT_meshopt_compression;
            const raw=Buffer.alloc(view.byteLength);
            MeshoptDecoder.decodeGltfBuffer(raw,ext.count,ext.byteStride,
                bin.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength),ext.mode);
            delete view.extensions;
            view.buffer=0;
            view.byteOffset=offset;
            const padding=Buffer.alloc((4-raw.length%4)%4);
            chunks.push(raw,padding);
            offset+=raw.length+padding.length;
        }
    }
    for(const a of newDoc.accessors) a.bufferView+=viewBase;
    for(const mesh of newDoc.meshes) for(const p of mesh.primitives) {
        for(const k in p.attributes) p.attributes[k]+=accessorBase;
        p.material+=materialBase;
        p.indices+=accessorBase;
    }
    for(const n of newDoc.nodes) {
        if('mesh' in n) n.mesh+=meshBase;
        if(n.children) n.children=n.children.map(id=>id+nodeBase);
        n.extras.profile='active';
    }
    for(const s of newDoc.scenes) s.nodes=s.nodes.map(id=>id+nodeBase);
    for(const k of ['nodes','meshes','materials','accessors','bufferViews','scenes']) d[k].push(...newDoc[k]);
    for(const k of ['extensionsRequired','extensionsUsed']) d[k]=d[k].filter(x=>x!=='EXT_meshopt_compression');
    d.buffers=[{byteLength:offset}];
    d.asset.extras.active_step_sources=newDoc.asset.extras.step_sources;
    const work=fs.mkdtempSync(path.join(__dirname,'exchange-d-'));
    try {
        fs.writeFileSync(path.join(work,'web.json'),JSON.stringify(d));
        fs.writeFileSync(path.join(work,'web.bin'),Buffer.concat(chunks));
        execFileSync('node',[path.join(supplier,'pack.cjs'),work,path.join(work,name+'.glb')]);
        for(const suffix of ['.glb','_validation.json']) fs.renameSync(path.join(work,name+suffix),path.join(ex,name+suffix));
    } finally {fs.rmSync(work,{recursive:true,force:true});}
}

(async()=>{
    await MeshoptDecoder.ready;
    for(const name of ['caplan_overall','caplan_modules']) await append(name);
})().catch(e=>{console.error(e);process.exitCode=1;});
