"""Working datums, stock sections and subsystem assemblies. All unsourced dimensions are design assumptions."""
from geometry import *
from photonics import THICK, layer, populate_cassette, coat_card, coat_tile


def clevis():
    j=P["joint"]; g=Group("Pin and bolted clevis")
    w,l,t=j["lug_width_mm"],j["lug_length_mm"],j["lug_t_mm"]
    u,gap=j["tongue_t_mm"],j["side_clearance_mm"]
    pitch,bd=j["bolt_spacing_mm"],j["bolt_hole_d_mm"]
    row="Wing root gimbal and bearing"
    # Native pin axis +Z. Flange plane YZ; fork prongs project along +X.
    fl=plate(66,36,5,holes=[(s*pitch/2,0,bd) for s in (-1,1)])
    lug=plate(l,w,t,holes=[(l/2-w/2,0,j["bore_d_mm"])])
    tongue=plate(l,w,u,holes=[(-l/2+w/2,0,j["bore_d_mm"])])
    g.stock(row,"Al",fl,(-l+w/2-2.5,0,0),(0,90,90),name="Fork base flange")
    shoe=plate(66,36,8,holes=[(k*pitch/2,0,bd) for k in (-1,1)])
    # Rotate the flange normal to X while leaving the bolt pitch along Y.
    g.items[-1]=(g.items[-1][0],translate((-l+w/2-2.5,0,0))@translate(xyz=(0,0,90))@translate(xyz=(90,0,0)))
    g.part("Drilled yoke shoe",row,"Al",shoe,matrix=translate((-l+w/2-9,0,0))@translate(xyz=(0,0,90))@translate(xyz=(90,0,0)))
    # XY local x after above transform is +Y; local plane normal is +X.
    for s in (-1,1):
        g.stock(row,"Ti",lug,(-(l-w)/2,0,s*(u/2+gap+t/2)),name="Pierced fork cheek")
    g.stock(row,"Ti",tongue,((l-w)/2,0,0),name="Pierced centre tongue")
    stack=2*t+u+2*gap
    shank=move(tube(j["pin_d_mm"],stack+7.2),(0,0,1.6))
    groove_z=stack/2+2.5
    shank=shank.cut(move(tube(13,1.35,11.25),(0,0,groove_z)))
    g.stock(row,"steel",shank,name="Ground shoulder pin")
    circlip=tube(17.5,1.2,11.3).cut(move(box(8,8,3),(8,0,0)))
    g.stock(row,"steel",circlip,(0,0,groove_z),name="Spring steel shaft circlip")
    g.stock(row,"steel",tube(19,3),(0,0,-stack/2-3.5),name="Pin head")
    g.stock(row,"steel",tube(18,1.6,12.1),(0,0,stack/2+.9),name="Retaining washer")
    for s in (-1,1):
        bore_y=s*pitch/2
        # Captive nut and through-shank connect flange and annulus mounting foot.
        g.stock(row,"steel",tube(j["bolt_shank_d_mm"],16),(-l+w/2-5,bore_y,0),(0,90,0),name="Mount bolt shank")
        head=cq.Workplane("XY").polygon(6,11).extrude(4).translate((0,0,-2)).val()
        g.stock(row,"steel",head,(-l+w/2+5,bore_y,0),(0,90,0),name="Mount bolt hex head")
        nut=head.cut(tube(6.1,6))
        g.stock(row,"steel",nut,(-l+w/2-15,bore_y,0),(0,90,0),name="Through nut")
    return g


