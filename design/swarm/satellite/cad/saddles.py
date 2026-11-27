"""Folded aluminium saddle and two CV-2946 insulating bonds in the leaf YZ plane."""
from functools import lru_cache
from geometry import *
ROW="Leaf harness thermal saddles"
CUTS=[]
@lru_cache(None)
def section(d,wall,run,offset):
    outer=d/2+wall; glue=.2; gauge=.3
    def half(ro,ri):
        ann=tube(2*ro,run,2*ri)
        return ann.intersect(move(box(ro+.2,2*ro+2,run+2),((ro+.2)/2,0,0)))
    ring=half(outer+glue+gauge,outer+glue)
    # Two return webs connect the shoulders to the back of the radiator. Feet face outwards.
    face=offset-.6; web=face-glue
    for s in (-1,1):
        ring=ring.fuse(move(box(web,gauge,run),(web/2,s*(outer+glue+gauge*.5),0)))
        ring=ring.fuse(move(box(gauge,5,run),(web-gauge/2,s*(outer+glue+gauge+2.48),0)))
    adhesive=compound([half(outer+glue,outer)]+[move(box(glue,5,run),(face-glue/2,s*(outer+glue+gauge+2.48),0)) for s in (-1,1)])
    return ring.clean(),adhesive
def add(g,kind,a,b,section_mm2,jacket):
    a,b=np.array(a),np.array(b);d=math.sqrt(4*section_mm2/math.pi);off=-a[0]
    assert np.isclose(a[0],b[0]) and off>d/2+jacket
    vz=b-a;length=float(np.linalg.norm(vz));vz=vz/length
    vx=np.array([1,0,0]);vy=np.cross(vz,vx)
    m=translate((a+b)/2);m[:3,:3]=np.column_stack([vx,vy,vz])
    key=f"{kind} {length:.4f}";objects=section(d,jacket,round(length,6),off)
    CUTS.append(dict(kind=kind,length_m=length/1000,section_mm2=section_mm2,jacket_mm=float(jacket),core_center_offset_mm=float(off),
        formed_Al_section_mm2=objects[0].Volume()/length,adhesive_section_mm2=objects[1].Volume()/length))
    for shape,mat in zip(objects,["Al","CV2946"]):
        g.part(key+" "+mat,ROW,mat,shape,matrix=m,finish="Al" if mat=="Al" else "wire")
def finish():
    # CUTS built once for a single leaf, with two symmetric leaf placements.
    totals={k:sum(i["length_m"]*i[f]*1e-6*DENSITY[m] for i in CUTS)*2 for k,f,m in
            [("aluminium_kg","formed_Al_section_mm2","Al"),("adhesive_kg","adhesive_section_mm2","CV2946")]}
    kg=sum(totals.values());ROWS[ROW]=dict(name=ROW,subsystem="local compute host",count=4,unit_mass_kg=kg/4,mass_kg=kg)
    return dict(row=ROW,leaf_count=2,half_leaf_kits=4,mass_kg=kg,**totals,cuts_per_leaf=CUTS)
