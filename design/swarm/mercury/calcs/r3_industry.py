"""Mature industrial district and two distinct material-source boundaries."""
from collections import Counter
import math

# Each of 100 support groups weighs 100 t. Fields are quantity, kg per item, material,
# dimensions in metres, prospective locally fabricated mass fraction. R2 cells are separate.
SUPPORT={
 'Local remanufacture and quality':[
 ('precision grinder and tracer',4,2000,'Fe-Si base, Al ways, purchased spindle and scales','4 x 2 x 2',.78),
 ('vacuum refining and sheet line',4,3000,'oxide lining, Al shell, imported hot face','6 x 3 x 3',.80),
 ('anneal, contact and inspection line',2,4000,'ceramic deck, Al enclosure, glass, purchased instrumentation','8 x 3 x 3',.72),
 ('assay benches and controls',4,500,'Al frame, supplied assay heads and standards','2 x 1 x 1.6',.30)],
 'Electrical and heat services':[
 ('solar rack',20,400,'Si, glass, Al and packaged drives','10 x 10 x 0.15',.82),
 ('shielded cooling panel',20,400,'Al channels, ceramic face, fluid and manifold','10 x 10 x 0.12',.90),
 ('pump and shade station',4,1000,'Al baffle, ceramic feet, imported pumps','6 x 4 x 3; folding shade',.70),
 ('bus isolation and power equipment',4,1000,'Al conductors, ceramic bushings, purchased switches','3 x 2 x 2',.63)],
 'Cargo and orbital transfer support':[
 ('covered receiving and inspection bay',2,6000,'Al frame, ceramic supports, glass isolation','24 x 12 x 6',.93),
 ('cargo handling and metrology cart',4,2000,'Al frame, Fe rails, purchased drive and instruments','5 x 3 x 2',.77),
 ('return-goods and critical spares store',2,3000,'Al racks, oxide footing, purchased seals','12 x 8 x 5',.89),
 ('utility trenches and powered connectors',4,1500,'Al conductors, ceramic ducts, purchased control boxes','50 x 1 x 1',.83)],
 'District civil works':[
 ('maintenance gantry',2,3500,'Al truss, Fe tooling, purchased actuators','12 x 8 x 6',.85),
 ('structural supports and service stock',2,3500,'Al and oxide stock with bought fasteners','14 x 6 x 3',.94)]
}
# Only the housing, base, passive screen, lid or mechanical portion of these purchased
# R2 assemblies moves into the mature local works. No assumed local chip/precision bearing.
REPLACED={'M01-03':.32,'M03-04':.40,'M05-04':.25,'M06-03':.45,'M08-04':.33,
          'M09-04':.22,'M11-04':.25,'M14-03':.20,'M15-03':.22,'M18-03':.20}
