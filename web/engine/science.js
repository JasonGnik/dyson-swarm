// The velocity samples determine the quadratic interpolation on each constant-force leg.
const get=id=>document.getElementById(id);
const secondsPerMyr=365.25*86400*1e6, metresPerLy=9.4607304725808e15;
export function sample(series,time){
  const rows=series.samples;
  if(time<=0)return rows[0];
  if(time>=rows.at(-1)[0])return rows.at(-1);
  const j=rows.findIndex(r=>r[0]>=time), a=rows[j-1],b=rows[j];
  const dt=time-a[0],v=a[2]+(b[2]-a[2])*dt/(b[0]-a[0]);
  return [time,a[1]+.5*(a[2]+v)*dt*secondsPerMyr/metresPerLy,v];
}
export function science(data,ring){
  const age=get('age').value, ref=data.optical_cases[age], c=ref.rings,i=ring-1;
  const s=data.mission_trace.series[age+'_brake'],tmax=s.samples.at(-1)[0];
  const [t,y,v]=sample(s,tmax*Number(get('clock').value)/1000);
  const x=u=>30+259*u/tmax, ypx=u=>70-61*u/4.37;
  const line=Array.from({length:101},(_,j)=>{const u=tmax*j/100;return (j?'L':'M')+x(u)+' '+ypx(sample(s,u)[1]);}).join(' ');
  get('chart').innerHTML='<g stroke="#53616a" fill="none"><path d="M30 5V70H290"/><path d="M159.5 7V70" stroke-dasharray="2 4"/></g><path d="'+line+'" stroke="#e5bb8c" stroke-width="2" fill="none"/><circle cx="'+x(t)+'" cy="'+ypx(y)+'" r="4" fill="#f4ead9"/><g fill="#bdc9cb" font-size="10"><text x="0" y="13">4.37 ly</text><text x="20" y="84">0</text><text x="141" y="84">reverse</text><text x="246" y="84">'+tmax.toFixed(2)+' Myr</text></g>';
  get('position').textContent=t.toFixed(2)+' Myr · '+y.toFixed(3)+' ly · '+v.toFixed(1)+' m/s relative to an unforced Sun';
  const e=ref.earth_equatorial,shade=get('shade').checked?e.block_direct_fraction:0;
  const flux=[['Direct disk',100*e.direct_over_bare*(1-shade)],['Extended infrared',100*e.cap_ir_over_bare]];
  get('flux').innerHTML=flux.map(([name,n],i)=>'<p>'+name+' · '+n.toFixed(3)+'%</p><div class="meter '+(i?'ir':'')+'"><i style="width:'+Math.min(n,100)+'%"></i></div>').join('');
  const continuous=sample(data.mission_trace.series[age+'_push'],10);
  get('continuous').textContent='Under continuous push from the 75° '+age+' cap, the Sun moves '+continuous[1].toFixed(3)+' ly from its unforced track in 10 Myr.';
  get('momentum').textContent='The 75° '+age+' cap gives a conditional '+(data.photon_flow.cases[age].net_north_N/1e17).toFixed(3)+' × 10¹⁷ N northward push, including thermal recoil.';
  get('telemetry').textContent='Ring '+ring+' · '+c.vane_deg[i].toFixed(3)+'° meridional vane command · '+c.fixed_film_K[i].toFixed(1)+' K film. The drawn tile needs external support.';
}
