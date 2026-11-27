"""Seasonal eclipse/planetshine/rail-power trade for a dawn-dusk near-Earth customer."""
import numpy as np
from r2_selected import colphys,throttle,qmc
from r2_io import *
def main():
    R=6378137.;r=R+550000; earth_mu=3.9860044e14;j2=.00108263
    inc=math.acos(-(2*math.pi/YEAR)/(1.5*j2*math.sqrt(earth_mu/r**3)*(R/r)**2))
    eps=math.radians(23.44);omega=2*np.pi*(1-math.sqrt(1-(R/r)**2))
    u=qmc.Sobol(2,scramble=True,seed=41).random_base2(8)
    mu=1-u[:,0]*omega/(2*np.pi);vv=np.sqrt(1-mu**2)
    disk=np.stack([mu,vv*np.cos(2*np.pi*u[:,1]),vv*np.sin(2*np.pi*u[:,1])],axis=1)
    ages=[0,2.5,5,7.5,10,15,19.99];output=[];tech=peer('collector/out/element.json')['baseline_PV']
    for age in ages:
        watts=[];shadow=[];betas=[];fail=[];qs=[];gas_area=[]
        for l in np.arange(12)*2*np.pi/12:
            sun=np.array([np.cos(l),np.sin(l)*np.cos(eps),np.sin(l)*np.sin(eps)])
            node=l+np.pi/2
            n=np.array([np.sin(node)*np.sin(inc),-np.cos(node)*np.sin(inc),np.cos(inc)])
            p=np.array([np.cos(node),np.sin(node),0]);q=np.cross(n,p)
            beta=math.asin(np.clip(n@sun,-1,1));betas.append(abs(math.degrees(beta)))
            for ph in np.arange(36)*2*np.pi/36:
                rv=p*np.cos(ph)+q*np.sin(ph);v=np.cross(n,rv)
                coords=np.stack([-rv,v,n]);ss=coords@sun;di=rv@sun
                occult=di<0 and r*math.sqrt(max(0,1-di*di))<R
                shadow.append(occult)
                if occult:watts.append(0.);fail.append(False);gas_area.append(35.);continue
                # Spin about the Sun ray to minimize Earth view of the edge-on user fins.
                tangent=np.array([1,0,0])-ss*ss[0]
                tangent/=max(np.linalg.norm(tangent),1e-9)
                M=SIGMA*240**4;ref=.3*SOL*max(0.,di)
                rad=omega/math.pi*np.mean(abs(disk@tangent))*(M+.105/.86*ref)
                sec=omega/math.pi*np.mean(abs(disk@ss))*(M+.86/.845*ref)
                env=colphys.env(1,sec=(sec,0),radsec=(rad,0))
                op=colphys.thermo(tech,env,age=age,stowed=.25)
                op=throttle(tech,env,op,age=age,stowed=.25)
                gas_area.append(625*abs(ss[1])+156*abs(tangent[1])+15.)
                watts.append(op['eligible_load_W']);fail.append(not op['thermal_pass']);qs.append(op['PV_direct_incident_W'])
        output.append(dict(age_yr=age,mean_W=np.mean(watts),mean_intercept_W=sum(qs)/len(watts),mean_ram_area_m2=np.mean(gas_area),mean_eclipse_fraction=np.mean(shadow),failed_fraction=np.mean(fail),beta_extremes_deg=[min(betas),max(betas)]))
    mass=peer('collector/out/element.json')['installed_system_mass_kg']
    usable=.95*peer('collector/out/element.json')['propellant_kg']
    ve=24000.;eff=.75
    total_dv=ve*eff*math.log(mass/(mass-usable))
    disposal=math.sqrt(earth_mu/r)*(1-math.sqrt(2*(R+120000)/(r+R+120000)))
    gas=output[0]['mean_ram_area_m2']
    rate=1.1*earth_mu/r*gas/mass*YEAR
    residual=total_dv-disposal-35.
    drag=[dict(mean_density_kg_m3=d,drag_dv_m_s_yr=rate*d,propellant_limited_service_yr=max(0.,residual)/(rate*d)) for d in [1e-14,1e-13,1e-12]]
    put('dawn_dusk',dict(drag_stress=drag,mean_density_ceiling_20yr_kg_m3=residual/20/rate,disposal_to_120km_dv_m_s=disposal,installed_total_dv_m_s=total_dv,
         collision_maneuver_and_acquisition_reserve_m_s=35.,drag_assumptions='Cd=2.2, 24 km/s effective jet, 75% vector efficiency, 95% usable Xe. Solar-active atmospheric density, ram accommodation and long EP life unverified.',altitude_km=550,first_order_J2_sun_synchronous_inc_deg=math.degrees(inc),age_history=output,qualified_access=False,
        sampling='12 seasonal phases × 36 true anomalies, uniform atmospheric IR, illuminated planetary disk albedo, 1 AU constant Sun. Solar-aspect roll, access, drag and disposal require mission proof.'))
if __name__=='__main__':main()
