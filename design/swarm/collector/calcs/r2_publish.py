"""Stable COL interchange and the complete installed and shipping inventories."""
from r2_inventory import *
from r2_physics import *
import hashlib,json
from collections import defaultdict
OUT=ROOT/'out'
def put(name,obj):
    path=OUT/(name+'.part');save_json(path,{'revision':'r2',**obj});path.replace(path.with_suffix('.json'))
def read(path):return json.loads(path.read_text())
def packaging():
    rows=[]
    def add(n,mat,d,c,u):rows.append(dict(name=n,subsystem='returnable stowage',material=mat,dims=d,count=c,unit_mass_kg=u,mass_kg=c*u,import_fraction=.12))
    add('Rack longeron','Al','3.40 m × 60 mm square × 3 mm wall',12,3.4*(.060**2-.054**2)*2700)
    add('Rack transverse tie','Al','1.70 m × 45 mm square × 2 mm wall',30,1.7*(.045**2-.041**2)*2700)
    add('Pallet base honeycomb','Al','3.40 × 1.70 × 0.045 m, bonded 2.7 kg/m²',3,3.4*1.7*2.7)
    add('Face-supported folded cassette tray','Al','0.65 × 0.65 × 0.055 m, 0.35 mm skins plus nesting posts',100,.60)
    add('Interleaf sheets','PI','0.625 × 0.625 × 0.03 mm; 16 per cassette',1600,.625**2*.00003*1420)
    add('Bumper separator for faceplates','epoxy','1 × 1 m × 2 mm grid sheet, 5% filled',156,.115)
    add('Captive dual-shear restraint pins','Ti','Ø20 mm × 70 mm including head and keeper',24,.108)
    add('Base clevis and webbing anchors','Ti','0.12 × 0.08 × 0.05 m pocketed',24,.48)
    add('Dry dust cover and grounding foil','PI','3.4 × 1.7 × 1.7 m cover net 26 m², 0.1 mm',3,3.8)
    add('Tray clamps instrumentation and safing straps','board','0.18 × 0.09 × 0.04 m equivalent fastening cluster',12,.82)
    return rows
def capture():
    required={'BOM':('bom/out/bom.json','pilot_collector'),'BEAM_network':('beaming/out/beaming.json','firm_engine_W'),'BEAM':('beaming/out/transmitter_spec.json','baseline_beam_W'),'ARCH':('architecture/out/architecture.json','external_firm_service_W'),
        'traffic':('architecture/out/traffic.json','formation_faults'),'dawn':('architecture/out/dawn_dusk.json','age_history'),'light':('architecture/out/photon_transport.json','history'),'LOG':('logistics/out/logistics.json','mercury_to_ring'),
        'MERC':('mercury/out/mercury.json','revision'),'MOON':('moon/out/moon.json','revision')}
    folder=ROOT/'notes'/'peer_inputs';folder.mkdir(exist_ok=True)
    blobs={k:(ROOT.parent/p).read_bytes() for k,(p,_) in required.items()}
    sources={k:path for k,(path,_) in required.items()}
    live_versions={}
    for k,(path,field) in required.items():
        if (ROOT.parent/path).read_bytes()!=blobs[k]:raise RuntimeError(f'{k} changed during snapshot; retry')
        live_versions[k]=json.loads(blobs[k]).get('revision')
        if live_versions[k]!='r2':
            saved=folder/(k+'.json')
            if not saved.exists():raise ValueError(f'{k} has no preserved r2 publication')
            blobs[k]=saved.read_bytes()
            sources[k]=str(saved.relative_to(ROOT.parent))
        item=json.loads(blobs[k])
        if item.get('revision')!='r2' or item.get(field) is None:raise ValueError(f'{k} requires r2 with {field}')
    dig={k:hashlib.sha256(v).hexdigest() for k,v in blobs.items()}
    data={k:json.loads(v) for k,v in blobs.items()}
    for k,blob in blobs.items():
        dest=folder/(k+'.json');tmp=dest.with_suffix('.part')
        tmp.write_bytes(blob);tmp.replace(dest)
    put('peer_reconciliation',dict(input_sha256=dig,live_revision_at_read=live_versions,required_fields={k:f for k,(_,f) in required.items()},
        BEAM_port_V=data['BEAM']['voltage_V'],BEAM_reference_100m_installed_kg=data['BEAM']['installed_feeder_kg'],
        historical_transfer_calendar_years=P['transit_years_stress'],qualification='R1 calendar stress only; current LOG route and acceptance are read independently',
        LOG_route=data['LOG']['mercury_to_ring'],LOG_release=data['LOG'].get('release'),MERC_status=data['MERC']['stage'],
        ARCH_firm_external=data['ARCH']['external_firm_service_W'],source_paths=sources))
    return data
