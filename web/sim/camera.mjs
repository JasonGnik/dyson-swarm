import * as T from 'three';
import {V} from './optics.mjs';
// A cubic approach in camera space. Both endpoints can move with a worker body.
export class CameraMove {
  constructor(){this.end=0;}
  begin(eye,look){
    this.eye=eye.clone();this.look=look.clone();
    this.start=performance.now();this.end=this.start+(matchMedia('(prefers-reduced-motion: reduce)').matches?0:1250);
  }
  apply(camera,target,eye,look,now){
    if(this.end>now){
      const t=T.MathUtils.smootherstep(now,this.start,this.end);
      const swing=V().subVectors(this.eye,eye).cross(camera.up).multiplyScalar(.13);
      const spline=new T.CubicBezierCurve3(this.eye,this.eye.clone().add(swing),eye.clone().addScaledVector(swing,.42),eye);
      camera.position.copy(spline.getPoint(t));target.lerpVectors(this.look,look,t);
    }else{camera.position.copy(eye);target.copy(look);}
    camera.lookAt(target);camera.updateMatrixWorld();
  }
}
