"""Independent ledger and release-file checks for CAD1. Run with the design venv."""
import json
import math

from build123d import import_step
import numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
import pint
from PIL import Image
import trimesh
from cad1_shade_checks import equilibrium
from v4_params import CONST, EXPORTS, RENDERS, SHADE, ledger

UNIT = pint.UnitRegistry()
Q = UNIT.Quantity
PLATES = ('antenna_hero','antenna_detail','antenna_orbit','shade_flyer','shade_cloud',
          'station_future','station_future_jets')


def close(a,b,rtol=1e-9):
    np.testing.assert_allclose(a,b,rtol=rtol,atol=0)


def measure(stem):
    base=EXPORTS/stem
    bom=json.loads(base.with_suffix('.bom.json').read_text())
    step=import_step(base.with_suffix('.step'))
    solids=list(step.solids())
    assert len(solids)==bom['step_solids']
    assert BRepCheck_Analyzer(step.wrapped).IsValid()
    assert all(BRepCheck_Analyzer(s.wrapped).IsValid() and s.volume>0 for s in solids)
    glb=trimesh.load_scene(base.with_suffix('.glb'))
    stl=trimesh.load_mesh(base.with_suffix('.stl'),process=False)
    coords=glb.to_geometry()
    assert len(coords.faces)==len(stl.faces)>0
    assert np.isfinite(coords.vertices).all() and np.isfinite(stl.vertices).all()
    assert np.isfinite(coords.area) and coords.area>0
    # glTF is Y-up, STL Z-up. Both contain mesh-only components omitted in STEP.
    stl_size=stl.extents/1000
    np.testing.assert_allclose(coords.extents[[0,2,1]],stl_size,rtol=2e-6,atol=2e-7)
    # Kernel bounding boxes include the BRep modelling tolerance for very thin parts.
    bbox=step.bounding_box(optimal=True)
    print(stem,'STEP',len(solids),'solids; GLB',len(glb.geometry),'groups;',
          len(stl.faces),'STL/GLB triangles; STL extent [m]',stl_size.tolist(),
          'STEP extent [m]',list(np.array(tuple(bbox.size))/1000),flush=True)
    if stem=='antenna_v4':
        areas={}
        for part in step.children:
            for prefix in ('Laser-PV_tile','One-sided_radiator_tile','Mo_current_collector_ribbon'):
                pieces=[p for p in part.children if p.label.startswith(prefix)]
                if pieces:
                    # The largest planar face is the active rectangle, mm² to m².
                    areas[prefix]=areas.get(prefix,0)+sum(max(f.area for f in p.faces()) for p in pieces)/1e6
        h=ledger('engine/alfven_antenna/out/results.json')['hardware']
        close(areas['Laser-PV_tile'],h['receiver_m2'])
        close(areas['One-sided_radiator_tile'],h['radiator_m2'])
        close(areas['Mo_current_collector_ribbon'],2*h['one_collector_m2'])
        print('STEP emitting, receiving and collecting areas [m²]',areas)
    if stem=='shade_flyer_v4':
        active=[p for g in step.children for p in g.children if 'mirror_bank' in p.label]
        assert len(active)==48
        close(sum(max(f.area for f in p.faces()) for p in active)/1e6,
              bom['single_optical_area_m2']*.02)
    return bom


def check_ledgers():
    shade=ledger('calcs/out/01_mirrors.json')['earth_sunshade']
    direct=shade['earth_gain_local_design']
    ir=sum(shade['earth_cap_ir_over_bare'].values())
    blocked=(direct+ir-1)/direct
    close(blocked,shade['blocking_fraction'])
    area=Q(SHADE['reference_area_m2'],'m²')*blocked/SHADE['reference_blocking_fraction']
    mass=area*Q(SHADE['areal_density_g_m2'],'g/m²')
    close(area.m_as('m²'),shade['area']['value'])
    close(mass.m_as('kg'),shade['mass']['value'])
    disk=math.pi*(Q(SHADE['flyer_optical_diameter_m'],'m')/2)**2
    assert math.ceil((area/disk).magnitude)==shade['idealized_flyer_count']
    tau=(area/(math.pi*Q(6200,'km')*Q(7200,'km')/4)).to('').magnitude
    print('Shade',area,mass.to('kg'),'flyer count',math.ceil((area/disk).magnitude),
          'random parallel-ray overlap loss',1+math.expm1(-tau)/tau)

    print('Static collinear screens: bare Sun',equilibrium(1),'Case S',equilibrium(direct))
    # Sum rectangle areas before union. This conservatively double-counts web joints,
    # intersections and the six root patches. Outside-disk tab area is separate.
    from shade_detail import make, WEB_WIDTH, RIM_WIDTH, R
    parts=make().parts
    webs=sum(d[0]*d[1] for _,name,_,_,d,_,_ in parts if name=='Web land')
    rim=math.pi*(R**2-(R-RIM_WIDTH)**2)
    roots=sum(d[0]*d[1] for _,name,_,_,d,_,_ in parts if name=='Laminated root overlap')
    inside=(webs+rim+roots)/(math.pi*R**2)
    assert inside < .009
    print('Web/rim/root projected area upper bound',inside,
          'web alone',webs,'m²; assumed width',WEB_WIDTH,'m')
    antenna=ledger('engine/alfven_antenna/out/results.json')
    a,h=antenna['article'],antenna['hardware']
    current=Q(a['current_rms_A'],'A')
    ohmic=(current**2*Q(h['wire_R_ohm'],'ohm')).to('W')
    contact=2*math.sqrt(2)/math.pi*current*Q(a['contact_pair_drop_V'],'V')
    bus=(ohmic+contact+Q(h['both_wings_W'],'W'))/a['converter_eff']+Q(h['aux_W'],'W')
    optical=bus/a['receiver_eff']
    tilt=math.sin(math.radians(a['inclination_deg']))
    duty=math.acos(math.cos(math.radians(a['polar_outer_deg']))/tilt)/math.pi
    period=2*math.pi*(Q(a['radius_Rsun']*CONST['R_sun_m'],'m')**3/Q(CONST['GM_sun_m3_s2'],'m³/s²'))**.5
    off_energy=Q(1000,'W')*(1-duty)*period
    heat=optical-ohmic-Q(h['both_wings_W'],'W')-off_energy/(duty*period)
    net=0.9*Q(CONST['sigma_SB'],'W/m²/K⁴')*Q(a['cold_radiator_K'],'K')**4-Q(a['cold_leak_W_m2'],'W/m²')
    close(bus.m_as('W'),h['bus_W']);close(optical.m_as('W'),h['optical_W'])
    close(duty,h['geometric_duty']);close(heat.m_as('W'),h['cold_heat_W'])
    close((heat/net).m_as('m²'),h['radiator_m2'])
    close(sum(h['mass_kg'].values()),h['total_kg'])
    print('Antenna',bus,optical,heat.to('kW'),(heat/net).to('m²'),period.to('hours'),duty)
    station=ledger('engine/station/out/station_mass_budget.json')['reference']['balanced_electric']
    close(sum(station['mass_kg'].values()),station['sized_mass_kg'])
    print('Station formation',station['sized_mass_kg'],'kg')


if __name__=='__main__':
    check_ledgers()
    for name in ('antenna_v4','shade_flyer_v4','station4_v4'):
        measure(name)
    for name in PLATES:
        with Image.open(RENDERS/(name+'.png')) as p:
            p.load()
            assert p.size==(1920,1080)
    print('Seven plates decoded.')
