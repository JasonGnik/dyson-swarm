// Oblique projection of the worker's ecliptic vectors. Different explicit
// scales keep Mercury, Neptune and the destination in the same field of view.
import {drawSource} from './plume.mjs';
import {dot} from './solar.mjs';
const TAU=2*Math.PI;
const palette=['#b9af9f','#edc789','#79d4e8','#ef9876','#d9b38c','#d6c497','#80c7c9','#849ee3'];

export class FlightView {
  constructor(canvas,p){
    this.canvas=canvas;this.p=p;this.ctx=canvas.getContext('2d');
    const [x,y]=p.mission_axis,h=Math.hypot(x,y);
    this.right=[x/h,y/h,0];this.depth=[-y/h,x/h,0];
    this.follow=true;this.close=false;this.trail=[];this.last=-Infinity;
    let seed=7401;
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    this.stars=Array.from({length:210},()=>[random(),random(),random()]);
  }
  reset(){this.trail=[];this.last=-Infinity;}
  project(v){return [dot(v,this.right),this.vertical*(-.48*dot(v,this.depth)+.877*v[2])];}
  draw(state){
    const canvas=this.canvas,ctx=this.ctx,w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w||!h)return;
    const ratio=Math.min(devicePixelRatio,2);
    if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){
      canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
    }
    ctx.setTransform(ratio,0,0,ratio,0,0);
    ctx.fillStyle='#09151f';ctx.fillRect(0,0,w,h);
    const compact=w<560, small=compact?9:11, t=state.track;
    for(const [x,y,l] of this.stars){
      ctx.fillStyle='rgba(173,203,214,'+(.15+.48*l)+')';
      ctx.fillRect(x*w,y*h,1+l*.6,1+l*.6);
    }
    this.vertical=t.active?-1:1;
    const scale=Math.min(w*.39,h*(this.follow?.69:.60));
    const local=v=>{
      const r=Math.hypot(...v), factor=scale*Math.log1p(3*r)/(Math.log1p(3*30)*(r||1));
      return this.project(v).map(q=>q*factor);
    };
    const routeScale=Math.min(w*.30,h*.29)/Math.max(4.37,t.x);
    const axis=this.project(t.axis), localSun=this.project(state.sun).map(v=>v*scale/6);
    const drift=axis.map(v=>v*t.x*routeScale);
    const origin=[w*(this.follow?.5:.46),h*(this.follow?.57:.53)];
    const center=origin.map((v,k)=>v+(this.follow?0:drift[k])+localSun[k]);
    const text=(str,x,y,color,size=small,align='left')=>{
      ctx.font=size+'px "Courier New", monospace';ctx.textAlign=align;
      ctx.lineWidth=3;ctx.strokeStyle='#09151f';ctx.strokeText(str,x,y);
      ctx.fillStyle=color;ctx.fillText(str,x,y);
    };
    const line=(points,color,width=1)=>{
      ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
      ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke();
    };
    const circle=(x,y,r,color)=>{
      ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.fillStyle=color;ctx.fill();
    };
    const pole=axis.map(v=>-(t.sign||(t.t<t.end/2?1:-1))*v);
    const source=(at,r,detail)=>{canvas.dataset.parcels=drawSource(ctx,at,r,pole,t,this.p.active,detail,this.p.R_sun_m);};
    if(t.active&&this.close){
      const r=Math.min(h*.142,w*.135);
      const at=[w*.48,h*(pole[1]<0?.63:.39)];
      source(at,r,true);
      text('Polar outflow',w*.07,h*.78,'#e6ecdf',compact?12:16);
      text((t.speed/1000).toFixed(0)+' km/s at infinity',w*.07,h*.83,'#a4dcec');
      text(t.flow.toExponential(2)+' kg/s',w*.07,h*.88,'#a4dcec');
      text('0.20 AU swarm · distances compressed',w-.04*w,h*.91,'#95aebb',small,'right');
      return;
    }
    canvas.dataset.parcels=0;
    if(t.t<this.last)this.reset();
    if(t.t>this.last){
      this.trail.push({x:t.x,sun:[...state.sun]});this.last=t.t;
      if(this.trail.length>360)this.trail=this.trail.filter((_,i)=>i%2===0||i===this.trail.length-1);
    }
    const pathPoint=(x,sun)=>{
      const reflex=this.project(sun);
      return origin.map((v,k)=>v+(x-(this.follow?t.x:0))*axis[k]*routeScale+reflex[k]*scale/6);
    };
    const path=this.trail.map(point=>pathPoint(point.x,point.sun));
    if(path.length>1)line(path,'#d6a563',2);
    if(t.x*routeScale>.12*w || t.x*routeScale>60){
      const [lx,ly]=pathPoint(0,[0,0,0]);
      circle(lx,ly,3,'#d6a563');text('Launch',lx-6,ly+17,'#d6b87d',small,'right');
    }
    const marks=[];
    for(let i=0;i<8;i++){
      const orbit=state.orbits[i],{a,e,P,Q}=orbit,beta=Math.sqrt(1-e*e);
      const pts=[];
      for(let j=0;j<=128;j++){
        const u=TAU*j/128,c=a*(Math.cos(u)-e),s=a*beta*Math.sin(u);
        const xy=local(P.map((v,k)=>v*c+Q[k]*s));
        pts.push(xy.map((v,k)=>v+center[k]));
      }
      line(pts,i%2?'#476473':'#375362');
      marks.push(local(state.planets[i]).map((v,k)=>v+center[k]));
    }
    // Destination bearing uses its actual vector relative to the travelling system.
    const target=this.project(this.p.mission_axis).map((v,k)=>v*4.37-axis[k]*t.x);
    const norm=Math.hypot(...target);
    const tx=target[0]/(norm||1),ty=target[1]/(norm||1);
    const dx=tx>=0?w-27-center[0]:center[0]-27;
    const dy=ty>=0?h-65-center[1]:center[1]-60;
    const reach=Math.max(0,Math.min(dx/(Math.abs(tx)||1e-9),dy/(Math.abs(ty)||1e-9)));
    const star=norm<1e-8?center:[center[0]+reach*tx,center[1]+reach*ty];
    const [sx,sy]=star;
    if(norm>1e-8){
      ctx.setLineDash([2,6]);line([center,star],'#7a8493');ctx.setLineDash([]);
    }
    line([[sx-6,sy],[sx+6,sy]],'#c6d9ff');line([[sx,sy-6],[sx,sy+6]],'#c6d9ff');circle(sx,sy,2.5,'#e3edff');
    const labelX=Math.min(w-10,Math.max(116,sx+7));
    text('Alpha Centauri',labelX,sy-11,'#d2e1ff',small,'right');
    text(t.remaining.toFixed(3)+' ly remaining',labelX,sy+16,'#aabdd1',small-1,'right');
    const [cx,cy]=center;
    const glow=ctx.createRadialGradient(cx,cy,0,cx,cy,24);
    glow.addColorStop(0,'#f7c478');glow.addColorStop(.25,'#c98e49aa');glow.addColorStop(1,'#f6b34f00');
    if(t.active)source(center,compact?7:11,false);
    else{circle(cx,cy,24,glow);circle(cx,cy,compact?4.5:6,'#ffe2a2');}
    const used=[];
    function label(name,x,y,color){
      const width=name.length*small*.62;
      const offsets=[[7,-6],[7,14],[-width-7,-7],[-width-7,15],[8,-20],[8,27]];
      for(const [dx,dy] of offsets){
        const left=Math.max(4,Math.min(w-width-4,x+dx)),base=y+dy;
        if(used.some(b=>left<b[2]+2&&left+width>b[0]-2&&base>b[1]&&base-small<b[3]))continue;
        text(name,left,base,color);used.push([left,base-small,left+width,base]);return;
      }
      text(name,x+7,y+31,color);
    }
    label('Sun',cx,cy,'#ffe2a2');
    marks.forEach(([x,y],i)=>{
      const r=[2.5,3.3,3.7,3,5.4,4.8,4.2,4.1][i]*(compact?.78:1);
      circle(x,y,r+1.5,'#0b1821');circle(x,y,r,palette[i]);
      if(i===5)line([[x-r*1.7,y+2.1],[x+r*1.7,y-2.1]],palette[i]);
      if(t.active){
        const f=this.project(state.forces[i+1]),mag=Math.hypot(...f);
        if(mag>0){
          const dx=f[0]/mag,dy=f[1]/mag,end=[x+dx*16,y+dy*16];
          line([[x+dx*r,y+dy*r],end],'#80d3bc',1.35);
          line([[end[0]-dx*5-dy*2,end[1]-dy*5+dx*2],end,[end[0]-dx*5+dy*2,end[1]-dy*5-dx*2]],'#80d3bc');
        }
      }
      label(this.p.planets[i].name,x,y,palette[i]);
    });
    if(t.active){
      text('↗ Planet control',15,h-61,'#91d4bd',small);
      text('◇ Comet shepherds · coverage modeled',15,h-43,'#91d4bd',small);
    }
    if(t.sign){
      const len=compact?49:72, mag=Math.hypot(...axis);
      const ux=t.sign*axis[0]/mag,uy=t.sign*axis[1]/mag;
      const x=cx+len*ux,y=cy+len*uy;
      line([[cx+9*ux,cy+9*uy],[x,y]],'#ffc676',2);
      line([[x-9*ux-4*uy,y-9*uy+4*ux],[x,y],[x-9*ux+4*uy,y-9*uy-4*ux]],'#ffc676',2);
      text(t.sign<0?'Braking':'Push',x+4,y-5,'#ffd198',small);
    }
  }
}
