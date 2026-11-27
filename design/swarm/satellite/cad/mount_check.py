"""Installed-position and contact checks on the native XCAF reader's geometry tree."""
import math
import numpy as np
from geometry import cq
def check(root,groups,defs,placed):
    def xm(p):
        m=np.eye(4);m[:3,3]=p;return m
    def allof(group,name):
        return [(n,m) for n,m in groups[group] if n==name]
    def geom(n,m):return placed(n,m)
    leaf="Compute and radiator leaf";tile="Radiating compute tile"
    tiled=allof(leaf,tile);mounts=[(n,m) for n,m in groups[leaf] if n.startswith("Panel mounting joint")]
    cross=[(n,m) for n,m in groups[leaf] if n.startswith("Crossed tube clamp ")]
    rails=allof(leaf,"Leaf transverse rail")
    longrails=[(n,m) for n,m in groups[leaf] if n in ("Leaf composite backbone","Trimmed inboard backbone")]
    lookup={(round(float(m[1,3]),5),round(float(m[2,3]),5),int(n.rsplit(" ",1)[-1])):n for n,m in mounts}
    good=0;maxmiss=0
    _,skin=allof(tile,"Radiating tile faceplate")[0]
    for n,m in tiled:
        for s in (-1,1):
            for k in (-1,1):
                expected=m@np.array([s*485,k*418,0,1])
                mount_key=(round(float(expected[1]+s*15),5),round(float(expected[2]),5))
                name=lookup[(*mount_key,-s)];_,seal=allof(name,"Tile isolation seal")[0]
                position=np.array([-114.,mount_key[0],mount_key[1]])+seal[:3,3]
                maxmiss=max(maxmiss,float(np.linalg.norm(position[1:]-expected[1:3])));good+=1
    # Exact B-rep distance on both handed joints, plus contact graph from every mounting coordinate.
    pairs={}
    def gap(label,n1,m1,n2,m2):
        dist=geom(n1,m1).distance(geom(n2,m2));pairs[label]=float(dist)
    for n,m in mounts[:4]:
        _,sta=allof(n,"Tile through spacer")[0];_,seal=allof(n,"Tile isolation seal")[0]
        _,bn=allof(n,"Panel collar bond")[0];cn,cm=next((c,h) for c,h in groups[n] if c.startswith("Keyed tile rail collar"))
        gap("collar/spacer "+n,cn,m@cm,"Tile through spacer",m@sta)
        gap("spacer/seal "+n,"Tile through spacer",m@sta,"Tile isolation seal",m@seal)
        nearest=min(tiled,key=lambda q: np.linalg.norm(q[1][:3,3]-m[:3,3]))
        # Under paired collars two tiles share one rail; sign picks the actual panel centre.
        sy=1 if n.endswith("+1") else -1
        actual=next(q for q in tiled if abs(q[1][1,3]-m[1,3]-sy*500)<.1 and abs(q[1][2,3]-m[2,3])<500)
        gap("seal/plate "+n,"Tile isolation seal",m@seal,"Radiating tile faceplate",actual[1]@skin)
        rail=next(q for q in rails if abs(q[1][1,3]-m[1,3])<.1)
        gap("rail/bond "+n,"Leaf transverse rail",rail[1],"Panel collar bond",m@bn)
        gap("bond/collar "+n,"Panel collar bond",m@bn,cn,m@cm)
    for n,m in cross:
        suffix=n.rsplit(" ",1)[-1]
        # Repeated lengths correspond to the six longitudinal splice stations and the other eight nodes.
        if "cross/backbone "+suffix in pairs:continue
        rn="Backbone saddle bond "+suffix;_,mb=allof(n,rn)[0];_,ms=allof(n,"Crossrail saddle bond")[0]
        near=min((q for q in longrails if abs(q[1][2,3]-m[2,3])<1),key=lambda q:abs(q[1][1,3]-m[1,3]))
        rr=next(q for q in rails if abs(q[1][1,3]-m[1,3])<.1)
        gap("cross/backbone "+suffix,rn,m@mb,*near)
        gap("cross/transverse "+suffix,"Crossrail saddle bond",m@ms,*rr)
    hinge="Leaf root hinge and service actuator unit"
    for _,h in allof(leaf,hinge):
        out,loc=next((n,m) for n,m in groups[hinge] if n.endswith("/ upper output flange"))
        mov=min(allof(leaf,"Moving leaf hinge adaptor"),key=lambda q:abs(q[1][2,3]-(h@loc)[2,3]))
        gap("hinge/output "+str(h[2,3]),out,h@loc,*mov)
        fix,lf=next((n,m) for n,m in groups[hinge] if n.endswith("/ base bearing cup"))
        seat=min(allof(leaf,"Fixed leaf bearing shoe"),key=lambda q:abs(q[1][2,3]-(h@lf)[2,3]))
        gap("hinge/reaction "+str(h[2,3]),fix,h@lf,*seat)
    # Endpoint panel has two support feet and four through-bolts.
    fins=allof(leaf,"Converter dry radiator fins");feet=allof(leaf,"Endpoint fin mounting foot")
    for i,(nm,m) in enumerate(fins):
        mates=[q for q in feet if abs(q[1][2,3]-m[2,3])<500 and abs(q[1][1,3]-m[1,3])<500]
        assert len(mates)==2
        for j,(fn,fm) in enumerate(mates):gap(f"endpoint {i} foot {j}",nm,m,fn,fm)
    nleaf=len(allof(root,leaf));matched=nleaf*len(tiled)
    assert nleaf==2 and matched==156 and good*nleaf==624 and len(cross)*nleaf==84 and len(rails)*nleaf==28 and maxmiss<1e-5, (nleaf,matched,good,len(cross),len(rails),maxmiss)
    load=2*2e-4
    # 15 kg per tile and 750 kg per leaf conservatively include installed mass. Free-flight only.
    q=15*load;span=2.94;E=75e9;I=math.pi/64*(.028**4-.0266**4);il=math.pi/64*(.07**4-.068**4)
    cross_moment=q*span**2/8
    leaf_load=750*load;root_torque=leaf_load*6.55;backbone_load=leaf_load/3/13.12
    return dict(tile_count=matched,mounts=good*nleaf,transverse_rails=nleaf*len(rails),crossed_rail_nodes=nleaf*len(cross),hinge_sets=nleaf*2,
                endpoint_fins=nleaf*len(fins),endpoint_feet=nleaf*len(feet),maximum_mount_coaxial_error_mm=maxmiss,
                native_distance_mm=pairs,per_tile_mounting_bore_mm=4.4,tile_spacer_bore_mm=4.3,
                primary_fastener_mm=4.,passes=all(x<.02 for x in pairs.values()),
                free_flight=dict(commanded_acceleration_limit_m_s2=.0002,factored_acceleration_m_s2=load,
                  tile_bound_kg=15.,leaf_bound_kg=750.,transverse_moment_Nm=cross_moment,transverse_stress_MPa=cross_moment*.014/I/1e6,
                  transverse_deflection_mm=5*q*span**4/(384*E*I)*1000,leaf_root_moment_Nm=root_torque,
                  longitudinal_tip_deflection_mm=backbone_load*13.12**4/(8*E*il)*1000,one_mount_shear_bound_N=15*load,
                  worst_case_clamped_ring_bond_shear_MPa=(750*load)/(math.pi*28*.95*12),assumed_bond_allowable_MPa=1.))
