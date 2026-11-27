"""CAD2 Moon R3 review. ENU metres. Small fittings and work poses are assumptions."""
from dataclasses import replace
from math import cos, sin, pi
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[2] / 'swarm/moon'
sys.path.insert(0, str(OWNER / 'cad'))
from geometry import Asset
from detail import railbase
from reference import catalog
from layout import campus, grid
from source import ROWS, CENTERS, WELL, PLATE, GAP, ZPLATE, PHASE, PILOT, IND, numbers, stated

PLATE_T = .003  # inherited illustrative thickness, readback from R3 CAD
LEAD_W = .023
FLOOR = .172
RACK_X_PITCH, RACK_Y_PITCH = 3.65, 7.25
PACK_X_PITCH, PACK_Y_PITCH = 2.30, 3.14
LANDER_X = -15.
CLASS_DIAMETER = 9.  # family diameter comparator, SpaceX Starship Users Guide v1 p.2
LIFT_X = LANDER_X + CLASS_DIAMETER / 2 + 1.20
EAST, NORTH = CENTERS['pad']

def lid_slab(a, width, depth, z, t, holes, name, mat):
    """Tile the solid sheet around rectangular penetrations, without overlapping solids."""
    edges = sorted({-width/2, width/2, *(x+sign*w/2 for x,y,w,d in holes for sign in (-1,1))})
    for x1,x2 in zip(edges,edges[1:]):
        x=(x1+x2)/2
        gaps=sorted((y-d/2,y+d/2) for cx,y,w,d in holes if abs(cx-x)<w/2)
        y1=-depth/2
        for low,high in gaps+[(depth/2,depth/2)]:
            if low>y1:
                a.box((x,(y1+low)/2,z),(x2-x1,low-y1,t),name,mat)
            y1=high