def hub():
    g=Group("Flight bus");hx,hy,hz=[v*1000 for v in dims("Hub yoke and panel frames")[:3]]
    j=P["joint"];J=clevis()
    syoke="Hub yoke and panel frames"
    # Six lightened panels carry load around access apertures; membrane shields close opposing faces.
    for nx,ny,dist,rot,norm,key in [(hx,hy,hz,(0,0,0),(0,0,1),"deck"),(hy,hz,hx,(90,0,90),(1,0,0),"end"),(hx,hz,hy,(90,0,0),(0,1,0),"side")]:
        skin=plate(nx,ny,P["hub"]["panel_t_mm"],windows=[(0,0,nx-140,ny-140)])
        for s in (-1,1):g.stock(syoke,"Al",skin,np.array(norm)*s*dist/2,rot,name="Flanged frame "+key)
    for s in (-1,1):
        g.stock("Bus thermal shield and emitter","Al",box(hx,hy,1),(0,0,s*(hz/2+4)),name="Bus thermal skin",finish="foil")
        for sy in (-1,1):
            g.rod("Corner backbone",syoke,"Al",(s*(hx/2-22),sy*(hy/2-22),-hz/2),(s*(hx/2-22),sy*(hy/2-22),hz/2),40,2)
    for sx in (-1,1):
        for sy in (-1,1):
            cx,cy=sx*(ROOT-100),sy*YC
            # Opposed fittings at ±220 mm react root moment on annular seat.
            for k in (-1,1):
                for t in (-1,1):
                    a=(sx*(hx/2-45+40*t),sy*hy/2,k*P["hub"]["strut_anchor_z_mm"])
                    b=(cx+t*24,cy-sy*194,k*j["bearing_lug_offset_mm"])
                    g.rod(f"Root yoke strut {axis_pose(a,b)[1]:.3f}",syoke,"CFRP",a,b,j["strut_od_mm"],j["strut_wall_mm"])
                    # Bonded metallic sleeves carry the laminate into drilled and bolted node flanges.
                    u=(np.array(b)-np.array(a))/np.linalg.norm(np.array(b)-np.array(a))
                    for end,dr in [(np.array(a),u),(np.array(b),-u)]:
                        g.rod("Bonded yoke tube socket",syoke,"Al",end,end+dr*95.,39.4,2.0)
                        plate_node=plate(88,48,6,holes=[(-30,0,6.6),(30,0,6.6)])
                        g.stock(syoke,"Al",plate_node,end,(90,0,0),name="Yoke node mounting foot")
                        for xx in (-30,30):
                            from equipment import round_screw
                            g.stock(syoke,"Ti",round_screw(6,13),end+[xx,0,0],(90,0,0),name="Yoke socket anchor bolt")
                g.add(J,(cx,cy-sy*150,k*j["bearing_lug_offset_mm"]),(0,0,90*sy))
            g.stock("Wing root gimbal and bearing","Al",tube(500,180,489),(cx,cy,0),(0,90,0),name="Cant bearing outer race")
            from bus_support import cant
            cant(g,sx,sy,cx,cy)
            g.stock("Wing root gimbal and bearing","Al",tube(486,166,480),(cx,cy,0),(0,90,0),name="Cant bearing inner race")
            for k in (-1,1):
                g.stock("Wing root gimbal and bearing","Al",tube(500,4,456),(cx+k*92,cy,0),(0,90,0),name="Bearing race retainer")
                g.rod("Roll-out barrel","Deployment drums brakes and ratchets","Al",(cx,cy+k*355,-150),(cx,cy+k*355,150),232,1.5)
                from equipment import gear,round_screw
                drumrow="Deployment drums brakes and ratchets"
                g.stock(drumrow,"Al",gear(42,4.5,4,170),(cx,cy+k*355,164),name="Drum keeper ratchet")
                g.stock(drumrow,"Ti",plate(48,13,5,holes=[(-14,0,6.2)]),(cx+104,cy+k*355+15,166),(0,0,52),name="Pawl release lever")
                g.stock(drumrow,"steel",tube(6,19),(cx+95.4,cy+k*355+4,167),name="Pawl pivot spindle")
                g.stock(drumrow,"Al",plate(39,32,4,holes=[(-8,0,6.2),(11,0,4.3)]),(cx+103.4,cy+k*355+4,158),name="Pawl support bracket")
                g.stock(drumrow,"Ti",round_screw(4,12),(cx+114.4,cy+k*355+4,158),name="Pawl mount fastener")
                for z in (-155,155):
                    g.stock("Deployment drums brakes and ratchets","Al",tube(240,3,64),(cx,cy+k*355,z),name="Drum end web")
            g.equipment("Cant motor encoder and fail-feather spring",box(180,140,120),(sx*(ROOT-302.5),cy-sy*264,0),(0,90*sx,0))
            g.equipment("Battery modules",box(210,135,105),(sx*470,sy*370,-220))
            g.equipment("Wheel motor and rotor",tube(180,85),(sx*155,sy*165,-95),(35*sy,42*sx,0))
            for z in (-355,355):
                g.rod("Grapple titanium socket","Grapple sockets and mating guides","Ti",(sx*760,sy*620,z),(sx*900,sy*620,z),80,4)
                g.equipment("Sun head",box(38,24,15),(sx*755,sy*610,z+55))
    for s in (-1,1):
        x=P["hub"]["optical_aperture_x_mm"]
        g.equipment("Crosslink transceiver with shutter",tube(140,240,128),(s*(x-120),0,P["hub"]["optical_aperture_z_mm"]),(0,90*s,0))
        g.equipment("Star tracker and baffle",tube(95,170,78),(s*460,s*590,340),(72*s,0,0))
        g.equipment("IMU and holdover clock",box(80,70,40),(s*290,240,-125))
        g.equipment("Isolated battery boost and 48 V rails",box(240,170,80),(s*280,145,162))
        g.equipment("Rack protected disconnect",box(350,250,180),(s*260,s*380,-46))
    for i in range(3):
        g.equipment("Flight and power supervision computer",box(190,130,55),(-355,3,100+70*i))
        for s in (-1,1):g.equipment("1 kV rail isolators and bus bars",box(200,160,90),((i-1)*235,s*208,-345))
    from bus_support import fit_bus
    fit_bus(g)
    return g