def basic(tech='III-V',r=1.,file='element'):
    rows=inventory(tech);gen=[x for x in rows if x['package']=='generator'];host=[x for x in rows if x['package']!='generator']
    b=thermo(tech,env(r,sec=(30,160),radsec=(60,80)) if r==1 else env(r),stowed=.4 if r==1 else 2.25);wet=total(gen);m=materials(gen); full=total(rows)
    gr=P['planning_mass_growth_fraction']
    pk=packaging()
    el=dict(status='conditional design; installed inventory closed, qualification and freight gates open',
       topology_id='ARCH-r2-wired-local-v1',port_id='ARCH-r2-wired-local-v1',
       near_Earth_altitude_km=550 if r==1 else None,service_regime='conditional dawn-dusk compute pilot' if r==1 else 'conditional sparse cap-off industrial lane',
       P_electric_definition='gross MPP at cell terminals in the specified light field, beginning of operation after transport',P_beamed_definition='radiated RF/optical export; no source terminals installed',
       product='four-wing generator with wet flight bus; attached compute and launch package incremental',baseline_PV=tech,aperture_m=25,area_m2=A,
       orbit_radius_AU=r,deployed_planform='Four 6.25 x 25 m panels. 25 m is equivalent square, not span.',
       P_sun_intercepted_W=b['PV_direct_incident_W'],P_electric_W=b['max_MPP_gross_W'],P_wired_bus_W=b['max_MPP_bus_W'],
       P_electric_dispatched_W=b['dispatched_gross_W'],P_bus_dispatched_W=b['bus_W'],P_named_load_W=b['eligible_load_W'],
       named_load='co-located 100 kW compute package rails; separate host bill in hosts.json',P_tx_input_W=0.,P_beamed_W=0.,
       firm_external_W=0.,firm_commissioned_load_W=0.,transmitter_count=0,mass_kg=wet,dry_mass_kg=wet-35,propellant_kg=35.,
       wet_with_growth_kg=wet*(1+gr),mass_reserve_fraction=gr,areal_density_kg_m2=wet/A,specific_power_W_kg=b['max_MPP_gross_W']/wet,
       bus_specific_power_W_kg=b['max_MPP_bus_W']/wet,lifetime_yr=20,life_basis='activated with scheduled exchanges; 7.23 yr stowed qualification stress',
       installed_system_mass_kg=full,host_incremental_kg=total(host),parts=gen,materials_by_mass_kg=m,
       mass_by_subsystem_kg={g:total([x for x in gen if x['subsystem']==g]) for g in sorted(set(x['subsystem'] for x in gen))},
       blanket_areal_density_kg_m2=total([x for x in gen if x['subsystem']=='PV cassette'])/A,
       first_fill_precision_import_kg=sum(x['mass_kg']*x['import_fraction'] for x in gen),
       operating_point=b,provenance='candidate masses and yields are engineering assumptions; zero as-built assets')
    # R3 owns the live industrial interchange. Historical R2 callers still receive their model.
    if file=='industrial_generator' and (OUT/'industrial_generator.json').exists() and read(OUT/'industrial_generator.json').get('revision')=='r3':
        return el
    put(file,el)
    if file!='element':return el
    put('hosts',dict(load_name=el['named_load'],parts=host,materials_by_mass_kg=materials(host),host_increment_kg=total(host),
      installed_including_generator_kg=full,installed_with_growth_kg=full*(1+gr),thermal_area_m2=156,active_packages=9984,
      qualified_W=0,variants={'generator_only':'standard 1 kV port; end user provides feeder, sink and load',
      'co_located_compute':'four metre feeder and two leaf trunks included here; eight BEAM-size converters, dry fins',
      'stand_off_factory':'same source, BEAM 100 m feeder and process-specific sink separately procured; no factory terminal on this article',
      'wireless':'optional research article outside production BOM; BEAM baseline zero heads'}))
    put('assembly_details',dict(packaging_parts=pk,packaging_materials_by_mass_kg=materials(pk),packaging_kg=total(pk),
       rack_count=3,external_envelope_each_m=[3.4,1.7,1.7],gross_cargo_mass_kg=full+total(pk),design_gross_kg=full*(1+gr)+total(pk),
       shipping_mass_limit_kg_per_rack=1100,interfaces='proposed payload racks; accelerator/trajectory acceptance unknown',
       material_recipes=M,operating_point=b))
    return el
if __name__=='__main__':capture();basic();basic('Si',.65,'industrial_generator')
