"""Phase A mature lunar surface campuses. Q_ uses the shared design Pint registry."""
import csv
import json
import hashlib
import math
from collections import Counter
from pathlib import Path
import numpy as np
from swarm_common import Q_, C
from polar_field import run
from operation import combined_profile

BASE=Path(__file__).resolve().parents[1]
AW={'Si':28.085,'Fe':55.845,'Ti':47.867,'Al':26.982,'O':15.999,'C':12.011}
FORM={'SiO2':('Si',1,2),'FeO':('Fe',1,1),'TiO2':('Ti',1,2),'Al2O3':('Al',2,3)}


def equipment(name="mature_parts"):
    with (BASE/'calcs'/(name+'.tsv')).open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
    for r in rows:
        r['per_campus']=int(r['per_campus'])
        for key in ('kg_each','conditional_local_kg_each'):r[key]=float(r[key])
        r['mass_kg_per_campus']=r['kg_each']*r['per_campus']
        assert 0<=r['conditional_local_kg_each']<=r['kg_each']
    return rows


def chemistry(p,fe=None):
    ore=p['feed_kg_h'];wt=p['oxide_fractions'];fe=p['mre_FE'] if fe is None else fe
    def split(oxide,mass):
        metal,n,k=FORM[oxide]
        frac=n*AW[metal]/(n*AW[metal]+k*AW['O'])
        return mass*frac,mass*(1-frac)
    def reduce(route, fractions):
        products=Counter(); oxygen=0; residue=ore[route]
        for oxide,fraction in fractions.items():
            converted=ore[route]*wt[oxide]*fraction
            metal,o=split(oxide,converted);products[FORM[oxide][0]]+=metal
            oxygen+=o;residue-=converted
        return products,oxygen,residue

    mm,mo,mr=reduce('MRE',{'SiO2':.20,'FeO':.60})
    cm,co,cr=reduce('Carbon',{'SiO2':.08,'FeO':.75})
    am,ao,ar=reduce('Alumina',{'Al2O3':.55*.90})
    tm,to,tr=reduce('FFC',{'TiO2':.50*.85})
    # 4 F per mole O2. Allocate unproductive charge via FE. A bad melt can limit the whole parallel train.
    amps=(Q_(mo,'kg/h')/Q_(.031998,'kg/mol')*4*Q_(96485.33,'C/mol')/fe).to('A').magnitude
    Icell=amps/224
    volts=2.95+Icell*.008/(p['mre_conductivity_S_m']*.050)
    dissolved=am['Al']+ao
    stoich_carbon=(ao+to)*AW['C']/(2*AW['O'])
    carbon=stoich_carbon*1.2
    tcs=.70  # kg/h Si in selected ferrosilicon charged to the chlorosilane train
    si=mm['Si']+cm['Si'];iron=mm['Fe']+cm['Fe']
    assert tcs<si
    refined=tcs*p['silicon_acceptance_fraction']
    area=4*60/100*.80
    area_good=area*p['fab_yield']
    dep_si=area*.0466;dep_other=area*.080
    good_glass=ore['Glass']*.82
    captured=mo*p['oxygen_capture']['MRE']+co*p['oxygen_capture']['Carbon']
    # HCl salt/solution, methane, Ti salt, water and airborne wear are made up at the modeled purge rate.
    makeup={'carbon_anodes':carbon,'film_contacts_and_seals':dep_other,
            'acid_equivalent':(ore['Alumina']*wt['Al2O3']*.55*2.146+tcs*3.895)*.015,
            'carbothermal_methane':co*16.04/15.999*.02,'CaCl2':ore['FFC']*wt['TiO2']*.50/.70*2*.02,
            'tool_refractory_consumables':.40,'water_and_makeup_fluoride':.50}
    outs={'cast_glass':good_glass-2.5*area,
          'PV_laminate':area_good*(2.5+.0233+.060),'refined_6N_Si_after_fab':refined-dep_si,
          'mixed_FeSi_stock':(si-tcs)*.88+iron*.15,
          # Accepted Fe equivalent in the separate cast stream. Gross alloy mass is unmeasured.
          'Fe_equivalent_in_cast_stock':iron*.72,'Al_equivalent_ingot':am['Al']*.92,
          'Ti_equivalent_in_sponge':tm['Ti']*.90,'instrument_grade_O2':captured}
    waste={'glass_cull':ore['Glass']-good_glass,'MRE_residue':mr,'Carbon_residue':cr,'FFC_residue':tr,
           'Alumina_residue':ar,'metal_assay_trim':(si-tcs)*.12+iron*.13+am['Al']*.08+tm['Ti']*.10,
           'Si_distillation_tails':tcs-refined,'fab_source_losses_and_rejects':area*2.5+dep_si+dep_other-outs['PV_laminate'],
           'oxygen_cleaning_purge':mo+co-captured,'anode_CO2':ao+to+stoich_carbon,'carbon_dust_and_anode_butts':carbon-stoich_carbon,
           'reagent_and_wear_purges':sum(makeup[k] for k in makeup if k not in ('carbon_anodes','film_contacts_and_seals'))}
    closure=sum(ore.values())+sum(makeup.values())-sum(outs.values())-sum(waste.values())
    assert abs(closure)<1e-8 and min(outs.values())>=0
    # Paired electrical input and ultimate cold-loop fraction. The rest is assigned to the warm loop.
    power={'Mine':(.08*sum(ore.values()),.65),'MRE':(amps*volts/1000/.92+1.05*ore['MRE'],.10),
           'Carbon':(2*ore['Carbon']+8*co,.12),'FFC':(24+22*tm['Ti'],.25),
           'Alumina':(2.3*ore['Alumina']+17*am['Al'],.12),'Silicon':(140*refined+22,.30),
           'Glass':(1.4*ore['Glass'],.06),'Fab':(55*area,.50),
           'Gas':(.8*captured+4,.75),'Machine':(36,.55)}
    return {'feed_kg_h':ore,'product_kg_h':outs,'waste_kg_h':waste,'imported_makeup_kg_h':makeup,
            'total_material_residual_kg_h':closure,'mre_A':amps,'mre_cell_A':Icell,'mre_cell_V':volts,
            'mre_reduced_metal_content_kg_h':dict(mm),'carbothermal_reduced_metal_content_kg_h':dict(cm),
            'alumina_metal_before_acceptance_kg_h':am['Al'],'FFC_titanium_before_acceptance_kg_h':tm['Ti'],
            'mre_oxygen_evolved_kg_h':mo,'carbon_oxygen_evolved_kg_h':co,'mre_FE':fe,
            'gross_refined_Si_kg_h':refined,'fab_attempt_m2_h':area,'fab_good_m2_h':area_good,
            'laminate_retained_import_fraction':.060/(2.5+.0233+.060),
            'fab_import_makeup_kg_per_accepted_m2':dep_other/area_good,
            'power_kW':{k:v[0] for k,v in power.items()},
            'process_warm_kW':sum(x*(1-y) for x,y in power.values()),'process_cold_kW':sum(x*y for x,y in power.values())}