def melt_cell():
    w,d,h=numbers(ROWS[4]['size_m'])
    cw,cd,depth=WELL
    ew,eh=PLATE
    a=Asset('Cartridge')
    railbase(a,w,d,.050)
    for x in (-1,1):
        for y in (-1,1):
            a.box((x*(w/2-.014),y*(d/2-.016),.304),(.028,.032,.508),'Jacket support post','iron')
    # Removable service face. Each nested wall has a real passage to the tap.
    hole_side=.018
    tap_z=FLOOR+.021
    tap_x=-.066
    for label,iw,id_,wall,base,top,mat in [
        ('hot face',cw,cd,.022,FLOOR,FLOOR+depth+.034,'oxide'),
        ('heater insulation',cw+.056,cd+.056,.035,FLOOR-.027,FLOOR+depth+.048,'ceramic'),
        ('cold jacket',w-.10,d-.108,.012,FLOOR-.06,.494,'alloy')]:
        for side in (-1,1):
            a.layer='near' if side<0 else 'fixed'
            yc=side*(id_+wall)/2
            span=iw+2*wall
            if side==1:
                a.box((0,yc,(base+top)/2),(span,wall,top-base),label+' rear',mat)
            else:
                for lo,hi in [(base,tap_z-hole_side/2),(tap_z+hole_side/2,top)]:
                    a.box((0,yc,(lo+hi)/2),(span,wall,hi-lo),label+' port jamb',mat)
                for lo,hi in [(-span/2,tap_x-hole_side/2),(tap_x+hole_side/2,span/2)]:
                    a.box(((lo+hi)/2,yc,tap_z),(hi-lo,wall,hole_side),label+' tap cheek',mat)
            a.layer='fixed'
            a.box((side*(iw+wall)/2,0,(top+base)/2),(wall,id_,top-base),label+' end',mat)
    a.box((0,0,FLOOR-.014),(cw+.044,cd+.044,.028),'Refractory hearth','oxide')
    a.tube((0,0,FLOOR-.041),.410,.026,'Removable liner carrier','iron',inner=.340)
    a.box((0,0,FLOOR-.061),(w-.074,d-.092,.014),'Cold support tray','alloy')
    for k in range(5):
        a.box((0,.116,FLOOR+.025+k*.046),(cw+.046,.008,.018),'Protected heater strip','copper')
    for sign in (-1,1):
        a.path([(sign*.241,-.176,.128),(sign*.241,.175,.128),(sign*.241,.175,.496)],
               .016,'Cold-side manifold','teal')
    # Floating supply and return. The hood has two isolated penetrations and one gas port.
    leads=[]
    for sign,mat in [(-1,'iron'),(1,'copper')]:
        x=sign*.073
        y=sign*(GAP+PLATE_T)/2
        leads.append((x,y,.043,.021))
        a.layer='electrodes'
        a.box((0,y,FLOOR+sum(ZPLATE)/2),(ew,PLATE_T,eh),'Wetted electrode',mat)
        low=FLOOR+ZPLATE[1]
        a.box((x,y,(low+.633)/2),(LEAD_W,PLATE_T,.633-low),'Isolated lead',mat)
        a.box((x,y,.637),(LEAD_W+.006,.025,.008),'Dry terminal lug',mat)
    a.layer='hood'
    outlet_y=.074
    lid_slab(a,w-.056,d-.060,.517,.026,leads+[(0,outlet_y,.048,.048)],'Removable hood','iron')
    for x,y,ww,dd in leads:
        # Split insulating gland fits around the flat conductor.
        ins=Asset('gland')
        lid_slab(ins,ww,dd,0,.048,[(0,0,LEAD_W,PLATE_T)],'Ceramic feedthrough','ceramic')
        a.items.extend(replace(i,pos=(x+i.pos[0],y+i.pos[1],.517),layer='hood') for i in ins.items)
    # The square gas opening is inside the circular takeoff skirt.
    a.tube((0,outlet_y,.551),.084,.042,'Oxygen pickup collar','alloy',inner=.047)
    a.tube((0,outlet_y,.596),.055,.048,'Oxygen outlet','teal',inner=.043)
    for x in (-.215,.215):
        for y in (-.195,.195):
            a.tube((x,y,.538),.020,.016,'Captive hood bolt','foil')
    a.layer='near'
    a.tube((tap_x,-(.09+.253)/2,tap_z),.018,.163,'Frozen-plug passage','oxide',inner=.010,rot=(90,0,0))
    a.tube((tap_x,-.240,tap_z),.035,.025,'Tap heater collar','copper',inner=.018,rot=(90,0,0))
    a.box((tap_x,-.252,.131),(.095,.042,.078),'Sealed assay cassette','iron')
    a.box((tap_x,-.268,.157),(.073,.014,.042),'Withdrawal receiver','foil')
    a.layer='fixed'
    for sign in (-1,1):
        a.bar((sign*.202,-.171,.052),(sign*.175,-.142,FLOOR-.069),.025,'Tray brace','alloy')
    return a

def tracker_wing():
    w,h,t,centre=numbers(ROWS[25]['size_m'])
    a=Asset('Tracker wing')
    y=-.30
    a.box((0,y,centre),(w,.013,h),'Active laminate','cell')
    for i in range(1,10):
        a.box(((i/10-.5)*w,y-.007,centre),(.012,.0015,h-.045),'Column interconnect','ice')
    for i in range(1,6):
        a.box((0,y-.007,centre+(i/6-.5)*h),(w-.045,.0015,.010),'Row interconnect','ice')
    for side in (-1,1):
        a.box((0,y+.059,centre+side*(h/2-.026)),(w,.13-.013,.052),'Back batten','alloy')
        a.box((side*(w/2-.021),y+.038,centre),(.042,.075,h-.104),'Edge closeout','alloy')
        a.bar((side*w*.46,y+.063,centre-h*.45),(0,y+.063,centre),.035,'Torque brace','iron')
    a.box((0,-.067,centre),(.44,.24,.34),'Azimuth drive case','iron')
    a.tube((0,-.18,centre),.23,.50,'Elevation shaft','alloy',rot=(0,90,0))
    for side in (-1,1):
        a.box((side*.205,-.19,centre),(.052,.20,.27),'Trunnion clevis','teal')
    return a

