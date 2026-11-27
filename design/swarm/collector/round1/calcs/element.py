"""Sweep integer service-bay layouts, radio-independent loads and temperatures.
Run with the design venv and -B. Bare numbers inside numerical kernels use SI.
"""
import hashlib
import json
import math
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

D=Path(__file__).resolve().parents[1]
ROOT=D.parent
sys.path.insert(0,str(ROOT/'calcs'))
from swarm_common import C,Q_,load_params,save_json
from inventory import build

P=load_params(D/'params.yaml')
g,pv,rad,powr,mis=[P[k] for k in ('geometry','pv','radiator','power','mission')]
spec_path=ROOT/'beaming/out/transmitter_spec.json'
spec=json.loads(spec_path.read_text())
eff=spec['dc_to_beam_efficiency']
side=g['side_m']
A=side**2
SIG=C.sigma_SB.to('W/m^2/K^4').magnitude
MU=C.GM_sun.to('m^3/s^2').magnitude
AU=C.AU.to('m').magnitude
LIGHT=C.c.to('m/s').magnitude
YEAR=Q_(1,'year').to('s').magnitude
S1=(C.L_sun/(4*math.pi*C.AU**2)).to('W/m^2').magnitude
fill=(g['cell_side_m']/g['cell_pitch_m'])**2
thermal_R=pv['through_resistance_m2K_W']
front=pv['eps_front']*pv['sky_front']
rear=pv['eps_back']*pv['sky_back']
dims=spec['external_dimensions_m']
shadow=math.sqrt(sum((dims[i]*dims[(i+1)%3])**2 for i in range(3))) # convex box max projected area
clearance=math.sqrt(sum(a*a for a in dims))
mercury=load_params(ROOT/'mercury/params.yaml') if (ROOT/'mercury/params.yaml').exists() else {}
ore_grade=mercury.get('feed_mass_fractions',{'Al':.06,'Si':.25,'Ti':.0015,'Fe':.018,'Mg':.13,'O':.42})
recover=mercury.get('recovery',{'Al':.65,'Si':.60,'Ti':.45,'Fe':.70,'Mg':.60,'O':.55})
local=set(ore_grade)&set(recover)
def output(name,data):
    dest=D/'out'/name
    temp=dest.with_suffix('.tmp')
    save_json(temp,data)
    temp.replace(dest)

def H(r):
    a=mis['source_AU']*AU
    b=r*AU
    return abs(math.sqrt(MU/a)*(math.sqrt(2*b/(a+b))-1))+abs(math.sqrt(MU/b)*(1-math.sqrt(2*a/(a+b))))

@lru_cache(maxsize=4096)
def blanket(s,age,ref=.302,slope=-.0023):
    def flux(tb):
        cross=pv['equivalent_exchange_to_terminal']*SIG*(tb**4-pv['terminal_skin_K']**4)
        rb=rear*SIG*(tb**4-3**4)+cross
        tf=tb+thermal_R*rb
        rf=front*SIG*(tf**4-3**4)
        pg=s*fill*pv['package_transmission']*max(0,min(.5,ref*(1+slope*(tf-298))))*age
        string_V=max(20,50*(2.38-.0065*(tf-298)))
        card_loss=(pg/string_V)**2*3*2.2e-8/4e-6
        row_loss=(10*pg/string_V)**2*2*(6+10/3)*powr['Al_resistivity_hot_ohm_m']/30e-6/10
        return tf,rf,rb,pg,card_loss+row_loss,string_V,cross,row_loss
    def residual(tb):
        _,rf,rb,pg,loss,*_=flux(tb)
        return pv['alpha']*s-rf-rb-pg+loss
    tb=brentq(residual,3,1400)
    tf,rf,rb,pg,loss,v,cross,row=flux(tb)
    return dict(front_K=tf,back_K=tb,front_IR_W_m2=rf,back_IR_W_m2=rb-cross,exchange_W_m2=cross,row_loss_W_m2=row,raw_W_m2=pg,card_loss_W_m2=loss,string_V=v)

@lru_cache(maxsize=None)
def inventory(bx,by,w,blank=0): return build(bx,by,w,spec,P,blank)

def make_layout(bx,by,w,blank=0):
    n=A//(bx*by)
    rows,mats,dry,prop=inventory(bx,by,w,blank)
    mined=max((mats.get(k,0)/(ore_grade[k]*recover[k]),k) for k in local)
    return dict(bx=bx,by=by,w=w,blank=blank,n=n,pa=n*by*w,ra=n*by*(bx-w-1-blank),ta=n*by,blank_area=n*by*blank,wet=dry+prop,dry=dry,prop=prop,
                local_kg=sum(mats.get(k,0) for k in local),ore_kg=mined[0],ore_driver=mined[1])

