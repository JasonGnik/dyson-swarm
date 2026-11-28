// Particle positions use time of flight at the exported terminal speed.
// Display lengths and parcel weights are compressed independently of orbit scale.
const TAU=2*Math.PI;
let surface;
function photosphere(){
  if(surface)return surface;
  surface=document.createElement('canvas');surface.width=surface.height=256;
  const c=surface.getContext('2d'),pixels=c.createImageData(256,256);
  for(let j=0;j<256;j++)for(let i=0;i<256;i++){
    const x=(i-128)/127,y=(j-128)/127,z2=1-x*x-y*y;
    if(z2<=0)continue;
    const z=Math.sqrt(z2),a=Math.atan2(x,z),b=Math.asin(y);
    const v=Math.sin(43*a+5*Math.sin(27*b))*Math.sin(41*b+a)+.46*Math.sin(134*a+39*b)+.55*Math.sin(14*a-11*b);
    const idx=4*(j*256+i);
    pixels.data.set([250+4*z+5*v,111+85*z+17*v,30+54*z+10*v,255*Math.min(1,z*40)],idx);
  }
  c.putImageData(pixels,0,0);return surface;
}
export function drawSource(ctx,center,radius,pole,t,profile,detail,solarRadius){
  const [cx,cy]=center,n=Math.hypot(...pole);
  const px=pole[0]/n,py=pole[1]/n,hx=-py,hy=px;
  const pt=(u,h)=>[cx+radius*(u*hx+h*px),cy+radius*(u*hy+h*py)];
  const line=(a,b,col,w)=>{ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke();};
  const glow=ctx.createRadialGradient(cx,cy,radius*.55,cx,cy,radius*1.8);
  glow.addColorStop(0,'#ffc273');glow.addColorStop(.4,'#e77c2848');glow.addColorStop(1,'#d9651600');
  ctx.fillStyle=glow;ctx.fillRect(cx-2*radius,cy-2*radius,4*radius,4*radius);
  ctx.drawImage(photosphere(),cx-radius,cy-radius,2*radius,2*radius);
  const fraction=Math.min(1,t.flow/profile.escaping_material_kg_s);
  const count=fraction>0?Math.ceil(110*Math.sqrt(fraction)):0;
  const start=pt(0,1),spread=Math.tan(profile.visuals.plume_envelope_half_angle_deg*Math.PI/180);
  for(let i=0;i<(detail?42:14);i++){
    const a=i*2.39996,rad=1.9+(i%5)*.28;
    const emitter=pt(Math.cos(a)*rad,.58+Math.sin(a)*.26+(i%3)*.16);
    ctx.fillStyle='#95cfe2';const edge=detail?3.1:2;
    ctx.fillRect(emitter[0]-edge,emitter[1]-edge/2,edge*2,edge);
    if(count&&i%2===0)line(emitter,start,'rgba(96,212,238,'+(.13+.50*Math.sqrt(fraction))+')',detail?1.05:.7);
  }
  const length=detail?2.25:2.8;
  // One visual jet length represents eight solar radii of travel.
  const phase=t.t*t.speed/(8*solarRadius);
  ctx.save();ctx.globalCompositeOperation='lighter';
  for(let i=0;i<count;i++){
    const age=(phase+i*.61803398875)%1;
    const seed=Math.sin((i+1)*127.1)*43758.5453;
    const lateral=2*(seed-Math.floor(seed))-1;
    const off=lateral*(.065+length*spread*age)+.012*Math.sin(15*age+i);
    const a=pt(off,1+length*age),b=pt(off*.96,1+length*Math.max(0,age-.05));
    line(b,a,'rgba('+((i%4===0)?'255,181,96':'123,208,242')+','+(.18+.70*(1-age))+')',detail?1.6+.8*(1-age):1.05);
  }
  ctx.restore();
  if(count){
    const flare=ctx.createRadialGradient(...start,0,...start,radius*.43);
    flare.addColorStop(0,'#fff5d9');flare.addColorStop(.27,'#ffdd95a0');flare.addColorStop(1,'#ffc77800');
    ctx.fillStyle=flare;ctx.fillRect(start[0]-radius*.43,start[1]-radius*.43,radius*.86,radius*.86);
  }
  return count;
}
