"""Regenerate the R2 product family and reusable inspection views."""
import argparse
from pathlib import Path
from assemblies import receiver,card_detail
from r2_hardware import *

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    work=ap.parse_args().work
    work.mkdir(parents=True,exist_ok=True);EXPORT.mkdir(exist_ok=True)
    src=digest(); results={}
    for b in [regional,optical,endpoint,bay,lambda:bay(False),independent_bus,*[lambda k=k:receiver(k) for k in RECEIVERS],
              lambda:card_detail(True),lambda:card_detail(False),feeder]:
        model=b();print('Building',model.name,flush=True)
        results[model.name]=model.export(EXPORT)
    for model in (feeder('bay'),feeder('end'),feeder('start'),feeder('tray'),cable_section(),receiver('optical_space',True),receiver('rf_space',True)):
        model.export(work,step=False)
    assert src==digest()
    save_json(EXPORT/'bom.json',dict(revision='r2',status='UNVERIFIED concept CAD - swarm v2 (r2)',sources=src,
        STEP='millimetres',GLB='metres, Y-up',assemblies=results,
        selected=dict(source=T['type'],emitter_count=T['baseline_optical_head_count'],beam_W=T['baseline_beam_W'],
                      separate_feeder_count=N['system']['selected_host']['separate_100m_feeder_count']),
        alternatives=HARD,feeder_operating_points=N['feeder_operating_points'],feeder_first_fill_import_kg=T['first_fill_feeder_import_kg'],
        boundaries='One rf_bay contains one bay_backbone and 100 rf_space tile packages. Nested optical and RF card allocations are included in their tile. Optional radiator packs and independent services are separate.'))
if __name__=='__main__':main()