def ramp():
    # Effective charge + hot-face mass, Cp (kJ/kg/K), delta T, effective latent kJ/kg and net electric efficiency.
    masses={'MRE charge':[224*33,1.0,1550,400,.68],'MRE walls':[224*18,.95,1550,0,.68],
            'carbothermal/FFC':[1900,.95,1250,160,.65],'Al melt and hearth':[2500,1.0,900,200,.70],
            'glass/anneal':[3300,.90,1100,130,.70],'Si and process tooling':[1700,.80,850,50,.72]}
    return {k:v[0]*(v[1]*v[2]+v[3])/3600/v[4] for k,v in masses.items()}


def schedule(profile,p,c,limits,*,racks,essential,goal,scale=1):
    cap=racks*140*.85*.80
    soc=cap;min_soc=cap;unmet=0.;locked=False
    led=Counter(); hours=Counter();cool_peaks=[0.,0.]
    ramp_energy=sum(ramp().values()); remaining=ramp_energy;hot=False;witness=2;starts=0
    active=c['process_warm_kW']+c['process_cold_kW']
    # Reserve 50 t x port electricity exactly once in the industrial work allowance.
    port=p['freight_offer_kg_year']*5.528846153846154/3.6/p['operating_hours_target']
    for i,solar in enumerate(profile*scale):
        left=solar;direct=min(essential,left);left-=direct
        take=min(soc,(essential-direct)/.95);soc-=take;min_soc=min(min_soc,soc)
        deficit=essential-direct-take*.95
        if deficit>1e-7:locked=True;unmet+=deficit
        led['direct_survival']+=direct;led['battery_to_survival']+=take*.95
        charge=min(left,p['charging_kW'],(cap-soc)/.94);soc+=charge*.94;left-=charge;led['charge_input']+=charge
        cold=essential+charge*.06;warm=0.
        hotel=p['awake_kW']-essential
        if not locked and hours['processing']<goal and left>=hotel and cold+hotel<=limits[1]:
            left-=hotel;cold+=hotel;led['awake_increment']+=hotel
            if hot:
                qport=port if witness==0 else 0.
                total=active+qport
                if left>=total and cold+c['process_cold_kW']<=limits[1] and c['process_warm_kW']+.35*qport<=limits[0]:
                    warm=c['process_warm_kW']+.35*qport;cold+=c['process_cold_kW'];left-=total
                    if witness:
                        witness-=1;hours['witness']+=1;led['witness']+=active
                    else:
                        hours['processing']+=1;led['processing']+=active;led['freight_service']+=qport
                else:
                    hot=False;remaining=ramp_energy;witness=2
            if not hot:
                # Begin only in a window that supports a useful campaign. Abort a partial ramp if supply collapses.
                ramp_kW=min(1200.,limits[0]*.95)
                if cold+c['process_cold_kW']<=limits[1] and left>=ramp_kW and (remaining<ramp_energy or (i+36<len(profile) and np.min(profile[i:i+36]*scale)>active+p['awake_kW']+port)):
                    if remaining==ramp_energy:starts+=1
                    q=min(ramp_kW,remaining);remaining-=q;left-=q;warm=q;led['ramp']+=q;hours['ramp']+=1
                    if remaining<1e-8:hot=True
                else:remaining=ramp_energy
        elif hours['processing']<goal:
            hot=False;remaining=ramp_energy;witness=2
        cool_peaks=[max(cool_peaks[0],warm),max(cool_peaks[1],cold)]
        led['curtailment']+=left
    solar=float(np.sum(profile*scale))
    residual=solar-(sum(led.values())-led['battery_to_survival'])
    assert abs(residual)<1e-4 and abs(soc-cap-.94*led['charge_input']+led['battery_to_survival']/.95)<1e-6
    assert all(v<=lim+1e-7 for v,lim in zip(cool_peaks,limits))
    return {'generated_kWh':solar,'energy_kWh':dict(led),'hours':dict(hours),'starts':starts,
            'minimum_internal_kWh':min_soc,'end_internal_kWh':soc,'unserved_essential_kWh':unmet,
            'service_locked_after_loss':locked,'thermal_peaks_kW':cool_peaks,'bus_residual_kWh':residual}


