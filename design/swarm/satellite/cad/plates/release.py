"""Regenerate from frozen native sources, reusing identical cached mesh/camera combinations."""
from pathlib import Path
import hashlib,json,os,subprocess,sys

HERE=Path(__file__).resolve().parent
TMP=Path('/tmp/dyson_satart')
CAD=HERE.parent
BLENDER='/opt/blender-dl/blender-4.2.3-linux-x64/blender'
CAMERAS={'cassette':'cassette','deployed':'deployed','exploded':'exploded','hub':'hub','section':'section',
'vane':'vane','clevis':'clevis','optics':'optics','circuit':'circuit','layers':'layers','wheel':'wheel','tension':'tension',
'rack':'rack','collar':'rack','pipe':'pipe','tile':'tile','board':'board','plan':'deployed','side':'deployed','end':'deployed','root_detail':'root_detail','optical_section':'optical_section'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    before=json.loads((CAD/'mass_properties.json').read_text())
    assert sha(CAD/'pair.step')==before['step_sha256']
    for script in ('stage.py','details.py','joint.py'):
        subprocess.run([sys.executable,'-B',str(HERE/script)],check=True)
    for camera,file in CAMERAS.items():
        glb=TMP/(file+'.glb');record=TMP/(camera+'-exposure.json')
        cached=json.loads(record.read_text()) if record.exists() else {}
        if (TMP/(camera+'.png')).exists() and cached.get('sha256')==sha(glb) and cached.get('renderer_sha256')==sha(HERE/'expose.py'):
            continue
        with (TMP/(camera+'-final.log')).open('w') as log:
            subprocess.run([BLENDER,'-b','--factory-startup','-t','2','--python-exit-code','1','-P',str(HERE/'expose.py'),'--',camera],check=True,stdout=log,stderr=subprocess.STDOUT,timeout=360)
    assert sha(CAD/'pair.step')==before['step_sha256'],'CAD changed while rendering'
    subprocess.run([sys.executable,'-B',str(HERE/'verify_freeze.py')],check=True)
    subprocess.run([sys.executable,'-B',str(HERE/'compose.py')],check=True)
if __name__=='__main__':run()
