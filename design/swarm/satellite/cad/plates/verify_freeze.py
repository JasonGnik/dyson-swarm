"""Bind the independently staged geometry to its reopened STEP and installed BOM."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;CAD=HERE.parent;TMP=Path('/tmp/dyson_satart')
def bind():
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    mass=json.loads((CAD/'mass_properties.json').read_text())
    if sha(CAD/'pair.step')!=mass['step_sha256']:raise RuntimeError('STEP and native readback differ')
    stage=json.loads((TMP/'stage.json').read_text())
    required=('geometry.py','components.py','photonics.py','equipment.py','leaf_support.py','bus_support.py','routes.py','saddles.py','station.py')
    for name in required:
        native=mass['source_sha256']['swarm/satellite/cad/'+name]
        if native!=stage['source_hashes'][name] or native!=sha(CAD/name):raise ValueError('Native and staged sources differ '+name)
    for k in ('step_sha256','unique_definitions','solid_instances','extents_mm','bounds_mm'):stage[k]=mass[k]
    register=json.loads((CAD.parent/'materials/installed_register.json').read_text())
    if register['cad_reconciliation']['as_drawn_file_sha256']!=sha(CAD/'pair.step') and register['cad_reconciliation']['as_drawn_file_sha256']!=sha(CAD/'mass_properties.json'):
        raise ValueError('Installed register is not tied to the frozen CAD')
    (TMP/'stage.json').write_text(json.dumps(stage,indent=2))
if __name__=='__main__':bind()
