"""Recheck final peer products without using downstream outputs to change the COL design."""
import hashlib
import json
import math
import re
from pathlib import Path
from element import ROOT,D,C,AU,S1,output
from package_details import publish

def reconcile():
    peer_files={'BEAM':'beaming/out/transmitter_spec.json','BEAM_network':'beaming/out/beaming.json',
                'ARCH':'architecture/out/architecture.json','ARCH_traffic':'architecture/out/traffic.json',
                'MERC':'mercury/out/mercury.json','LOG':'logistics/out/logistics.json','MOON':'moon/out/moon.json'}
    peers={}
    hashes={}
    for name,relative in peer_files.items():
        path=ROOT/relative
        if path.exists():
            peers[name]=json.loads(path.read_bytes())
            hashes[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    ele=json.loads((D/'out/element.json').read_text())
    spec=peers['BEAM']
    assert ele['transmitter_spec_sha256']==hashes['BEAM']
    assert math.isclose(ele['P_tx_input_W']*spec['dc_to_beam_efficiency'],ele['P_beamed_W'])
    results={}
    for name,section,keys in [('BEAM_network','collector',{'reported_P_electric_W':'P_electric_W','reported_P_beamed_W':'P_beamed_W'}),
                               ('ARCH','element',{'mass_kg':'mass_kg','P_beamed_W':'P_beamed_W','orbit_radius_AU':'orbit_radius_AU'}),
                               ('MERC','collector',{'mass':'mass_kg','ring':'orbit_radius_AU','life':'lifetime_yr'})]:
        if name in peers:
            results[name]=all(math.isclose(peers[name][section][k],ele[kk]) for k,kk in keys.items())
    arch=peers.get('ARCH',{})
    layers=arch.get('thermal',{}).get('radial_layers',[])
    ti=[]
    for r in (.10,.23,.30,.387098,.48,.62,.67):
        sun_half=math.degrees(math.asin(C.R_sun.to('m').magnitude/(r*AU)))
        angle=math.degrees(math.acos(min(1,(r/.67)**2)))
        ti.append(dict(radius_AU=r,tilt_deg=angle,solar_half_angle_deg=sun_half,
                  point_sun_effective_flux_W_m2=S1/.67**2,solar_disk_straddles_plane=angle+sun_half>=90))
    details=publish()
    for note in (D/'notes').glob('*.md'):
        for target in re.findall(r'\]\(([^)\s]+)\)',note.read_text()):
            if target.startswith(('https://','http://','#')): continue
            assert (note.parent/target.split('#')[0]).exists(),(note,target)
    result=dict(input_sha256=hashes,current_collector_sha256=hashlib.sha256((D/'out/element.json').read_bytes()).hexdigest(),
                peer_scalar_matches=results,latest_arch_shell_samples=[dict(radius_AU=q['r_AU'],
                    other_W_m2=q['other_radiation_W_per_m2'],aperture_W=q['tx_DC_W']*spec['dc_to_beam_efficiency']) for q in layers],
                terminal_reference_W=spec['launched_W'],latest_peer_transfer_years=peers.get('MERC',{}).get('collector',{}).get('transfer_time_yr'),
                low_radius_feather_trade=ti,nested_package_detail_count=len(details),
                missing_peer_files=[k for k in peer_files if k not in peers])
    output('peer_reconciliation.json',result)
    print(results,len(details),'nested parts checked')

if __name__=='__main__':reconcile()
