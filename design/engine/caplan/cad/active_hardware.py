"""Build and reopen three local articles. Dimensions mm. All exchange writes are atomic."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from collections import Counter
import numpy as np
import hardware as h
from core import Group, ann, cone, slab, trace, socket, pose, loc
from build123d import Axis, Face, Wire, Solid, Plane, Pos
sys.path.insert(0,str(h.ROOT/'design/engine/exhibit/cad'))
import exchange as xc
from meshes import CaplanScene, metric, collector_web
from OCP.XCAFDoc import XCAFDoc_DocumentTool

EX=Path(__file__).resolve().parents[1]/'exports'
READY='FUTURE-TECH'
DENS=dict(h.DENS,optic=2200,mirror=2700,radiator=2700,ceramic=3900)
FNS={'polar_relay':'Relay a portion of the fleet illumination to an active solar pole.',
     'planet_trim':'Receive opposed optical paths and transmit metered photon momentum to tractor ballast.',
     'comet_shepherd':'Anchor to a mapped nucleus, meter native ice and hold its external acceleration.'}


def at(r,a,z):
    a=math.radians(a)
    return (r*math.cos(a),r*math.sin(a),z)


def wedge(ri,ro,angle,base,thick,focal):
    # Annular parabolic facet made by revolving its sampled meridional section.
    def z(r):
        return base+(r*r-ri*ri)/(4*focal) if focal else base
    rs=np.linspace(ri,ro,13)
    poly=[(r,0,z(r)) for r in rs]+[(r,0,z(r)+thick) for r in rs[::-1]]
    solid=Solid.revolve(Face(Wire.make_polygon(poly)),angle,Axis.Z)
    return solid, math.radians(angle)*(ro**2-ri**2)*thick/2


def optics(name,radius,focus):
    g=Group(name,name)
    prefix='Polar' if focus else 'Tractor'
    def put(tag,title,mat,recipe,xf=None,to=None,role='mount',style=None):
        return g.put(tag,prefix+' '+title,mat,recipe,xf,to,role,style)
    ri=.21*radius
    put('hub','vacuum load collar','Ti',ann(ri,240,ri-24))
    put('flange','drilled azimuth flange','Ti',h.port_flange(ri+60,ri-24,30,ri+30,12,14),
        pose(z=-135),'hub','bearing')
    put('bearing','bearing shield race','steel',ann(ri+48,38,ri-10),pose(z=-169),'flange','bearing')
    put('motor','annular torque winding','Cu',ann(ri+39,54,ri-6),pose(z=-215),'bearing','power')
    rise=((radius**2-ri**2)/(4*focus)) if focus else 0.
    put('rim','box-section perimeter hoop','CFRP',ann(radius-5,100,radius-23),pose(z=70+rise))
    for j in range(12):
        a=30*j
        mount=at(ri-3,a,110)
        outer=at(radius-12,a,100+rise)
        arm=g.rod('radial'+str(j),prefix+' tapered-dish radial spar','CFRP',mount,outer,24,3,'hub','load')
        if j==0:g.link('rim',arm,'perimeter seat')
        rod=g.rod('lace'+str(j),prefix+' alternating diagonal tie','Ti',at(ri-3,a,-78),at(radius-12,a+30,90+rise),13,2,'hub','preload')
        g.link(rod,'rim','load')
        put('optic'+str(j),'replaceable figured sector','optic',
            wedge(ri,radius,29.6,120,5,focus),pose(rz=a+.2),'rim','optical seat','mirror' if not focus else 'optic')
        put('stud'+str(j),'captive flange stud','steel',socket(6,26),pose(*at(ri+30,a,-135)), 'flange','fastener')
    # Beam steering pickoff or thrust metrology head, joined by three convergent legs.
    top=620 if not focus else 1550
    put('throat','metrology barrel','Ti',ann(110,240,90),pose(z=top))
    put('glass','protected pickoff lens','optic',ann(95,18),pose(z=top+105),'throat','optical seat')
    put('shroud','stray light baffle','CFRP',cone(110,153,166,5),pose(z=top+203),'throat','optical seat')
    for j in range(3):
        a=j*120+15
        brace=g.rod('spider'+str(j),prefix+' triangulated pickoff strut','CFRP',at(ri-5,a,110),at(100,a,top-80),
                    17,2.5,'hub','load')
        g.link(brace,'throat','metrology')
    # Axial heat headers, return bends and twelve radial radiator leaves underneath the rim.
    put('header','thermal distribution sleeve','Cu',ann(ri+9,70,ri-4),pose(z=-65),'hub','heat')
    for j in range(6):
        a=60*j
        pipe=trace(((ri,0,-70),(ri+75,0,-70),(ri+150,0,-145),(radius*.76,0,-145)),10,20,7)
        put('tube'+str(j),'bent coolant branch','Cu',pipe,pose(rz=a),'header','coolant')
        put('leaf'+str(j),'rounded heat exchanger leaf','Al',slab(radius*.48,210,9,45),
            pose(rz=a)@pose(x=radius*.55,z=-157), 'tube'+str(j),'thermal saddle','radiator')
    return g


def shepherd():
    g=Group('comet_shepherd','comet_shepherd')
    def put(tag,title,mat,recipe,xf=None,to=None,role='mount',style=None):
        return g.put(tag,'Shepherd '+title,mat,recipe,xf,to,role,style)
    put('vessel','refractory converter jacket','Ti',ann(650,1800,634))
    put('deck','bolted thermal bulkhead','Al',h.port_flange(760,450,72,700,16,22),pose(z=936),'vessel','heat')
    put('lower','feed isolation flange','Ti',ann(710,80,420),pose(z=-940),'vessel','load')
    put('bowl','conical volatile feed hopper','Ti',cone(520,435,550,8),pose(z=-1255),'lower','feed')
    put('foot','annular ice anchor shoe','Ti',ann(545,92,390),pose(z=-1576),'bowl','anchor')
    put('feed','metering capillary cluster housing','steel',ann(445,160,425),pose(z=-976),'lower','feed')
    put('nozzle','neutral plasma discharge bell','ceramic',cone(460,720,1020,16),pose(z=1482),'deck','ion path')
    put('exit','cooled exit electrode','Cu',ann(730,44,698),pose(z=1992),'nozzle','power')
    put('bus','induction power toroid','Cu',ann(665,180,641),pose(z=500),'vessel','power')
    put('manifold','radiator distribution manifold','Cu',ann(730,120,643),pose(z=250),'vessel','coolant')
    put('liner','removable power converter cartridge','steel',ann(634,1100,620),pose(z=160),'vessel','heat')
    put('shield','converter shadow shield','tungsten',ann(634,100,160),pose(z=-440),'liner','shielding')
    put('meter','ice feed screw casing','steel',ann(170,510,148),pose(z=-685),'shield','feed')
    put('plenum','annular propellant plenum','Ti',ann(440,120,160),pose(z=-995),'feed','feed')
    put('drum','receiver film payout drum','Al',ann(365,450,339),pose(x=940,z=-105,ry=90))
    put('drumcap','film spool bearing end plate','Ti',ann(385,22,190),pose(x=704,z=-105,ry=90),'drum','bearing')
    put('gland','deployable bus feedthrough','ceramic',ann(220,182,190),pose(x=645,z=-105,ry=90),'drumcap','power')
    g.link('gland','vessel','mount')
    put('camera-seat','star camera interface boss','Ti',ann(95,115,50),pose(x=685,z=700,ry=90),'vessel','metrology')
    put('camera','navigation telescope sunshield','CFRP',cone(80,117,320,5),pose(x=902,z=700,ry=90),'camera-seat','metrology')
    put('objective','recessed telescope objective','optic',ann(78,12),pose(x=755,z=700,ry=90),'camera','optical seat')
    for j in range(8):
        a=45*j
        put('port'+str(j),'socket-head flange screw','steel',socket(10,63),pose(*at(700,a,936)),'deck','fastener')
        put('pipe'+str(j),'hot fluid elbow','Cu',trace(((657,0,250),(855,0,250),(1000,0,395),(1490,0,395)),
            27,55,19),pose(rz=a),'manifold','coolant')
        # Radiator blades stand vertically, leaving open sky above and below.
        xf=pose(rz=a)@pose(x=6850,z=400,rx=90)
        put('blade'+str(j),'taper-ended radiator blade','Al',slab(11200,3200,14,300),xf,'pipe'+str(j),'thermal saddle','radiator')
        g.rod('rail'+str(j),'Shepherd tubular blade root','CFRP',at(640,a,-500),at(3200,a,400),32,4,'vessel','load')
        g.link('rail'+str(j),'blade'+str(j),'load')
        for n,z in enumerate((120.,-250.)):
            put('trunk'+str(j)+'_'+str(n),'parallel heat transport line','Cu',ann(24,10500,19),
                pose(rz=a)@pose(x=6750,y=21,z=z,ry=90),'blade'+str(j),'heat')
        pad=put('pad'+str(j),'anchor reaction pad','Ti',slab(480,320,48,55),
                pose(rz=a)@pose(x=1030,z=-1700))
        leg=g.rod('leg'+str(j),'Shepherd splayed anchor spar','Ti',at(633,a,-710),at(1030,a,-1690),34,5,'vessel','load')
        g.link(pad,leg,'anchor')
    return g


def write_json(path,data):
    tmp=path.with_suffix('.partial.json')
    tmp.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    tmp.replace(path)


def exchange(group):
    name=group.name
    path=EX/(name+'.step')
    d=xc.doc()
    tree=XCAFDoc_DocumentTool.ShapeTool_s(d.Main())
    xc.product(tree,group,{})
    xc.save(d,path)
    root,solids,graph=xc.decode(path)
    installed={tag:(n,s.moved(loc(x))) for tag,n,x in graph[root] for s in [solids[n]]}
    rows={}
    for tag,(n,solid) in installed.items():
        native=h.parts[n]
        if not solid.is_valid or len(solid.solids())!=1:raise ValueError(n+' invalid solid')
        info=rows.setdefault(n,dict(material=native.material,density_kg_m3=DENS[native.material],
            geometric_volume_mm3=solid.solids()[0].volume,stock_mm3=native.stock_mm3,faces=len(solid.faces()),count=0))
        info['count']+=1
    pairs=[]
    connected={tag:set() for tag in installed}
    for a,b,role in group.mates:
        gap=installed[a][1].distance_to(installed[b][1])
        pairs.append(dict(a=a,b=b,role=role,gap_mm=gap))
        if gap<=.5:
            connected[a].add(b)
            connected[b].add(a)
    seen=set()
    todo=[next(iter(connected))]
    while todo:
        key=todo.pop()
        if key not in seen:
            seen.add(key)
            todo.extend(connected[key]-seen)
    bad=[p for p in pairs if p['gap_mm']>.5]
    if bad or len(seen)!=len(installed):
        raise ValueError((name,bad,sorted(set(installed)-seen)))
    cad=sum(p['geometric_volume_mm3']*p['density_kg_m3']*p['count']*1e-9 for p in rows.values())
    stock=sum(p['stock_mm3']*p['density_kg_m3']*p['count']*1e-9 for p in rows.values())
    return dict(source_step=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        bytes=path.stat().st_size,occurrences=len(installed),masters=len(rows),
        connected_components=1,interfaces=pairs,cad_dry_kg=cad,drawing_stock_kg=stock,parts=rows)


def mesh(items,audits):
    with TemporaryDirectory(dir=Path(__file__).parent,prefix='exchange-d-') as work:
        s=CaplanScene(work,audits['planet_trim']['sha256'])
        s.doc['asset']['extras']=dict(readiness=READY,length_unit='m',step_sources={k:v['sha256'] for k,v in audits.items()})
        for g in items:
            key=g.name
            audit=audits[key]
            root,solids,graph=xc.decode(EX/audit['source_step'])
            def md(label,mass,mat):
                return dict(id=key+'/'+label,subsystem=key,function=FNS[key],material=mat,mass_kg=mass,readiness=READY)
            parent=s.scene(key,md(key,audit['cad_dry_kg'],'assembled article'))
            for tag,n,xf in graph[root]:
                p=h.parts[n]
                mi,de,_=s.mesh_body(n,solids[n],p.style)
                meta=md(tag,solids[n].solids()[0].volume*1e-9*DENS[p.material],p.material)
                s.attach(parent,s.node(n,meta,metric(xf)@de,mesh=mi))
        collector_web.pad(s.file)
        s.doc['buffers']=[dict(byteLength=s.file.tell())]
        s.file.close()
        write_json(Path(work)/'web.json',s.doc)
        dst=Path(work)/'active_control.glb'
        subprocess.run(['node',str(h.COLLECTOR/'pack.cjs'),work,str(dst)],check=True)
        for f in [dst,dst.with_name('active_control_validation.json')]:f.replace(EX/f.name)


if __name__=='__main__':
    groups=[optics('polar_relay',2000,1550),optics('planet_trim',3000,0),shepherd()]
    records={g.name:exchange(g) for g in groups}
    mesh(groups,records)
    write_json(EX/'active_hardware.json',records)
    print({k:(v['occurrences'],v['cad_dry_kg']) for k,v in records.items()})