def cassette():
    g=Group("Replaceable photovoltaic cassette")
    cw,cl,_=dims("Blanket carrier");x,y=cl*1000,cw*1000
    populate_cassette(g,x,y)
    for i in range(8):g.stock("Fold hinge tapes","PI",box(15,y,.12),((i+.5)*x/8-x/2,0,-.14))
    for s in (-1,1):
        g.stock("Cassette strain relief and latch","Ti",plate(120,20,3,holes=[(-45,0,6.6),(45,0,6.6)]),(-x/2+75,s*(y/2-30),-2))
    g.equipment("Cassette edge jumper plug",box(45,25,12),(-x/2+60,0,-11))
    return g


def wing(side=1):
    g=Group(f"Roll-out wing {side:+d}"); sub=cassette()
    nlen=round(L/(dims("Blanket carrier")[1]*1000));nwidth=round(W/(dims("Blanket carrier")[0]*1000))
    bl,od,w=dims("Wing longitudinal tube segments")[:3];bl*=1000
    sl,sd,sw=dims("Keyed sleeve and captive pin")[:3]
    for s in (-1,1):
        for i in range(round(L/bl)):
            y=s*W/2
            drilled=tube(od,bl,od-2*w)
            for end in (-1,1):
                transverse=tube(6.6,od+2).rotate((0,0,0),(1,0,0),90)
                drilled=drilled.cut(move(transverse,(0,0,end*(bl/2-33))))
            g.stock("Wing longitudinal tube segments","CFRP",drilled,((i+.5)*bl,y,0),(0,90,0),name="Drilled composite longeron")
            # First sleeve joins a root socket; the other nine bridge interior seams.
            sleeve=tube(sd,sl,sd-2*sw).cut(move(box(1.2,14,sl+2),(0,sd/2,0)))
            for offset in (-33,33):
                bore=tube(6.6,sd+5).rotate((0,0,0),(1,0,0),90)
                sleeve=sleeve.cut(move(bore,(0,0,offset)))
                g.stock("Keyed sleeve and captive pin","Ti",tube(6,104),(i*bl+offset,y,0),(90,0,0),name="Splice through pin")
            g.stock("Keyed sleeve and captive pin","Ti",sleeve,(i*bl,y,0),(0,90,0),name="Split splice sleeve")
        socket=tube(100,65,96).cut(move(tube(6.6,110).rotate((0,0,0),(1,0,0),90),(0,0,-.5)))
        g.stock("Wing root gimbal and bearing","Al",socket,(-32.5,s*W/2,0),(0,90,0),name="Root longeron ferrule")
        # Seat the root cross-batten onto the lower portion of each ferrule.
        saddle=box(30,46,25).cut(tube(35.1,60).rotate((0,0,0),(1,0,0),90).translate((0,0,-10)))
        g.stock("Wing root gimbal and bearing","Al",saddle,(-4,s*(W/2-8),-43),name="Batten end saddle")
        g.stock("Wing root gimbal and bearing","Al",box(72,16,22),(-32,s*200,-48),name="Batten to inner race key")
        g.rod("Perimeter stay","Perimeter tension cable","steel",(0,s*(W/2-62),-28),(L,s*(W/2-62),-28),3)
        for x in (90,L-90):g.equipment("Spring takeup and load cell",box(120,70,55),(x,s*(W/2-96),-84))
    g.stock("Wing root gimbal and bearing","Al",tube(480,6,365),(-68,0,0),(0,90,0),name="Rotating bearing torque flange")
    for i in range(nlen+1):
        x=i*L/nlen;g.rod("Hollow batten","Deployable battens","CFRP",(x,-W/2,-53),(x,W/2,-53),35,.55)
        g.rod("Transverse tie","Cross ties","CFRP",(x+20,-W/2,-31),(x+20,W/2,-31),2)
        if i==nlen:continue
        x+=(L/nlen)/2
        for k in range(nwidth):
            y=(k+.5)*W/nwidth-W/2;g.add(sub,(x,y,50.1))
            for pole in (-1,1):
                # An in-plane service fold stores the same cut length on all five rows.
                # Both ends touch the jumper and edge converter. Offset harness depth by row.
                a=np.array([x-2440,y+pole*6,40.])
                b=np.array([x,side*(W/2-26)+pole*6,-57.])
                def bend(dx):
                    return np.array([(a[0]+b[0])/2+dx,(a[1]+b[1])/2,-83-k*11.])
                lo,hi=0.,5000.
                for _ in range(48):
                    u=(lo+hi)/2;mid=bend(u)
                    if np.linalg.norm(a-mid)+np.linalg.norm(mid-b)<P["thermal_install"]["cassette_one_way_mm"]:lo=u
                    else:hi=u
                for j,spot in enumerate((.9*a+.1*mid,.15*mid+.85*b)):
                    # Four reusable clamp stations/cassette. Bored split P-clamp and stud;
                    # dimensional assembly analogues, lash points on carrier subframe.
                    clamp=plate(30,14,5,holes=[(-8,0,8.2),(8,0,5.2)])
                    g.stock("Tether points guide saddles fasteners","PI",clamp,spot-np.array([8,0,2.5]),name="Tap clamp base")
                    g.stock("Tether points guide saddles fasteners","steel",tube(8,39),spot-np.array([16,0,18]),name="Cassette tie bolt")
                for j,(start,end) in enumerate([(a,mid),(mid,b)]):
                    key=f"{axis_pose(start,end)[1]:.4f}"
                    d=math.sqrt(32/math.pi)
                    g.rod("Cassette tap "+key,"Local cassette tap pair","Al",start,end,d)
                    g.rod("Tap sleeve "+key,"Trunk and tap insulation","PI",start,end,d+1.6,.8,finish="wire")
        from station import add_links
        add_links(g,x,side)
        for k in (-1,1):
            fx=x+k*P["thermal_install"]["mppt_fin_centres_along_station_mm"];fy=side*(W/2+260)
            g.equipment("Wing quadrant MPPT power stages",box(160,200,55),(fx,fy,-57.8),name="MPPT half stage",allowance=.5)
            g.stock("MPPT cold spreaders","Al",box(275,400,4),(fx,fy,-28.3),name="Split MPPT cold spreader")
            g.stock("MPPT radiating fins","Al",box(2000,500,.7),(fx,fy,-25.15))
            g.stock("MPPT laminated graphite spreader","graphite",box(2000,500,.8),(fx,fy,-25.9))
            layer(g,"MPPT fin selective finish","MPPT outer white finish",2000,500,(fx,fy,-24.8+THICK/2))
            layer(g,"MPPT fin selective finish","MPPT masked graphite white finish",2000,500,(fx,fy,-26.3-THICK/2),[(0,0,275,400)])

    for pole in (-1,1):
        d=math.sqrt(120/math.pi)
        q=[(L-2500,side*(W/2-26)+pole*6,-57),(2500,side*(W/2-26)+pole*6,-57),(-100,pole*6,-50)]
        for k,(a,b) in enumerate(zip(q,q[1:])):
            name=f"Wing HV {k} {axis_pose(a,b)[1]:.4f}"
            g.rod(name+" core","Wing HV trunk pair","Al",a,b,d)
            g.rod(name+" sleeve","Trunk and tap insulation","PI",a,b,d+1.6,.8)
    for s in (-1,1):
        for x in (320,L-320):
            g.stock("Variable reflectance trim patches","PI",box(500,500,.22),(x,s*(W/2-315),50.6),finish="foil")
    return g


