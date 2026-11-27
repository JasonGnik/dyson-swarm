"""R2 sparse element model. Optical inputs refer to individual planar faces.
P_load is electrical at compute package rails. Currents use the actually dispatched load.
"""
from pathlib import Path
import sys, math
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom
from functools import lru_cache
from r2_inventory import TECH
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'calcs'))
from swarm_common import C,Q_,load_params,save_json
P=load_params(ROOT/'params.yaml')['round2']
SIG=C.sigma_SB.to('W/m^2/K^4').m
S1=(C.L_sun/(4*math.pi*C.AU**2)).to('W/m^2').m
A=625
HOTEL=480. # incl attitude, housekeeping and duty averaged orbit control
RHO=P['hot_aluminum_ohm_m']
HOURS=Q_(1,'yr').to('h').m
def dust(r,cosine):
    # Three paired directions; at normal incidence sun-facing area sees mainly radial dust.
    # Factor 2 makes a randomly oriented two-sided plate reproduce twice one-sided flux.
    s=math.sqrt(max(0,1-cosine*cosine))
    return 1.488*r**-1.8*4*(.30*cosine+.55*s*.7071+.15*s*.7071)
@lru_cache(maxsize=16000)
def mismatch(n,p):
    count=n//2
    if p>=1:return 1.
    k=np.arange(1,count+1)
    return float(max(k/count*binom.sf(k-1,count,p)))
def retention(tech,r,mu,age,stowed,fatal):
    # Conservative common MPPT: a string contributes only when above commanded bypass group count.
    p=math.exp(-dust(r,mu)*age*2*.0625**2*fatal)
    return math.exp(-P['radiation_loss_per_year_at_1AU']*age/r**2-P['storage_loss_per_year']*stowed)*mismatch(TECH[tech][3],round(p,7))
def env(r,solar=1.,sec=(0.,0.),radsec=(0.,0.),aged=False):
    return dict(r=r,solar=solar,sec=sec,radsec=radsec,aged=aged)
