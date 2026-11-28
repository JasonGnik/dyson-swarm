// Blender 4.2 lacks the required Meshopt importer. Decode the original GLB's
// views without altering the signed-16 positions, UV repeat or node matrices.
const fs = require('node:fs');
const path = require('node:path');

async function decode() {
  const { MeshoptDecoder } = await import('../../../../web/collector/vendor/meshoptimizer/meshopt_decoder.module.js');
  await MeshoptDecoder.ready;
  const base = path.resolve(__dirname, '..');
  const work = path.join(base, '.work/runB');
  fs.mkdirSync(work, {recursive:true});
  const key = process.argv[2];
  const glb = fs.readFileSync(path.join(base, 'exports', key+'.glb'));
  const length = glb.readUInt32LE(12);
  const doc = JSON.parse(glb.subarray(20, 20+length));
  const data = glb.subarray(28+length);
  const chunks = [];
  let offset = 0;
  for (const view of doc.bufferViews) {
    const ext = view.extensions?.EXT_meshopt_compression;
    let chunk;
    if (ext) {
      chunk = Buffer.alloc(view.byteLength);
      MeshoptDecoder.decodeGltfBuffer(chunk, ext.count, ext.byteStride,
        data.subarray(ext.byteOffset, ext.byteOffset+ext.byteLength), ext.mode);
    } else chunk = data.subarray(view.byteOffset, view.byteOffset+view.byteLength);
    view.byteOffset = offset;
    chunks.push(chunk);
    offset += chunk.length;
  }
  fs.writeFileSync(path.join(work, key+'.bin'), Buffer.concat(chunks));
  fs.writeFileSync(path.join(work, key+'.json'), JSON.stringify(doc));
}
decode().catch(e => {console.error(e); process.exitCode = 1;});
