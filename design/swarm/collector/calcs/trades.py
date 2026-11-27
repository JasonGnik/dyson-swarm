"""Alternative converters on a common service boundary. Additional condenser area and mass are explicit."""
import math
from element import (D,g,pv,rad,mis,powr,spec,eff,side,A,SIG,YEAR,blanket,inventory,
                     make_layout,fleet_environment,operate,output,run,clearance)
from verification import checks

def conversion(l,r,pt,e):
    cases=[]
    # Competing blanket products can change the PV/radiator split and module count;
    # common host subsystems and material allowances are preserved.
    for name,ref,slope,retention,stack_mass,limit in [
        ('III-V ELO',.302,-.0023,.765,e['mass_by_subsystem_kg']['PV']/l['pa'],413),
        ('CIGS on PI',.19,-.0033,.82*.90,.29,393),
        ('perovskite on PI',.20,-.0020,.70*.90,.23,363),
        ('thin crystalline Si on PI',.23,-.0036,.80*.90,.41,413)]:
        options=[]
        for x,y in g['candidate_bays_m']:
            for w in range(1,x-1):
                for blank in (0,1,2):
                    if x-1-w-blank<clearance: continue
                    q=make_layout(x,y,w,blank)
                    rows,_,dry,prop=inventory(x,y,w,blank)
                    actual=sum(i['mass_kg'] for i in rows if i['subsystem']=='PV')
                    # Match propellant fraction to the altered dry mass on the same reservation policy.
                    mass=q['wet']+(q['pa']*stack_mass-actual)*(1+prop/dry)
                    b=operate(q,r,retention,ref=ref,slope=slope)
                    h=operate(q,r,retention,solar=1.63,ref=ref,slope=slope)
                    f=operate(q,r,retention,ref=ref,slope=slope,**fleet_environment(r))
                    if not (b['feasible'] and h['feasible'] and f['feasible']):continue
                    options.append(dict(name=name,ref_efficiency=ref,slope_rel_K=slope,EOL_retention=retention,
                              PV_stack_kg_m2=stack_mass,wet_kg=mass,whole_kg_m2=mass/A,
                              nominal_electric_W=b['P_electric_W'],nominal_aperture_W=b['P_beamed_W'],
                              hot_aperture_W=h['P_beamed_W'],T_nom_K=b['loaded_front_K'],T_hot_K=h['loaded_front_K'],
                              limit_K=limit,passes_temperatures=h['loaded_front_K']<=limit,
                              conversion_waste_heat_W=.90*b['flux']*q['pa']-b['P_electric_W'],
                              whole_aperture_W_kg=min(b['P_beamed_W'],h['P_beamed_W'],f['P_beamed_W'])/mass,
                              loaded_bay_m=[x,y],width_m=w,passive_width_m=blank,
                              low_grade_radiator_m2=q['ra']))
        best=max(options,key=lambda k:k['whole_aperture_W_kg'])
        cases.append(best)
    # Other solar converters replace the PV blanket on the same footprint and keep its
    # DC interface. Assess at BOL-friendly optimistic conversion points, debit heat
    # rejection and mass. Give incremental radiators unobstructed sky and no solar load.
    a=l['pa'];s=pt['flux']; base_array=e['mass_by_subsystem_kg']['PV']
    fixed_wet=e['mass_kg'];rad_density=4.0
    thermal=[]
    aux=sum(pt[k] for k in ('pump_W','hotel_W','EP_bus_W','spine_loss_W'))
    for name,through,conc,Th,Tc,eta,kg_kW,struct_density in [
        ('4x film concentrator / III-V',.88,4,450,405,.32*(1-.0023*(450-298))*.85,0.18,.80),
        ('closed Brayton',.87,600,1100,500,.48*(1-500/1100),1.30,1.2),
        ('thermionic',.87,1500,1600,700,.12,1.5,1.5),
        ('thermophotovoltaic',.85,10000,2450,325,.34,1.0,1.8)]:
        # CPV uses an absorbing receiver with the receiver heat in the condenser ledger.
        cavity=0 if conc==4 else .85*SIG*Th**4*a/conc
        absorbed=max(0,through*s*a-cavity)
        electric=absorbed*eta
        heat=absorbed-electric
        extra=heat/(2*.85*.92*SIG*Tc**4)
        installed=struct_density*a+kg_kW*absorbed/1000+rad_density*extra
        mw=fixed_wet+(installed-base_array)*(1+l['prop']/l['dry'])
        # Approximate local distribution at the nominal branch efficiency ratio.
        dc=min(l['n']*spec['dc_nameplate_W'],max(0,electric*.944-aux))
        dc=min(dc,max(0,(pt['thermal_capacity_W']*.90-aux)/(1-eff+.06)))
        thermal.append(dict(name=name,primary_area_m2=a,temperature_hot_K=Th,sink_K=Tc,
               throughput=through,concentration=conc,absorbed_W=absorbed,cavity_reradiation_W=cavity,
               internal_efficiency=eta,gross_electric_W=electric,available_aperture_W=dc*eff,
               converter_heat_rejected_W=heat,extra_condenser_m2=extra,full_low_grade_radiator_m2=l['ra'],
               incremental_converter_kg=installed,mass_kg=mw,kg_per_gross_solar_m2=mw/A,
               W_kg=eff*dc/mw,packing='Extra condenser outside 100 m square, no sun load; structure allowance optimistic'))
    for waste in (.15,.75):
        optical=.045*s*a
        dumped=waste*s*a
        extra=dumped/(2*.85*.92*SIG*320**4)
        # Retain house power via external allowance of 500 m² PV. Remove unused terminals and their panel.
        mass=fixed_wet-e['mass_by_subsystem_kg']['transmitter']-base_array-4*l['ra']+a*.9+extra*4+500*.40
        thermal.append(dict(name='direct solar pumped optical, %.0f%% low-grade waste'%(100*waste),
                 optical_W=optical,gross_electric_W=0,extra_condenser_m2=extra,converter_heat_rejected_W=dumped,
                 ambient_reflected_or_high_grade_dump_W=(1-.045-waste)*s*a,mass_kg=mass,W_kg=optical/mass,
                 packing='Separate optimistic 500 m² service PV; useful angular quality and electricity product unverified.'))
    output('conversion_trade.json',dict(fitted_direct_EOLelements=cases,thermal_alternatives_nominal_only=thermal,
          method='Direct options maximize three-environment min(W)/kg at integrated radius. Additional condenser hardware for alternatives uses optimistic unshaded emission.'))
    return cases,thermal

if __name__=='__main__':
    l,r,pt,e=run()
    tests=checks(l,r,pt,e)
    assert all(i['pass_test'] for i in tests.values())
    print(conversion(l,r,pt,e))
