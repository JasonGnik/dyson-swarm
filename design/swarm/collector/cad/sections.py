"""Display sections, cargo rack geometry and handling proxies. All unexplained offsets
are ILLUSTRATIVE concept detail, not sized by calcs."""
from article import *

def pv_section():
    g=Group('Two-cell hinged sample')
    # Split two adjacent sheet facets at the middle crease.
    gauges=physical_layers('Si')
    for i,(key,mat) in enumerate([('emitter','ceramic'),('carrier','kapton'),('bond','bond'),('active','pv'),('glass','glass')]):
        z=i*.015
        for s in (-1,1):
            width={'active':CELL,'glass':dims('Segmented cover slips')[0]/1000,'bond':CELL}.get(key,PITCH-.0005)
            x=s*PITCH/2
            g.box(key.title(),mat,(x,0,z),(width,width,gauges[key]*15))
            if key=='active':
                for j in range(22):
                    g.box('Illustrative front electrode','silver',(x,(j-10.5)*CELL/23,z+.00049),(CELL-.002,.00019,.00006),False)
                for sign in (-1,1):
                    g.box('Collector busbar','silver',(x+sign*.016,0,z+.00055),(.0007,CELL,.00008),False)
    for s in [-1,1]:
        p=[(-.060,s*.016,.029),(-.010,s*.016,.029),(-.004,s*.016,.026),(0,s*.016,.024),(.004,s*.016,.026),(.010,s*.016,.029),(.060,s*.016,.029)]
        for a,b in zip(p,p[1:]):
            g.rod('Bridged trace','copper',a,b,.0008)
    g.box('Bypass package','black',(0,-.021,.022),(.004,.004,.001))
    g.box('PI fold tape','trim',(0,0,.017),(.015,PITCH,.00012))
    return g

def board(g,x,y,z,size):
    # Machined-through grid, with four copper heat paths per board.
    q=size; w=q*.069
    for i in range(3):
        v=(i-1)*(q-w)/2
        g.box('Open board longitudinal web','pcb',(x+v,y,z),(w,q,.0011))
        g.box('Open board transverse web','pcb',(x,y+v,z),(q,w,.0011))
    for xx in [-1,1]:
        for yy in [-1,1]:
            a,b=x+xx*q/4,y+yy*q/4
            g.box('Copper pad and TIM','copper',(a,b,z-.003),metres('Solid TIM and copper spreader'))
            g.box('Die package','black',(a,b,z+.001),metres('Compute package'))
            g.box('Die lid','ti',(a,b,z+.00265),(.015,.015,.0003),False)
            for k in [-1,1]:
                g.box('Board trace','trim',(a+k*q*.06,b,z+.0008),(q*.018,q*.40,.0001),False)

def thermal():
    g=Group('Dry radiator exploded coupon')
    g.box('Tile spreader','al',(0,0,0),first('Radiating tile faceplate'))
    g.box('Dielectric emissive coat','ceramic',(0,0,.003),(.996,.996,.000025))
    frame(g,0,0,-.012,1,1,.017)
    for i in range(4):
        for j in range(4):
            if i==3 and j==0: continue
            board(g,(i-1.5)*.248,(j-1.5)*.248,.044,BOARD_SIDE)
    # One card lifted along the normal to expose the pad stack.
    board(g,.372,-.372,.19,BOARD_SIDE)
    st=stage()
    # Separate MPPT and endpoint thermal paths in an inset, drawn in the plate key.
    for s in [-1,1]:
        g.box('Fused branch','copper',(s*.49,0,.028),(.014,.98,.010))
    return g

