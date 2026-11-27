"""Record the round-three inputs, including the retained near-Earth and freight releases."""
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import hashlib

USED={
    'collector':['industrial_generator','industrial_localization','industrial_control','element','wireless_host'],
    'beaming':['beaming'], 'moon':['moon'], 'mercury':['mercury'],
    'architecture':['architecture','capture_calendar','dense_reference_current_cap','engine_interface','dawn_dusk'],
    'logistics':['logistics']
}

def save_archive(directory,root,hashes):
    dest=directory/'r3_figure_inputs.zip'
    stage=dest.with_suffix('.part')
    with ZipFile(stage,'w',ZIP_DEFLATED) as z:
        for key,expected in sorted(hashes.items()):
            raw=(root/key).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=expected:
                raise RuntimeError(f'{key} changed during finalization')
            z.writestr(key,raw)
    stage.replace(dest)
