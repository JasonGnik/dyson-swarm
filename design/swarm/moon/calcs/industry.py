"""Product receiving and procurement, with each physical part represented once."""
from collections import Counter
from math import ceil, floor, log
from pathlib import Path
import csv

HERE=Path(__file__).resolve().parent
BUYER={'Service apron pavers':(72,'surface robot service apron'), 'Replaceable hopper tiles':(48,'screen workshop'),
       'Kiln plinth blocks':(10,'kiln maintenance bay'), 'Fixture ballast blanks':(4,'metrology fixture rack')}
# Assumed installed service life; replace bought assemblies in whole units, per kit. Structural lines need inspection.
LIFE={'Cell strings with pack monitoring':8,'Azimuth head and elevation yoke':10,
      'Converter and protection rack':10,'Drums with teeth':5,'Arms and sealed drum drives':8,
      'Wheel and drive':8,'Wheel and motor':8,
      'Loop pump and drainback package':7,'Wired assay and inspection drawer':10,
      'Sealed coupon deposition bench':8,'Batch glass kiln and press':10,'Repair fixture and grinding bench':10,
      'Laminated cell wing':15,'Isolated programmable supplies':12,'Gas cleanup and metering skid':8,
      'Pump and heat exchanger rack':7,'Hot cartridge with electrode shoe':2,
      'Deposition and activation cluster':8,'Metrology and electrical test racks':10,
      'Melt and press furnace':10,'Spare pump, heater and coating replacements':7,
      'Replacement hot cartridges and seals':4,'Service rovers':10}
PROSPECT={'Laminated cell wing':8,'Pantograph and battens':8,'Azimuth head and elevation yoke':8,
          'Telescopic lattice mast':8,'Anchor shoe blocks':32,'Cell strings with pack monitoring':4,
          'Heated pack enclosure':4,'Feeder reel':2,'Converter and protection rack':1,'Fiber and sensor reel':1,
          'Manipulator service crawler':1,'Core and grade package':1,'Foldout ramp and winch':1,'Knockdown A-frame':1,
          'Black-start station':1,'Wired assay and inspection drawer':1,'Cold radiator tile and header':8,
          'Shade and strut set':8,'Radiator foot tiles':32,'Loop pump and drainback package':1,'Twin tube branch kit':2,
          'Terminal and mast':1,'Local mesh node':2,'Crane ground pads':4,'Spares, targets and fluids lockers':1}


def parts(file):
    with (HERE/file).open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
    for r in rows:
        r['count']=int(r['count']); r['kg_each']=float(r['kg_each']);r['kg_total']=r['count']*r['kg_each']
    return rows


def small(rows):
    return [dict(r,count=PROSPECT[r['part']],kg_total=r['kg_each']*PROSPECT[r['part']])
            for r in rows if r['part'] in PROSPECT]


def replacement(rows,years,cartridges=None):
    annual=[]
    for y in range(1,years+1):
        orders={r['part']:r['kg_total'] for r in rows if r['part'] in LIFE and y>1 and (y-1)%LIFE[r['part']]==0}
        if cartridges and cartridges[y-1]["landed_replacements"]:
            orders["Hot cartridge and electrode pack"]=25*cartridges[y-1]["landed_replacements"]
        annual.append(orders)
    return annual