def wireless():
    g=Group('Metrology optical service link')
    # Source and receiver face each other along X across the published service gap.
    case=first('Source extrusion and conductively bonded flange')
    g.box('Source base','al',(-.009,0,0),(case[2]/1000,case[0]/1000,case[1]/1000))
    for i in range(8):
        g.box('Cooling rib','ti',(-.023,(i-3.5)*.012,0),(.019,.004,.094))
    g.box('Low voltage driver','pcb',(-.006,0,0),(.012,.06,.06))
    for sy in (-1,1):
        for sz in (-1,1):
            g.box('Red LED','mark',(-.001,sy*.014,sz*.014),(.003,.004,.004))
    g.box('Opal diffuser','glass',(0,0,0),(metres('Flat opal diffuser and retaining clip')[2],WIRE['aperture_m'],WIRE['aperture_m']))
    gap=WIRE['scenarios'][1]['gap_m'];x=gap
    g.box('Receiver perforated carrier','al',(x+.002,0,0),(.001,.4,.2))
    for i in range(4):
        for j in range(2):
            g.box('Si receiver','port',(x,(i-1.5)*.1,(j-.5)*.1),tuple(reversed(metres('Shaded receiver Si segments'))))
    for sy in [-1,1]:
        g.box('Shroud side','black',(x-.03,sy*.20,0),(.06,.0003,.20))
    g.box('Shroud roof','black',(x-.03,0,.100),(.06,.40,.0003))
    for sy in [-1,1]:
        hardware(g,'Pallet instrument',(x+.012,sy*.035,0),(.01,.045,.035),'pcb',3)
        for sz in [-1,1]:
            g.box('Pallet guide clip','kapton',(x+.006,sy*.19,sz*.08),(.008,.018,.04))
    return g

