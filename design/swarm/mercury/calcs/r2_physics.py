"""Conditional polar dispatch, survival and electrochemical balance; component values are design trials."""
import math
from collections import Counter
import numpy as np
from scipy.constants import physical_constants
import model as r1
from r2_parts import MATERIAL
SIGMA=r1.C.sigma_SB.to('W/m^2/K^4').magnitude
YEAR_H=r1.Q_(1,'year').to('hour').magnitude

def site(horizon=.10, coating=.12, hot_intrusion=0.0, glass_aging=1, outages=True, latitude=89):
    # Vernal mean Sun at 89 N. This synthetic horizon does not establish a site elevation.
    n=176*24
    theta=2*np.pi*np.arange(n)/n
    elev=np.degrees(np.arcsin(np.cos(np.radians(latitude))*np.cos(theta)))
    terrain_horizon=horizon+.20*np.cos(3*theta+.9)
    lit=elev>terrain_horizon
    # Orbit-averaged phase with eccentric distance variation. No absolute epoch claim.
    E=2*theta
    for _ in range(8):
        E=2*theta+.2056*np.sin(E)
    r=.387098*(1-.2056*np.cos(E))
    S=r1.LS/(4*np.pi*(r*r1.C.AU.to('m').magnitude)**2)
    terrain=(100**4+.87*np.maximum(0,np.sin(np.radians(elev)))*S/(.92*SIGMA))**.25
    # Front and back heat the shield, each has emissivity 0.80. Rear view of
    # hot terrain is stressed separately. Projected area varies with azimuth.
    view_panel=.22*(960+720)/576
    baffle_K=((coating*S*lit*np.abs(np.cos(theta))*(1+.06) +
               .8*SIGMA*((.55+(.35-hot_intrusion))*terrain**4+
                         hot_intrusion*700**4+view_panel*(.57*380**4+.43*303**4)))/(1.60*SIGMA))**.25
    sky=.75
    def rejection(area,T):
        absorbed=.22*baffle_K**4+(.03 if not hot_intrusion else .01)*terrain**4+(.02*700**4 if hot_intrusion else 0)
        return area*.88*SIGMA*(T**4-absorbed)
    hot=rejection(960,380);cold=rejection(720,303)
    face_W=2800*.20*.90*glass_aging
    # Upper-bound foreground silhouettes (10 x 5 m) on four real CAD grids.
    # Sum overlap then clamp per wing, conservative for multiple shadows.
    pos=np.array([(cx+40*i,cy+40*j) for cx in (-165,165) for cy in (-345,-150)
                  for i in range(-2,3) for j in (-1.5,-.5,.5,1.5)])
    delta=pos[:,None]-pos[None,:]
    unshaded=[]
    for az,el in zip(theta[12::24],elev[12::24]):
        forward=delta@np.array([np.cos(az),np.sin(az)])
        side=delta@np.array([-np.sin(az),np.cos(az)])
        area=np.maximum(0,10-np.abs(side))*np.maximum(0,5-forward*np.tan(np.radians(max(0,el))))*(forward>1e-8)
        unshaded.append(np.maximum(0,1-area.sum(axis=1)/50).mean())
    illumination=np.repeat(unshaded,24)
    generation=4000*face_W*lit*illumination
    usable=np.maximum(0,np.minimum.reduce([generation-55000,hot/.82,(cold-55000)/.18]))
    # Cold restart consumes energy and reserves production time. 8h per sunrise.
    for idx in np.flatnonzero(lit & ~np.roll(lit,1)):
        usable[(idx+np.arange(8))%n]=0
    if outages:
        usable[np.arange(n)%101==0]=0
    duty=np.minimum(usable/550000,1)
    doubled=np.tile(~lit,2); groups=np.flatnonzero(np.diff(np.r_[False,doubled,False])).reshape(-1,2)
    dark=max((b-a for a,b in groups),default=0)
    return dict(hours_per_cycle=n, productive_h_yr=round(float(duty.mean()*YEAR_H),4),
        direct_light_fraction=float(lit.mean()),mean_unshaded_when_sunlit=float(illumination[lit].mean()),longest_dark_days=dark/24, peak_baffle_K=float(baffle_K.max()),
        cold_net_rejection_min_sunlit_kW=float(cold[lit].min()/1000),
        peak_terrain_K=float(terrain.max()),mean_process_W=float(duty.mean()*550000),
        # Meter ceiling from this dispatch; the production schedule can curtail it further.
        duty_by_month=[float(x.mean()) for x in np.array_split(duty,12)],
        productive_hours_by_cycle_day=duty.reshape(-1,24).sum(axis=1).tolist(),
        site_basis='synthetic 176-day cycle, hourly; signed radiator flux and two-sided baffle balance')