def products(p,hw,op,rows,glass_fixture=True):
    a=p['production'];h=op['productive_h'];reject=op['rejected_first_article_h']
    # Same oxide reduction vector as the R1 highland feed. Scale its metal/O ratio to the actual current.
    gas=hw['mre']['oxygen_evolved_kg_h']; ore_mre=12*gas/1.1337664383954407
    metal=gas*1.2554335616/1.1337664383954407
    alloy=(h*metal)*.97*.85  # 3% chemistry sampling then 85% usable ingots
    fab_time=h*a['fab_fraction_of_hot_hours']
    cycles=floor(fab_time*60/sum(a['fab_cycle_min']))
    fab_glass=cycles*.25*1.25
    cast=h*a['glass_feed_kg_h']*a['first_pass']-fab_glass
    accepted=Counter();per_sku={};available={'glass':cast,'alloy':alloy}
    for r in rows:
        name=r['part']
        if name not in BUYER: continue
        stock='glass' if glass_fixture and name=='Fixture ballast blanks' else r['local_copy']
        order,owner=BUYER[name];m=r['kg_each']
        n=min(order,floor(available[stock]*a['receiving_pass']/m))
        available[stock]-=n*m/a['receiving_pass']
        accepted[stock]+=n*m
        per_sku[name]={'planned_customer':owner,'annual_order_units':order,'candidate_material':stock,'accepted_units_if_tests_pass':n,
                       'unit_kg':m,'conditional_received_kg':n*m,'confirmed_received_kg':0}
    raw=(a['glass_feed_kg_h']+ore_mre)*(h+reject)/.85
    imported_film=cycles*.25*(.0466+.080)
    good_coupons=floor(cycles*a['fab_acceptance'])
    outputs={'glass_and_alloy_accepted':sum(accepted.values()),'glass_and_alloy_surplus':sum(available.values()),
             'machining_and_receiver_rejects':sum(accepted.values())*(1/a['receiving_pass']-1),
             'coupon_mass_good':good_coupons*.25*(1.25+.0233+.06),
             'fab_rejects_and_source_loss':fab_glass+imported_film-good_coupons*.25*(1.25+.0233+.06),
             'measured_O2_at_instrument':h*gas*a['gas_capture'],'uncaptured_O2':h*gas*(1-a['gas_capture']),
             'MRE_slag':h*(ore_mre-metal-gas),'alloy_sample_and_trim':h*metal-alloy,
             'glass_cull':h*a['glass_feed_kg_h']*(1-a['first_pass']),
             'quarantined_first_batches':reject*(a['glass_feed_kg_h']+ore_mre),'screen_rejects':.15*raw}
    assert abs(sum(outputs.values())-raw-imported_film)<1e-5
    return dict(raw_feed_kg_yr=raw,mre_feed_kg_h=ore_mre,glass_stock_kg_yr=cast,alloy_stock_kg_yr=alloy,
                coupons_attempted=cycles,coupons_conditionally_accepted=good_coupons,good_area_m2=good_coupons*.25,
                imported_film_kg=imported_film,outputs_kg_yr=outputs,local_buyer=per_sku,
                free_material_after_orders_kg=dict(available),conditional_displaced_landed_kg_yr=sum(accepted.values()),
                qualified_oxygen_kg_yr=0,qualified_6N_silicon_kg_yr=0,qualified_water_kg_yr=0,qualified_export_kg_yr=0)