def rack(label):
    g=Group('Transport rack '+label)
    l,b,h=RACK; a=dims('Rack longeron')[1]/1000
    tie=dims('Rack transverse tie')[1]/1000
    g.box('Honeycomb base','al',(0,0,.0225),(l,b,.045))
    for sy in (-1,1):
        for z in [a/2,h-a/2]:
            g.box('Longeron','al',(0,sy*(b-a)/2,z),(l,a,a))
        for x in [-l/2+tie/2,0,l/2-tie/2]:
            g.box('U-frame upright','ti',(x,sy*(b-tie)/2,h/2),(tie,tie,h))
        for x in [-l/2+.12,-l/2+.26,l/2-.26,l/2-.12]:
            g.box('Base clevis','trim',(x,sy*(b-.10)/2,.081),(.12,.08,.05))
            g.rod('Double shear pin','ti',(x,sy*.77,.095),(x,sy*.84,.095),.010)
    for x in [-l/2+tie/2,0,l/2-tie/2]:
        g.box('Transverse tie','al',(x,0,h-tie/2),(tie,b,tie))
    g.box('Load introduction tie','ti',(.48,0,.088),(tie,b,tie))
    if label=='G':
        # Hub and its internal harness stay with G. Wing-root extensions are broken down.
        hub=Group('Stowed bus');populate(hub,False,industrial=True)
        for z in [-HUB[2]/2,HUB[2]/2]:
            frame(hub,0,0,z,*HUB[:2],.045)
            hub.box('Transport shield','mli',(0,0,z),(HUB[0]-.10,HUB[1]-.10,.001))
        g.add(hub,(0,0,.52))
        # Illustrative split packs for R3. Positive and negative pod flight kits ship
        # on opposite rack ends. Packaging mass remains the common R2 estimate.
        for sign in [-1,1]:
            cd,cl=metres('Solid feed cartridge housing',2)
            g.rod('Sealed Mg stock cartridge','ti',(sign*1.30,-cl/2,.36),(sign*1.30,cl/2,.36),cd/2)
            for j in range(4):
                g.box('Folded vane and petal pack','silver',(sign*1.17,.06,.56+j*.056),(.68,1.02,.036))
            g.rod('Nested axial mast','al',(sign*.92,-.65,.20),(sign*.92,.65,.20),MAST[1]/2000)
            hardware(g,'Protected pod head',(sign*1.44,.49,.25),(.20,.20,.22),'carbon',3)
        for i in range(PART['Wing longitudinal tube segments']['count']):
            y=(i%14-6.5)*.105
            z=1.06+(i//14)*.105
            g.rod('Stowed boom segment','carbon',(-1.25,y,z),(1.25,y,z),.05,.0492)
        for j in range(24):
            y=-.68+(j%4)*.048;z=.22+(j//4)*.061
            g.rod('Nested batten halves','ti',(-1.5625,y,z),(1.5625,y,z),.0175)
    else:
        tray=first('Face-supported folded cassette tray')
        for bank in range(2):
            x=-1.66+(bank+.5)*tray[0]
            for j in range(25):
                z=.07+(j+.5)*tray[2]
                g.box('Protected folded PV tray','kapton',(x,.0,z),(tray[0],tray[1],tray[2]*.83))
                g.box('Tray skin','al',(x,0,z+tray[2]*.41),(tray[0],tray[1],.001),False)
            for dx in [-.29,.29]:
                for dy in [-.29,.29]:
                    g.rod('Positive tray post','ti',(x+dx,dy,.058),(x+dx,dy,1.48),.011)
        for bank in range(2):
            x=-.34+(bank+.5)*1.00
            for j in range(39):
                z=.08+j*.032
                g.box('Nested compute tile','ceramic',(x,0,z),(.999,.999,.002))
                g.box('Faceplate edge spacer','carbon',(x,-.48,z+.009),(.991,.021,.014),False)
        for x in (-1.65,-.36,1.65):
            g.box('Axial end stop','trim',(x,0,.14),(.025,1.12,.13))
        for y in (-.57,.57):
            g.rod('Axial restraint tie','trim',(-1.68,y,.25),(1.68,y,.25),.013)
    return g

def reference():
    g=Group('1.75 m scale figure')
    g.sph('Reference helmet','suit',(0,0,PERSON-.13),.13)
    g.sph('Visor','trim',(0,-.074,PERSON-.124),.098)
    g.box('Reference torso','suit',(0,0,1.15),(.34,.20,.50))
    for s in [-1,1]:
        route(g,'Reference arm','suit',[(s*.17,0,1.34),(s*.24,-.018,1.12),(s*.29,-.08,.99)],.063)
        route(g,'Reference leg','suit',[(s*.09,0,.92),(s*.11,-.015,.49),(s*.13,0,.105)],.086)
        g.box('Boot','black',(s*.13,-.035,.055),(.17,.25,.11))
    return g

def bonded_pair():
    """Two-cell true-gauge coupon. A simplified flat flex link crosses the centre seam."""
    g=Group('Bonded industrial Si coupon')
    levels=physical_layers('Si');z=0.
    for key,mat in [('emitter','ceramic'),('carrier','kapton'),('bond','bond'),('active','pv'),('glass','glass')]:
        h=levels[key]
        width={'active':CELL,'glass':metres('Segmented cover slips')[0],'bond':CELL}.get(key,PITCH-.0005)
        for s in [-1,1]:
            g.box(key.title(),mat,(s*PITCH/2,0,z+h/2),(width,width,h))
        z+=h
    tape=first('Fold hinge tapes')
    g.box('PI fold tape','kapton',(0,0,-tape[2]/2000),(tape[0],PITCH,tape[2]/1000))
    trace=metres('Serpentine traces')
    for s in [-1,1]:
        g.box('Local bridge segment','copper',(0,s*CELL/4,-.00015),(.014,trace[1],trace[2]))
    bypass=metres('Bypass dies with bonds')
    g.box('Two-cell bypass die','black',(0,-.020,-.00012-bypass[2]/2),bypass)
    return g

def installed_tile():
    """One customer tile with all cards and package stacks in contact at nominal gauge."""
    g=Group('Flight tile representative repeat');tile=first('Radiating tile faceplate')
    half=tile[2]/2
    g.box('Tile faceplate','al',(0,0,0),tile)
    coating=dims('Emitter finish and dielectric')[1]*1e-6
    for s in [-1,1]:
        g.box('Emitter finish','ceramic',(0,0,s*(half+coating/2)),(tile[0],tile[1],coating))
    pad=metres('Solid TIM and copper spreader');die=metres('Compute package')
    z0=half+coating
    for i in range(4):
        for j in range(4):
            x,y=(i-1.5)*TILE_SIDE/4,(j-1.5)*TILE_SIDE/4
            sub=Group('Service card');board(sub,0,0,0,BOARD_SIDE)
            for s in sub.shapes:
                if s.name=='Copper pad and TIM':s.matrix[2,3]=z0+pad[2]/2
                elif s.name=='Die package':s.matrix[2,3]=z0+pad[2]+die[2]/2
                elif s.name=='Die lid':s.matrix[2,3]=z0+pad[2]+die[2]+.00015
                else:s.matrix[2,3]+=z0+pad[2]
            g.add(sub,(x,y,0))
    frame(g,0,0,-.01,TILE_SIDE,TILE_SIDE,.016)
    return g
