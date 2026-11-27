"""Named-load comparisons on the same meter. No remote sale or shipment is booked."""
import math
from physics import P, SIGMA
from scipy.optimize import brentq

def rankings(col,host,reg,hardware,spec,feeder,leo):
    e=P['round2']['economics']
    rack=host['load_design_W']
    load_in=rack/host['converter_eta']+host['network_aux_W']
    load_in+=(load_in/host['root_voltage_V'])**2*host['root_resistance_ohm']
    generator=col.get('wet_mass_kg',col['mass_kg'])
    bus=col['P_wired_bus_W']
    host_mass=host['mass_kg']
    whole_source_import=col.get('first_fill_precision_import_kg',generator*e['assumed_generator_import_fraction'])
    cases=[]
    def add(name,frame,imports,src_w,delivered,extra_repl,site,duty,qualification):
        # Conditional checkout screen; min(100 kW, throughput), hosting all 100 kW of rack mass.
        generators=math.ceil(src_w/bus) if src_w else 0
        installed=frame+generators*generator+host_mass
        ic=imports+generators*whole_source_import+host['import_kg']
        if site=='LEO': ic=installed # co-manifest everything from Earth
        series=[]
        for life in (5,10,20):
            for intensity in e['assumed_factory_and_transport_kWh_kg']:
                first=installed*intensity*1.05
                net=-first; pay=None; imported=ic*1.05; cost=first
                energy=0.
                for year in range(life):
                    repl=sum(p['total_kg'] for p in host['parts'] if year and year%p['replacement_yr']==0)
                    repl_imp=sum(p['total_kg']*p['import_mass_fraction'] for p in host['parts'] if year and year%p['replacement_yr']==0)
                    for m,i,y in extra_repl:
                        if year and year%y==0: repl+=m;repl_imp+=m*i
                    for p in col['parts']:
                        interval=p.get('exchange_interval_yr',20)
                        if year and interval and year%interval==0:
                            repl+=p['mass_kg']*generators
                            repl_imp+=p['mass_kg']*p.get('import_fraction',.4)*generators
                    cost+=repl*intensity*1.05
                    net-=repl*intensity*1.05
                    imported+=(repl if site=='LEO' else repl_imp)*1.05
                    supply=delivered*8766/1000*duty*(.995**year)
                    if pay is None and supply and net+supply>=0:pay=year-net/supply
                    energy+=supply;net+=supply
                series.append(dict(life_years=life,intensity_kWh_kg=intensity,lifetime_named_GWh=energy/1e6,
                                   through_life_input_GWh=cost/1e6,net_GWh=net/1e6,
                                   first_payback_from_commission_yr=pay,through_life_import_kg=imported,
                                   replacement_debited_energy_ratio=energy*1000/(cost*1000) if cost else None))
        cases.append(dict(option=name,site=site,qualified=qualification,generator_count=generators,
                          installed_kg=installed,source_dc_draw_W=src_w,conditional_peak_rack_W=delivered,duty=duty,
                          initial_import_kg_per_conditional_peak_kW=ic*1.05/(delivered/1000) if delivered else None,
                          actual_import_kg_per_commissioned_kW=None,firm_growth_commissioned_kW_yr=0,results=series))
    # No separate output converter on direct host; peer source output already conditioned.
    add('integrated wired rack',0,0,load_in,rack,[],'heliocentric',.8,False)
    add('near-Earth integrated rack',0,0,load_in,rack,[],'LEO',leo,False)
    # Distinct isolated B2B user bus, deliberately priced as a full extra feeder and converter.
    ref=brentq(lambda w:feeder(w)['conditioned_user_W']-load_in,0,350000)
    rows=spec['feeder_parts']
    panels=max(1,math.ceil(feeder(ref)['converter_heat_W']/(4*.75*SIGMA*(320**4-120**4))))
    add('100 m isolated feeder',spec['installed_feeder_kg']+12*panels,spec['first_fill_feeder_import_kg']+3*panels,
        ref,rack,[(x['installed_kg'],x['import_fraction'],x['life_years']) for x in rows]+[(12*panels,.25,15)],'heliocentric',.8,False)
    for r in reg:
        if r['range_km']!=1 or not r['available_net_W']: continue
        n=math.ceil(load_in/r['available_net_W'])
        bay=hardware['bays']['rf_space']
        frames=n*(hardware['regional_source_mass_kg']+r['source_increment_kg']+100*bay['mass_kg'])
        rf_parts=hardware['regional_fixed_source_parts']
        imps=n*(sum(x['total_kg']*x['import_fraction'] for x in rf_parts)+r['source_increment_kg']*.65+100*bay['first_fill_import_kg'])
        repl=[(x['total_kg']*n*100,x['import_fraction'],x['life_yr']) for x in bay['parts']]
        repl.extend((x['total_kg']*n,x['import_fraction'],x['life_yr']) for x in rf_parts)
        if r['source_increment_kg']: repl.append((r['source_increment_kg']*n,.65,8))
        add('1 km '+r['configuration']+' RF',frames,imps,n*2500,rack,repl,'heliocentric',.8,False)
        cases[-1].update(nonoverlapping_link_cells=n,field_support_scope='100 independently attached bays per cell; excludes dedicated free-flight host and field-to-user long trunks, so cost is a floor.')
    return cases
