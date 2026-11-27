"""Independent SI node and circuit solution; no imports of owner calculation code.
Numbers without a measurement are review or project design allocations, see SWX.md.
"""
import math
import hashlib
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom
from scipy.constants import Stefan_Boltzmann as sigma, astronomical_unit as AU, c, g
import trimesh

from common import SWARM, U, INPUTS, data, save

L = 3.828e26
SUN = L / (4 * math.pi * AU**2)
AREA = 4 * 25 * 6.25
RHO = 4.2e-8
DAY = 86400
GMS = 1.3271244e20
GEN = data('collector/out/industrial_generator.json')
CONTROL = data('collector/out/industrial_control.json')
HOTEL = CONTROL['revised_average_hotel_W']
HOST = data('collector/out/hosts.json')
LOC = data('collector/out/industrial_localization.json')['reference']


def losses(gross, voltage, hotel, leaf_v, trunk_fraction, active_tiles):
    cassette = 100 * (gross / (100 * voltage))**2 * 7 * RHO / 8e-6
    converter = .024 * (gross - cassette)
    hv = gross - cassette - converter
    harness = 4 * (hv / 4000)**2 * 53 * RHO / 30e-6
    bus = hv - harness
    at_root = max(0., bus - hotel)
    wire = (at_root / 1000)**2 * (8 * RHO / 120e-6 + .0006)
    endpoint = .98 * (at_root - wire)
    leaf = 2 * (endpoint / (2*leaf_v))**2 * 28 * RHO / (420e-6*trunk_fraction) / 3
    taps = active_tiles * (endpoint / (active_tiles*leaf_v))**2 * 2.6 * 2.2e-8 / 4e-6
    usable = .955 * (endpoint - leaf - taps)
    return dict(bus_W=bus, rail_W=usable, cable_W=wire, root_A=at_root/1000,
                heat_W=endpoint, leaf_W=leaf+taps, mppt_W=converter, endpoint_W=.02*(at_root-wire),
                hotel_W=min(bus,hotel), gen_wires_W=cassette+harness, POL_W=(endpoint-leaf-taps)*.045)


@lru_cache(maxsize=None)
def retention(radius, mu, age, stow, string, fatal):
    # Expected delivered power at the best common bypass-group threshold, before window losses.
    radial_flux = 1.488 * radius**-1.8 * 4*(.30*mu+.70*.7071*math.sqrt(1-mu*mu))
    survival = math.exp(-radial_flux*age*2*.0625**2*fatal)
    groups = string//2
    k = np.arange(1,groups+1)
    mismatch = max(k/groups * binom.sf(k-1,groups,survival))
    return mismatch * math.exp(-.009*age/radius**2-.003*stow)