def pad_beacon():
    w,d,h=numbers(ROWS[37]['size_m'])
    a=Asset('Pad beacon')
    a.box((0,0,.14),(w,d,.28),'Edge restraint','basalt')
    a.box((-.86,0,.43),(.60,.48,.30),'Sealed instrument cabinet','white')
    a.tube((.76,0,.80),.075,1.04,'Beacon stalk','alloy')
    a.tube((.76,0,h-.10),.21,.2,'Optical beacon','foil')
    a.box((.76,-.08,1.18),(.28,.22,.14),'Dust camera housing','iron')
    a.tube((.76,-.206,1.18),.10,.055,'Camera bezel','cell',rot=(90,0,0))
    for x in (-1.65,1.65):
        a.tube((x,0,.291),.085,.022,'Curb dowel','alloy')
    return a

def interface_proxy():
    """Only the lower barrel and transfer apparatus, illustration of an offload pose."""
    a=Asset('Visiting vehicle interface')
    r=CLASS_DIAMETER/2
    a.tube((0,0,7.9),2*r,10.0,'Lower barrel section only','white',inner=2*r-.09)
    for z in (3.0,5.5,8.,10.5,12.85):
        a.tube((0,0,z),2*r+.022,.065,'Shell seam','alloy',inner=2*r)
    for i in range(4):
        t=(i+.5)*pi/2
        foot=(7*cos(t),7*sin(t),.12)
        a.tube(foot,1.35,.24,'Illustrative foot bearing area','iron')
        for delta in (-.20,.20):
            a.bar((r*cos(t+delta),r*sin(t+delta),5.4),foot,.15,'Illustrative leg link','alloy')
        a.bar((r*cos(t),r*sin(t),3.0),foot,.24,'Illustrative landing strut','iron')
    lift=LIFT_X-LANDER_X
    for y in (-1.,1.):
        a.box((r+.20,y,6.45),(.12,.11,12.7),'Lift guide, sectioned at top','alloy')
        for z in (3.5,6.6,9.6,12.1):
            a.bar((r-.14,y,z),(r+.26,y,z),.075,'Guide bracket','iron')
    a.box((lift,0,.22),(2.3,2.55,.14),'Lift basket deck','iron')
    for y in (-1.24,1.24):
        for x in (lift-.98,lift,lift+.98):
            a.bar((x,y,.29),(x,y,1.35),.055,'Guard stanchion','alloy')
        for z in (.80,1.36):
            a.bar((lift-1.08,y,z),(lift+1.08,y,z),.047,'Basket rail','foil')
    # Surface is 60 mm below the hardstand. Ramp upper face meets the deck
    # at its hinge and the hardstand at its toe. Its inclined solid stays
    # clear of the tile by ending at a tapered tip.
    import numpy as np
    # A pitched plate meets the ground tangent at its lower forward corner.
    run,rise=.72,.23
    angle=np.degrees(np.arctan2(rise,run))
    length=np.hypot(run,rise)
    a.box((lift+1.15+run/2,0,.06+rise/2+.018),
          (length,2.40,.035),'Transfer threshold','alloy',rot=(0,angle,0))
    return a