def card():
    g=Group("Populated grid card");s=245
    # Four load-carrying grid windows remove 65% of the square board by area.
    a=s*math.sqrt(.65)/2
    substrate=plate(s,s,1.1,windows=[(ix*s/4,iy*s/4,a,a) for ix in (-1,1) for iy in (-1,1)])
    # Purchased packet includes laminate, SRAM, local POL and conductors.
    g.equipment("Card SRAM local POL and board",substrate,(0,0,4.55),finish="pcb")
    for x,y in [(-s/4,0),(s/4,0),(0,-s/4),(0,s/4)]:
        g.stock("Solid TIM and copper spreader","Cu",box(32,32,1),(x,y,.5))
        g.equipment("Compute package",box(20,20,3),(x,y,2.5),finish="dark")
    coat_card(g)
    return g


def tile():
    g=Group("Radiating compute tile"); c=card()
    tw,th,tt=(v*1000 for v in dims("Radiating tile faceplate")[:3])
    g.stock("Radiating tile faceplate","Al",plate(tw,th,tt,holes=[(x,y,4.4) for x in (-485,485) for y in (-418,418)]),(0,0,0),finish="radiator")
    for s in (-1,1):
        for k in range(2):
            d=(tw if k==0 else tw-1.6)
            location=(0,s*(th/2-.4),10.625) if k==0 else (s*(tw/2-.4),0,10.625)
            g.stock("Tile ribs and keyed clips","Al",box(d,.8,20),location,(0,0,k*90),name=f"Tile edge blade {k}")
    coat_tile(g)
    for ix in range(4):
        for iy in range(4):g.add(c,((ix-1.5)*248,(iy-1.5)*248,.625))
    g.stock("Leaf shielding and service ties","Al",box(1000,30,.7),(0,0,-1.0),name="Rear shielding band")
    return g