def point(radius=.65, age=0., stow=2.25, tech='Si', tiles=156, leaf_v=48., metal=1.,
          aged=False, hotel=HOTEL, fatal=.08, illumination=1., earth=False, target=1e5, full_sun=False, converter_count=8, cell_eff=None, fluence_factor=None):
    s = SUN/radius**2*illumination
    pv_sky=.845*(.94+.90)*(.85 if aged else 1)
    rack_em=.78 if aged else .86
    rack_alpha=.16 if aged else .105
    rack_sky=rack_em*(.91+.87)*(.85 if aged else 1)
    alpha=.86
    pv_env=.845*190 if earth else 0.
    mu=min(1., (radius/.65)**2, (pv_sky*sigma*412**4-pv_env)/(alpha*s))
    if full_sun: mu=1.
    intercepted=AREA*mu*s
    pv_in=alpha*intercepted+AREA*pv_env
    rack_in=rack_alpha*s*math.sin(math.radians(2)+695700000/(radius*AU))+(rack_em*140 if earth else 0.)
    exchange=.10/(1/.845+1/rack_em-1)
    eff, slope, vcell, count = (.174,-.0036,.51,320) if tech=='Si' else (.302,-.0023,2.35,80)
    retain=retention(radius,mu,age,stow,count,fatal)
    if cell_eff is not None: eff=cell_eff
    if fluence_factor is not None: retain=fluence_factor
    potential=lambda T: intercepted*eff*.9216*.965*retain*(1+slope*(T-298.15))
    # Owner's isolated panel and MPP voltage convention, independently solved.
    tmp=brentq(lambda T: AREA*pv_sky*sigma*T**4+potential(T)-pv_in,200,550)
    voltage=count*vcell*(1+(slope-.00045)*(tmp-298.15))
    gross_peak=potential(tmp) if voltage >= (53 if tech=='Si' else 75) else 0.
    def circuit(q):return losses(q,voltage,hotel,leaf_v,metal,tiles)
    def temperatures(q):
        line=circuit(q)
        # Symmetric radiative conductance between wing and rack, finite external sky.
        common=tiles*exchange
        matrix=[[AREA*pv_sky+common,-common],[-common,tiles*rack_sky+common]]
        forcing=[pv_in-q,rack_in*tiles+line['heat_W']]
        x,y=np.linalg.solve(matrix,forcing)
        panel,plate=(x/sigma)**.25,(y/sigma)**.25
        package_R=math.log(.0625/.016)/(2*math.pi*160*.0012)+.85
        junction=plate+line['rail_W']*package_R/(64*tiles)
        env=rack_in+rack_em*.10*sigma*panel**4
        def hot_tip(power,area,res):
            return ((power/area+env)/(rack_sky*sigma))**.25+power/area*res
        endpoint_tip=hot_tip(line['endpoint_W'],converter_count,1.25*math.log(.71/.14)/(2*math.pi*(160*.0012+600*.0018))+.025)
        mppt_tip=hot_tip(line['mppt_W'],40,1.3*math.log(1.03/.13)/(2*math.pi*(160*.0007+600*.0008))+.025)
        residual=pv_in+rack_in*tiles+line['heat_W']-q-AREA*pv_sky*x-tiles*rack_sky*y
        return panel,plate,junction,endpoint_tip,mppt_tip,residual
    def limit(q):
        t=temperatures(q)
        return max(t[2]-360,t[3]-350,t[4]-350)
    peak=circuit(gross_peak)
    dispatch=brentq(lambda q:circuit(q)['rail_W']-target,0,gross_peak) if peak['rail_W']>target else gross_peak
    if limit(dispatch)>0:dispatch=brentq(limit,0,dispatch) if limit(0)<0 else 0.
    line=circuit(dispatch)
    pv,plate,junction,endpoint,mppt,residual=temperatures(dispatch)
    assert abs(residual)<1e-6
    meter=sum(line[k] for k in ['rail_W','cable_W','mppt_W','endpoint_W','leaf_W','gen_wires_W','POL_W','hotel_W'])
    assert abs(meter-dispatch)<1e-6
    return dict(solar_W_m2=s,projected_PV_m2=AREA*mu,mu=mu,PV_incident_W=intercepted,retention=retain,
                open_isolated_K=(pv_in/(AREA*sigma*pv_sky))**.25,PV_K=pv,plate_K=plate,junction_K=junction,
                endpoint_K=endpoint,MPPT_K=mppt,max_gross_W=gross_peak,max_bus_W=peak['bus_W'],
                thermal_residual_W=residual,electrical_residual_W=dispatch-meter,dispatched_gross_W=dispatch,**line)


