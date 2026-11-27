from industry import BEAM, TX
from ledger import normalized


def network(book,data):
    b=data[BEAM]
    receiver=b['receiver_and_optional_source_BOM']
    def add(key,rows,expected,src=BEAM,local='Mercury'):
        result=normalized(rows,'beaming',key,src,local=local)
        book.article(key,result,expected)
        return result
    add('stand_off_feeder',data[TX]['feeder_parts'],data[TX]['installed_feeder_kg'],TX)
    book.case('stand_off_feeder','Optional 100 m feeder; COL short root is already in the compute host',{'stand_off_feeder':1})
    for name,bay in receiver['bays'].items():
        local={'rf_earth':'Earth','rf_moon':'Moon'}.get(name,'Mercury')
        key='bay_'+name
        rows=add(key,bay['parts'],bay['mass_kg'],local=local)
        if name=='optical_space':
            # Two known sublayers of one bonded receiver. The remaining carrier/cover/contact mixture is unresolved.
            tile=next(x for x in rows if x['part']=='PV submodule')
            m=tile['total_mass_kg'];indium=bay['indium_inventory_first_fill_kg']
            carrier=bay['GaAs_carrier_first_fill_kg']
            ga=carrier*69.723/(69.723+74.921595)
            tile['material_mass_fractions']={'In':indium/m,'Ga':ga/m,'As':(carrier-ga)/m,
                                             'unassayed optical stack remainder':1-(carrier+indium)/m}
        book.case(key,'One optional receiver bay, first fill. Local production is a siting assumption.',
                  {key:1},spares_and_replacements_feed_20yr_inclusive_kg=bay['factory_feed_through_20yr_kg'])
    for key,field,kg in [('independent_receiver_bus','independent_bay_extra_parts','independent_bay_extra_kg'),
                         ('regional_source','regional_fixed_source_parts','regional_source_mass_kg'),
                         ('optical_source','dedicated_optical_cost_floor_parts','dedicated_optical_cost_floor_kg')]:
        add(key,receiver[field],receiver[kg])
        book.case(key,'Optional equipment, one reference unit',{key:1})
    witness='collector/out/wireless_host.json'
    if witness in data:
        w=data[witness]
        parts=normalized(w['parts'],'collector','service pallet',witness,recipes=data['collector/out/assembly_details.json']['material_recipes'])
        book.article('pallet_witness',parts,w['baseline_generator_increment_kg']+w['matched_receiver_increment_kg'])
        book.case('pallet_witness','Optional matched optical witness on an existing shaded pallet, Earth procurement assumption',
                  {'pallet_witness':1},source_increment_kg=w['baseline_generator_increment_kg'],
                  receiver_increment_kg=w['matched_receiver_increment_kg'],emitted_W=w['P_beamed_W'],
                  commissioned_W=w['commissioned_W'],owner_assumed_embodied_input_kWh=w['assumed_embodied_input_kWh'])
    # R2 Earth case prices a terrestrial rectenna. Rounding a continuous area to complete bays
    # does not qualify the space transmitter or license the ground site.
    ground=b['destinations']['Earth']
    from math import ceil
    bays=ceil(ground['ground_area_m2']/receiver['bays']['rf_earth']['side_m']**2)
    book.case('optional_earth_receiver_field','Earth-receiver sensitivity at the owner ground-power study area, complete rectangular bays; gateway and site works external',
              {'bay_rf_earth':bays},design_area_m2=ground['ground_area_m2'],facility_commissioned=False)
    selected=b['regional'][0]
    count=round(selected['receive_m2']/receiver['bays']['rf_space']['side_m']**2)
    book.case('regional_space_example','One optional fixed regional source and connected receiving field; site host and load external',
              {'regional_source':1,'bay_rf_space':count},receiver_area_m2=selected['receive_m2'])
    book.case('wireless_baseline','Active network as published; local root and load appear in the host bill',{},
              active_links=b['active_links_by_destination'],firm_external_W=b['firm_external_W'])
    e=data['architecture/out/engine_interface.json']
    book.case('engine_interface','Swarm-supplied hardware at the engine boundary',{},
              conditional_hardware_installed=e['installed_relay_field_capacity'],ports=e['ports'],
              external_propulsive_W=e['S']['nominal_external_propulsive_W'],
              engine_owned_panel_count=e['S']['panel_count'],
              engine_owned_control_W=e['S']['full_control_DC_W'],firm_engine_W=b['firm_engine_W'])