def operate(l,r,age=None,solar=1.,rad_alpha=None,eps=None,sky_loss=0.,ref=None,slope=None,pump_on=True,heat_frac=1.,tx_eff=None):
    age=pv['end_life_retention'] if age is None else age
    ref=pv['efficiency_298K'] if ref is None else ref
    slope=pv['relative_slope_per_K'] if slope is None else slope
    te=eff if tx_eff is None else tx_eff
    s=S1*solar/r**2
    a,b,t,n=[l[k] for k in ('pa','ra','ta','n')]
    bl=blanket(s,age,ref,slope)
    op=blanket(s,0,ref,slope)
    alpha=rad['alpha'] if rad_alpha is None else rad_alpha
    e=rad['eps'] if eps is None else eps
    er=e*(rad['sky_front']*b+rad['sky_back_clear']*(b-n*shadow))*(1-sky_loss)
    rad_solar=alpha*s*b
    # Size pump electricity at the full plate duty and fixed design pressure drop.
    pump_each=(spec['dc_nameplate_W']*(1-te)+3500)/(rad['coolant_cp_J_kgK']*rad['coolant_rise_K']*rad['coolant_density_kg_m3'])*rad['pump_head_Pa']/rad['pump_efficiency']
    pump=n*pump_each if pump_on else 0.
    hotel=powr['hotel_fixed_W']
    ep=powr['ep_reserved_W']
    exhaust=ep*mis['ep_eff']
    R=2*powr['local_one_way_m']*powr['Al_resistivity_hot_ohm_m']/(powr['conductor_mm2']*1e-6)
    # PPU input is measured at the end of four 52 m feeder pairs.
    spine_loss=4*(ep/4/powr['bus_V'])**2*(2*52*powr['Al_resistivity_hot_ohm_m']/50e-6)
    aux=hotel+ep+pump+spine_loss
    src_one=(bl['raw_W_m2']-bl['card_loss_W_m2'])*a/n
    maxraw=n*src_one
    def chain(u):
        conv=u*powr['conversion_eff']
        wire=n*(conv/n/powr['bus_V'])**2*R
        tx=conv-wire-aux
        share=u/maxraw if maxraw else 0
        mutual=a*(op['exchange_W_m2']+share*(bl['exchange_W_m2']-op['exchange_W_m2']))
        heat=u-te*tx-exhaust+mutual
        return tx,heat,wire
    thermal_capacity=er*SIG*(rad['mean_limit_K']**4-3**4)-rad_solar
    avail=(1 if age==1 else rad['end_life_available_fraction'])*heat_frac
    cap=g['radiator_design_utilization']*thermal_capacity*avail if pump_on else 0
    high=min(maxraw,n*50000,n*powr['local_protection_A']*powr['bus_V']/powr['conversion_eff'])
    if chain(high)[0]<=0 or chain(0)[1]>cap:
        return dict(feasible=False,reason='housekeeping or thermal floor',flux=s,open_K=op['front_K'])
    if chain(high)[0]>n*spec['dc_nameplate_W']:
        high=brentq(lambda u:chain(u)[0]-n*spec['dc_nameplate_W'],0,high)
    if chain(high)[1]>cap:
        high=brentq(lambda u:chain(u)[1]-cap,0,high)
    tx,heat,wire=chain(high)
    if tx<=0: return dict(feasible=False,reason='no export',flux=s,open_K=op['front_K'])
    load_fraction=high/maxraw
    pgen=load_fraction*a*bl['raw_W_m2']
    T=(3**4+(heat/avail+rad_solar)/(er*SIG))**.25
    reflected=s*((1-pv['alpha'])*a+(1-alpha)*b+.80*t+.90*l['blank_area'])
    trim_IR=s*(.20*t+.10*l['blank_area'])
    pv_ir=a*(load_fraction*(bl['front_IR_W_m2']+bl['back_IR_W_m2'])+(1-load_fraction)*(op['front_IR_W_m2']+op['back_IR_W_m2']))
    rad_ir=avail*er*SIG*(T**4-3**4)+(1-avail)*rad_solar
    err=s*A-reflected-trim_IR-pv_ir-rad_ir-te*tx-exhaust
    return dict(feasible=True,flux=s,loaded_front_K=bl['front_K'],loaded_back_K=bl['back_K'],open_K=op['front_K'],
                raw_MPP_W=a*bl['raw_W_m2'],P_electric_W=pgen,P_tx_input_W=tx,P_beamed_W=te*tx,
                string_V=bl['string_V'],PV_wiring_loss_W=pgen-high,row_loss_W=load_fraction*a*bl['row_loss_W_m2'],
                mutual_blanket_to_terminal_W=a*(op['exchange_W_m2']+load_fraction*(bl['exchange_W_m2']-op['exchange_W_m2'])),feeder_loss_W=wire,spine_loss_W=spine_loss,
                MPPT_loss_W=high*(1-powr['conversion_eff']),terminal_heat_W=(1-te)*tx,pump_W=pump,hotel_W=hotel,
                EP_bus_W=ep,exhaust_kinetic_W=exhaust,thermal_capacity_W=thermal_capacity*avail,available_radiator_fraction=avail,
                radiator_solar_W=rad_solar,radiator_internal_heat_W=heat,radiator_mean_K=T,rad_IR_W=rad_ir,
                blanket_IR_W=pv_ir,trim_IR_W=trim_IR,reflected_W=reflected,energy_residual_W=err,
                active_electrical_fraction=load_fraction,feeder_A=high*powr['conversion_eff']/n/powr['bus_V'],
                source_limited=load_fraction>.99999)
