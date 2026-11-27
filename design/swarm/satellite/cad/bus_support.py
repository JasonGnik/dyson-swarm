"""Installed node, drive and feed fittings. Dimensions and material selections are assumptions."""
from geometry import *
from equipment import gear,round_screw
def cant(g,sx,sy,cx,cy):
    bearing="Wing root gimbal and bearing";motor="Cant motor encoder and fail-feather spring"
    for k in (-1,1):
        g.stock(bearing,"PI",tube(489,12,486.12),(cx+k*60,cy,0),(0,90,0),name="Cant radial plain bearing")
        g.stock(bearing,"PI",tube(486,6.85,479.8),(cx+k*86.425,cy,0),(0,90,0),name="Cant axial thrust washer")
    # Inboard gear flange clears the fixed retaining race and transfers torque through a column circle inside its bore.
    x=sx*(ROOT-205)
    g.stock(motor,"Al",gear(160,3,11,395),(x,cy,0),(0,90,0),name="Cant annular crown gear")
    for k in range(8):
        ang=k*math.pi/4+.12;y=cy+205*math.cos(ang);z=205*math.sin(ang)
        g.rod("Cant crown torque column",bearing,"Al",(x+sx*5.5,y,z),(sx*(ROOT-71),y,z),10,1.5)
        g.stock(bearing,"Ti",round_screw(4,12),(x,y,z),(0,-90*sx,0),name="Torque flange anchor screw")
    g.stock(motor,"steel",gear(16,3,11,11.9),(x,cy-sy*264,0),(0,90,0),name="Cant output pinion")
    g.rod("Cant motor output shaft",motor,"steel",(sx*(ROOT-285),cy-sy*264,0),(x+sx*5.5,cy-sy*264,0),12)
    g.stock(motor,"steel",tube(24,9,12.1),(x-sx*11,cy-sy*264,0),(0,90,0),name="Cant outboard pilot bearing")
    # The servo mounting flange and bearing share a stationary reaction bracket clamped to the outer race.
    a=(sx*(ROOT-284),cy-sy*264,0);b=(cx-sx*60,cy-sy*249,0)
    g.rod("Cant reaction link",bearing,"Al",a,b,29,2)
    g.stock(motor,"Al",tube(128,4,56),(sx*(ROOT-360),cy-sy*264,0),(0,90,0),name="Servo mount flange")
    for k in range(4):
        ang=k*math.pi/2;g.stock(motor,"Ti",round_screw(4,10),(sx*(ROOT-360),cy-sy*264+57*math.cos(ang),57*math.sin(ang)),(0,90,0),name="Cant mount screw")
def fit_bus(g):
    row="Hub yoke and panel frames"
    # Three machined cross-bus decks. Apertures clear battery volume and provide cable access.
    for z in [-281,-41,127]:
        deck=plate(1560,1350,1.4,windows=[(0,0,740,750)],holes=[(sx*690,sy*635,5.5) for sx in (-1,1) for sy in (-1,1)])
        g.stock(row,"Al",deck,(0,0,z),name="Lightened service deck")
        for sx in (-1,1):
            for sy in (-1,1):
                g.stock(row,"Al",plate(42,74,3,holes=[(0,0,5.5)]),(sx*690,sy*635,z-2.2),name="Riveted deck seat")
                g.rod(f"Deck brace {z}",row,"Al",(sx*690,sy*635,z-3.7),(sx*763,sy*670,z-53.7),15,1.3)
                g.stock(row,"Ti",round_screw(5,12),(sx*690,sy*635,z-4),name="Service deck through bolt")
    original=list(g.items)
    for obj,m in original:
        if not isinstance(obj,Group):continue
        n=obj.name;ctr=m[:3,3]
        if "unit" not in n or "Cant motor" in n or "actuator" in n:continue
        if n.startswith("Wheel"):
            # Fasteners use the existing 82 mm PCD-radius rear mounting bores. A tripod ties the tilted flange to the tray.
            for idx in (0,2,4):
                r=idx*math.pi/3;v=np.array([82*math.cos(r),82*math.sin(r),-42.,1]);p=(m@v)[:3]
                q=np.array([np.sign(ctr[0])*400,p[1],-280.3]);mrot=m[:3,:3]
                loc=m@translate((v[0],v[1],-42))
                g.part("Wheel seat washer",row,"Al",tube(18,3,3.3),matrix=loc)
                g.rod("Wheel tripod "+str(round(math.dist(p,q),3)),row,"Al",p,q,11,1.3)
                g.stock(row,"Al",plate(33,20,3,holes=[(8,0,3.3)]),q,name="Wheel brace foot")
                g.stock(row,"Ti",round_screw(3,7),q+[8,0,0],name="Wheel brace foot bolt")
        elif n.startswith("Crosslink") or n.startswith("Star tracker"):
            rad=73.5 if n.startswith("Crosslink") else 47.5
            zlocal=-80 if n.startswith("Crosslink") else -55
            g.part("Optical barrel clamp "+str(rad),row,"Al",tube(2*rad+5,14,2*rad),matrix=m@translate((0,0,zlocal)))
            for k in (-1,1):
                p=(m@np.array([k*rad,0,zlocal,1]))[:3];q=np.array([np.clip(p[0],-760,760),np.clip(p[1],-620,620),127.7])
                g.rod("Optics tripod "+str(round(math.dist(p,q),3)),row,"Al",p,q,12,1.1)
                g.stock(row,"Al",plate(48,27,3,holes=[(14,0,4.4)]),q,name="Optics mounting shoe")
                g.stock(row,"Ti",round_screw(4,8),q+[14,0,0],name="Optics mount bolt")
        else:
            # Each equipment cold wall receives a local carrier and thermally conductive feet leading to a deck or perimeter node.
            bed=next((d for d,l in obj.items if isinstance(d,Definition) and ("cold-wall chassis" in d.name or "vent tray" in d.name or "sensor body" in d.name)),None)
            if bed is None:continue
            bb=bed.body.BoundingBox();w,h,depth=bb.xlen,bb.ylen,bb.zlen
            z0=ctr[2]-depth/2-1.5;pad=plate(w*.9,h*.9,3,holes=[(k*w*.35,0,3.5) for k in (-1,1)])
            key=bed.row
            g.stock(row,"Al",pad,(ctr[0],ctr[1],z0),name="Equipment carrier "+key)
            zdeck=min((-280.3,-40.3,127.7),key=lambda v:abs(v-z0))
            for k in (-1,1):
                pt=np.array([ctr[0]+k*w*.35,ctr[1],z0]);target=pt.copy();target[2]=zdeck
                if abs(pt[0])<375 and abs(pt[1])<380:target[0]=k*391
                g.rod("Equipment leg "+str(round(math.dist(pt,target),4)),row,"Al",pt,target,8,1)
                g.stock(row,"Ti",round_screw(3,8),pt,name="Equipment carrier screw")