def reference_layout():
    names,assets,_=catalog()
    assets['Cartridge']=melt_cell()
    assets['Tracker wing']=tracker_wing()
    assets['Pad beacon']=pad_beacon()
    tile=Asset('Apron tile')
    tile.put('bevel',numbers(ROWS[36]['size_m']),(0,0,.030),'Chamfered wearing tile','basalt')
    assets['Apron tile']=tile
    assets['Retort']=carbon_retort()
    assets['Gas recycle']=gas_skid()
    assets['Packing bench']=packing_bench()
    # The stock skid template puts 20 mm of each bearing shoe beyond
    # the allocated envelope. Keep the rail/anchor axes; shorten the toes.
    for article in assets.values():
        if not hasattr(article,'fit_size'):
            article.items=[replace(i,key=('box',.24,.16,i.key[-1])) if i.name=='Bearing shoe'
                           else i for i in article.items]
    # The rack fronts now face their service corridors. Rotate every subpart about Z.
    assets['Battery'].items=[replace(i,pos=(-i.pos[1],i.pos[0],i.pos[2]),
                                    rot=(i.rot[0],i.rot[1],i.rot[2]+90)) for i in assets['Battery'].items]
    loc={}
    for n,p in campus(names):
        loc.setdefault(n,[]).append(p)
    cx,cy=CENTERS['mre']
    groups=[(cx+s*16+(j-3)*RACK_X_PITCH,cy+(r-.5)*RACK_Y_PITCH) for s in (-1,1)
            for r in range(2) for j in range(7)]
    loc['Cartridge']=[(x+(j-.5)*.85,y+(k-1.5)*.83,0.) for x,y in groups for k in range(4) for j in range(2)]
    loc['Rectifier']=[(x,y+2.12,0.) for x,y in groups]
    loc['Battery']=grid(ROWS[28]['per_campus'],*CENTERS['power'],13,PACK_X_PITCH,PACK_Y_PITCH)
    # Move one campus gantry and a service rover to the hardstand for the offload pose.
    loc['Gantry'][-1]=(EAST+2,NORTH,0.)
    loc['Service rover'][-1]=(EAST+1,NORTH-6.4,0.)
    # Stagger the two rows of each solar subfield. With a near-horizontal
    # cross-row Sun the gaps in the first row expose the second row.
    old=loc['Tracker wing']
    field=[]
    feeders=[]
    for i in range(0,len(old),20):
        group=old[i:i+20]
        x=sum(p[0] for p in group)/20
        y=sum(p[1] for p in group)/20
        # Return camera-proxy sectors to the perimeter before expanding the row spacing.
        if y==-136:
            y=-510
        feeders.append((x,y+16,0.))
        for side in (-1,1):
            for row in (-1,1):
                for col in range(5):
                    field.append((x+side*33+(col-2)*10.2+row*2.55,y+row*45.0,0.))
    loc['Tracker wing']=loc['Tracker mast']=field
    loc['Feeder station']=feeders
    # The inherited 100-row paving strip extended into the cold radiator field.
    # Use four yards of 300 pavers at grade, inside the freight precinct.
    loc['Bay paver']=[(x+(c-7)*.6,y+(r-9.5)*.4,-.065)
                      for x,y in [(74.5,-40.5),(85.5,-40.5),(74.5,-31.5),(85.5,-31.5)]
                      for r in range(20) for c in range(15)]
    loc['Pad beacon']=[(x,y,-.06) for x,y,z in loc['Pad beacon']]
    # Keep end boxes and converters outside the pack access lanes.
    loc['Converter']=grid(4,86,42,4,3.6,1.)
    return assets,loc