def geometry_ok(l,pt):
    if not pt['feasible']: return False
    return pt['loaded_front_K']<=pv['normal_limit_K'] and pt['open_K']<=pv['survival_limit_K']-g['minimum_open_circuit_margin_K']

def fleet_environment(r):
    nodes=np.array(P['arch_layer_screen']['rows_radius_solar_W_m2_extra_absorbed_W_m2'])
    direct=float(np.interp(r,nodes[:,0],nodes[:,1]))
    extra=float(np.interp(r,nodes[:,0],nodes[:,2]))
    return dict(solar=direct*r**2/S1,rad_alpha=rad['alpha']+extra/direct)

def sweep():
    layouts=[make_layout(x,y,w,d) for x,y in g['candidate_bays_m'] for w in range(1,x-1) for d in (0,1,2) if x-1-w-d>=clearance]
    arch=load_params(ROOT/'architecture/params.yaml').get('coexisting_band_AU',[.80,.94])
    robust=[]
    results=[]
    for r in np.round(np.arange(.1,1.50001,g['candidate_radial_step_AU']),3):
        ranked=[]
        for l in layouts:
            pt=operate(l,float(r))
            if not geometry_ok(l,pt): continue
            launched=pt['P_beamed_W']; factor=math.exp(H(r)/mis['tug_exhaust_m_s'])
            ranked.append(dict(radius_AU=float(r),bay_m=[l['bx'],l['by']],pv_width_m=l['w'],passive_width_m=l['blank'],terminals=l['n'],
                  wet_kg=l['wet'],PV_K=pt['loaded_front_K'],open_K=pt['open_K'],rad_K=pt['radiator_mean_K'],
                  aperture_W=launched,raw_W=pt['P_electric_W'],aperture_W_per_wet_kg=launched/l['wet'],
                  W_per_finished_local_kg=launched/l['local_kg'],W_per_ore_kg=launched/l['ore_kg'],
                  ideal_tug_dv_m_s=H(r),W_per_departure_kg=launched/(l['wet']*factor),ore_driver=l['ore_driver'],
                  curtailment=1-pt['active_electrical_fraction']))
            if arch[0]<=r<=arch[1]:
                hot=operate(l,float(r),solar=1.63)
                fleet=operate(l,float(r),**fleet_environment(r))
                if geometry_ok(l,hot) and geometry_ok(l,fleet):
                    robust.append(dict(**ranked[-1],hot_aperture_W=hot['P_beamed_W'],
                        fleet_W=fleet['P_beamed_W'],robust_W_kg=min(launched,hot['P_beamed_W'],fleet['P_beamed_W'])/l['wet']))
        isin=any(a<=r<=b for a,b in g['lanes_AU'])
        results.append(dict(radius_AU=float(r),in_lane=bool(isin),valid_layouts=len(ranked),
                   best_wet=max(ranked,key=lambda q:q['aperture_W_per_wet_kg'],default=None),
                   best_local=max(ranked,key=lambda q:q['W_per_finished_local_kg'],default=None),
                   best_ore=max(ranked,key=lambda q:q['W_per_ore_kg'],default=None),
                   best_departure=max(ranked,key=lambda q:q['W_per_departure_kg'],default=None)))
    output('orbit_trade.json',dict(objective='EOL launched W per installed wet kg; each radius refits integer PV and radiator widths',radius_sweep=results))
    best=max((row['best_wet'] for row in results if row['in_lane'] and row['valid_layouts']),key=lambda q:q['aperture_W_per_wet_kg'])
    choice=max(robust,key=lambda v:(round(v['robust_W_kg'],9),v['W_per_departure_kg']))
    output('selection.json',dict(standalone_lane_best=best,cap_band_robust=choice,cap_band_AU=arch,hot_multiplier=1.63,
        objectives='maximin nominal, bright cap and crowded ARCH reference aperture W/wet kg; ties favor departure specific power',
        best_ore_robust=max(robust,key=lambda v:v['robust_W_kg']*v['wet_kg']*v['W_per_ore_kg']/v['aperture_W']),
        best_finished_local_robust=max(robust,key=lambda v:v['robust_W_kg']*v['wet_kg']*v['W_per_finished_local_kg']/v['aperture_W']),
        contenders=sorted(robust,key=lambda v:-v['robust_W_kg'])[:15]))
    return make_layout(*choice['bay_m'],choice['pv_width_m'],choice['passive_width_m']),choice['radius_AU']