def plant(p,r2,old_parts):
    m=p['mature_plant_kg'];cells=p['productive_cells']; groups=p['module_count']
    parts=[dict(function=group,part=n,count_per_group=q,each_kg=w,material=mat,dimensions=d,local_fraction=f)
           for group,parts in SUPPORT.items() for n,q,w,mat,d,f in parts]
    added=sum(i['count_per_group']*i['each_kg'] for i in parts)*groups
    local=sum(i['count_per_group']*i['each_kg']*i['local_fraction'] for i in parts)*groups
    localization=[]
    for parent in old_parts['seed_hardware']:
        for part in parent['children']:
            sku=part['sku']
            if sku in REPLACED:
                net=parent['count']*part['kg_per_machine']*REPLACED[sku]
                localization.append(dict(sku=sku,name=part['name'],share=REPLACED[sku],new_local_kg_per_cell=net))
    assert len(localization)==len(REPLACED) and m==added+cells*100000
    local+=cells*(100000*old_parts['eligible_local_mass_fraction']+sum(i['new_local_kg_per_cell'] for i in localization))
    s=r2['site']['normal'];hours=s['productive_h_yr'];eff=p['usable_equipment_fraction']
    gross_s=r2['plant_recipe_per_100t']['feed_kg']/100000
    # Extra machining for localization and skid manufacture: allowance on the same ore scale.
    ore=m*gross_s*1.10
    energy=m*p['machine_MJ_kg']
    return dict(district_kg=m,surface_km2=p['complex_land_km2'],r2_cell_count=cells,additional_support_groups=groups,
        support_kg=added,support_parts=parts,new_local_SKUs=localization,local_content_kg=local,local_fraction=local/m,
        nonlocal_kg=m-local,factory_MJ_per_copy=energy,ore_kg_per_copy=ore,
        civil_movement_kg_per_copy=cells*280000,
        surface_PV_m2=cells*4000+groups*2000,one_sided_radiators_m2=cells*1680+groups*2000,
        available_MJ_yr=550*3.6*hours*cells*eff,available_dry_shop_kg_yr=hours*16*cells*eff,
        available_excavation_kg_yr=hours*170*cells*eff,available_refinery_kg_yr=hours*130*cells*eff,
        available_web_m2_yr=hours*4.8*cells*eff,productive_equivalent_h_yr=hours*eff,
        bulk_MRE_current_A_per_active_cell=r2['plant_recipe_per_100t']['current_A_at_130kg_h'],
        baffle_peak_K=s['peak_baffle_K'],dark_interval_days=s['longest_dark_days'],
        positive_cold_sink_kW_per_cell=s['cold_net_rejection_min_sunlit_kW'])
def article(parts,recipes,grade,recovery,p):
    elements=Counter();local=Counter();residual=Counter();energy=0;mass=0
    for i in parts:
        mat=i['material'];kg=i['mass_kg'];mass+=kg
        if 'earth_kg' in i:
            # COL supplies the complete localized article's purchased stock and local material.
            imp=i['earth_kg'];bought_mat=i['import_stock'];chem=i['composition']
            for el,v in chem.items():
                amount=kg*v;buy=imp*recipes[bought_mat].get(el,0)
                assert amount>=buy-1e-7
                elements[el]+=amount;local[el]+=max(0,amount-buy);residual[el]+=buy
            energy+=imp*(p['compute_embodied_MJ_kg'] if bought_mat=='board' else p['precision_embodied_MJ_kg'])
            if i['name']=='Diced active cells':energy+=i['mercury_kg']*800
        else:
            for el,v in recipes[mat].items():
                amount=v*kg;elements[el]+=amount
                share={'Al':.95,'glass':.95,'silicon':.95,'steel':.70}.get(mat,0) if el in ('Al','Si','Fe','O') else 0
                local[el]+=amount*share;residual[el]+=amount*(1-share)
                energy+=amount*(1-share)*(p['compute_embodied_MJ_kg'] if mat=='board' else p['precision_embodied_MJ_kg'])
    ore=max((m/(grade[e]*recovery[e]*p['commodity_feed_yield']) for e,m in local.items() if m>1e-8),default=0)
    local_MJ=2.6*ore+sum(m*{'Al':95,'Fe':25,'Si':180,'O':6,'Mg':75}.get(e,0)/p['commodity_feed_yield'] for e,m in local.items())+p['bulk_fabrication_MJ_kg']*mass
    return dict(mass_kg=mass,bulk_ore_kg=ore,chemistry_kg=dict(elements),regional_specialty_kg=dict(residual),
        local_kg=sum(local.values()),regional_kg=sum(residual.values()),local_fraction=sum(local.values())/mass,
        local_fabrication_MJ=local_MJ,precision_production_MJ=energy)