BOOT=[
 ('phase-change storage',4200,'84 sealed 50 kg water cells with expansion volume','2.8 x 1.7 x 1.4 m envelope'),
 ('low-pressure can and compliant bags',380,'Al can and bought expansion bags','3.0 x 1.9 x 1.55 m'),
 ('multilayer shell and supports',230,'Al foil, low-conductivity supports','3.4 x 2.3 x 1.9 m'),
 ('battery and cold start controller',340,'imported cells, silicone wiring, Si logic','1.1 x 0.8 x 0.65 m'),
 ('photovoltaics and DC isolation',900,'four hinged Si/glass wings and DC regulators','4 wings 4 x 4 m each'),
 ('unloading winch and anchor frame',1020,'Al frame, Fe drum, bought brakes','2.1 x 1.4 x 1.1 m'),
 ('unloading rover and leveling legs',1600,'Al chassis, Fe feet, bought motors','2.4 x 1.5 x 1.4 m'),
 ('radio, independent bus and heaters',380,'Si controls, Al harness, patch radio','0.9 x 0.6 x 0.6 m'),
 ('dust cover, rail skid and restraints',950,'Al ribs, foil and ceramic standoffs','3.8 x 2.5 x 2.2 m')]
def bootstrap(dark_days):
    assert sum(x[1] for x in BOOT)==10000
    # Charge PCM before descent. Essential electronics powered off throughout dark.
    area=32
    watts=.004*area*SIGMA*(300**4-100**4)+.075*(300-100)
    capacity=4200*.180*.80 # MJ usable phase-change capacity, 20% protected
    endurance=capacity*1e6/(2*watts)/86400
    # Redesign direct-ingress shield from e_eff .004 to .0025 and qualify doubled leakage.
    revised=.0035*area*SIGMA*(273.2**4-100**4)+.055*173.2
    capacity=4200*.3335*.80
    days=capacity*1e6/(2*revised)/86400
    return dict(parts=[dict(name=a,mass_kg=b,material=c,envelope=d) for a,b,c,d in BOOT],
      planning_MJ=capacity,old_doubled_leak_endurance_days=endurance,double_leak_endurance_days=days,
      tested_gap_days=max(dark_days,125),pass_dark=days>=max(dark_days,125),
      remaining_usable_MJ_after_test=capacity-2*revised*max(dark_days,125)*86400/1e6,
      recharge_hours_at_20kW=capacity*1e6/(20000*.85*3600),
      first_light_peak_kW=64*2800*.20*.9/1000, two_missed_racks_survive_repeated_cycles=days>=max(dark_days,125),
      assumptions='Arrival sunlit or warm-stowed with descent power and precharged batteries. Offload by autonomous winch; qualification conditional.')

def process(finished, gross, reduced, rec_factor=1):
    # gross includes machining/rejection; oxides entering finished glass/ceramic do not liberate oxygen.
    feed=max(v/(r1.grade[k]*r1.recovery[k]*(rec_factor if k=='Al' else 1)) for k,v in gross.items())
    electro={'Al':3/26.9815,'Si':4/28.085,'Fe':2/55.845,'Mg':2/24.305,'Ti':4/47.867}
    mol_e=sum(1000*m*electro.get(el,0) for el,m in reduced.items())
    F=physical_constants['Faraday constant'][0]
    coulomb=mol_e*F/.70
    oxygen=mol_e*.031998/4
    # Oxygen demand cannot be satisfied twice. 85% capture to receiver followed by assay, no flight credit.
    recovered=Counter(gross);recovered['O']+=oxygen
    tail={el:feed*g-recovered.get(el,0) for el,g in r1.grade.items()}
    assert min(tail.values())>=-1e-6 and math.isclose(sum(tail.values())+sum(recovered.values()),feed)
    q_A_at130=coulomb/(feed/130*3600)
    throughput=min(130,130*50000/q_A_at130) if q_A_at130 else 130
    # Upper of original metal budget and explicit melt electrochemistry; metal allowances include reduction already.
    material_MJ=sum(r1.F['extract_and_purify_MJ_kg'][el]*m for el,m in gross.items())
    melt_MJ=coulomb*4.2/1e6
    energy_MJ=2.6*feed+max(material_MJ,melt_MJ)+75*sum(finished.values())+oxygen*.85*3
    return dict(feed_kg=feed,shop_input_kg=dict(gross),local_finished_kg=dict(finished),
                electrolyte_reduced_metals_kg=dict(reduced),electrolytic_O2_kg=oxygen,
                contained_O2_before_assay_kg=.85*oxygen,uncollected_O2_kg=.15*oxygen,
                qualified_flight_O2_kg=0,mixed_tailings_by_element_kg=tail,charge_C=coulomb,
                current_A_at_130kg_h=q_A_at130,current_limited_feed_kg_h=throughput,
                process_electric_MJ=energy_MJ,scrap_kg=sum(gross.values())-sum(finished.values()),
                material_balance_residual_kg=feed-sum(tail.values())-sum(recovered.values()))
def cell_recipe(bom,factor=1):
    reduced=Counter()
    for m in bom['machines']:
        for child in m['children']:
            if child['material'] in ('P','Silica','Alumina','Magnesia'):continue
            for el,v in child['elemental_fractions'].items():
                reduced[el]+=v*m['count']*child['kg_per_machine']/child['yield_fraction']
    return process(bom['finished_local_elements_kg'],bom['local_shop_feed_elements_kg'],reduced,factor)
