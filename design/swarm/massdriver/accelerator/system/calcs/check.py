"""Independent readback of issued accounts, model budgets, geometry and figure."""
import struct
from itertools import combinations
import json
from math import ceil, floor, isclose
from pathlib import Path
import hashlib

import build123d as b
import numpy as np
from PIL import Image
import pint
import trimesh

system=Path(__file__).resolve().parents[1]
swarm=system.parents[2]
cad=swarm.parent/'cad/v4/massdriver/system'
data=json.loads((system/'out/accelerator_system.json').read_text())
q=pint.UnitRegistry().Quantity


def close(a,b):
    assert isclose(a,b,rel_tol=1e-8,abs_tol=1e-8),(a,b)


for key,digest in data['input_sha256'].items():
    assert hashlib.sha256((swarm/key).read_bytes()).hexdigest()==digest,key
m=data['lunar']
close(m['grid_MWh'],m['conversion_MWh']+m['ancillary_MWh']+m['payload_kinetic_MWh'])
for row in m['radiator_cases']:
    if row['effective_area_m2'] is None:
        assert row['net_W_m2']<=0
    else:
        close((q(row['effective_area_m2'],'m**2')*q(row['net_W_m2'],'W/m**2')*q(m['work_h'],'h')).m_as('MWh'),row['loss_MWh'])

mer=data['mercury']
a=mer['dated_capital']
close(a['fixture_t']+a['apron_t']+a['unresolved_t'],a['original_reserve_t'])
budget=json.loads((system.parent.parent/'out/blk1_service.json').read_text())['constrained_operation']
md=json.loads((system.parent/'out/procurement.json').read_text())
for design in mer['first_site_designs']:
    close(sum(r['kg'] for r in design['rows'])/1000,design['utility_t'])
    for row in design['rows']:
        for i in range(2):
            close(row['conditional_local_kg_range'][1-i]+row['earth_kg_range'][i],row['kg'])
    for f in design['funding']:
        port_earth=design['legacy_implicit_earth_reserve_t']+f['utility_earth_t']
        nonport_overhaul=budget['overhaul_earth_t']-.015*budget['pilot_capital_earth_kg']/1000
        available=budget['inbound_cap_t']-nonport_overhaul-budget['tool_kits_earth_t']-port_earth*(.015+1/budget['port_replacement_period_yr'])
        close(available,f['available_product_earth_t'])
        assert floor(available/md['new_import_t_per_four_visits'])==f['attempt_sets']

for case in mer['thermal_cases']:
    t=case['t_yr']
    for name, specific in [('parked_GWh','park_MJ_kg'),('service_heat_GWh','heat_MJ_kg'),('grid_service_GWh','grid_MJ_kg')]:
        close((q(t,'tonne')*q(mer[specific],'MJ/kg')).m_as('GWh'),case[name])
    if case['sink_K']==400:
        assert case['work_bus_MW'] is None and not any(case['two_branch_serviceable'].values())
        continue
    close(case['work_bus_MW']*mer['work_h']/1000,case['parked_GWh']+case['service_heat_GWh']+case['incremental_pump_GWh'])
    for g,supported in case['two_branch_serviceable'].items():
        assert supported==(case['two_branch_capacity_t'][g]>=t)
    nblock=case['full_blocks_with_spare']-1
    assert nblock*320>=case['active_panel_count'] and 25*nblock>=case['work_bus_MW']
    assert (nblock-1)*320<case['active_panel_count'] or (nblock-1)*25<case['work_bus_MW']

geometry=[]
for name in ['mercury_service_site','apron_section','parked_handling_cart']:
    bom=json.loads((cad/(name+'_bom.json')).read_text())
    shape=b.import_step(cad/(name+'.step'))
    scene=trimesh.load(cad/(name+'.glb'),force='scene')
    # CAD writes one glTF node per equipment instance, with a primitive per face.
    # Scene importers may expand those primitives to separate meshes.
    raw=(cad/(name+'.glb')).read_bytes()
    size,kind=struct.unpack_from('<I4s',raw,12)
    assert kind==b'JSON'
    nodes=json.loads(raw[20:20+size])['nodes']
    instances=sum('mesh' in node for node in nodes)
    assert shape.is_valid and sum(bom['part_counts'].values())==len(shape.solids())==instances
    np.testing.assert_allclose(list(shape.bounding_box().size),bom['bounds_mm'],atol=.05)
    np.testing.assert_allclose(scene.extents[[0,2,1]]*1000,bom['bounds_mm'],atol=.05)
    xyz=scene.to_geometry().vertices[:,[0,2,1]]*np.array([1000,-1000,1000])
    np.testing.assert_allclose([xyz.min(axis=0),xyz.max(axis=0)],
        [list(shape.bounding_box().min),list(shape.bounding_box().max)],atol=.05)
    # Layout envelopes are axis-aligned; reject positive-volume interference.
    boxes=[]
    for r in bom['placements']:
        x,y=r['center_xy_m']
        l,w,h=bom['dimensions_m'][r['part']]
        if r['yaw_deg']==90:
            l,w=w,l
        z=r['base_z_m']
        boxes.append((np.array([x-l/2,y-w/2,z]),np.array([x+l/2,y+w/2,z+h])))
    for (a0,a1),(b0,b1) in combinations(boxes,2):
        assert not np.all(np.minimum(a1,b1)-np.maximum(a0,b0)>1e-8),name
    geometry.append(dict(assembly=name,solid_count=len(shape.solids()),extent_mm=bom['bounds_mm']))
    if name=='apron_section':
        close(shape.volume*1e-9*2500,bom['accounting']['mass_kg'])
        close(shape.volume*1e-9*2500/12*a['apron_tiles']/1000,a['apron_t'])
assert Image.open(cad/'mercury_service_overview.png').size==(1920,1080)
result=dict(status='PASS',input_hashes=len(data['input_sha256']),regional_history_years=mer['regional_demand']['years'],
    mercury_energy_and_outage_cases=len(mer['thermal_cases']),lunar_flux_cases=len(m['radiator_cases']),
    procurement_variants=len(mer['first_site_designs'])*2,geometry=geometry,plate_pixels=[1920,1080],
    scope='Arithmetic and digital exchange only. Material, thermal, service and flight qualification remain open.')
(system/'out/verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