def hot_feed(g):
    row="Heater shutter and feed drive";dry="Pod solid spreader straps"
    u=np.array([-1/math.sqrt(2),-1/math.sqrt(2),0]);stop=u*320+[0,0,-455]
    # Sealed face-heater collar surrounds the cartridge outlet. A fixed heated line runs to the gimbal axis.
    face=tube(200,4,189);g.stock(row,"Ti",face,stop,(0,90,45),name="Billet evaporator face rim")
    feed=P["mg_feed"];d=feed["vapor_bore_mm"];wall=feed["vapor_wall_mm"]
    # CNC-bent welded fixed tube with a separate vacuum-tight corrugated pivot element.
    start=np.array([-267.,-267.,-455.])+u*62
    vertices=[(475,-445),(495,-406),(461,-345),(355,-269),(208,-228),(72,-225),(24,-215),(0,-188)]
    points=[start]+[u*r+[0,0,z] for r,z in vertices]
    tangent=cq.Vector(*u);last=cq.Vector(0,0,1)
    spine=cq.Edge.makeSpline([cq.Vector(*p) for p in points],tangents=(tangent,last),scale=False)
    path=cq.Wire.assembleEdges([spine]);axis_plane=cq.Plane(origin=cq.Vector(*start),normal=tangent)
    assert spine.Length()+feed["bellows_free_length_mm"] < feed["vapor_line_length_limit_mm"]
    def shell(name,inner,thick,mat):
        body=annular_sweep(path,axis_plane,inner,thick)
        g.stock(row,mat,body,name=name)
    shell("Heated Mg supply tube",d,wall,"Ti")
    shell("Ceramic heater electrical insulation",d+2*wall,.12,"ceramic")
    shell("Resistive film heater carrier",d+2*wall+.24,.08,"steel")
    for i in range(feed["radiation_shields"]):
        shell("Radiation screen "+str(i),d+3+i*1.2,feed["foil_mm"],"Ti")
    # A single, hermetic corrugated wall contains vapour all the way across the articulation.
    n=feed["bellows_convolutions"];length=feed["bellows_free_length_mm"];r=d/2
    pts=[(r+(4 if j%2 else 0),j*length/(2*n)) for j in range(2*n+1)]
    shape=cq.Workplane("XZ").polyline(pts+[(x+.18,z) for x,z in pts[::-1]]).close().revolve(360,(0,0),(0,1)).val()
    g.stock(row,"Ti",shape,(0,0,-188),name="Sealed convoluted vapour bellows")
    for z in (-188,-68):
        g.stock(row,"Ti",tube(d+9,4,d),(0,0,z),name="Vapour bellows weld neck")
    for phi in range(4):
        direction=np.array([math.cos(phi*math.pi/2),math.sin(phi*math.pi/2),0])
        a=direction*82+[0,0,-70];b=direction*224+[0,0,-228]
        g.rod("Pod heat collector leg",dry,"graphite",a,b,feed["hot_strap_d_mm"])
    a=np.array([215.,-210.,-349.]);b=np.array([192.,-115.,-228.]);loc,length=axis_pose(a,b)
    w,h=feed["ppu_strap_section_mm"];g.part("Processor heat strap",dry,"graphite",box(w,h,length),matrix=loc)
    g.stock(dry,"Al",box(65,45,6),a,name="PPU strap clamping shoe")
    shoe=tube(457,10,432).intersect(move(box(65,76,12),(194,-113,0))).clean()
    g.stock(dry,"Al",shoe,(0,0,-228),name="Hoop strap landing")


from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.TopoDS import TopoDS
def annular_sweep(path,plane,inner,thick):
    def pipe(r):
        root=cq.Workplane(plane).circle(r).val()
        maker=BRepOffsetAPI_MakePipeShell(path.wrapped);maker.SetMode(False);maker.Add(root.wrapped,False,False);maker.Build()
        shell=cq.Shape.cast(maker.Shape());start=cq.Wire(maker.FirstShape());end=cq.Wire(maker.LastShape())
        return shell,start,end
    o,os,oe=pipe(inner/2+thick);i,ins,ine=pipe(inner/2)
    sides=[*o.Faces(),*[cq.Face(f.wrapped.Reversed()) for f in i.Faces()]]
    faces=[*sides,cq.Face.makeFromWires(os,[ins]),cq.Face.makeFromWires(oe,[ine])]
    solid=cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    if solid.Volume()<0:solid=cq.Solid(solid.wrapped.Reversed())
    assert solid.isValid() and solid.Volume()>0
    return solid