def leaf():
    import saddles
    saddles.CUTS.clear()
    g=Group("Compute and radiator leaf");t=tile();n_col,n_row=map(int,re.search(r"Each has ([0-9]+) × ([0-9]+) square tiles",SPEC).groups())
    for i in range(n_col):
        for j in range(n_row):g.add(t,(0,(i+.5)*1000,(j+.5-n_row/2)*1000),(90,0,90))
    for z in [-2940,0,2940]:
        for i in range(7):
            g.rod("Leaf composite backbone" if i else "Trimmed inboard backbone","Leaf backbone segments","CFRP",(-64,max(-120,i*2000-1000),z),(-64,(i+1)*2000-1000,z),70,1)
    for s in (-1,1):
        x=52
        for pole in (-1,1):
            x=-12.;zz=s*(1500+pole*20);d=math.sqrt(840/math.pi)
            g.rod("Leaf 48 V bus","Leaf distribution trunk conductors","Al",(x,-1000,zz),(x,13000,zz),d)
            g.rod("Leaf insulation","Hub to leaf harness insulation","PI",(x,-1000,zz),(x,13000,zz),d+2,1)
            for i in range(13):
                # Saddles terminate at panel seams for exchange. End 1 m of the bus is inside the root.
                saddles.add(g,"Trunk cradle",(x,i*1000+5,zz),(x,(i+1)*1000-5,zz),210.,1.)
                for j in range(3):
                    zc=s*((j+.5)*1000)
                    start=np.array([-4.,(i+.5)*1000+pole*14,zz]);end=np.array([-4.,(i+.5)*1000+pole*14,zc+pole*14])
                    travel=abs(end[2]-start[2]);dy=(1300-travel)/2
                    sign=1 if (i==0 or dy<470) else -1
                    bend=start+np.array([0,sign*dy,0]);bend2=end+np.array([0,sign*dy,0])
                    for a,b in [(start,bend),(bend,bend2),(bend2,end)]:
                        run=math.dist(a,b);wd=math.sqrt(16/math.pi)
                        key=f"Tile branch {run:.3f}"
                        g.rod(key+" core","Tile 48 V feeds and fuses","Cu",a,b,wd)
                        g.rod(key+" jacket","Tile 48 V feeds and fuses","PI",a,b,wd+1.6,.8)
                        # Saddle ends leave space for corner radius, taps and test probes.
                        if run>20:saddles.add(g,"Tile cradle",a+(b-a)*5/run,b-(b-a)*5/run,4.,.8)
            for yy in (540,1560):
                zh=s*(1500+pole*20)
                saddles.add(g,"Downlead cradle",(-12,yy+pole*16,zh+s*5),(-12,yy+pole*16,s*2995),105.,1.)
        g.equipment("Leaf root hinge and service actuator",box(320,190,140),(-100,-120,s*440))
        for i in range(2):
            y=540+1020*i; z=s*3550
            g.stock("Converter dry radiator fins","Al",plate(1000,1000,1.2,holes=[(k*280+u*22,-s*480,4.4) for k in (-1,1) for u in (-1,1)]),(50,y,z),(90,0,90),finish="radiator")
            g.stock("Endpoint graphite spreader","graphite",plate(1000,1000,1.8,holes=[(k*280+u*22,-s*480,4.4) for k in (-1,1) for u in (-1,1)]),(51.5,y,z),(90,0,90))
            layer(g,"Endpoint fin selective finish","Endpoint outer white face",1000,1000,(49.4-THICK/2,y,z),rot=(90,0,90))
            pads=[(u*250,v*250,180,120) for u in (-1,1) for v in (-1,1)]
            pads.append((312,-s*395,160,100))
            layer(g,"Endpoint fin selective finish","Endpoint graphite masked coat "+str(s),1000,1000,(52.4+THICK/2,y,z),pads,(90,0,90))
            # 400 × 280 footprint is in the radiator plane; conductor lugs face inboard.
            for ky in (-1,1):
                for kz in (-1,1):
                    # Four thermally distributed parallel stages share a bonded fin.
                    g.equipment("Regulated 1 kV to 48 V converter",box(48,180,120),(76.4,y+ky*250,z+kz*250),name="Distributed converter quadrant",allowance=.25)
            # Bonded PCB power strips run between the quadrant contacts and the edge bus.
            # Design-to equipment masses already include internal copper and substrate.
            g.part("Converter interconnect carrier","Regulated 1 kV to 48 V converter","equipment",plate(700,540,2,windows=[(0,0,570,410)]),(103,y,z),(90,0,90),allowance=0,finish="pcb")
            g.equipment("Data switch and optical connector",box(60,160,100),(82.4,y+312,z-s*395))
    from leaf_support import add as add_leaf_mounts
    add_leaf_mounts(g)
    saddles.finish()
    return g