def main():
    b=point()
    for key,owner in [('PV_K','PV_K'),('max_bus_W','max_MPP_bus_W'),('plate_K','plate_K'),('rail_W','rail_W')]:
        assert math.isclose(b[key],GEN['operating_point'][owner],rel_tol=1e-6)
    scene=trimesh.load_scene(SWARM/'collector/cad/exports/industrial_compute.glb')
    mesh_path='collector/cad/exports/industrial_compute.glb'
    INPUTS[mesh_path]=hashlib.sha256((SWARM/mesh_path).read_bytes()).hexdigest()
    pressure=(U.Quantity(b['solar_W_m2'],'W/m^2')/U.Quantity(c,'m/s')).to('Pa').magnitude
    mu=b['mu']
    force=pressure*AREA*mu*(.86+2*.14*mu**2)
    flight={}
    for k,mass,fill,cases in [('standard',GEN['mass_kg'],60,'service_cases'),('localized',LOC['mass_kg'],64,'reference_service_cases')]:
        grown=(mass+HOST['host_increment_kg'])*1.18
        dv=.65*1800*g*(-math.log1p(-.9*fill/grown))
        case=CONTROL[cases]
        residual=case['persistent_10pct_shadow']['residual_max_rolling20_m_s']
        clear=max(case[n]['residual_max_rolling20_m_s'] for n in ['phase_90_deg','phase_180_deg','one_pair_parked_and_trim'])
        flight[k]=dict(grown_kg=grown,dv_m_s=dv,clear_budget_m_s=135+1.25*clear,
                       shadow_budget_m_s=135+1.25*residual,full_photon_time_fraction=case['nominal']['days_fraction_fully_photonic'],
                       integrated_norm_ratio_two_worst_windows=case['nominal']['residual_max_rolling20_m_s']/case['nominal']['full_max_rolling20_m_s'])
    cases={str(age):point(age=age) for age in [0,5,9.99,10,15,20]}
    drops={}
    for fatal in [0,.08,.16]:
        f=lambda y:point(age=y,fatal=fatal)['rail_W']-99999.
        drops[str(fatal)]=brentq(f,0,40) if f(40)<0 else None
    redesigned=point(leaf_v=96,metal=.5)
    parts={p['name']:p['mass_kg'] for p in HOST['parts']}
    saving=parts['Leaf distribution trunk conductors']/2
    # Reassign packages to surviving tiles only at existing sites, fixed concurrent rail target.
    tile_limits={str(aged):next((n for n in range(1,221) if point(tiles=n,aged=aged)['rail_W']>=99999),None) for aged in [False,True]}
    press_force_max=2*pressure*(625+72)
    gravity=GMS/(AU*.65)**2
    wet=GEN['mass_kg']+HOST['host_increment_kg']
    rad_env=.105*b['solar_W_m2']*math.sin(math.radians(2)+695700000/(.65*AU))
    rad_env+=.1/(1/.845+1/.86-1)*sigma*(b['PV_K']**4-310**4)
    area_at_310=b['heat_W']/(1.78*.86*sigma*310**4-rad_env)
    result=dict(area_planform_for_310K_m2=area_at_310,reference=b,age_sweep=cases,no_replacement_first_below_99999_W_year=drops,
        aged_optics=point(aged=True),aged_10pct_tiles_out=point(tiles=140,aged=True),tiles_for_100kW=tile_limits,
        pilot=point(1,tech='III-V',stow=.4,hotel=480,earth=True),sun_normal_open_K=point(full_sun=True)['open_isolated_K'],
        industrial_bus_W_kg=b['max_bus_W']/GEN['mass_kg'],industrial_pair_rail_W_kg=1e5/wet,
        at_one_AU_same_Si_bus_W_kg=point(1)['max_bus_W']/GEN['mass_kg'],
        pressure_Pa=pressure,wing_radial_force_N=force,torque_at_50mm_Nm=force*.05,
        ideal_hover_mass_kg=press_force_max/gravity,gravity_N=wet*gravity,statite_max_beta=press_force_max/(wet*gravity),
        flight=flight,glb_extents_m=scene.extents.tolist(),pressure_unit_check=bool(pressure>0),
        redesign_96V_half_trunk=redesigned,redesign_saves_kg=saving,redesign_net_pair_kg_before_new_electronics=wet-saving,
        redesign_break_even_endpoint_efficiency_loss_approx=(b['leaf_W']-redesigned['leaf_W'])/b['heat_W'],
        pilot_vendor_cell_mass_kg=576*.000870/.0037,pilot_design_cell_mass_kg=576*.132)
    save('collector.json',result)

if __name__=='__main__':main()
