"""Rebuild launch, manufacturing, on-orbit spares and useful energy as dated flows."""
import math
import numpy as np
from collections import defaultdict
from common import U, data, save
from collector import point

def eclipse():
    R=6378137
    r=R+550e3
    inclination=math.acos(-(2*math.pi/(365.25*86400))/(1.5*.00108263*math.sqrt(3.9860044e14/r**3)*(R/r)**2))
    # Continuous orbital phase integration at each mean solar longitude, cylindrical shadow.
    longitude=np.arange(65536)*2*math.pi/65536
    tilt=math.radians(23.44)
    sin_beta=(np.sin(inclination)*(np.cos(longitude)**2+np.sin(longitude)**2*math.cos(tilt))
              +math.cos(inclination)*np.sin(longitude)*math.sin(tilt))
    fraction=np.arccos(np.minimum(1,math.sqrt(1-(R/r)**2)/np.sqrt(1-sin_beta**2)))/math.pi
    return dict(inclination_deg=math.degrees(inclination),refined=float(fraction.mean()),
                max_orbit_blackout_minutes=float(fraction.max()*2*math.pi*math.sqrt(r**3/3.9860044e14)/60))

def pilot():
    p=data('collector/out/element.json')
    rows=p['parts']+data('collector/out/hosts.json')['parts']
    packaging=data('collector/out/assembly_details.json')['packaging_parts']
    sum_kg=lambda rows:sum(row['count']*row['unit_mass_kg'] for row in rows)
    wet=sum_kg(rows); reserve_kg=wet*1.18+sum_kg(packaging)
    purchased=sum(r['mass_kg']*r['import_fraction'] for r in rows)
    route=data('mercury/out/mercury_r2.json')['orbital_freight_and_energy']['comparison'][0]
    price=route['initial_input_GWh']/route['installed_system_kg']
    cost=lambda mass,precision:mass*price+precision*.0007
    initial=cost(reserve_kg*1.08,purchased)
    eclipse_case=eclipse()
    dawn=data('architecture/out/dawn_dusk.json')['age_history']
    shade=max(x['mean_eclipse_fraction'] for x in dawn)
    ram=max(x['mean_ram_area_m2'] for x in dawn)
    gas=.5*1e-13*2.2*3.986e14/(6371000+550000)*ram*31557600/(24000*.8)
    annual_gas=cost(1.4*gas+14,gas)+gas*24000**2/(2*.5)/3.6e12
    draws=defaultdict(list)
    for row in rows:
        if row['exchange_interval_yr']>=20:continue
        period=math.floor(row['exchange_interval_yr']-.4)
        for yr in range(period,20,period):draws[yr].append(row)
    tile_names={'Radiating tile faceplate','Emitter finish and dielectric','Tile ribs and keyed clips',
                'Solid TIM and copper spreader','Compute package','Card SRAM local POL and board'}
    tile_mass=sum_kg([r for r in rows if r['name'] in tile_names])/156
    cost_full=data('collector/out/route_ledger.json')['LOG_additional_full_accepted_launch_GWh']
    accounts={}
    for label,fraction,extra,per_visit in [('shared',shade,0,False),('refined_eclipse',eclipse_case['refined'],0,False),
                                           ('dedicated',shade,1,False),('dedicated_every_visit',shade,1,True)]:
        output=0.; spent=initial+extra*cost_full; cross=None; expenses=[]
        for year in range(20):
            due=draws[year]
            cargo=annual_gas
            if due:cargo+=cost(sum_kg(due)*1.18**2+28,sum(r['mass_kg']*r['import_fraction'] for r in due))
            repair=year>0 and year%2==0
            if repair:
                count=math.ceil(156*(-math.expm1(-1.488*4*.30*2*.0008)))
                cargo+=cost(tile_mass*count*1.18**2+(0 if due else 28),.35*tile_mass*count)
            if per_visit and (repair or due):cargo+=cost_full
            spent+=cargo
            down=int(bool(due or repair))*2/365.25
            rail=point(1,tech='III-V',age=year+.5,stow=.4,tiles=155,hotel=480,earth=True)['rail_W']
            earned=(U.Quantity(rail,'W')*U.Quantity(1,'year')).to('GWh').m*(1-fraction)*.94*(1-down)
            if cross is None and output+earned>=spent:cross=.4+year+(spent-output)/earned
            output+=earned
            expenses.append(cargo)
        accounts[label]=dict(through_life_GWh=spent,output_GWh=output,EROI=output/spent,payback_build_yr=cross,net_GWh=output-spent)
    truth=data('collector/out/selection.json')['selected']['years'][2]
    for k,j in [('through_life_GWh','input_GWh'),('output_GWh','load_GWh'),('payback_build_yr','first_positive_yr_from_build')]:
        assert math.isclose(accounts['shared'][k],truth[j],rel_tol=1e-8),(accounts,truth)
    return dict(generator_kg=sum_kg(p['parts']),pair_kg=wet,initial_GWh=initial,refill_kg_yr=gas,
                eclipse_fraction_owner=shade,**eclipse_case,accounts=accounts,full_launch_GWh=cost_full,
                additional_flights_to_erase_shared_net=accounts['shared']['net_GWh']/cost_full)


def laser():
    m=data('mercury/out/mercury_r1.json')
    kit=m['collector_and_transfer_recipe_per_kg_installed_before_losses']
    mass=m['transfer']['peer_reference_kit_kg']
    stages={'factory':kit['factory_electric_MJ'],'departure':kit['freight_electric_MJ'],'transfer':m['transfer']['sep_electric_MJ_per_kg_kit']}
    stage_GWh={k:(U.Quantity(v,'MJ/kg')*U.Quantity(mass,'kg')).to('GWh').m for k,v in stages.items()}
    inp=sum(stage_GWh.values())/.96
    cap=(50*U.Quantity(14,'kW')*U.Quantity(5,'year')).to('GWh').m
    r1=data('collector/round1/out/element.json')
    return dict(attempt_inputs_GWh=stage_GWh,accepted_input_GWh=inp,max_aperture_GWh=cap,max_EROI=cap/inp,
                break_even_at_nameplate_year=5*inp/cap,net_upper_GWh=cap-inp,
                payback_fixed_EOL_yr=inp/(r1['P_beamed_W']*8766/1e9),receiver_efficiency_required=inp/cap)

if __name__=='__main__':save('energy.json',dict(pilot=pilot(),laser=laser()))
