"""Independent review, with owner-ledger comparisons, CAD readbacks and unit checks."""
import argparse
import hashlib
import json
import math
import struct
from collections import Counter
from pathlib import Path
import numpy as np
import trimesh
import yaml
from design import (HERE,OWNER,PLATE_T,LEAD_W,reference_layout,site_index,service_sets,
                    WELL,PLATE,ZPLATE,GAP,ROWS,PILOT,IND,PHASE,CENTERS,numbers)
from source import Q_, P, SPEC, stated
from swarm_common import C
from reference import pilot_catalog
from layout import campus
from geometry import build_asset
EXP=HERE/"exports"

def check_close(a,b,tol=1e-7):
    assert math.isclose(a,b,rel_tol=tol,abs_tol=tol),(a,b)

def m(value):return Q_(value,'m')

def shadow(points,bearing):
    """Parallel rays and two fixed vertical rows, no terrain or other sectors.
    Return blocked active face / all active face. Bearing is relative to the front normal."""
    xyz=np.array(points)
    angle=math.radians(2.1)
    beta=math.radians(bearing)
    front=xyz[xyz[:,1]<xyz[:,1].mean()]
    rear=xyz[xyz[:,1]>xyz[:,1].mean()]
    w,h,_,_=numbers(ROWS[25]['size_m'])
    area=0.
    for x,y,z in rear:
        for sx,sy,sz in front:
            gap=y-sy
            dx=abs(x-(sx+gap*math.tan(beta)))
            dz=abs(z-sz-gap*math.tan(angle)/math.cos(beta))
            area+=max(0,w-dx)*max(0,h-dz)
    return area/(len(points)*w*h)

def field_shadow(points,azimuth,elevation):
    """Exact rectangular shadow union on fixed south-facing vertical panels in a level campus."""
    xyz=np.array(points)
    beta=math.radians(azimuth);e=math.radians(elevation)
    w,h,_,_=numbers(ROWS[25]['size_m'])
    total=0.
    for x,y,z in xyz:
        dy=y-xyz[:,1]
        dx=xyz[:,0]-x+dy*math.tan(beta)
        dz=xyz[:,2]-z+dy*math.tan(e)/math.cos(beta)
        select=(dy>0)&(abs(dx)<w)&(abs(dz)<h)
        rects=[(max(0.,u),min(w,w+u),max(0.,v),min(h,h+v)) for u,v in zip(dx[select],dz[select])]
        edges=sorted({b for rect in rects for b in rect[:2]})
        for left,right in zip(edges,edges[1:]):
            segs=sorted((bottom,top) for x0,x1,bottom,top in rects if x0<right and x1>left)
            covered=0.;end=0.
            for lo,hi in segs:
                covered+=max(0.,hi-max(end,lo));end=max(end,hi)
            total+=(right-left)*covered
    return total/(len(points)*w*h)

def cap_review():
    design=OWNER.parents[1]
    cfg=yaml.safe_load((design/'params.yaml').read_text())
    engine=cfg['statite'];constants=cfg['constants']
    trace=json.loads((design/engine['trace_source']).read_text())
    case=json.loads((design/'calcs/out/03_cases.json').read_text())['cases']['S']
    shade=json.loads((design/'calcs/out/01_mirrors.json').read_text())['earth_sunshade']
    side=m(engine['side_m']);pitch=m(engine['slot_pitch_m'])
    frac=(side/pitch)**2
    radius=m(constants['AU_m'])*engine['radius_AU']
    rings=trace['local']
    ring_area=2*math.pi*radius**2*np.diff(trace['cap_ring_cos_colatitude_edges'][::-1])*frac
    grades=Q_(rings['panel_loading_g_m2'],'g/m²')
    mass=(ring_area*grades).sum().to('kg').magnitude
    check_close(mass,case['mass']['value'])
    area=ring_area.sum().to('m²').magnitude
    check_close(area,case['area']['value'])
    check_close(area,(2*math.pi*radius**2*(1-math.cos(math.radians(trace['rim_deg'])))*frac).to('m²').magnitude)
    thrust=rings['film_ir_thrust_N']+rings['solar_plus_specular_thrust_N']
    check_close(thrust,case['thrust']['value'])
    direct=rings['earth_photospheric_irradiance_over_bare']
    ir=sum(rings['earth_cap_ir_over_bare'].values())
    block=1-(1-ir)/direct
    check_close(block,shade['blocking_fraction'])
    vane=side*(engine['vane_area_fraction']/4/.50)
    tip=(vane/2*math.sin(math.radians(engine['vane_max_tilt_deg']))).to('m').magnitude
    return dict(fill=frac.magnitude,area_m2=area,mass_kg=mass,segments=area/side.magnitude**2,
                force_component_sum_N=thrust,tip_excursion_m=tip,direct=direct,IR=ir,blocking=block,net=direct*(1-block)+ir)

