import * as T from 'three';
import {V,up} from './optics.mjs';

export class Outflow {
  constructor(parent,profile,solarRadius){
    this.profile=profile;this.solarRadius=solarRadius;this.root=new T.Group();parent.add(this.root);
    const seed=[];let hash=3345;const random=()=>((hash=Math.imul(hash,1664525)+1013904223>>>0)/4294967296);
    for(let i=0;i<1152;i++)seed.push(random(),random(),random(),random());
    const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));
    g.setAttribute('parcel',new T.InstancedBufferAttribute(new Float32Array(seed),4));
    this.uniforms={phase:{value:0},power:{value:0},velocityRatio:{value:1},spread:{value:Math.tan(profile.visuals.plume_envelope_half_angle_deg*Math.PI/180)},weight:{value:1}};
    this.jet=new T.Mesh(g,new T.ShaderMaterial({uniforms:this.uniforms,transparent:true,depthWrite:false,blending:T.AdditiveBlending,
      vertexShader:`attribute vec4 parcel;uniform float phase,spread,velocityRatio;varying vec2 st;varying float age,rand;
      void main(){age=fract(parcel.x+phase);rand=parcel.y;float z=age*3.85*velocityRatio;
      float phi=6.283185*parcel.z+age*2.;float w=(.077+spread*z)*sqrt(parcel.w)*(.72+.24*sin(14.*age));
      vec3 centre=vec3(w*cos(phi)+.045*sin(z*4.)*age,1.+z,w*sin(phi)+.033*sin(z*9.)*age);
      vec4 eye=modelViewMatrix*vec4(centre,1.);
      float radius=(.048+.40*age)*(.42+.8*parcel.y);
      eye.xy+=position.xy*radius*length(modelMatrix[0].xyz)*2.;
      gl_Position=projectionMatrix*eye;st=uv*2.-1.;}`,
      fragmentShader:`uniform float power,weight;varying vec2 st;varying float age,rand;
      void main(){float r2=dot(st,st);if(r2>1.)discard;
      float density=exp(-3.3*r2)*(1.-smoothstep(.5,1.,r2))*(1.-smoothstep(.54,1.,age));
      // Illustrative cooling continuum. Scattered photospheric light dominates the footpoint.
      float kelvin=3200.+18800.*exp(-3.8*age);
      vec3 temp=mix(vec3(.69,.30,.12),vec3(.91,.85,.74),smoothstep(3200.,6500.,kelvin));
      temp=mix(temp,vec3(.29,.51,.90),smoothstep(6500.,17000.,kelvin));
      temp=mix(temp,vec3(.96,.72,.42),exp(-age*25.));
      gl_FragColor=vec4(temp,density*power*weight*(.024+.040*rand));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`}));
    this.jet.frustumCulled=false;this.jet.renderOrder=3;this.root.add(this.jet);
    this.emitters=[];
    for(let i=0;i<15;i++){
      const phi=i*2.399963,r=1.75+.7*random(),v=V(Math.cos(phi)*r,.8+.38*Math.sin(phi*2.3),Math.sin(phi)*r);
      this.emitters.push(v);
    }
    // Narrow cones carry a soft transverse density profile and decay at both ends.
    const positions=[],attrs=[],normals=[];
    for(const v of this.emitters.filter((_,i)=>i%2===0)){
      const end=V(0,1.01,0),axis=end.clone().sub(v).normalize(),u=V().crossVectors(axis,up).normalize(),w=V().crossVectors(axis,u);
      const at=(t,a)=>v.clone().lerp(end,t).addScaledVector(u,.032*(1.-.6*t)*Math.cos(a)).addScaledVector(w,.032*(1.-.6*t)*Math.sin(a));
      for(let j=0;j<8;j++){const a=j*Math.PI/4,b=(j+1)*Math.PI/4;
        for(const [t,k] of [[0,a],[1,a],[0,b],[0,b],[1,a],[1,b]]){positions.push(...at(t,k).toArray());attrs.push(t);normals.push(...u.clone().multiplyScalar(Math.cos(k)).addScaledVector(w,Math.sin(k)).toArray());}
      }
    }
    const beams=new T.BufferGeometry();beams.setAttribute('position',new T.Float32BufferAttribute(positions,3));beams.setAttribute('normal',new T.Float32BufferAttribute(normals,3));beams.setAttribute('along',new T.Float32BufferAttribute(attrs,1));
    this.beams=new T.Mesh(beams,new T.ShaderMaterial({uniforms:this.uniforms,transparent:true,depthWrite:false,side:T.FrontSide,blending:T.AdditiveBlending,
      vertexShader:'attribute float along;varying float f;varying vec3 n,v;void main(){f=along;n=normalMatrix*normal;vec4 e=modelViewMatrix*vec4(position,1.);v=-e.xyz;gl_Position=projectionMatrix*e;}',
      fragmentShader:`uniform float power,phase;varying float f;varying vec3 n,v;void main(){float soft=pow(abs(dot(normalize(n),normalize(v))),2.);gl_FragColor=vec4(.22,.83,1.,.72*soft*power*(.55+.45*sin(3.14159*f))*(.82+.18*cos(12.56637*(f-phase))));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`}));
    this.root.add(this.beams);
  }
  update(track,dir,radius,level){
    const fraction=Math.min(1,Math.abs(track.flow||0)/this.profile.escaping_material_kg_s);
    const budget=level==='low'?220:level==='medium'?570:1152;
    const count=Math.ceil(budget*Math.sqrt(fraction));
    this.jet.geometry.instanceCount=count;this.uniforms.power.value=Math.sqrt(fraction);
    this.uniforms.weight.value=1000/budget;
    const speed=track.speed||0,reference=this.profile.visuals.plume_terminal_m_s;
    this.uniforms.velocityRatio.value=speed/reference;
    const drawnLength=8*this.solarRadius*this.uniforms.velocityRatio.value;
    this.uniforms.phase.value=drawnLength>0?(track.t*speed/drawnLength)%1:0;
    this.root.quaternion.setFromUnitVectors(up,dir);
    this.root.scale.setScalar(radius);this.root.visible=!!track.active;
    return count;
  }
}
