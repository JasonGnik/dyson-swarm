"""Touchdown material balance and independently heated commissioning loads."""
from r2_physics import process
from collections import Counter

def landing(bom, site, seed_t, first=2065, waiting=3, missed=False):
    racks=int(seed_t/10)
    lots=[dict(ordinal=i+1,year=first+(i+(1 if missed and i>=1 else 0))//2,
          half=(i+(1 if missed and i>=1 else 0))%2,net_kg=10000) for i in range(racks)]
    label=['survival, handling and prospect power','priority drives, digger, field circuit and controls',
           'covered haul, mills and field assembly','refinery vessels and startup hot bus',
           'refinery controls, chemistry and metrology','forming, foil and heat transport',
           'power sectors and heat rejection','PV process and clean-room hardware',
           'tooling, spares and surface assembly','remaining service plant and inventory']
    for i,l in enumerate(lots):l['delivery_group']=label[i%10] if i<10 else 'additional productive-cell modules'
    if seed_t<100:return dict(manifest=lots,accepted_full_cell=0,commission_year=None)
    # Move exactly 10 t of nonessential locally cast terminal and building components
    # to the commissioning work order. All precision equipment still flies.
    remain=10000;items=[];finished=Counter();gross=Counter();reduced=Counter()
    for line in sorted(bom['machines'],key=lambda m: 0 if m['line']=='port' else 1):
        if line['line'] not in ('port','civil','reserve'):continue
        for ch in line['children']:
            if ch['material']=='P':continue
            kg=min(remain,line['count']*ch['kg_per_machine'])
            if not kg:continue
            remain-=kg;items.append(dict(sku=ch['sku'],deferred_stock_kg=kg))
            for el,v in ch['elemental_fractions'].items():
                finished[el]+=kg*v;gross[el]+=kg*v/ch['yield_fraction']
                if ch['material'] not in ('Alumina','Silica','Magnesia'):reduced[el]+=kg*v/ch['yield_fraction']
    assert remain==0
    p=process(finished,gross,reduced);full=seed_t//100
    civil=280000*full;heat=29025*full
    hours=max((p['feed_kg']+civil)/170,p['feed_kg']/130,10000/16,
              (p['process_electric_MJ']+civil*.16+heat)/1980)
    # Conservative full-year epoch following the last delivery, then field work.
    start=lots[-1]['year']+1
    available=sum(site['productive_hours_by_cycle_day'][(day+int((start-first)*365.25))%176]
                  for day in range(int(waiting*365.25)))
    return dict(manifest=lots,landed_kg=seed_t*1000,initial_shipped_productive_hardware_kg=seed_t*1000-10000,
         landed_boot_kg=10000,local_finish_kg=10000,deferred_local_stock=items,commission_year=start+waiting if available>=hours else None,
         first_build_year=start,accepted_full_cell=full if available>=hours else 0,startup_feed_kg=p['feed_kg'],startup_shop_input_kg=p['shop_input_kg'],
         startup_process_MJ=p['process_electric_MJ']+.16*civil+heat,local_civil_moved_kg=civil,initial_vault_charge_MJ=heat,
         minimum_productive_h=hours,available_h=available,units='planning lots of ten tonnes, actual item packing/lander interfaces unqualified')
