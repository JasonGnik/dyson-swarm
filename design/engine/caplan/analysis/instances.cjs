// Decode the shipped meshopt GPU transform streams, including the extension the validator skips.
const fs = require('fs');
const path = require('path');
const base = process.argv[2] || path.resolve(__dirname, '..', 'exports');
const {MeshoptDecoder} = require(path.resolve(__dirname, '../../../swarm/satellite/v2/cad/node_modules/meshoptimizer'));
async function check() {
    await MeshoptDecoder.ready;
    const raw = fs.readFileSync(path.join(base,'caplan_overall.glb'));
    const jsonSize = raw.readUInt32LE(12);
    const gltf = JSON.parse(raw.subarray(20,20+jsonSize));
    const binary = raw.subarray(28+jsonSize);
    function floats(id) {
        const a=gltf.accessors[id];
        const view=gltf.bufferViews[a.bufferView], e=view.extensions.EXT_meshopt_compression;
        if(a.componentType!==5126) throw Error('Unexpected transform encoding');
        const bytes=new Uint8Array(view.byteLength);
        MeshoptDecoder.decodeGltfBuffer(bytes,e.count,e.byteStride,binary.subarray(e.byteOffset,e.byteOffset+e.byteLength),e.mode);
        return new Float32Array(bytes.buffer);
    }
    const counts={}, bounds=[Infinity,-Infinity];
    let normError=0,fieldBanks=0;
    for(const scene of gltf.scenes){
        const group=gltf.nodes[scene.nodes[0]];
        if (group.extras.profile === 'active') continue;
        for(const id of group.children){
            const n=gltf.nodes[id], a=n.extensions.EXT_mesh_gpu_instancing.attributes;
            const tr=floats(a.TRANSLATION),sc=floats(a.SCALE),qr=floats(a.ROTATION),count=tr.length/3;
            if(sc.length!==3*count || qr.length!==4*count || count!==n.extras.occurrences) throw Error(n.name);
            if(n.extras.banks_per_sample) fieldBanks+=count*n.extras.banks_per_sample;
            else counts[n.name]=count;
            for(let i=0;i<count;i++){
                const q=Array.from(qr.subarray(i*4,i*4+4)),s=sc.subarray(i*3,i*3+3),t=tr.subarray(i*3,i*3+3);
                if(![...q,...s,...t].every(Number.isFinite)||Math.min(...s)<=0)throw Error('Invalid transform '+n.name);
                normError=Math.max(normError,Math.abs(Math.hypot(...q)-1));
                if(n.name==='Continuous composite longeron'){
                    const axialX=2*(q[0]*q[2]+q[3]*q[1])*s[2];
                    bounds[0]=Math.min(bounds[0],t[0]-Math.abs(axialX));
                    bounds[1]=Math.max(bounds[1],t[0]+Math.abs(axialX));
                }
            }
        }
    }
    console.log(JSON.stringify({counts,span_m:bounds[1]-bounds[0],normError,fieldBanks}));
}
check().catch(err=>{console.error(err);process.exit(1);});