def audit():
    ref=PHASE['phase_2']['reference_design'];big=PHASE['phase_3']['reference_design']
    assets,poses=reference_layout()
    counts={k:len(v) for k,v in poses.items()}
    assert list(counts.values())==[r['per_campus'] for r in ROWS]
    pilot=sum(p['kg_each']*p['count'] for p in PILOT['parts'])
    one=sum(r['kg_each']*n for r,n in zip(ROWS,counts.values(),strict=True))
    total=pilot+big['campuses']*one
    check_close(total,big['surface_installed_hardware_kg'])
    q=IND['process_per_campus']
    feed=sum(q['feed_kg_h'].values());makeup=sum(q['imported_makeup_kg_h'].values())
    residue=feed+makeup-sum(q['product_kg_h'].values())-sum(q['waste_kg_h'].values())
    check_close(residue,0.)
    heat=sum(q['power_kW'].values())-q['process_warm_kW']-q['process_cold_kW']
    check_close(heat,0.)
    annual=IND['nominal_year_per_campus'];e=annual['energy_kWh']
    bus=annual['generated_kWh']-(sum(e.values())-e['battery_to_survival'])
    assert abs(bus)<1e-4
    storage=P['power'];n=counts['Battery']
    end_soc=n*storage['rack_kWh']*storage['swing']*storage['eol']+storage['eta_charge']*e['charge_input']-e['battery_to_survival']/storage['eta_discharge']
    check_close(end_soc,annual['end_internal_kWh'])
    irradiance=C.L_sun/(4*math.pi*C.AU**2)
    wing_area=m(5)*m(3);nwing=counts['Tracker wing']
    pv=(irradiance*wing_area*nwing*storage['pv_efficiency']).to('kW').magnitude
    check_close(pv,ref['local_generation_added_kW'])
    t=P['thermal'];rad=[]
    for loop in ['warm','cold']:
        hi=t[loop+'_in_K']-t['heat_exchanger_approach_K']-t['panel_bond_drop_K']
        lo=t[loop+'_out_K']-t['heat_exchanger_approach_K']-t['panel_bond_drop_K']
        # Composite trapezoidal quadrature, independent of the owner's analytic primitive.
        T=np.linspace(lo,hi,1001)
        avg=np.trapezoid(T**4,T)/(hi-lo)
        net=C.sigma_SB*Q_(avg-t['sink_stress_K']**4,'K**4')*t['dusty_emissivity']*t['sky_view']
        net-=irradiance*t['dusty_absorptance']*t['cap_gain']*math.sin(math.radians(t['horizon_max_deg']))+Q_(t['diffuse_leak_W_m2'],'W/m²')
        w,d,_=numbers(ROWS[30]['size_m'])[:3]
        rad.append((net*m(w)*m(d)*counts[loop.capitalize()+' radiator']*7/8).to('kW').magnitude)
    np.testing.assert_allclose(rad,ref['warm_and_cold_rejection_limit_kW'],rtol=1e-7)
    assert np.all(np.array(rad)>annual['thermal_peaks_kW'])
    p=P['mature'];mt=Q_(p['feed_kg_h']['MRE'],'kg/h')
    oxygen=mt*(p['oxide_fractions']['SiO2']*.20*31.998/60.083+p['oxide_fractions']['FeO']*.60*15.999/71.844)
    amps=(oxygen/Q_(.031998,'kg/mol')*4*Q_(96485.33,'C/mol')/p['mre_FE']/counts['Cartridge']).to('A')
    R=m(GAP)/(Q_(p['mre_conductivity_S_m'],'S/m')*m(PLATE[0])*m(PLATE[1]))
    volts=(amps*R).to('V').magnitude+2.95
    check_close(amps.magnitude,q['mre_cell_A'])
    check_close(volts,q['mre_cell_V'])
    # Installed liquid volume, with the upper lead ends immersed to the fill level.
    density=Q_(2700,'kg/m³') # R3 melt-density assumption implied by its gross 32.8 kg fill
    gross=m(WELL[0])*m(WELL[1])*m(WELL[2])
    displaced=2*m(PLATE_T)*(m(PLATE[0])*m(PLATE[1])+m(LEAD_W)*m(WELL[2]-ZPLATE[1]))
    wet=((gross-displaced)*density).to('kg').magnitude
    revised=(Q_(wet*counts['Cartridge'],'kg')*(Q_(1,'kJ/(kg*K)')*Q_(1550,'K')+Q_(400,'kJ/kg'))/.68).to('kWh').magnitude
    one_start=IND['restart_energy_by_system_kWh']['MRE charge']
    # Engineering geometry checks use emitted component coordinates and dimensions.
    packs=poses['Battery'];cells=poses['Cartridge'];rectifiers=poses['Rectifier']
    def extents(asset):
        _,meshes=build_asset(asset)
        b=np.array([m.bounds for m in meshes.values()])
        return b[:,0].min(axis=0),b[:,1].max(axis=0)
    packmin,packmax=extents(assets['Battery'])
    dx,dy=(packmax-packmin)[:2]
    pack_pitch_x=packs[1][0]-packs[0][0];pack_pitch_y=packs[13][1]-packs[0][1]
    pack_gaps=[pack_pitch_x-dx,pack_pitch_y-dy]
    assert min(pack_gaps)>=1.2
    pack_lo=np.min(packs,axis=0)+packmin;pack_hi=np.max(packs,axis=0)+packmax
    cx,cy=CENTERS['power']
    assert pack_lo[0]>=cx-16 and pack_hi[0]<=cx+16 and pack_lo[1]>=cy-12.5 and pack_hi[1]<=cy+12.5
    # Full group bounds include the dry supply cabinet. Side access permits withdrawal
    # of either column of cartridges without pulling through the adjacent cartridge.
    cmin,cmax=extents(assets['Cartridge']);rmin,rmax=extents(assets['Rectifier'])
    assert np.all(cmax-cmin<=np.array(numbers(ROWS[4]['size_m']))+1e-8)
    envelopes=[]
    for i,rect in enumerate(rectifiers):
        eight=np.array(cells[i*8:i*8+8])
        lo=np.minimum(eight.min(axis=0)+cmin,np.array(rect)+rmin)
        hi=np.maximum(eight.max(axis=0)+cmax,np.array(rect)+rmax)
        ex=CENTERS['mre'][0]+(-16 if i<14 else 16);ey=CENTERS['mre'][1]
        assert lo[0]>=ex-14 and hi[0]<=ex+14 and lo[1]>=ey-8 and hi[1]<=ey+8
        envelopes.append((lo,hi))
    side_gap=envelopes[1][0][0]-envelopes[0][1][0]
    north_gap=envelopes[7][0][1]-envelopes[0][1][1]
    assert min(side_gap,north_gap)>=1.2
    old=[p for k,p in campus(list(poses)) if k=='Tracker wing']
    new=poses['Tracker wing']
    survey={str(e):{str(a):[field_shadow(old,a,e),field_shadow(new,a,e)] for a in (0,5,15,22,35)}
            for e in (.5,1.,2.1)}
    # Each 2.2 x 1.6 km parcel contains its complete mast rotation envelope, the
    # nominal sphere bound including a half-depth allowance at its centre.
    xy=np.array(new)[:,:2]
    swept_radius=.55+math.hypot(2.5,1.5)  # conservative yoke offset from pivot
    assert np.max(np.abs(xy[:,0]))+swept_radius<=1100
    assert np.max(np.abs(xy[:,1]))+swept_radius<=800
    from scipy.spatial import cKDTree
    separation=cKDTree(xy).query(xy,k=2)[0][:,1].min()
    assert separation>2*swept_radius
    sh={str(b):[shadow(old[:20],b),shadow(poses['Tracker wing'][:20],b)] for b in (0,5,15,22,35)}
    pavers=np.array(poses['Bay paver']);xc,yc=CENTERS['freight']
    assert np.max(abs(pavers[:,0]-xc))+.3<=16 and np.max(abs(pavers[:,1]-yc))+.2<=9
    a=Q_(1280,'')*m(.5)**2; hard_mass=1280*ROWS[36]['kg_each']
    fill_mass=(math.pi*m(30)**2*m(.18)*Q_(1650,'kg/m³')).to('tonne').magnitude
    O2=(8*(Q_(1.8,'MPa')*4*math.pi/3*m(.8)**3*Q_(.031998,'kg/mol')/
          (Q_(8.314462618,'J/(mol*K)')*Q_(300,'K')))).to('kg').magnitude
    return dict(cap=cap_review(),accounting=dict(pilot_kg=pilot,campus_kg=one,district_plus_pilot_kg=total,
                     gross_feed_kg_h=feed,makeup_kg_h=makeup,material_residual_kg_h=residue,
                     total_process_kW=sum(q['power_kW'].values()),process_heat_residual_kW=heat,
                     bus_residual_kWh=bus,end_internal_kWh=end_soc,warm_cold_7_of_8_kW=rad,
                     peak_warm_cold_kW=annual['thermal_peaks_kW'],campus_pv_kW=pv,usable_O2_kg=O2),
                process=dict(cartridge_envelope_xyz_m=(cmax-cmin).tolist(),gross_liquid_kg=(gross*density).to('kg').magnitude,net_liquid_kg=wet,
                     old_start_kg=33*counts['Cartridge'],net_start_kg=wet*counts['Cartridge'],
                     old_charge_start_kWh=one_start,net_charge_start_kWh=revised,nominal_A=amps.magnitude,
                     nominal_V=volts,amps_per_cm2=amps.magnitude/(PLATE[0]*PLATE[1]*1e4)),
                layout=dict(old_cell_side_gap_m=3.65-3*.85-.56,cell_group_xy_side_clear_m=[side_gap,north_gap],
                            battery_xy_clear_m=pack_gaps,sector_shadow_fraction_old_new=sh,campus_shadow_fraction_old_new=survey,
                            minimum_mast_center_spacing_m=separation,swept_radius_upper_m=swept_radius,
                            apron_m2=a.to('m²').magnitude,apron_kg=hard_mass,grade_work_t=fill_mass))

