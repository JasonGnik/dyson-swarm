"""Discrete component receipts, machine wear, batch qualification and lineage.
All unflown manifests are proposals and are marked as such by the caller.
"""
from collections import Counter, defaultdict, deque
import math
from r2_physics import YEAR_H, process
from r2_start import landing

def setup(bom):
    sku={}
    needs=Counter()
    for machine in bom['machines']:
        for child in machine['children']:
            if child['material']=='P':
                code=child['sku'];needs[code]=machine['count']
                sku[code]=(child['kg_per_machine'],25)
    for code,w in bom['wear'].items():
        sku[code]=(w['unit_kg'],w['shelf_yr'])
    sku.update({'PV-CONTACT':(10,8),'PV-DRIVE':(18,12)})
    wing=Counter()
    gross=Counter()
    red=Counter()
    for row in next(m for m in bom['machines'] if m['name']=='Articulated PV wing')['children']:
        if row['material']=='P':continue
        for el,v in row['elemental_fractions'].items():
            qty=row['kg_per_machine']*v;wing[el]+=qty;gross[el]+=qty/row['yield_fraction']
            if row['material']!='Silica':red[el]+=qty/row['yield_fraction']
    return sku,needs,process(wing,gross,red)

def generate(bom,recipe,site,receipts,seed_t=100,interval=5,max_cells=4,
             loss_sku=None,wear_multiplier=1,first=2065,last=2140,age_seed=3,failed_test=False):
    """receipts maps year -> permitted net tonnes expressed in kg. No shipment after last listed date.
    Allocates the bounded prospective loads before arrival; retains the exact purchase manifest.
    """
    max_cells=max(max_cells,seed_t//100+2) if max_cells>1 else max_cells
    sku,copy_need,wing=setup(bom)
    machine_count={m['id']+'-W':m['count'] for m in bom['machines']}
    # Annual deliveries ordered two years in advance against an explicit planning curve.
    actual={}; cum_copy=Counter();cum_wear=Counter();cum_wing=Counter()
    planned_decks=0
    wear_table=bom['wear']
    for yr,limit in sorted(receipts.items()):
        budget=float(limit);pack=Counter()
        def take(code,n):
            nonlocal budget
            if code==loss_sku:return 0
            count=max(0,min(int(n),int((budget+1e-8)//sku[code][0])))
            pack[code]+=count;budget-=count*sku[code][0];return count
        # Stock wear kits in rolling age-limited cohorts; allowance includes early variability.
        active_goal=min(max_cells, max(1,1+(yr-min(receipts))//max(1,interval)))
        for code,w in wear_table.items():
            demand=w['installed_count']*site['productive_h_yr']/w['life_run_h']
            target=math.ceil(demand*wear_multiplier*active_goal+0.3*w['installed_count'])
            cum_wear[code]+=take(code,target)
        # Stage complete kits in fixed BOM order, with a share of each receipt left for usable wings.
        held=budget*.20;budget-=held
        if seed_t>=100:
            for _ in range(max(0,max_cells-max(1,seed_t//100))):
                for code,n in copy_need.items():
                    target=n*(_+1)
                    cum_copy[code]+=take(code,target-cum_copy[code])
                if any(cum_copy[code]<n*(_+1) for code,n in copy_need.items()):break
        budget+=held
        for code in ['PV-CONTACT','PV-DRIVE']:
            # Keep pairs intact, reserve two pairs per new cell for commissioning failures.
            if code=='PV-CONTACT': pairs=int(budget//28)
            cum_wing[code]+=take(code,min(pairs,8*active_goal+4))
        if any(pack.values()):actual[yr]={k:n for k,n in pack.items() if n}
        assert sum(sku[k][0]*n for k,n in pack.items())<=limit+1e-6
    inventory=defaultdict(deque)
    expired=Counter(); consumed=Counter();delivered=Counter();first_short={}
    def count(k):return sum(n for _,n in inventory[k])
    def debit(needed):
        if any(count(k)<n for k,n in needed.items()):return False
        for k,n in needed.items():
            consumed[k]+=n
            while n>0:
                expiry,q=inventory[k][0];x=min(q,n);q-=x;n-=x
                if q:inventory[k][0]=(expiry,q)
                else:inventory[k].popleft()
        return True
    def missing(needed,t):
        for k,n in needed.items():
            if count(k)<n:first_short.setdefault(k,round(t,3))
    cells=[];events=[];outputs=[];ore=0;energy=0;customer=0;actual_hours=0;stock_hours=0
    yearrows=[];elapsed=Counter()
    effective=site['productive_hours_by_cycle_day']
    def cell(parent,t,qualified=False):
        idx=len(cells)
        new=dict(id=idx,parent=parent,gen=0 if parent is None else cells[parent]['gen']+1,
                 born=t,qualified=qualified,progress=0.,copy_bought=False,final_integration_h=0.,test=0.,wing_work=0.,area_wings_done=0,
                 ages={k:0. for k in wear_table},failures=Counter())
        cells.append(new);events.append(dict(year=round(t,3),factory=idx,parent=parent,event='seed ready' if qualified else 'assembled; trials pending',generation=new['gen']))
    # All 100 t cohorts contain the same machinery. A 30 t pilot lacks refining and spindle lines.
    full=seed_t//100
    target=max(full,max_cells)
    startup=landing(bom,site,seed_t,first,age_seed)
    commission=startup['commission_year']
    slice_h=YEAR_H/12
    h_feed=max(recipe['feed_kg']/recipe['current_limited_feed_kg_h'],(recipe['feed_kg']+280000)/170,
        100000/16,recipe['process_electric_MJ']/(550*.0036*1000),4000/4.8)
    # Acceptance work: daughter's own 320 kg caster frame, 20 kg rolled stock, one tested field wing.
    # This is a destructive verification lot. The next production bill remains whole.
    test_material=Counter({'Al':340/.87})
    test_recipe=process({'Al':340},test_material,test_material)
    th=max(test_recipe['feed_kg']/130,(340+138)/16,
           (test_recipe['process_electric_MJ']+wing['process_electric_MJ'])/1980)+80
    wing_h=max(wing['feed_kg']/wing['current_limited_feed_kg_h'],138/16,50/4.8,wing['process_electric_MJ']/1980)
    all_zero={k:0 for k in ['ore','energy','wing','customer','repair','stopped']}
    for year in range(first,last+1):
        annual=Counter(all_zero)
        recovered=Counter()
        if commission and startup['first_build_year']<=year<commission:
            annual['ore']+=startup['startup_feed_kg']/age_seed
            annual['energy']+=startup['startup_process_MJ']/age_seed
            for k,v in startup['startup_shop_input_kg'].items():recovered[k]+=v/age_seed
        for mo in range(12):
            t=year+mo/12
            for k,lots in inventory.items():
                while lots and lots[0][0]<=t:expired[k]+=lots.popleft()[1]
            if mo==0:
                for k,n in actual.get(year,{}).items():
                    inventory[k].append((year+sku[k][1],n));delivered[k]+=n
            if t==commission:
                for _ in range(full):cell(None,t,True)
            day0=math.floor(((year-first)*12+mo)*365.25/12)
            day1=math.floor(((year-first)*12+mo+1)*365.25/12)
            hrs=sum(effective[i%176] for i in range(day0,day1))
            for line in list(cells):
                if hrs<=0:continue
                work=hrs
                # Synchronized replacement within each redundant bank is a conservative common-cause test.
                # Stop at the next due overhaul, allowing already-good running hours.
                left={k:max(0,w['life_run_h']/wear_multiplier-line['ages'][k]) for k,w in wear_table.items()}
                for k,remaining in left.items():
                    if remaining<work and count(k)<machine_count[k]:
                        work=remaining;line['failures'][k]+=1
                        missing({k:machine_count[k]},t)
                for k,remaining in left.items():
                    if work>remaining+1e-9:
                        assert debit({k:machine_count[k]})
                        line['ages'][k]-=wear_table[k]['life_run_h']/wear_multiplier
                        annual['repair']+=machine_count[k]*wear_table[k]['unit_kg']
                annual['stopped']+=hrs-work
                if work>0 and line['qualified']:elapsed[line['id']]=year
                for k in wear_table:line['ages'][k]+=work
                if not line['qualified']:
                    run=min(work,th-line['test']);line['test']+=run
                    for k in set(test_recipe['shop_input_kg'])|set(wing['shop_input_kg']):recovered[k]+=run/th*(test_recipe['shop_input_kg'].get(k,0)+wing['shop_input_kg'].get(k,0))
                    annual['ore']+=run/th*(test_recipe['feed_kg']+wing['feed_kg'])
                    annual['energy']+=run/th*(test_recipe['process_electric_MJ']+wing['process_electric_MJ'])
                    if line['test']>=th-1e-7:
                        need={'PV-CONTACT':1,'PV-DRIVE':1}
                        if failed_test or not debit(need):
                            if not failed_test:missing(need,t)
                            continue
                        line['qualified']=True
                        events.append(dict(year=round(t+1/12,3),factory=line['id'],generation=line['gen'],parent=line['parent'],
                           event='accepted frame, strip and powered wing',accepted_frame_kg=320,accepted_stock_kg=20,
                           wing_test_load_W=20000,assumed_test_W=50*2800*.20*.9,assumed_dimensional_error_mm=.035,acceptance_error_mm=.05))
                    continue
                # Prefer the newest qualified lineage. One daughter per parent while proving the next generation.
                eligible=len(cells)<target and (line['id']==0 or line['gen']>0) and not any(x['parent']==line['id'] for x in cells)
                a=min(work*.80,(1-line['progress'])*h_feed) if eligible else 0.
                line['progress']+=a/h_feed
                for k,v in recipe['shop_input_kg'].items():recovered[k]+=a/h_feed*v
                annual['ore']+=a/h_feed*recipe['feed_kg']
                annual['energy']+=a/h_feed*(recipe['process_electric_MJ']+280000*.16+29025)
                installation=0.
                if eligible and line['progress']>=1-1e-9 and t-line['born']>=interval:
                    if not line['copy_bought']:
                        line['copy_bought']=debit(copy_need)
                        if not line['copy_bought']:missing(copy_need,t)
                    if line['copy_bought']:
                        installation=min(max(0,work-a),160-line['final_integration_h'])
                        line['final_integration_h']+=installation
                        annual['energy']+=installation*20*3.6
                        if line['final_integration_h']>=160-1e-7:
                            cell(line['id'],t+1/12);line['progress']=0.
                # Do not make web with no waiting purchased contact/drive pair.
                # Firm internal engineering demand: four spare wings plus 5/yr per active field.
                # Unordered output cannot create a fictitious customer for preheat electricity.
                ordered=4+int(5*max(0,t-line['born']))-line['area_wings_done']
                pairs=min(count('PV-CONTACT'),count('PV-DRIVE'),max(0,ordered))
                if ordered and not pairs:missing({'PV-CONTACT':1,'PV-DRIVE':1},t)
                b=min(work-a-installation,max(0,pairs*wing_h-line['wing_work']))
                line['wing_work']+=b
                for k,v in wing['shop_input_kg'].items():recovered[k]+=b/wing_h*v
                annual['ore']+=b/wing_h*wing['feed_kg'];annual['energy']+=b/wing_h*wing['process_electric_MJ']
                wings=int((line['wing_work']+1e-8)//wing_h)
                if wings:
                    assert debit({'PV-CONTACT':wings,'PV-DRIVE':wings})
                    line['wing_work']-=wings*wing_h;annual['wing']+=wings;line['area_wings_done']+=wings
                # Dedicated metered load consumes only when the ore preheater is working.
                meter=min((a/h_feed*recipe['feed_kg']+b/wing_h*wing['feed_kg'])*2.3,(a+b)*150*3.6)
                annual['customer']+=meter
                if line['id']==0:
                    annual['founder_meter']+=meter
                    for wings_on in (1,2,3,4,5,7):
                        thermal_kW=min(150,wings_on*50*2.8*.20*.90*.96)
                        annual['meter_'+str(wings_on)]+=min(a/h_feed*recipe['feed_kg']*2.3,a*thermal_kW*3.6)+min(b/wing_h*wing['feed_kg']*2.3,b*thermal_kW*3.6)
                actual_hours+=a+b+installation
                annual['spare_h']+=work-a-b-installation
        ore+=annual['ore'];energy+=annual['energy'];customer+=annual['customer']
        yearrows.append(dict(year=year,accepted_factory_mass_kg=100000*sum(x['qualified'] for x in cells),working_factory_mass_kg=100000*sum(elapsed.get(x['id'])==year for x in cells),
             assembled_machines_kg=100000*len(cells),shop_input_by_element_kg=dict(recovered),surface_wings_accepted=int(annual['wing']),
             ore_kg=annual['ore'],process_MJ=annual['energy'],preheat_meter_MJ=annual['customer'],founder_preheat_meter_MJ=annual['founder_meter'],founder_MJ_by_active_wings={n:annual['meter_'+str(n)] for n in (1,2,3,4,5,7)},
             spare_workcell_h=annual['spare_h'],factory_outage_h=annual['stopped'],wear_issued_kg=annual['repair'],orbital_receipts=0))
    for k in sku:
        assert delivered[k]==consumed[k]+expired[k]+count(k),(k,delivered[k],consumed[k])
    grand=next((e['year'] for e in events if e['generation']==2 and e['event'].startswith('accepted')),None)
    return dict(seed_t=seed_t,first_seed_commission=commission if full else None,assumed_minimum_copy_interval_yr=interval,
        copy_feed_h=h_feed,qualification_productive_h=th,first_granddaughter_acceptance=next((e['year'] for e in events if e['generation']>=2 and e['event'].startswith('accepted')),None),
        genealogy=events,annual=yearrows,proposed_receipts_kg_by_year={y:sum(sku[k][0]*n for k,n in load.items()) for y,load in actual.items()},
        startup_manifest=startup,orders_by_year={y-2:items for y,items in actual.items()},receipts_by_SKU=actual,first_unfilled_request_year_by_SKU={k:first_short.get(k) for k in sku},
        stock_balance_by_SKU={k:dict(received=delivered[k],issued=consumed[k],expired=expired[k],remaining=count(k)) for k in sku},
        net_factory_growth_pct_yr_to_granddaughter=(100*((3/full)**(1/(grand-commission))-1) if grand and full==1 else None),accepted_surface_wings=sum(x['surface_wings_accepted'] for x in yearrows),
        total_preheat_meter_MWh=customer/3600,total_feed_kg=ore,total_process_MWh=energy/3600,
        whole_plant_outage_h=sum(x['factory_outage_h'] for x in yearrows))