def collector_versions(pilot):
    folder=BASE.parent/'collector/out'
    industrial=json.loads((folder/'industrial_generator.json').read_text())
    local_doc=json.loads((folder/'industrial_localization.json').read_text());local=local_doc['reference']
    source={'industrial_revision':industrial['revision'],'recipe_revision':local_doc['revision'],
            'gross_DC_W':industrial['P_electric_W'],'named_load_W':industrial['P_named_load_W'],
            'current_wet_kg':industrial['mass_kg'],'current_installed_kg':industrial['installed_system_mass_kg'],
            'localized_wet_kg':local['mass_kg'],'localized_host_with_growth_kg':local['installed_with_host_grown_kg']}
    sizes={'Phase 1 flight comparator':(pilot['specific_power_W_kg'],pilot['P_named_load_W']/pilot['installed_system_mass_kg']),
           'Industrial Si current-grade':(source['gross_DC_W']/source['current_wet_kg'],source['named_load_W']/source['current_installed_kg']),
           'Industrial Si localized reference':(source['gross_DC_W']/source['localized_wet_kg'],source['named_load_W']/source['localized_host_with_growth_kg'])}
    return {'normalized_fields':source,'source_fields_sha256':hashlib.sha256(json.dumps(source,sort_keys=True).encode()).hexdigest()},sizes