def inspect_export(path,record):
    scene=trimesh.load(path.with_suffix('.glb'),force='scene',process=False)
    assert len(scene.geometry)==record['glb_meshes'] and len(scene.graph.nodes_geometry)==record['glb_instances']
    faces_per_mesh={name:len(mesh.faces) for name,mesh in scene.geometry.items()}
    glb_triangles=sum(faces_per_mesh[scene.graph[node][1]] for node in scene.graph.nodes_geometry)
    assert glb_triangles==record['stl_triangles']
    np.testing.assert_allclose(scene.bounds,record['bounds_m_Y_up'],atol=.0002,rtol=0)
    stl=path.with_suffix('.stl')
    with stl.open('rb') as f:
        f.seek(80);n=struct.unpack('<I',f.read(4))[0]
    assert n==record['stl_triangles'] and stl.stat().st_size==84+50*n
    mesh=np.memmap(stl,mode='r',dtype=trimesh.exchange.stl._stl_dtype,offset=84,shape=(n,))
    low=np.full(3,np.inf);high=-low
    for start in range(0,n,100000):
        pts=mesh[start:start+100000]['vertices'].reshape(-1,3)
        assert np.isfinite(pts).all()
        low=np.minimum(low,pts.min(axis=0));high=np.maximum(high,pts.max(axis=0))
    # Compare the actual tessellated bounds in two independently decoded files.
    y_up=np.array([[low[0],low[2],-high[1]],[high[0],high[2],-low[1]]])/1000
    np.testing.assert_allclose(y_up,scene.bounds,atol=.001,rtol=0)