def site_index(loc):
    """Survey planning geometry for ten sites. Plot industrial plant and pilot on separate datums."""
    assets={}
    places={}
    def add(name,asset,xyz):
        assets[name]=asset
        places[name]=xyz
    def slab(name,w,d,h,mat):
        a=Asset(name)
        a.box((0,0,h/2),(w,d,h),name,mat)
        return a
    # Make a sector master from actual mast locations, using simple skins at district scale.
    positions=loc['Tracker wing']
    centers=[(sum(p[0] for p in positions[i:i+20])/20,
              sum(p[1] for p in positions[i:i+20])/20) for i in range(0,len(positions),20)]
    s=Asset('Twenty-wing solar sector')
    x0,y0=centers[0]
    w,h,t,z=numbers(ROWS[25]['size_m'])
    for x,y,_ in positions[:20]:
        x-=x0;y-=y0
        s.box((x,y,z/2),(.4,.4,z),'Tracker mast envelope','iron')
        s.box((x,y-.30,z),(w,t,h),'Vertical wing envelope','cell')
    s.box((0,16,1),(2.4,1.2,2),'Feeder cabinet','teal')
    for i,(cx,cy) in enumerate(centers):
        assert all(abs(x-cx-(positions[k][0]-x0))<1e-7 and abs(y-cy-(positions[k][1]-y0))<1e-7
                   for k,(x,y,_) in enumerate(positions[20*i:20*i+20]))
    add(s.name,s,[(x,y,0) for x,y in centers])
    c=CENTERS
    for name,xy,size,mat in [
        ('Ore reception',c['ore'],(34,22,.20),'oxide'),
        ('Direct electrolysis west',(c['mre'][0]-16,c['mre'][1]),(28,16,.20),'oxide'),
        ('Direct electrolysis east',(c['mre'][0]+16,c['mre'][1]),(28,16,.20),'oxide'),
        ('Carbothermal and FFC',c['retort'],(30,18,.20),'oxide'),
        ('Al refining',c['al'],(26,18,.20),'oxide'),('Silicon',c['si'],(38,23,.20),'ice'),
        ('Glass and tooling',c['glass'],(40,24,.20),'ice'),('Batteries',c['power'],(32,25,.20),'teal'),
        ('Oxygen buffer',c['gas'],(15,14,.20),'teal'),('Freight yard',c['freight'],(32,18,.2),'foil'),
        ('Warm radiator court',c['heat'][:2],(78,58,.20),'alloy'),
        ('Cold radiator court',c['heat'][2:],(70,49,.20),'alloy'),
        ('Offload hardstand',c['pad'],(16,20,.06),'ceramic')]:
        add(name,slab(name,*size,mat),[(*xy,-size[-1])])
    cw,ch=stated(r'([\d.]+) × ([\d.]+) km sector envelope')
    n=PHASE['phase_3']['reference_design']['campuses']
    shifts=[((i%5)*cw*1000,(i//5)*ch*1000) for i in range(n)]
    return assets,{k:[(x+sx,y+sy,z) for sx,sy in shifts for x,y,z in points]
                   for k,points in places.items()}

def service_sets(loc):
    def relative(names,axis):
        return {k:[(x-axis[0],y-axis[1],z) for x,y,z in loc[k]] for k in names}
    field={k:[(x-loc['Feeder station'][0][0],y-loc['Feeder station'][0][1]+16,z)
              for x,y,z in loc[k][:n]] for k,n in [('Tracker wing',20),('Tracker mast',20),('Feeder station',1)]}
    landing=relative(['Apron tile','Pad beacon'],CENTERS['pad'])
    landing['Pad beacon']=[(x,y,-.06) for x,y,z in landing['Pad beacon']]
    landing.update({'Visiting vehicle interface':[(LANDER_X,0.,-.06)],'Gantry':[(2,0,0)],
                    'Service rover':[(1,-6.4,0)],'Native work circle':[(0,0,-.16)]})
    return {'district':None,'campus':loc,
            'cartridge':{'Cartridge':[(0,0,0)]},
            'carbon_train':{'Retort':[(0,0,0)],'Gas recycle':[(3.75,0,0)],'Gas transfer spool':[(0,0,0)]},
            'pv_sector':field,'landing':landing,
            'freight_yard':relative(['Packing bench','Stillage'],CENTERS['freight'])}

def external_assets():
    a=Asset('Native work circle')
    a.tube((0,0,.05),60,.10,'Plot surface of graded area','basalt')
    return {a.name:a,'Visiting vehicle interface':interface_proxy(),'Gas transfer spool':service_spool()}

def carbon_retort():
    """Sectionable sealed reaction chamber. No pressure or temperature rating is claimed."""
    from reference import frame
    w,d,h=numbers(ROWS[7]['size_m'])
    bore,depth=stated(r'Ø([\d.]+) m × ([\d.]+) m working hearth')
    a=frame('Retort',(w,d,h))
    z=.55
    a.tube((0,0,z-.04),.65,.08,'Insulated hearth floor','oxide')
    for k in range(2):
        a.layer=('fixed','near')[k]
        rot=(0,0,180*k)
        for inside,outside,mat,label in [(bore,.49,'oxide','Charge cup'),(.49,.63,'ceramic','Hearth insulation'),
                                         (.63,.66,'alloy','Cold hearth jacket')]:
            a.tube((0,0,z+depth/2),outside,depth,label,mat,inner=inside,arc=180,rot=rot)
        for j in range(4):
            a.tube((0,0,z+depth+.045+j*.075),.60,.024,'Radiant heater band','copper',
                   inner=.558,arc=180,rot=rot)
        a.tube((0,0,.842),.67,.41,'Thermal shield','ceramic',inner=.612,arc=180,rot=rot)
        a.tube((0,0,.842),.704,.41,'Vacuum jacket','alloy',inner=.675,arc=180,rot=rot)
        a.tube((0,0,1.065),.75,.036,'Hood flange','iron',inner=.52,arc=180,rot=rot)
    a.layer='fixed'
    for side in (-1,1):
        a.bar((side*.29,0,.15),(side*.24,0,z-.08),.078,'Cradle leg','iron')
        a.box((side*.61,.41,.98),(.085,.095,1.51),'Lid lift guide','iron')
        a.tube((side*.61,.41,1.43),.13,.48,'Lift actuator','alloy')
    a.tube((0,0,z+.017),bore-.004,.034,'Partial charge shown','bath')
    a.layer='lid'
    # Central feed lock and gas annulus are open into the headspace.
    a.revolve((0,0,1.083),[(.083,0),(.37,0),(.37,.027),(.119,.153),(.083,.153)],
              'Removable thermal hood','alloy')
    a.tube((0,0,1.334),.166,.196,'Feed neck','iron',inner=.12)
    for zz in (1.45,1.70):
        a.tube((0,0,zz),.244,.039,'Isolation valve housing','teal',inner=.112)
        a.box((.172,0,zz),(.15,.086,.077),'Gate actuator','iron')
    a.tube((0,0,1.577),.201,.219,'Charge lock','alloy',inner=.14)
    a.tube((0,0,1.83),.165,.21,'Sealed feed funnel','ceramic',inner=.11,top=.32)
    a.tube((0,0,1.945),.338,.024,'Charging port cover','white')
    a.path([(.155,0,1.195),(.36,0,1.195),(.48,0,1.31),(.70,0,1.31)],
           .050,'Gas takeoff envelope','teal')
    a.tube((.72,0,1.31),.098,.035,'Gas sampling flange','iron',inner=.038,rot=(0,90,0))
    for j in range(12):
        t=j*pi/6
        a.tube((.344*cos(t),.344*sin(t),1.126),.025,.027,'Captive hood bolt','foil')
    a.layer='fixed'
    a.box((0,-.44,.275),(.38,.37,.22),'Closed discharge drawer','iron')
    a.box((0,-.626,.275),(.31,.027,.164),'Assay lock door','white')
    a.path([(0,-.24,.51),(0,-.44,.51),(0,-.44,.391)],.065,'Discharge envelope','oxide')
    return a

def gas_skid():
    from reference import frame
    w,d,h=numbers(ROWS[8]['size_m'])[:3]
    a=frame('Gas recycle',(w,d,h))
    for x,r,hh,mat,label in [(-1.,.20,.66,'alloy','Particle separator'),(-.38,.255,1.05,'iron','Catalytic methanator'),
                              (.36,.23,.88,'ice','Condenser'),(.99,.19,.48,'teal','Water receiver')]:
        zb=.35
        a.tube((x,.10,zb+hh/2),2*r,hh,label,mat)
        a.tube((x,.10,zb+hh+.025),2*r+.033,.05,'Access flange','alloy')
        for sx in (-1,1):a.bar((x+sx*r*.72,.1,.13),(x+sx*r*.72,.1,zb),.048,'Vessel foot','iron')
    for x0,x1,z0,z1 in [(-1.,-.38,1.04,1.46),(-.38,.36,1.47,1.28),(.36,.99,1.28,.88)]:
        a.path([(x0+.075,.03,z0),(x0+.075,.03,1.64),(x1-.075,.03,1.64),(x1-.075,.03,z1)],.038,'Gas process crossover','alloy')
    for j in range(7):
        a.tube((.36,.10,.43+j*.10),.49,.028,'Condenser cooling band','teal',inner=.456)
    for k in range(9):
        a.box((.52+k*.083,-.44,.56),(.045,.42,.48),'Water electrolysis stack plate','iron')
    a.path([(.99,.10,.59),(.99,-.25,.59),(.99,-.44,.59)],.033,'Metered condensate','teal')
    a.path([(-w/2,0,1.31),(-1.30,0,1.31),(-1.30,.1,.83),(-1.15,.1,.83)],.05,'Return gas inlet','teal')
    a.box((-.90,-.44,.52),(.72,.40,.61),'Process isolation and metering','white')
    return a

def packing_bench():
    """Two identical benches. Specify the force path, lot reader, restraint and service side."""
    w,d,h=numbers(ROWS[41]['size_m'])
    a=Asset('Packing bench')
    railbase(a,w,d,.13)
    for x in (-w*.34,w*.34):
        for y in (-d*.37,d*.37):
            a.box((x,y,.45),(.11,.11,.64),'Frame leg','iron')
        a.box((x,0,.80),(.13,d*.87,.095),'Frame cross rail','alloy')
        a.box((x,0,.91),(.54,.25,.125),'Protected load cell','teal')
        a.box((x,0,.998),(.60,.30,.045),'Load introduction pad','iron')
    a.box((0,0,1.055),(w*.93,d*.85,.07),'Floating weigh table','ice')
    for i in range(11):
        a.tube(((i/10-.5)*w*.82,0,1.142),.10,d*.73,'Transfer roller','alloy',rot=(90,0,0))
    for x in (-.95,.95):
        a.box((x,.54,1.24),(.18,.20,.30),'Retractable lot stop','foil')
    for x in (-1.76,1.76):
        a.box((x,.73,1.39),(.11,.12,1.22),'Inspection arch','iron')
    a.box((0,.73,2.045),(3.63,.16,.11),'Reader bridge','alloy')
    a.box((.26,.68,1.896),(.34,.20,.17),'Lot and assay reader','white')
    for x in (.18,.32):
        a.tube((x,.67,1.795),.065,.04,'Reader optics','cell')
    a.box((-1.82,-.68,.54),(.49,.18,.25),'Operator mass terminal','white')
    a.box((-1.82,-.780,.554),(.34,.021,.122),'Scale and lot display','cell')
    a.path([(-1.82,-.57,.54),(-1.82,-.41,.23),(-1.42,-.41,.23)],.025,'Protected reader loom','copper')
    return a

def service_spool():
    """Removable gas spool for the one-retort inspection jig; a gas-skid subcomponent."""
    a=Asset('Gas transfer spool')
    # The jig uses a nominal 3.75 m centre-to-centre spacing. Keep the disconnected
    # retort-side mating plane available while the retort hood is being serviced.
    start=.7375;end=3.75-1.6
    for lo,hi,od,mat,label in [(start+.022,1.29,.050,'alloy','Return gas pipe'),
                                (1.29,1.48,.105,'teal','Isolation valve envelope'),
                                (1.48,end-.022,.050,'alloy','Return gas pipe')]:
        a.tube(((lo+hi)/2,0,1.31),od,hi-lo,label,mat,inner=.038,rot=(0,90,0))
    for x in [start+.011,1.29,1.48,end-.011]:
        a.tube((x,0,1.31),.096,.022,'Spool flange','iron',inner=.038,rot=(0,90,0))
    a.tube((1.39,0,1.38),.032,.06,'Valve stem','alloy')
    a.box((1.39,0,1.427),(.14,.09,.044),'Valve actuator','teal')
    return a