def vane():
    g=Group("Reflective trim vane");v=dims("Vane reflective foil");sz=v[0]*1000;t=v[2]*.001
    g.stock("Vane reflective foil","Al",box(sz,sz,t),(0,0,0),finish="mirror")
    g.stock("Vane rear oxide emitter and optical overcoat","coating",box(sz,sz,.0061),(0,0,-.00905),finish="dark")
    for s in (-1,1):
        for k in range(2):
            p=(0,s*sz/2,-12) if not k else (s*sz/2,0,-12)
            g.stock("Vane edge rails","Al",tube(20,sz,19.4),p,(90,0,90*(1-k)),name="Sliding edge rail")
        for j in (-1,1):
            g.rod("Vane quadrant half-batten","Vane radial battens","Al",(0,0,-32),(s*sz/2,j*sz/2,-20),16,.35)
            for ang in (0,90):
                g.stock("Vane folding latches and cleats","steel",plate(50,12,5,holes=[(-18,0,4.5),(18,0,4.5)]),(s*(sz/2-8),j*(sz/2-8),-24-6*ang/90),(0,0,ang),name="Vane clamp")
    g.equipment("Vane root azimuth and elevation set",box(220,160,120),(0,0,-108))
    # The blade hub bolts onto the actual moving upper output flange and captures all four radial battens.
    for sx in (-1,1):
        for sy in (-1,1):
            g.rod("Vane output spider","Vane root azimuth and elevation set","Al",(sx*23,sy*12,-50),(sx*122,sy*122,-31),11,1)
            g.stock("Vane root azimuth and elevation set","Al",tube(20,15,16.1),(sx*122,sy*122,-31),(90,0,-45*sx*sy),name="Diagonal batten clamp")
    g.equipment("Vane tip driver and sun-angle resolver",box(70,50,20),(0,112,-100))
    return g


