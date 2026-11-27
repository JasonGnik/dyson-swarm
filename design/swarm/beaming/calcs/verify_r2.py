"""Independent regression checks for the specific R1 review failures."""
import hashlib
import json
import math
import re
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from interface import HERE,Q_
from footprints_r2 import plane,net_density
from physics import AU,GUARDED,BROAD,CORE,SIGMA
from service_r2 import publish
from integration_r2 import digest_inputs

def main():
    x=json.loads((HERE/'out/beaming.json').read_bytes())
    s=json.loads((HERE/'out/transmitter_spec.json').read_bytes())
    checks={}
    for pp in [x,s]: assert pp['revision']=='r2'
    checks['current_public_contract']=s['installed_mass_kg']==0 and s['baseline_beam_W']==x['firm_engine_W']==0
    f=x['feeder_operating_points'][1]
    q=(Q_(f['current_A'],'A')**2*Q_(f['hot_loop_ohm'],'ohm')).to('W')
    checks['units_and_closed_feeder']=math.isclose(q.magnitude,f['conductor_heat_W']) and max(abs(r['max_heat_residual_W']) for r in x['feeder_operating_points'])<1e-5
    checks['inventory']=math.isclose(sum(p['count']*p['unit_kg'] for p in s['feeder_parts']),s['installed_feeder_kg'])
    checks['destination_plane']=all(v==0 for v in x['active_links_by_destination'].values()) and x['system']['selected_host']['separate_100m_feeder_count']==0
    samples=[]
    full=GUARDED*1.064e-6*AU/5
    for size in (1,.1):
        side=full*size
        flux,_=plane(5,1.064e-6,AU,side,401,.05*full,BROAD,CORE)
        p=brentq(lambda w:net_density('optical_space',w*flux,'live').mean()*side**2-1e6,0,2e10)
        hi=p/.35
        ref=next(r for r in x['optical_area_and_hop_trade'] if r['hops']==1 and r['mode']=='live' and r['scale']==size)
        samples.append(dict(receiver_side_m=side,source_W_grid401=hi,relative_source_delta=abs(hi/ref['source_DC_W']-1)))
    checks['optical_grid_convergence']=max(r['relative_source_delta'] for r in samples)<.0001
    checks['cold_sleep']=all(r['export_to_gateway_W']==0 for r in x['distant_joint_IV_temperature'] if r['environment_W_m2']==5)
    checks['historical_absolute_peaks']=all(abs(a['nominal_peak_W_m2']/b-1)<.005 for a,b in zip(x['versioned_routes']['irradiance_faults'],[435,3229,215]))
    checks['both_aperture_models_rank_connected_first']=all(max((r for r in x[key] if r['range_km']==1),key=lambda r:r[power])['configuration']=='connected' for key,power in [('regional','available_net_W'),('fixed_regional_layout','signed_receiver_W')])
    checks['both_long_range_fields_consume_power']=all(r['signed_receiver_W']<0 for r in x['fixed_regional_layout'] if r['range_km']>1)
    checks['stored_and_delivered_energy']=all(abs(r['ledger_residual_Wh'])<.001 and 0<=r['storage_end_Wh']<=r['storage_Wh'] for r in x['surface_passes']+x['owner_schedule_and_clearance_passes'])
    checks['bounded_factory_growth']=all(r['realized_orbital_growth_per_yr']==0 for r in x['system']['primary_site_rank'])
    checks['cheap_capture_trade_survives']=samples[0]['source_W_grid401']>9*samples[1]['source_W_grid401']
    checks['submodule_indium_subset']=0<x['receiver_and_optional_source_BOM']['bays']['optical_space']['indium_inventory_first_fill_kg']<x['receiver_and_optional_source_BOM']['bays']['optical_space']['InGaAs_first_fill_kg']
    broken=[]
    for name in ('design.md','cad_spec.md','iterations.md'):
        path=HERE/'notes'/name
        for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if '://' not in link and not (path.parent/link.split('#')[0]).exists():broken.append(link)
    # The verification output is created only after all assertions succeed.
    checks['documents_linked']=not [p for p in broken if p!='../out/verification.json']
    freshness={}; raws={}
    for path,record in x['peer_snapshot'].items():
        raw=(HERE.parent/path).read_bytes()
        raws[path]=hashlib.sha256(raw).hexdigest()
        freshness[path]=digest_inputs(record['peer_key'],json.loads(raw))==record['consumed_fields_sha256']
    assert all(freshness.values()),freshness
    checks['demand_meter_independent_of_installed_wings']=x['destinations']['Mercury']['customer_W']==150000

    assert all(checks.values()),checks
    assert all(x['checks'].values())
    publish('verification.json',dict(revision='r2',checks=checks,integrated_checks=x['checks'],optical_refinement=samples,
        peer_raw_sha256_at_audit=raws,peer_consumed_inputs_match_last_solver_run=freshness,all_peers_match_at_check=all(freshness.values()),
        firm_capacity_W=0,scope='numerical and interface validation; physical measurement and shipment qualification remain open'))
    print(f"{len(checks)} audit checks and {len(x['checks'])} integrated checks passed; {sum(freshness.values())}/{len(freshness)} peer files match.")
if __name__=='__main__': main()
