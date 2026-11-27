"""Run the published COL generator and actual dry-host kernels on ARCH directional light histories."""
import numpy as np
from r2_io import *
sys.path.insert(0,str(SWARM/'collector/calcs'))
import r2_physics as colphys
from scipy.stats import qmc
AGE=[0,2.5,5,7.5,9.99]
RAD=params()['study_radii_AU']
def irr(row,angle):
    angle=min(80.,max(0,angle));j=int(angle//5)*5;k=min(80,j+5);t=(angle-j)/5
    z=(1-t)*np.array(row['angle_wing_IR'][str(j)])+t*np.array(row['angle_wing_IR'][str(k)])
    # Use both faces of the hotter paired wing for every wing conservatively.
    return z[np.argmax(z.sum(axis=1))].tolist()
def throttle(tech,env,op,**kwargs):
    if op['thermal_pass'] or op['rail_W']<1 or op['open_K']>447:return op
    # A full-demand thermal fault may leave a viable lower-load solution.
    zero=colphys.thermo(tech,env,demand=0.,**kwargs)
    if not zero['thermal_pass']:return op
    low,high=0.,op['rail_W'];best=zero
    for _ in range(12):
        mid=(low+high)/2
        trial=colphys.thermo(tech,env,demand=mid,**kwargs)
        if trial['thermal_pass']:best=trial;low=mid
        else:high=mid
    return best
def calculate(r,row,cap,mode,age,tech,stowed):
    gain=row['solar_multiplier'] if cap else 1
    failure=mode in ['normal_jam','blackout'];stressed=mode=='combined';aged=stressed
    if stressed:gain=max(1.65,gain)
    angle=math.degrees(math.acos(min(1,(r/.65)**2)))
    scale=.75 if mode=='normal_jam' else 1.
    last=None
    for k in range(4):
        sec=irr(row,angle) if cap else [0,0]
        if cap and stressed and sum(sec)<236.3:sec=[x+(236.3-sum(sec))/2 for x in sec]
        rad=row['edge_on_user_IR_W_m2'] if cap else [0,0]
        env=colphys.env(r,gain,sec,rad,aged)
        op=colphys.thermo(tech,env,age=age,stowed=stowed,scale=scale,
               demand=0. if mode=='blackout' else 1e5, fixed_mu=1. if mode=='blackout' else None)
        if abs(op['cant_deg']-angle)<.03:break
        angle=op['cant_deg']
    if mode!='blackout':op=throttle(tech,env,op,age=age,stowed=stowed,scale=scale)
    jam=op['open_K']
    if failure:
        sec=irr(row,0) if cap else [0,0]
        jam=((.86*SOL*gain/r**2+.845*sum(sec))/(.845*1.84*SIGMA))**.25
    valid=op['thermal_pass'] and (not failure or jam<=447)
    dose=max(op['open_K'],jam)
    return dict(phase_deg=row['phase_deg'],load_W=float(op['eligible_load_W']) if valid else 0.,
        valid=bool(valid),cant_deg=op['cant_deg'],open_K=dose,PV_K=op['PV_K'],junction_K=op['junction_K'],
        plate_K=op['plate_K'],endpoint_K=op['endpoint_fin_K'],mu=op['cosine'],
        direct_W=op['PV_direct_incident_W'],generator_W=op['dispatched_gross_W'] if valid else 0.,
        bus_W=op['bus_W'] if valid else 0.,raw_pv_residual_W=op['panel_residual_W'],raw_rack_residual_W=op['rack_residual_W'])
def regional(tech):
    cases=[];n=96
    for site,R,alt,r,albedo,Tnight in [('LEO',6371008.4,400e3,1.,.30,240.),('Mercury_peri',2439700,400e3,.3075,.10,110.),('Mercury_apo',2439700,400e3,.4667,.1,110.)]:
        ang=math.asin(R/(R+alt));u=qmc.Sobol(2,scramble=True,seed=19).random_base2(9)
        mu=1-u[:,0]*(1-math.cos(ang));trans=np.sqrt(1-mu*mu)
        ray=np.stack([mu,trans*np.cos(2*np.pi*u[:,1]),trans*np.sin(2*np.pi*u[:,1])],axis=1)
        omega=2*np.pi*(1-math.cos(ang));out=[]
        for age in AGE:
            loads=[];max_temp=0.;fail=0
            for t in np.arange(n)*2*np.pi/n:
                lit=abs((t+np.pi)%(2*np.pi)-np.pi)<np.pi-ang
                if not lit:loads.append(0.);continue
                di=max(0,np.cos(t));M=SIGMA*Tnight**4+(0 if site=='LEO' else (1-albedo)*SOL/r**2*di)
                ref=albedo*SOL/r**2*di; sun=np.array([-np.cos(t),np.sin(t),0])
                rad=omega/math.pi*np.mean(abs(ray[:,2]))*(M+.105/.86*ref)
                angle=math.acos(min(1,(r/.65)**2))
                for j in range(3):
                    normal=sun*math.cos(angle)+np.array([0,0,1])*math.sin(angle)
                    W=omega/math.pi*np.mean(abs(ray@normal))*(M+.86/.845*ref)
                    op=colphys.thermo(tech,colphys.env(r,sec=(W,0),radsec=(rad,0)),age=age,stowed=.25 if site=='LEO' else 7.23)
                    angle=math.radians(op['cant_deg'])
                # No evidence of qualified zero-hold or powered cutout. Zero any rejected interval.
                op=throttle(tech,colphys.env(r,sec=(W,0),radsec=(rad,0)),op,age=age,stowed=.25 if site=='LEO' else 7.23)
                loads.append(float(op['eligible_load_W']));fail+=int(not op['thermal_pass']);max_temp=max(max_temp,op['open_K'])
            out.append(dict(age_yr=age,mean_W=np.mean(loads),max_open_K=max_temp,failed_fraction=fail/n))
        cases.append(dict(site=site,r_AU=r,altitude_m=alt,age_history=out,eclipse_fraction=ang/math.pi))
    return cases
def main():
    l=read(HERE/'out/photon_transport.json'); c=peer('collector/out/element.json');tech=c['baseline_PV']
    result=[];epochs=[]
    for r in RAD:
        for cap in [False,True]:
            hist=l['history'][str(r)][::4] if cap else l['history'][str(r)][:1]
            for mode in ['normal','combined','normal_jam','blackout']:
                for age in (AGE if mode=='normal' else [5.]):
                    rows=[calculate(r,row,cap,mode,age,tech,7.23) for row in hist]
                    result.append(dict(r_AU=r,cap=cap,mode=mode,age_yr=age,mean_user_W=np.mean([x['load_W'] for x in rows]),
                        mean_projected_area_m2=c['area_m2']*np.mean([x['mu'] for x in rows]),
                        zero_fraction=np.mean([x['load_W']<=0 for x in rows]),proved_safe_within_screen=all(x['valid'] for x in rows),
                        max_open_K=max(x['open_K'] for x in rows),max_junction_K=max(x['junction_K'] for x in rows),
                        min_load_W=min(x['load_W'] for x in rows),mean_cant_deg=np.mean([x['cant_deg'] for x in rows]),
                        max_abs_energy_residual_W=max(max(abs(x['raw_rack_residual_W']),abs(x['raw_pv_residual_W'])) for x in rows)))
                    if mode=='normal' and age==5:epochs.extend(dict(r_AU=r,cap=cap,**v) for v in rows)
    out=dict(source='COL published generator+dry 156 m² host, without extra ARCH rack or 100 m BEAM feeder',tech=tech,COL_sha256=digest(SWARM/'collector/out/element.json'),
             cases=result,phase_history=epochs,regional=regional(tech))
    put('selected_dispatch',out)
if __name__=='__main__':main()