def pod():
    g=Group("Magnesium propulsion pod")
    row="Magnesium feedstock";bd=dims(row)[0];length=32e9/(DENSITY["Mg"]*math.pi*(bd/2)**2)
    g.stock(row,"Mg",tube(bd,length),(0,0,-455),(0,90,0),name="Solid magnesium billet",finish="billet")
    # Slotted formed can with air space between structural shell and the bore-following rails.
    r="Solid feed cartridge housing";cd,cl,bore=dims(r)[:3]
    shell=tube(cd,cl,cd-3).cut(move(box(35,30,cl+2),(0,cd/2,0)))
    g.stock(r,"Al",shell,(0,0,-455),(0,90,0),name="Slotted cartridge can")
    for s in (-1,1):g.stock(r,"Al",tube(cd,3,bore),(s*(cl/2+1.5),0,-455),(0,90,0),name="Cartridge guide ring")
    # Stock rests against a ten-millimetre end stop, with the follower against the other end.
    for side in (-1,1):
        g.stock(r,"Al",tube(204,10,178),(side*(cl/2-5),0,-455),(0,90,0),name="Billet end retainer")
    for idx,(item,m) in enumerate(g.items):
        if item.name=="Solid magnesium billet":
            pos=m.copy();pos[0,3]=-cl/2+10+length/2;g.items[idx]=(item,pos)
    fx=-cl/2+10+length
    g.stock(r,"Al",tube(200,14,160),(fx+7,0,-455),(0,90,0),name="Perforated billet follower")
    for k in range(4):
        yy=(-1 if k%2 else 1)*56;zz=(-1 if k//2 else 1)*56
        g.stock(r,"steel",tube(9,30,7.6),(fx+29,yy,-455+zz),(0,90,0),name="Follower spring guide")
    # The cartridge crosses the petal cruciform diagonally. Cardinal petals remain unobstructed.
    for idx,(d,m) in enumerate(g.items):g.items[idx]=(d,translate(xyz=(0,0,45))@m)
    mastrow="Axial telescoping pod mast"
    g.stock(mastrow,"Al",tube(94,26,77),(0,0,-640),name="Fork mast saddle")
    for sign in (-1,1):
        a=(sign*18,-sign*18,-640);b=(sign*100,-sign*100,-576);c=(sign*115,-sign*115,-235)
        g.rod("Fork spreader lower arm",mastrow,"Al",a,b,22,1)
        g.rod("Fork cheek upper",mastrow,"Al",b,c,22,1)
        g.rod("Machined cradle saddle",r,"Al",c,(sign*75,-sign*75,-190),22,2)
    g.stock("Pod radiator coating and root clamps","Al",tube(455,6,438),(0,0,-228),name="Conductive petal root hoop")
    from bus_support import hot_feed
    hot_feed(g)
    g.equipment("Mg propulsion head",tube(180,180,92),(0,0,0),finish="engine")
    for k in range(4):
        phi=k*math.pi/2
        g.stock("Dry electron emitter insert","tungsten",tube(18,42,16.5),(64*math.cos(phi),64*math.sin(phi),89),name="Hollow emitter insert")
    g.equipment("Pod balancing gimbal",tube(225,170,184),(0,0,-130))
    g.equipment("Heater shutter and feed drive",box(145,100,80),(-267,-267,-455),(0,0,45))
    g.equipment("Power processor and isolation",box(260,180,90),(215,-210,-395))
    petal=Group("Edge-on radiator petal")
    petal.stock("Pod radiator petals","Al",box(1000,2.5,500),(720,0,-300),finish="radiator")
    petal.stock("Pod solid spreader straps","graphite",box(400,3,180),(420,2.75,-300))
    for s in (-1,1):
        a,b=(120,-7.7,-300+s*135),(1220,-7.7,-300+s*135)
        petal.rod("Sintered wall wick","Sealed Ti water heat pipe and wick","Ti",a,b,11.7,.10)
        header=box(95,16,26).cut(tube(12.8,98).rotate((0,0,0),(0,1,0),90))
        petal.stock("Pod radiator coating and root clamps","Al",header,(235,-7.7,-300+s*135),name="Conductive pipe saddle header")
        petal.rod("Petal sealed heat pipe","Sealed Ti water heat pipe and wick","Ti",a,b,12.7,.5)
        # Uniform working inventory equivalent to 20 mL liquid across sealed length.
        petal.rod("Water inventory","Water charge in heat pipes","water",a,b,math.sqrt(4*20000/(math.pi*1100)))
        petal.stock("Pod radiator coating and root clamps","coating",box(1000,.03,500),(720,s*1.265,-300),finish="radiator")
        petal.stock("Pod radiator coating and root clamps","Al",box(50,3,180),(245,s*5,-300),name="Petal clamping shoe")
    for k in range(4):g.add(petal,xyz=(0,0,k*90))
    return g


def spacecraft():
    g=Group("Industrial generator with attached compute host");g.add(hub())
    w={i:wing(i) for i in (-1,1)};leaf_group=leaf();v=vane();p=pod()
    for s in (-1,1):
        g.add(leaf_group,(0,s*1000,0),(0 if s>0 else 180,0,0))
        for t in (-1,1):
            # Sign relative to physical +X axis so both z slopes are mirrored in y.
            g.add(w[s*t],(s*ROOT,t*YC,0),(s*t*CANT,0,0 if s>0 else 180))
            d=math.sqrt(120/math.pi)
            # Route along the stationary yoke, allowing the short section at the bearing to flex.
            for pole in (-1,1):
                a=(s*(ROOT-100),t*YC+pole*6,-50);b=(s*700,t*1160+pole*6,-160);c=(s*430,t*510+pole*6,-290)
                for k,(start,end) in enumerate([(a,b),(b,c)]):
                    key=f"Yoke feeder {k} {axis_pose(start,end)[1]:.4f}"
                    g.rod(key+" core","Wing HV trunk pair","Al",start,end,d)
                    g.rod(key+" sleeve","Trunk and tap insulation","PI",start,end,d+1.6,.8)
            for i,off in enumerate(VANE_Y):
                loc=(s*VANE_X,t*off,0);g.add(v,loc,(t*(45 if i else -45),0,0))
                tiproot=translate((s*ROOT,t*YC,0),(s*t*CANT,0,0 if s>0 else 180))
                seat=tiproot@np.array([L,s*t*(W/2 if not i else 0),0 if not i else -53,1.])
                a=tuple(seat[:3])
                vm=translate(loc,(t*(45 if i else -45),0,0))
                b=tuple((vm@np.array([0,0,-164.,1.]))[:3])
                axis=np.subtract(b,a);length=np.linalg.norm(axis);u=axis/length
                stock_length,n=(2500.,3) if i==0 else (2000.,2)
                for seg,start in enumerate(np.linspace(0,length-stock_length,n)):
                    sa=np.array(a)+u*start;sb=sa+u*stock_length;od=44.-1.8*seg
                    g.rod(f"Nested vane outrigger {i}-{seg}","Vane outrigger and telescoping sleeve","Al",sa,sb,od,.65)
                    if seg<n-1:
                        ca=sb-55*u
                        g.rod(f"Keyed outrigger collar {seg}","Vane outrigger and telescoping sleeve","Al",ca,sb,od+8,4)
                # Tube collar bonds to the canted outer longeron or the centre of the actual tip batten.
                tube_d=100 if not i else 35
                ring=tube(tube_d+5,32,tube_d+.15)
                orient=translate(xyz=(0,90,0) if not i else (90,0,0))
                base=translate((L,s*t*(W/2 if not i else 0),0 if not i else -53))
                g.part("Vane canted tip clamp "+str(i),"Vane outrigger and telescoping sleeve","Al",ring,matrix=tiproot@base@orient)
                for station in (np.array(a),np.array(b)):
                    mount=plate(90,50,9,holes=[(-30,0,8.5),(30,0,8.5)])
                    g.stock("Vane outrigger and telescoping sleeve","Al",mount,station,name="Outrigger end fitting")
                # Sensor wire and data cable are routed along the wing and outrigger.
                x1=s*(ROOT+100); y1=t*(YC+100)
                for j,(a,b) in enumerate([((x1,y1,-132),(s*TIP,y1,-132)),((s*TIP,y1,-132),(s*VANE_X,t*off,-110))]):
                    g.rod(f"Vane loom {i}-{j}","Vane feed and telemetry loom","PI",a,b,3.1)
        g.add(p,(0,0,s*5000),(0 if s>0 else 180,0,0))
        for i,(a,b) in enumerate([((0,0,s*350),(0,0,s*2500)),((0,0,s*2350),(0,0,s*4360))]):
            g.rod(f"Nested pod mast {i}","Axial telescoping pod mast","Al",a,b,80-i*3.2,1.1)
        g.rod("Pod HV pair conductors","Propulsion HV feeder pair","Al",(52,-4,s*100),(52,-4,s*4750),math.sqrt(16/math.pi))
        g.rod("Pod harness jacket","Propulsion isolation jacket and shield","PI",(52,-4,s*100),(52,-4,s*4750),5,.8)
    from routes import add_routing
    add_routing(g)
    # Local harness is a purchased, mass-allocated insulated loom. Two clips per turn.
    for i in range(8):
        g.equipment("Local harness telemetry and heater straps",tube(6,1300),((i-3.5)*30,0,385),(90,0,0),finish="wire")
    return g