def build(params,phase1,hw):
    p=params['mature'];rows=equipment();c=chemistry(p);loads=c['power_kW']
    flux=(C.L_sun/(4*math.pi*C.AU**2)).to('W/m^2').magnitude
    pv=800*15*flux*.25/1000
    profile=run('split')[0]*pv*p['protected_bus_efficiency']*p['industrial_field_factor']
    degraded=combined_profile(run('split',.25)[0]*pv*p['protected_bus_efficiency']*p['industrial_field_factor'])
    def design_limits(cold_tiles,available=.875):
        return [hw['thermal'][loop]['net_W_m2']*10*count*available/1000 for loop,count in [('warm',300),('cold',cold_tiles)]]
    counts={r['system']:r['per_campus'] for r in rows if r['system']=='Storage' and r['article'].startswith('140')}
    assert counts['Storage']==p['storage_racks']
    cold_tiles=next(r['per_campus'] for r in rows if r['article']=='Cold radiator cassette')
    limits=design_limits(cold_tiles)
    def op(prof,racks,essential,goal=3000,scale=1,cold=cold_tiles):
        return schedule(prof,p,c,design_limits(cold),racks=racks,essential=essential,goal=goal,scale=scale)
    nominal=op(profile,p['storage_racks'],p['emergency_kW'])
    tests={'initial_cold_panels':op(profile,72,15,cold=180),'initial_storage_compound':op(degraded,59,18,scale=.60),
           'intermediate_storage_compound':op(degraded,71,18,scale=.60),'compound':op(degraded,p['storage_racks']-1,18,scale=.60),'extended_output':op(profile,p['storage_racks'],15,goal=8760)}
    tests['loss_of_two_radiator_strings']=schedule(profile,p,c,design_limits(cold_tiles,.75),
                                                racks=p['storage_racks'],essential=p['emergency_kW'],goal=3000)
    h=nominal['hours'].get('processing',0);wh=nominal['hours'].get('witness',0)
    mass=sum(r['mass_kg_per_campus'] for r in rows)
    local=sum(r['per_campus']*r['conditional_local_kg_each'] for r in rows)
    partmass=Counter()
    for r in rows:partmass[r['system']]+=r['mass_kg_per_campus']
    # Distinguish a sustained electrical customer from hypothetical displacement of imported materials.
    # Sized as a separate receiving PV support package using the explicit mature mast/feeder mass.
    depot=equipment('depot_parts')
    depot_mass=sum(r['mass_kg_per_campus'] for r in depot)
    # Assign candidate local structural content to separate commodity stocks. Alloy and ceramic
    # buckets require formed and inspected copies; no electronic or precision mechanism is copied.
    metals={'Mine':(.50,.25),'MRE':(.05,.15),'Carbon':(.15,.20),'FFC':(.10,.20),'Alumina':(.15,.15),
            'Silicon':(.20,.15),'Glass':(.10,.10),'Fab':(.45,.10),'Machine':(.20,.45),'Gas':(.70,.20),
            'Power':(.75,.03),'Storage':(.75,.10),'Thermal':(.74,.08),'Mobility':(.62,.25),'Landing':(0,0),
            'Structures':(.09,.02),'Freight':(.60,.15),'Control':(.65,.10),'Stores':(.20,.15)}
    net_parts=Counter()
    for r in rows:
        a,f=metals[r['system']];unit=r['conditional_local_kg_each']
        r['local_allocation_kg_each']={'Al':unit*a,'Fe':unit*f,'glass_ceramic':unit*(1-a-f)}
        for k,v in r['local_allocation_kg_each'].items():net_parts[k]+=v*r['per_campus']
    yields={'Al':.84,'Fe':.80,'glass_ceramic':.86}
    materials={k:v/yields[k] for k,v in net_parts.items()}
    adverse=chemistry(dict(p,mre_conductivity_S_m=10,fab_yield=.4),fe=.30)
    bad_limit=min(1,250/adverse['mre_cell_A'],(8-2.95)*10*.05/.008/adverse['mre_cell_A'])
    # Hold back sheltered work-pack energy / robot-hours before offering material to construction.
    regular_products=c['product_kg_h']; parent_stock={'Al':regular_products['Al_equivalent_ingot']*h*.70,
                'Fe':regular_products['Fe_equivalent_in_cast_stock']*h*.70,
                'glass_ceramic':(regular_products['cast_glass']*h-p['freight_offer_kg_year'])*.70}
    copies={}
    for delivery,buy_alloy in [(r,b) for r in (0,50000,150000,500000) for b in (False,True)]:
        needed=materials.copy();import_target=mass-local
        if buy_alloy:
            import_target+=net_parts["Al"]+net_parts["Fe"]
            needed["Al"]=needed["Fe"]=0.
        import_kg=0;inventory=Counter();active=1;job_h=None;ready=[];annual=[]
        for year in range(1,26):
            active=min(10,1+sum(v<=year for v in ready))
            import_kg+=delivery
            for k,v in parent_stock.items():inventory[k]+=v*active
            if active<10 and job_h is None and import_kg>=import_target and all(inventory[k]>=v for k,v in needed.items()):
                import_kg-=import_target
                for k,v in needed.items():inventory[k]-=v
                job_h=18000
            if job_h is not None:
                # Purchased 0.6 GWh/yr commissioning reserve per parent, 0.54 GWh per job.
                job_h-=min(job_h,3000*active,600000*active/30)
                if job_h<1e-7:
                    ready.append(year+1);job_h=None
            annual.append(active)
        copies[str(delivery)+('_import_metal_parts' if buy_alloy else '_local_metals')]={'additional_import_kg_per_copy':import_target,'new_campus_commission_years_within_25':[y for y in ready if y<=25],
                               'active_campuses_by_year':annual,'final_growth_campuses_per_year':(annual[-1]-1)/25}
    phase={}
    driver=phase1['mass_driver']; spec=driver['element_specific_electric_W_kg']
    kg_for_PW=(Q_(1,'PW')/Q_(spec,'W/kg')).to('kg').magnitude
    net_grid=(.5*Q_(p['reference_escape_speed_m_s'],'m/s')**2*1.15/.65).to('kWh/kg').magnitude
    # A putative customer buys the gross output of a separately equipped, newly produced
    # cell cohort. Support, MPPT and storage are additional. This metric is an upper bound.
    new_pv_kW=c['fab_good_m2_h']*h*flux*.08/1000
    first_year_kWh=new_pv_kW*float(np.sum(profile/pv))
    use=first_year_kWh*sum(.99**i for i in range(10))
    freight_MJ_kg=phase1['pilot_incremental_freight']['LOG_allocated_MJ_per_landed_kg']
    pilot_mass=phase1['weighed_allocation_kg']
    service={'customer':'new wired lunar workshop, flexible daytime absorption; requires separate field support and local load agreement',
             'first_year_useful_kWh_upper_bound':first_year_kWh,'ten_year_useful_kWh_upper_bound':use,
             'annual_cohort_nameplate_kW':new_pv_kW,'fab_only_operating_kWh_yr':loads['Fab']*(h+wh),
             'all_workshop_operating_energy_kWh_yr':sum(nominal['energy_kWh'].values())-nominal['energy_kWh']['curtailment']-nominal['energy_kWh']['battery_to_survival'],
             'annual_buyer_acceptance_today_kWh':0,'separate_field_support_is_unbudgeted':True}
    # Explicitly charge long-lived machinery and replacement risk on a common per-kg delivered-energy boundary.
    replacement_mass=sum(r['mass_kg_per_campus']/life for r in rows for life in
                         ([8] if r['article'].startswith('140 kWh') else [15] if r['article']=='Wing and tracker'
                          else [10] if r['system'] in ('Control','Mobility','Fab','Mine','Silicon','MRE') else []))
    # Current-carrying inserts wear much faster than the MRE frame and power racks.
    # The 0.40 kg/h tool debit in the chemistry ledger covers other process consumables.
    hot_h=h+wh+nominal['hours']['ramp']
    wear={}
    for lifetime in (500,1000,2000):
        fittings=224*hot_h/lifetime
        wear[str(lifetime)]={'changes_per_year_mean':fittings,'new_liner_Mo_and_seals_kg_yr':fittings*(18+1.1+.4),
                             'gross_Ir_facing_kg_yr':fittings*.05*.00025*22560,
                             'fresh_Ir_if_90pct_reclaimed_kg_yr':fittings*.05*.00025*22560*.1}
    worn=wear['1000']
    annual_machinery= replacement_mass+worn['new_liner_Mo_and_seals_kg_yr']+worn['fresh_Ir_if_90pct_reclaimed_kg_yr']
    # Equal named daytime service for distinct field procurements. The existing factory is sunk
    # in the incremental cases. Charge all new support hardware, including approximate trunk shares.
    area=c['fab_good_m2_h']*h
    r2_field=partmass['Power']/800
    imported_support=(partmass['Power']-sum(r['conditional_local_kg_each']*r['per_campus'] for r in rows if r['system']=='Power'))/800-26
    cohort_trades={}
    for name,eff,local_laminate,charge_factory in [('local_8pct_incremental_fab',.08,True,False),('local_8pct_existing_campus',.08,True,False),
                                       ('imported_25pct_laminate',.25,False,False),('local_8pct_first_campus',.08,True,True)]:
        field_area=area*.08/eff
        towers=math.ceil(field_area/15)
        import_mass=towers*(imported_support+(0 if local_laminate else 26))
        additional=0.
        if local_laminate:
            # Charge stage energy via the whole 1-year coincident operating campaign as a conservative
            # allocation. No avoided-energy credit from the other material coproducts.
            additional=service['all_workshop_operating_energy_kWh_yr']
            import_mass+=sum(c['imported_makeup_kg_h'].values())*(h+wh)+annual_machinery
        if name=='local_8pct_incremental_fab':
            # The independent buyer already pays for upstream industrial standby and bulk production.
            fab_share_si=c['fab_attempt_m2_h']*.0466/c['gross_refined_Si_kg_h']
            fab_share_glass=c['fab_attempt_m2_h']*2.5/(p['feed_kg_h']['Glass']*.82)
            additional=(h+wh)*(loads['Fab']+loads['Silicon']*fab_share_si+loads['Glass']*fab_share_glass)
            import_mass=towers*imported_support+(h+wh)*c['imported_makeup_kg_h']['film_contacts_and_seals']+partmass['Fab']/10
        if charge_factory:import_mass+=mass
        manufacture_MJ=150*(towers*r2_field+(mass if charge_factory else 0))
        energy=additional+(import_mass*freight_MJ_kg+manufacture_MJ)/3.6
        acc=0.;pay=None
        for year in range(1,11):
            amount=first_year_kWh*.99**(year-1)
            if pay is None and acc+amount>=energy:pay=year-1+(energy-acc)/amount
            acc+=amount
        cohort_trades[name]={'rated_kW':new_pv_kW,'new_field_area_m2':field_area,'15m2_masts':towers,
                'imported_kg':import_mass,'imported_kg_per_new_kW':import_mass/new_pv_kW,
                'charged_input_GWh':energy/1e6,'ten_year_reference_customer_GWh':acc/1e6,
                'years_to_energy_parity_within_service_life':pay,'qualified_today_delivered_kWh':0}
    collector_input,versions=collector_versions(phase1['peer_inputs']['collector']['fields'])
    for n,budget,key in ((1,1e6,'phase_2'),(10,1e7,'phase_3')):
        production={k:v*h*n for k,v in c['product_kg_h'].items()}
        dispatch=min(p['freight_offer_kg_year']*h/p['operating_hours_target']*n,production['cast_glass'])
        terminal=dispatch*p['freight_receipt_fraction']; installed=phase1['weighed_allocation_kg']+n*mass
        assert installed<=budget
        reference={'campuses':n,'surface_installed_hardware_kg':installed,'surface_budget_kg':budget,'unassigned_margin_kg':budget-installed,
               'mature_local_substitution_kg':local*n,'minimum_imported_hardware_kg_if_local_substitution_succeeds':installed-local*n,
               'local_generation_added_kW':pv*n,'site_total_generation_kW':pv*n+phase1['installed_local_generation_W']/1000,
               'industrial_storage_pack_kWh':n*p['storage_racks']*140,'process_hours_per_campus_yr':h,
               'industrial_power_while_producing_kW':sum(loads.values())*n,'annual_generated_industrial_bus_kWh':nominal['generated_kWh']*n,
               'warm_and_cold_rejection_limit_kW':[v*n for v in limits],
               'annual_wear_and_capital_replacement_import_allowance_kg':annual_machinery*n,
               'annual_waste_including_witness_kg':{k:v*(h+wh)*n for k,v in c['waste_kg_h'].items()},
               'single_new_cell_cohort_service':{k:(v*n if isinstance(v,(float,np.floating)) else v) for k,v in service.items()},
               'raw_feed_kg_yr':sum(c['feed_kg_h'].values())*(h+wh)*n,'first_article_quarantine_kg_yr':sum(c['product_kg_h'].values())*wh*n,
               'product_before_freight_kg_yr':production,'imported_process_makeup_kg_yr':{k:v*(h+wh)*n for k,v in c['imported_makeup_kg_h'].items()},
               'annual_screened_surplus_kWh':nominal['energy_kWh']['curtailment']*n,
               'annual_gross_avoided_freight_energy_GWh_if_surface_glass_displaces_imports':(production['cast_glass']-dispatch)*freight_MJ_kg/3.6e6,
               'earth_freight_screen_initial_GWh_all_import':(installed-pilot_mass)*freight_MJ_kg/3.6e6,
               'good_cell_area_m2_yr':c['fab_good_m2_h']*h*n,'PV_cell_nameplate_added_W_yr':c['fab_good_m2_h']*h*n*.08*flux,
               'glass_remaining_surface_kg_yr':production['cast_glass']-dispatch,
               'freight':{'destination':'proposed Earth–Moon L2 vicinity materials depot','surface_tender_kg_yr':dispatch,'reference_received_kg_yr':terminal,
                          'unreceived_or_rejected_kg_yr':dispatch-terminal,'departure_kWh_yr':net_grid*dispatch,
                          'input_energy_kWh_kg_received':net_grid/p['freight_receipt_fraction'],'departure_conversion_loss_kWh_yr':net_grid*dispatch*.35,
                          'launcher_hardware_kg':None,'intercept_and_orbit_matching_hardware_kg':None,
                          'post_rendezvous_depot_hardware_kg':depot_mass*n,'post_rendezvous_inspection_capacity_kg_yr':80000*n,
                          'post_rendezvous_buffer_kg':3000*n,'post_rendezvous_work_h_yr':terminal/(100*n),
                          'post_rendezvous_energy_kWh_yr':(.2*8760+3*terminal/(100*n))*n,
                          'capacity_multiple_for_PW_generator_equivalent':kg_for_PW/terminal if terminal else None,
                          'capacity_multiple_for_PW_full_named_load_equivalent':driver['complete_generator_and_host_kg_per_yr_for_PW_at_named_load']/terminal if terminal else None},
               'crew':0,'dedicated_landing_apron_m2':320*n,'ground_robot_counts':{'excavators':5*n,'haulers':5*n,'service_rovers':5*n},
               'downstream_attribution':'Industrial quantities exclude the separately operating retained Phase 1 pilot. Power and hardware totals explicitly identified above.'}
        reference['freight']['PW_by_collector_boundary']={}
        for article,(generator_spec,customer_spec) in versions.items():
            accepted=(Q_(1,'PW')/Q_(generator_spec,'W/kg')).to('kg').magnitude
            host=(Q_(1,'PW')/Q_(customer_spec,'W/kg')).to('kg').magnitude
            reference['freight']['PW_by_collector_boundary'][article]={
              'generator_DC_W_per_kg':generator_spec,'customer_W_per_installed_kg':customer_spec,
              'received_generator_kg_year':accepted,'received_generator_plus_host_kg_year':host,
              'generator_capacity_multiple':accepted/terminal,'named_load_capacity_multiple':host/terminal,
              'average_departure_electric_GW_for_generator_increment':(Q_(accepted,'kg/yr')*Q_(net_grid/p['freight_receipt_fraction'],'kWh/kg')).to('GW').magnitude}
        qualified={'commissioned_surface_hardware_kg':0,'mine_feed_kg_yr':0,'product_before_freight_kg_yr':{k:0 for k in production},'good_cell_area_m2_yr':0,'delivered_freight_kg_yr':0,'customer_power_W':0}
        phase[key]={'qualified_today':qualified,'reference_design':reference}
    return {'current_COL_industrial_readback':collector_input,'cell_cohort_procurement_trades':cohort_trades,'mre_insert_wear_cases_h':wear,'depot_parts_per_campus':depot,'forming_yields':yields,'copy_finished_local_kg':dict(net_parts),
            'copy_required_stock_kg':materials,'available_annual_construction_stock_after_orders_kg':parent_stock,
            'growth_cases_incremental_import_kg_year':copies,'bad_melt_max_feed_fraction':bad_limit,
            'bad_melt_uncapped_current_A_per_cell':adverse['mre_cell_A'],
            'bad_melt_and_fab_sensitivity':{'mre_feed_kg_h':bad_limit*p['feed_kg_h']['MRE'],
                'MRE_O2_at_header_kg_h':bad_limit*adverse['mre_oxygen_evolved_kg_h']*p['oxygen_capture']['MRE'],
                'fab_good_m2_yr':h*adverse['fab_good_m2_h']},'status':'Phase A installed-state scenarios; each customer and process acceptance is conditional.',
            'phases':phase,'parts_per_campus':rows,'process_per_campus':c,'hardware_mass_by_system_kg':dict(partmass),
            'restart_energy_by_system_kWh':ramp(),'nominal_year_per_campus':nominal,'stress_runs_per_campus':tests,
            'power_for_PW_claim_received_GW':(Q_(kg_for_PW,'kg/yr')*Q_(net_grid/p['freight_receipt_fraction'],'kWh/kg')).to('GW').magnitude}