def run():
    l,r=sweep()
    pt=operate(l,r)
    rows,mats,dry,prop=inventory(l['bx'],l['by'],l['w'],l['blank'])
    bysub=Counter()
    for line in rows:bysub[line['subsystem']]+=line['mass_kg']
    wet=dry+prop; reserve=dry*mis['mass_growth_fraction']
    assert abs(sum(mats.values())-wet)<1e-6 and abs(sum(bysub.values())-wet)<1e-6
    assert abs(pt['energy_residual_W'])<.01
    assert abs(bysub['transmitter']-spec['installed_mass_kg']*l['n'])<1e-5
    e=dict(revision='COL v5. Sizing assumptions, unqualified; continuous sun-normal EOL with EP allocation, unshaded, ordinary solar luminosity.',
        aperture_m=side,area_m2=A,mass_kg=wet,areal_density_kg_m2=wet/A,orbit_radius_AU=r,
        P_sun_intercepted_W=pt['flux']*A,P_electric_W=pt['P_electric_W'],P_beamed_W=pt['P_beamed_W'],P_tx_input_W=pt['P_tx_input_W'],
        P_beamed_definition='Radiant watts leaving transmitter apertures. P_tx_input_W is DC input. Receiver capture, outages and conversion external.',
        specific_power_W_kg=pt['P_electric_W']/wet,specific_aperture_power_W_kg=pt['P_beamed_W']/wet,
        lifetime_yr=mis['lifetime_yr'],lifetime_status='assumed replacement/service interval',
        materials_by_mass_kg=mats,parts=rows,dry_mass_kg=dry,propellant_kg=prop,dry_mass_growth_allowance_kg=reserve,
        wet_with_growth_kg=wet+reserve,mass_boundary='installed wet including propellant sized for dry growth. Unallocated dry growth separate.',
        mass_by_subsystem_kg=dict(bysub),PV_blanket_area_m2=l['pa'],active_cell_area_m2=l['pa']*fill,radiator_planform_m2=l['ra'],
        trim_planform_m2=l['ta'],passive_film_planform_m2=l['blank_area'],transmitter_count=l['n'],transmitter_type=spec['type'],transmitter_aperture_m=spec['aperture_m'],
        transmitter_spec_sha256=hashlib.sha256(spec_path.read_bytes()).hexdigest(),service_bay_m=[l['bx'],l['by']],
        PV_width_per_bay_m=l['w'],P_electric_definition='gross extracted cell DC at commissioned EOL service point, after dispatch curtailment, before losses',
        P_raw_MPP_W=pt['raw_MPP_W'],P_PV_intercepted_W=pt['flux']*l['pa'],rated_beam_W=l['n']*spec['launched_W'],
        end_of_life_balance=pt,beginning_of_life_balance=operate(l,r,1.),bright_cap_stress=operate(l,r,solar=1.63),crowded_belt_aperture_W=operate(l,r,**fleet_environment(r))['P_beamed_W'],industrial=dict(local_element_demand_kg=l['local_kg'],
        other_finished_demand_kg=wet-l['local_kg'],common_ore_lower_bound_kg=l['ore_kg'],limiting_element=l['ore_driver'],
        mass_basis='common ore, max over recoverable peer grades; elemental availability only, purchased compounds left intact'))
    output('element.json',e)
    return l,r,pt,e

if __name__=='__main__':
    layout,radius,point,elem=run()
    print(layout,radius,point)