def daughter(reference,prod,eligible_share,dated_imports=None,glass_ballast=False):
    recipe={};local=Counter();raw_needed=Counter();robot_h=0.
    yields={'Anchor shoe blocks':.86,'Removable base counterweight':.95,'Replaceable hopper tiles':.84,
            'Kiln plinth blocks':.85,'Fixture ballast blanks':.80,'Radiator foot tiles':.90,'Service apron pavers':.92,'Crane ground pads':.85}
    for r in reference:
        if r['local_copy']=='import': continue
        count=floor(r['count']*eligible_share)
        recipe[r['part']]=count
        material='glass' if glass_ballast and r['part']=='Fixture ballast blanks' else r['local_copy']
        local[material]+=count*r['kg_each']
        raw_needed[material]+=count*r['kg_each']/yields[r['part']]
        robot_h+=count*.75
    assembly_h=1250+robot_h
    imports=100000-sum(local.values())
    def run(orders):
        cash=0.;stock=Counter();committed=[]
        job_h=None;job_kWh=0.
        for y in range(1,26):
            cash+=orders.get(y,0)
            stock.update(prod['free_material_after_orders_kg'])
            if job_h is None and cash>=imports and all(stock[k]>=v for k,v in raw_needed.items()):
                for k in raw_needed:stock[k]-=raw_needed[k]
                cash-=imports;job_h=assembly_h;job_kWh=3800.
            if job_h is not None:
                # Labor and electricity expire each year. Spend both on a reserved,
                # physically present kit, with proportional work and energy per increment.
                fraction=min(1.,450/job_h,3000/job_kWh)
                job_h*=1-fraction;job_kWh*=1-fraction
                if job_h<1e-7:
                    job_h=None;job_kWh=0.
                    if y<25:committed.append(y+1)
        return committed
    signed=run(dated_imports or {})
    research=run({y:10000 for y in range(1,26)})
    return {'ballast_design':'glass ceramic thickened' if glass_ballast else 'R1 alloy','forming_yield_by_part':yields,'stock_required_kg':dict(raw_needed),'target_fraction_of_eligible':eligible_share,'eligible_mass_kg':sum(r['kg_total'] for r in reference if r['local_copy']!='import'),
            'whole_part_counts':recipe,'local_qualified_if_pass_kg':dict(local),'required_import_kg':imports,
            'conditional_commissioned_blocks_25yr':len(research), 'conditional_capacity_additions_per_year':len(research)/25,
            'all_daughter_mass_fraction':sum(local.values())/100000,'required_robot_h':assembly_h,
            'commission_energy_kWh':3800,'confirmed_commissioned_years':signed,
            'hypothetical_10t_yr_funded_commission_years':research,'actual_growth_per_yr':0}


def rank(label,rows,landed_kg,run,consumable_kg_y,p,years,operating_blocks=1,cartridges=None):
    # All architectures compete for ONE 8 kW assay customer. No payment for dumping power.
    due=replacement(rows,years,cartridges)
    annual_energy=run['loads_kWh'].get('accepted_assay_bus',0)
    imported=0.;useful=0.;build=[];cumulative=[];pay=None;fullpay=None
    epart=p['procurement']['embodied_MJ_kg']/3.6
    efreight=p['procurement']['freight_MJ_kg_screen']/3.6
    for i in range(years):
        # First year half staffed after landing/deployment; growth options already have their capital charged.
        active=.5 if i==0 else 1
        m=(sum(due[i].values())+consumable_kg_y*active)*operating_blocks
        if i==0:m+=landed_kg
        prev=useful;imported+=m;useful+=annual_energy*active
        build.append(m)
        for cost,kind in ((epart,'factory'),(epart+efreight,'full')):
            if useful>=imported*cost and annual_energy*active>0:
                when=i+max(0,(imported*cost-prev)/(annual_energy*active))
                if kind=='factory' and pay is None:pay=when
                if kind=='full' and fullpay is None:fullpay=when
        cumulative.append(useful-imported*(epart+efreight))
    return {'case':label,'years':years,'named_load':'Connecting Ridge assay and inspection drawer',
            'conditional_lifetime_useful_kWh':useful,'landed_imports_kg':imported,'annual_imports_kg':build,
            'imports_kg_per_commissioned_kW':imported/8 if useful else None,'machinery_payback_yr':pay,
            'with_freight_payback_yr':fullpay,'full_end_net_kWh':cumulative[-1],
            'EROI_with_freight':useful/(imported*(epart+efreight)), 'machinery_only_EROI':useful/(imported*epart),
            'maximum_embodied_plus_freight_MJ_kg_for_parity':useful*3.6/imported,
            'net_kWh_by_manufacturing_and_freight_MJ_kg':{f'{m:g}+{d:g}':useful-imported*(m+d)/3.6
                 for m in (50,150,400) for d in (0,63,12000,p['procurement']['freight_MJ_kg_screen'])},
            'accepted_daughter_growth_per_year':0,'return_boundary':'conditional operations; freight at average input of the LOG dedicated pilot, uniformly allocated to all options and resupply. Replacements charged on service due dates; no external value credited to research heat.'}