def release(work):
    results=audit()
    assets,loc=reference_layout()
    parts={k:{**r,'district_count':r['per_campus']*10,'subcomponent_counts_per_article':dict(Counter(i.name for i in assets[k].items))}
           for k,r in zip(loc,ROWS,strict=True)}
    records={}
    for key in ['campus','district','pilot','cartridge','carbon_train','pv_sector','landing','freight_yard']:
        records[key]=json.loads((work/(key+'_export.json')).read_text())
        inspect_export(EXP/key,records[key])
    inputs=[OWNER/'out/industrial.json',OWNER/'out/parts.json',OWNER/'notes/cad_spec.md',OWNER/'params.yaml',
            OWNER/'out/field.json',OWNER.parent/'massdriver/notes/cad_spec.md',
            *[(OWNER/'cad'/f) for f in ['layout.py','reference.py','detail.py','geometry.py','source.py','step_instances.py','reopen.py']]]
    digest={str(f.relative_to(OWNER.parents[1])):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}
    bom=dict(source_sha256=digest,units={'STEP':'mm Z-up','STL':'mm Z-up, assembly shells','GLB':'m Y-up'},
             boundary='Ten industrial campuses plus the single separately located pilot. Detail assemblies are subsets and service poses.',
             carbon_train='One retort and its shared gas-skid inspection pose. The transfer spool is an unsized gas-skid subcomponent. Four retorts are allocated per skid.',
             visiting_vehicle='External interface proxy, unbudgeted. Native work circle is civil context.',
             transport='No assigned launcher or alignment. Freight yard includes only the 30 stillages and two benches; plate hauler is redeployed.',
             results=results,exports=records,campus_articles=parts,pilot_articles=PILOT['parts'],
             pilot_geometry_rows=pilot_catalog()[1],surface_hardware_assigned_kg=results['accounting']['district_plus_pilot_kg'])
    (EXP/'moon_bom.json').write_text(json.dumps(bom,indent=2,allow_nan=False)+'\n')
    print(json.dumps(results,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path)
    release(p.parse_args().work)