def power_park(district, r2, parks):
    """Charge new panels, heat sinks, and remanufacturing capacity to every copy."""
    from copy import deepcopy
    plant=deepcopy(district)
    # Each independently isolated island repeats the known wing and radiator drawing.
    # Gross solar input & cold-side emission are derated to their lower envelope.
    parts=[
      ('100 m² solar racks',10000,360,'Si/glass and Al, switched local branches','10 x 10 x 0.18',.88),
      ('hot radiator cassettes',5000,410,'Al channels, emissive ceramic, fluid','10 x 10 x 0.15',.92),
      ('cold radiator cassettes',10000,410,'Al channels, emissive ceramic, fluid','10 x 10 x 0.15',.92),
      ('thermal shades, pump and header skids',500,2200,'Al foils and pipe, purchased pumps','12 x 6 x 3.5; six folding shade leaves',.80),
      ('DC and service substation',200,4500,'Al bus, ceramic insulation, purchased devices','8 x 4 x 3.5',.70)]
    mass=sum(q*m for _,q,m,_,_,_ in parts)
    loc=sum(q*m*f for _,q,m,_,_,f in parts)
    cold=r2['site']['normal']['cold_net_rejection_min_sunlit_kW']/720 # kW/m²
    # 50% process dissipation to cold loop, rest to hot; zero credit for night operation.
    solar_kW=1e6*2.8*.2*.90*r2['site']['normal']['mean_unshaded_when_sunlit']
    hot_kW_m2=.88*5.670374419e-8*(380**4-(.22*406**4+.03*340**4))/1000
    bus=min(solar_kW,cold*1e6/.50,hot_kW_m2*.5e6/.50)*.90
    extra=parks*mass
    plant.update(power_park_count=parks,power_park_parts=parts,added_mass_kg=extra,district_kg=plant['district_kg']+extra,
        power_park_net_lit_kW_each=bus,surface_km2=plant['surface_km2']+parks*70,
        factory_MJ_per_copy=plant['factory_MJ_per_copy']+extra*250,
        ore_kg_per_copy=plant['ore_kg_per_copy']+extra*16,
        civil_movement_kg_per_copy=plant['civil_movement_kg_per_copy']+extra,
        surface_PV_m2=plant['surface_PV_m2']+parks*1e6,one_sided_radiators_m2=plant['one_sided_radiators_m2']+parks*1.5e6,
        available_MJ_yr=plant['available_MJ_yr']+parks*bus*3.6*plant['productive_equivalent_h_yr'],
        local_content_kg=plant['local_content_kg']+parks*loc,nonlocal_kg=plant['nonlocal_kg']+parks*(mass-loc))
    plant['local_fraction']=plant['local_content_kg']/plant['district_kg']
    return plant

def clean_works(f, r2):
    """Strict locality case reserves dedicated clean manufacturing and commodity finishing."""
    from copy import deepcopy
    f=deepcopy(f)
    parts=[('wafer and deposition tool string',20,180000,'SiC/quartz process chambers, Fe frames, vacuum equipment','36 x 16 x 8',.55),
           ('patterning, implantation and metrology string',20,160000,'precision optics, isolation beds, controls','32 x 16 x 8',.30),
           ('separation, water recovery and gas cleanup block',20,240000,'oxide beds, retorts, Al/steel tanks, seals','35 x 20 x 9',.75),
           ('packaging, board assembly and die-sort line',20,140000,'Al/ceramic jigs and precision heads','28 x 14 x 6',.60),
           ('clean enclosure, utility and chemical reclaim',20,280000,'Al frames, glass, pumps, recycle and abatement','50 x 24 x 10',.78)]
    kg=sum(q*m for _,q,m,_,_,_ in parts);local=sum(q*m*s for _,q,m,_,_,s in parts)
    f['district_kg']+=kg;f['ore_kg_per_copy']+=kg*16;f['factory_MJ_per_copy']+=kg*350
    f['local_content_kg']+=local;f['nonlocal_kg']+=kg-local
    f['local_fraction']=f['local_content_kg']/f['district_kg'];f['surface_km2']+=12
    f['clean_works_parts']=parts;f['clean_works_kg']=kg
    # Per string: 12,000 wafers/yr, 180 candidate dies/wafer and 70% usable.
    f['accepted_compute_packages_yr']=20*12000*180*.70
    return f
