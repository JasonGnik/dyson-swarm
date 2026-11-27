"""Coupled candidate for the attached compute load. Includes two-stage adversarial tests."""
import math
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.constants import Stefan_Boltzmann as sigma, c
from collector import point, SUN, AREA, HOST, GEN, CONTROL
from common import save

def main():
    cases={}
    common=dict(leaf_v=96,metal=.5,converter_count=9)
    aged=dict(aged=True,tiles=140,hotel=2638.)
    for name,configuration in [('baseline',{}),('96V_half_trunk',dict(leaf_v=96,metal=.5)),('nine_endpoint_modules',common)]:
        for name2,condition in [('clear',{}),('aged_full_burn',aged),('aged_full_burn_pre_exchange',dict(aged,age=9.99))]:
            cases[name+'_'+name2]=point(**configuration,**condition)
    def near_full(eta):
        return point(**common,**aged,age=9.99,cell_eff=eta)['rail_W']-99999.
    threshold=brentq(near_full,.174,.20)
    final=point(**common,**aged,age=9.99,cell_eff=.185)
    cases['18p5_clear']=point(**common,cell_eff=.185)
    cases['18p5_aged_full_burn']=point(**common,**aged,cell_eff=.185)
    cases['18p5_aged_full_burn_pre_exchange']=final
    parts={p['name']:p for p in HOST['parts']}
    extra_module=sum(parts[k]['unit_mass_kg'] for k in ['Regulated 1 kV to 48 V converter','Converter dry radiator fins','Endpoint graphite spreader'])
    saved=.5*parts['Leaf distribution trunk conductors']['mass_kg']-extra_module
    nominal=point();old=point(aged=True)
    force=lambda mu:SUN/.65**2/c*AREA*mu*(.86+.28*mu**2)
    change=force(nominal['mu'])-force(old['mu'])
    clear_authority=CONTROL['service_cases']['nominal']['positive_radial_increment_N']
    grown=CONTROL['grow_mass_with_compute_kg']
    leftover=max(0.,change-clear_authority)
    t0=point(.55,age=2,hotel=480,stow=0)['PV_K']
    dt=quad(lambda temp:320/(.86*SUN/.55**2-1.84*.845*sigma*temp**4),t0,447)[0]
    orbits={str(r):point(r,age=9.99,**common,**aged)['rail_W'] for r in [.60,.65,.70,.75,.82,.88,.94]}
    thinner=576*2330*(60-40)*1e-6
    pilot=point(1,tech='III-V',stow=.4,hotel=480,earth=True)
    solar_tests={str(f):point(fluence_factor=f)['rail_W'] for f in [.75,.62]}
    assert final['rail_W']>99999. and final['junction_K']<360 and final['endpoint_K']<350
    save('redesign.json',dict(cases=cases,threshold_reference_cell_efficiency=threshold,unqualified_18p5pct_test=final,
          extra_converter_assembly_kg=extra_module,net_mass_saved_kg=saved,provisional_wet_pair_kg=GEN['mass_kg']+HOST['host_increment_kg']-saved,
          aged_SRP_loss_N=change,nominal_positive_vane_authority_N=clear_authority,
          unresolved_radial_force_N=leftover,fixed_slot_lower_dv_per_year=leftover/grown*31557600,
          no_cap_orbit_rail_W=orbits,sharp_remaining_factor_only_rail_W=solar_tests,
          thirtyfive_second_feather_reaches_447_in_s=dt,normal_jam_065_asymptote_K=point(full_sun=True)['open_isolated_K'],
          thinner_Si_at_same_efficiency_mass_saved_kg=thinner,additional_glass_50um_kg=160000*.061**2*50e-6*2450,
          pilot_baseline_bus_W=pilot['max_bus_W'],
          conclusion='Candidate hardware masses retain prior part allocations. Re-test local converters, EMC, strings, strength and coating.'))
if __name__=='__main__':main()
