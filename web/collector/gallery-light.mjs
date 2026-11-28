import * as T from 'three';

// Blender's studio.exr by Greg Zaal / Poly Haven (CC0), downsampled to
// linear RGBA half floats, bottom row first. Retains highlights above white.
export function galleryLight(renderer, scene, redraw) {
  renderer.toneMapping=T.AgXToneMapping;
  renderer.toneMappingExposure=1.14;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=T.PCFShadowMap;
  const key=new T.DirectionalLight(0xffedda,2.6);
  key.castShadow=true;
  key.shadow.mapSize.set(1024,1024);
  key.shadow.radius=2;
  scene.add(key,key.target,new T.HemisphereLight(0xc6d8f2,0x806f60,.50));
  fetch(new URL('./studio.rgba16f',import.meta.url)).then(async response=>{
    if(!response.ok)return;
    const pixels=new Uint16Array(await response.arrayBuffer());
    const hdr=new T.DataTexture(pixels,256,128,T.RGBAFormat,T.HalfFloatType);
    hdr.mapping=T.EquirectangularReflectionMapping;
    hdr.colorSpace=T.LinearSRGBColorSpace;
    hdr.needsUpdate=true;
    const pmrem=new T.PMREMGenerator(renderer);
    scene.environment=pmrem.fromEquirectangular(hdr).texture;
    scene.environmentIntensity=.76;
    hdr.dispose();pmrem.dispose();redraw();
  }).catch(()=>{}); // Direct and hemispherical lights also work offline without the map.
  return (center,radius)=>{
    const r=Math.max(.001,radius)*1.06;
    key.target.position.copy(center);
    key.position.copy(center).addScaledVector(new T.Vector3(-.72,1.1,.86).normalize(),r*3);
    const camera=key.shadow.camera;
    Object.assign(camera,{left:-r,right:r,top:r,bottom:-r,near:r,far:5*r});
    camera.updateProjectionMatrix();
    key.shadow.normalBias=.00012*r;
    key.shadow.bias=-.00010;
    renderer.shadowMap.needsUpdate=true;
  };
}
