"""Manufacturing, repair and retirement accounting for fixed receiver bays."""
import math
from physics import P, SIGMA

def part(row):
    name,material,dims,n,m,imp,life=row
    return dict(name=name,material=material,dimensions_m=dims,count=n,unit_kg=m,total_kg=n*m,import_fraction=imp,life_yr=life)

def field_bom(kind):
    r=P['receivers']
    mt=r['kinds'][kind][-1]
    opt=kind=='optical_space'
    tiles=r['common_parts']+r['optical_parts' if opt else 'rf_parts']+r['mounts'][mt]
    rows=[]
    for name,material,dims,n,m in tiles:
        precision=any(x in name for x in ('board','rectifier','submodule','coupon','disconnect'))
        rows.append(part([name,material,dims,n*100,m,.8 if precision else .15,8 if precision else 15]))
    rows.extend(part(x) for x in P['round2']['bay']['parts'])
    for row in rows:
        y=.70 if row['name']=='PV submodule' else .92
        copies=math.ceil(.05*row['count'])
        replacements=row['count']*((20-1)//row['life_yr'])
        accepted=row['total_kg']+(copies+replacements)*row['unit_kg']
        row.update(spares_count=copies,replacement_count_through_20yr=replacements,
                   first_fill_import_kg=row['total_kg']*row['import_fraction'],
                   accepted_yield=y,factory_input_through_life_kg=accepted/y,
                   delivered_parts_through_life_kg=accepted,packaging_through_life_kg=.06*accepted,
                   retired_mass_including_retired_original_kg=row['total_kg']+replacements*row['unit_kg'],
                   assembly_hours_through_life=(row['count']+copies+replacements)*(.2 if row['unit_kg']<1 else 1.0))
    def total(k): return sum(x[k] for x in rows)
    film=.9216*100*2e-6*5500
    indium=.24*114.818/(.24*114.818+.76*69.723+74.922)
    substrate=100*.9216*.0001*5320
    return dict(kind=kind,side_m=10,parts=rows,mass_kg=total('total_kg'),first_fill_import_kg=total('first_fill_import_kg'),
                logistics_mass_through_20yr_kg=total('delivered_parts_through_life_kg')+total('packaging_through_life_kg'),
                factory_feed_through_20yr_kg=total('factory_input_through_life_kg'),
                assembly_hours_through_20yr=total('assembly_hours_through_life'),
                retirement_mass_kg=total('retired_mass_including_retired_original_kg'),
                projected_film_area_m2=92.16 if opt else 0,InGaAs_first_fill_kg=film if opt else 0,
                indium_inventory_first_fill_kg=film*indium if opt else 0,
                indium_feed_first_fill_kg=film*indium/.70 if opt else 0,
                GaAs_carrier_first_fill_kg=substrate if opt else 0,
                GaAs_carrier_gross_feed_kg=substrate/.7 if opt else 0,
                GaAs_carrier_net_feed_with_half_scrap_recovery_kg=(substrate+0.5*(substrate/.7-substrate)) if opt else 0)
    
def hardware():
    kinds={k:field_bom(k) for k in P['receivers']['kinds']}
    regional=[part(x) for x in P['round2']['regional_source']['parts']]
    attachments=[part(x) for x in P['round2']['bay']['independent_options']]
    # Broad optical receiver sensitivity only. Cabinet is a supplier comparator; flight additions provisional.
    optic=[part(x) for x in [
      ['commercial 10 kW cabinet','supplier integrated', '0.430 x 0.808 x 0.900 cabinet',1,250,1,8],
      ['passive optical assembly allowance','SiC glass and CFRP','5.4 x 5.4 x 2.2 envelope',1,195,.72,15],
      ['acquisition metrology and mechanisms allowance','ceramic optics electronics Al','0.7 x 0.5 x 0.4 envelope',1,58,.90,8],
      ['conversion and field services','SiC Cu Al','0.8 x 0.6 x 0.25',1,32,.75,8],
      ['coolant skid','Al stainless and fluid','1.0 x 0.6 x 0.40',1,40,.55,10],
      ['radiator modules','Al composite','2 x 2 x 0.04',9,12,.25,15],
      ['brackets and harness','Al Ti and Cu','2 x 0.5 x 0.3',1,23,.35,15]]]
    mass=sum(r['total_kg'] for r in regional)
    return dict(bays=kinds,independent_bay_extra_parts=attachments,independent_bay_extra_kg=sum(x['total_kg'] for x in attachments),
                regional_fixed_source_parts=regional,regional_source_mass_kg=mass,
                regional_source_waste_W=1500,regional_radiator_one_face_capacity_W=4*.8*SIGMA*(320**4-120**4),
                dedicated_optical_cost_floor_parts=optic,dedicated_optical_cost_floor_kg=sum(x['total_kg'] for x in optic),
                dedicated_optical_source_DC_W=10000/.50/.96,dedicated_optical_post_train_W=10000*.85,
                dedicated_optical_heat_W=10000/.50/.96-8500,
                dedicated_optical_cooling_W=36*.75*SIGMA*(320**4-120**4),
                qualification='No candidate has measured face-wide IV, thermal-vac performance or service acceptance. Independent bus price excludes formation servicing/distribution; an isolated bay cannot export DC to a distant load.')