def thermo(tech,en,age=0,stowed=0,demand=1e5,scale=1.,hostarea=156.,fault_tiles=0,auto=True,fixed_mu=None,fatal=None,hotel_W=HOTEL,leaf_bus=None):
    r=en['r'];S=S1/r**2*en['solar']; aged=en['aged']; area=A*scale
    # Constrain open-circuit radiation and loaded thermal control with independent spring feather.
    fsky=(.94+.90)*(.85 if aged else 1)
    e=.845*fsky; pv_alpha=.86; secondary=.845*sum(en['sec'])
    pv_limit=363 if tech=='perovskite' else (397 if tech=='CIGS' else 413)
    # Mission command retains SYS paired cant; thermistor guard can feather further.
    mu=min(1.,(r/.65)**2)
    if auto:
        mu=min(mu,max(0,(e*SIG*(pv_limit-1)**4-secondary)/(pv_alpha*S)))
    if fixed_mu is not None:mu=fixed_mu
    inc=S*mu
    ret=retention(tech,r,mu,age,stowed,P['dust_group_fatal_probability'] if fatal is None else fatal)
    eta,slope,vc,ns,*_=TECH[tech]
    def effective(T): return max(0,eta*(1+slope*(T-298.15))*.9216*.965*ret)
    def solv(Q):
        return ((pv_alpha*inc+secondary-Q/area)/(e*SIG))**.25
    oc=solv(0.)
    def gross(T):return inc*area*effective(T)
    tm=brentq(lambda T:e*SIG*T**4-pv_alpha*inc-secondary+gross(T)/area,40,650)
    grossmax=gross(tm)
    # Vmp includes technology-specific voltage coefficient proxy, individual input MPPT windows.
    v=vc*ns*max(.45,1+(slope-.00045)*(tm-298.15))
    low_window={'Si':53,'III-V':75,'CIGS':42,'perovskite':60}[tech]
    if v<low_window:grossmax=0.
    leaf = leaf_bus or {"voltage_V":48, "conductor_mm2":420, "cooled_endpoints":8}
    volts = leaf["voltage_V"]
    section = leaf["conductor_mm2"] * 1e-6
    endpoints = leaf["cooled_endpoints"]
    # Frozen R2 used 156 taps even in fault trials. The reviewed bus uses powered taps.
    live_feeds = max(0, 156 - fault_tiles) if leaf_bus is not None else 156
    if min(volts, section, endpoints) <= 0:
        raise ValueError("A powered leaf requires positive voltage, conductor area and cooling")
    if not live_feeds:
        demand = 0.
    def distribution(q):
        # 100 tapes to 20 stages, 4 trunks to hub. Full trunk current over entire length upper-bound.
        tap=100*scale*(q/(100*scale*max(v,1)))**2*2*3.5*RHO/8e-6
        conv=(q-tap)*(1-P['mppt_efficiency'])
        i=(q-tap-conv)/(4*1000)
        trunk=4*i*i*2*26.5*RHO/30e-6
        bus=q-tap-conv-trunk
        h=max(0,bus-hotel_W)
        root=(h/1000)**2*(2*4*RHO/120e-6+.0006)
        endpoint=(h-root)*.98
        # Uniform 48 V taps on 2 leaves. One-third full-root I²R on each tapped pair.
        ileaf=endpoint/(2*volts)
        leaf_trunk=2*ileaf**2*(2*14*RHO/section)/3
        leaf_taps=live_feeds*(endpoint/(max(1,live_feeds)*volts))**2*(2*1.3*2.2e-8/4e-6)
        rail=max(0,(endpoint-leaf_trunk-leaf_taps)*P['useful_point_of_load_efficiency'])
        return dict(bus_W=bus,root_loss_W=root,endpoint_loss_W=h-root-endpoint,leaf_loss_W=leaf_trunk+leaf_taps,
            POL_loss_W=max(0,endpoint-leaf_trunk-leaf_taps-rail),tap_loss_W=tap,MPPT_loss_W=conv,gen_trunk_loss_W=trunk,rail_W=rail)
    free=distribution(grossmax)
    rad_eps=.78 if aged else .86;rad_a=.16 if aged else .105
    # Edge sun intrudes through 2° attitude error + full solar half-diameter. Allocate solar to exposed face.
    edge=math.sin(math.radians(2)+C.R_sun.to('m').m/(C.AU.to('m').m*r))
    sky=(.91+.87)*(.85 if aged else 1)
    # Finite temperature wings occupy a bounded fraction of the finite front/rear hemispheres.
    # Remaining non-sky fraction modeled at same hot PV temperature (conservative).
    view=.10
    alive=max(1,hostarea-fault_tiles)
    rth=math.log(.0625/.016)/(2*math.pi*160*.0012)+.85  # sheet + measured-required TIM, package K/W
    def test(q):
        b=distribution(q);T=solv(q)
        heat=b['rail_W']+b['POL_loss_W']+b['leaf_loss_W']
        solar_ir=rad_a*S*edge+rad_eps*sum(en['radsec'])
        mutual=view/(1/.845+1/rad_eps-1)
        rad_y=sky*rad_eps+mutual
        f=mutual*alive/area
        yp=(pv_alpha*inc+secondary-q/area+f*(heat/alive+solar_ir)/rad_y)/(e+f-f*mutual/rad_y)
        yr=(heat/alive+solar_ir+mutual*yp)/rad_y
        T=(yp/SIG)**.25
        plate=(yr/SIG)**.25
        incoming=solar_ir+mutual*(yp-yr)
        peak=plate+b['rail_W']/(64*alive)*rth
        return b,T,incoming,plate,peak,heat
    # Hardware clamps demand, plate junction temperature and first-stage heat rejection.
    dc=min(grossmax,brentq(lambda q:distribution(q)['rail_W']-demand,0,grossmax) if free['rail_W']>demand else grossmax)
    if test(dc)[4]>P['junction_limit_K'] and test(0)[4]<=P['junction_limit_K']:
        dc=brentq(lambda q:test(q)[4]-P['junction_limit_K'],0,dc)
    elif test(0)[4]>P['junction_limit_K']:dc=0
    def package_limit(q):
        bb,tt,*_=test(q)
        ext=rad_a*S*edge+rad_eps*(sum(en['radsec'])+view*SIG*tt**4)
        def tip(loss,area,res):
            return ((loss/area+ext)/(sky*rad_eps*SIG))**.25+loss/area*res
        return max(tip(bb['endpoint_loss_W'],endpoints,1.25*math.log(.71/.14)/(2*math.pi*(160*.0012+600*.0018))+.025),
                   tip(bb['MPPT_loss_W'],40,1.3*math.log(1.03/.13)/(2*math.pi*(160*.0007+600*.0008))+.025))
    if package_limit(dc)>350 and package_limit(0)<350:
        dc=brentq(lambda q:package_limit(q)-350,0,dc)
    b,T,incoming,plate,junction,heat=test(dc)
    mutual_net=(incoming-rad_a*S*edge-rad_eps*sum(en['radsec']))*alive
    fin_input=rad_a*S*edge+rad_eps*(sum(en['radsec'])+view*SIG*T**4)
    def fin(loss,area):return ((loss/area+fin_input)/(sky*rad_eps*SIG))**.25
    mppt=fin(b['MPPT_loss_W'],40.)+b['MPPT_loss_W']/40*(1.3*math.log(1.03/.13)/(2*math.pi*(160*.0007+600*.0008))+.025)
    endpoint=fin(b['endpoint_loss_W'],endpoints)+b['endpoint_loss_W']/endpoints*(1.25*math.log(.71/.14)/(2*math.pi*(160*.0012+600*.0018))+.025)
    # Source, endpoint & hub plates separately checked; operating limits engineering screens.
    passT=T<=pv_limit+1e-5 and oc<=447 and junction<=360.001 and mppt<=350.001 and endpoint<=350.001
    return dict(tech=tech,r_AU=r,cosine=mu,cant_deg=math.degrees(math.acos(mu)),PV_K=T,open_K=oc,PV_limit_K=pv_limit,
      max_MPP_gross_W=grossmax,max_MPP_bus_W=free['bus_W'],dispatched_gross_W=dc,**b,hot_string_V=v,
      PV_retention=ret,plate_K=plate,junction_K=junction,mppt_fin_K=mppt,endpoint_fin_K=endpoint,thermal_pass=bool(passT),
      eligible_load_W=b['rail_W'] if passT else 0.,PV_direct_incident_W=inc*area,PV_direct_reflected_W=.14*inc*area,
      PV_secondary_incident_W=sum(en['sec'])*area,PV_secondary_reflected_W=.155*sum(en['sec'])*area,
      PV_emitted_W=e*SIG*T**4*area,PV_transmitted_W=0.,rack_net_electrical_heat_W=heat,
      rack_external_absorbed_W=incoming*alive,rack_emitted_W=sky*rad_eps*SIG*plate**4*alive,
      rack_direct_incident_W=S*edge*alive,rack_direct_reflected_W=(1-rad_a)*S*edge*alive,
      rack_secondary_incident_W=sum(en['radsec'])*alive,rack_secondary_reflected_W=(1-rad_eps)*sum(en['radsec'])*alive,
      PV_to_rack_net_IR_W=mutual_net,
      panel_residual_W=inc*area*.86+secondary*area-dc-e*SIG*T**4*area-mutual_net,
      rack_residual_W=heat+incoming*alive-sky*rad_eps*SIG*plate**4*alive)
