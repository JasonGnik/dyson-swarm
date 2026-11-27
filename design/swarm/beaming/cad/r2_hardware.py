"""R2 mechanical models. ILLUSTRATIVE concept detail, not sized by calcs.
Purchased conversion equipment is represented by external packages. Units are metres.
"""
from functools import lru_cache
from math import sqrt,pi,cos,sin,tau
from build123d import Plane, Vector, Solid, Pos, Box
from geometry import Model,crate
from detail import *

F=rowmap(T['feeder_parts'])
L,W,H=T['feeder_external_dimensions_m']
PITCH,CHORD_OD,CHORD_WALL=dims(F['space truss chord'])
NB=round(L/PITCH)
CH=((-.5*W,0),(.5*W,0),(0,H))
JACKET=dims(F['double insulation and braid'])[1]
A_MM2=dims(F['phase conductors'])[1]
CORE=sqrt(A_MM2*1e-6/pi)
@lru_cache(maxsize=512)
def tube_shape(length,outer,inner):
    body=Solid.make_cylinder(outer,length)
    if inner:body=body-Solid.make_cylinder(inner,length)
    return body
def tube(m,a,b,outer,inner,style,label):
    v=Vector(b)-Vector(a)
    m.add(Plane(origin=a,z_dir=v).location*tube_shape(round(v.length,9),outer,inner),style,label)
def radial(m,a,b,od,wall,style,label):
    tube(m,a,b,od/2,od/2-wall,style,label)
def make_truss(m,n,exploded):
    for j in range(n+1):
        for k,(y,z) in enumerate(CH):
            x=j*PITCH
            m.item('node sleeve and captive pins',3*j+k)
            d=dims(F['node sleeve and captive pins'])
            m.box((x,y,z),d,'titanium','pinned node')
            m.rod((x,y-d[1]*.53,z),(x,y+d[1]*.53,z),.009,'gold','captive pin')
            m.item('triangular transverse tie',3*j+k)
            _,od,wall=dims(F['triangular transverse tie'])
            yz=CH[(k+1)%3];dx=.16 if exploded and j else 0
            radial(m,(x+dx,y,z),(x+dx,*yz),od,wall,'aluminum','transverse tube')
            if j==n:continue
            m.item('space truss chord',3*j+k)
            spread=1.5 if exploded else 1
            endz=(z-H/3)*spread+H/3
            radial(m,(x,y*spread,endz),(x+PITCH,y*spread,endz),CHORD_OD,CHORD_WALL,'aluminum','chord tube')
            m.item('space truss diagonal',3*j+k)
            _,od,wall=dims(F['space truss diagonal'])
            pair=(CH[k],yz) if j%2==0 else (yz,CH[k])
            shift=.20 if exploded else 0
            radial(m,(x,pair[0][0],pair[0][1]+shift),(x+PITCH,pair[1][0],pair[1][1]+shift),od,wall,'titanium','alternating diagonal')
        for i,y in enumerate((-.5*POLE_PITCH,.5*POLE_PITCH)):
            m.item('cable standoff',j*2+i)
            size=dims(F['cable standoff'])
            m.box((x,y,size[2]/2),size,'titanium','tie saddle')
            m.rod((x,y,size[2]),(x,y,size[2]+.065),.016,'ceramic','standoff')
            for k in range(3):
                z=.054+.02*k
                m.rod((x,y,z),(x,y,z+.008),.024,'ceramic','insulator skirt')
    for i,y in enumerate((-.5*POLE_PITCH,.5*POLE_PITCH)):
        m.item('phase conductors',i)
        tube(m,(0,y,.115),(n*PITCH,y,.115),CORE,0,'aluminum','metal strand envelope')
        m.item('double insulation and braid',i)
        tube(m,(0,y,.115),(n*PITCH,y,.115),JACKET/2,CORE+.00015,('return','supply')[i],'protected pole')
def tray(m,x=0,section=False):
    plates=dims(F['cold plate and adapter'])
    c=dims(F['isolated converter cassette'])
    for j in range(2):
        y=(j-.5)*(plates[1]+.1)
        m.item('cold plate and adapter',j)
        m.box((x,y,-.050),plates,'aluminum','liquid cold plate')
        for sign in (-1,1):
            m.rod((x-.56,y+sign*.26,-.081),(x+.56,y+sign*.26,-.081),.017,'supply' if sign>0 else 'return','sealed coolant header')
        for k in range(4):
            u=x+(k%2-.5)*.49;v=y+(k//2-.5)*.32
            m.item('isolated converter cassette',4*j+k)
            if section and j==0 and k==1:
                m.box((u,v,-.029),(c[0],c[1],.012),'copper','spreader contact section')
                m.box((u-c[0]*.17,v,.005),(c[0]*.61,c[1]*.95,.054),'black','sectioned opaque core')
                m.box((u-.09,v+.03,.19),(c[0],c[1],.009),'aluminum','lifted lid')
            else:crate(m,(u,v,-.035+c[2]/2),c,'gold')
def feeder(mode='full'):
    full=mode=='full';m=Model('feeder' if full else 'feeder_'+mode,T['feeder_parts'])
    if mode in ('full','bay','end'):make_truss(m,NB if full else 2 if mode=='end' else 1,mode=='bay')
    if mode=='bay':return m
    if mode=='start':
        make_truss(m,1,False)
    if full:
        n=F['expansion loop clamp']['count']
        for j in range(n):
            m.item('expansion loop clamp',j)
            x=(j+.5)*L/n
            m.box((x,0,.073),dims(F['expansion loop clamp']),'titanium','spring clamp')
    x=L+.82 if full else 2*PITCH+.82 if mode=="end" else 0
    if mode!='start':tray(m,x,mode=='tray')
    for i in range(2):
        if not full and i!=int(mode!='start'):continue
        ex=(-.26 if i==0 else x+.83)
        m.item('protected bus disconnect',i);size=dims(F['protected bus disconnect'])
        crate(m,(ex,0,.10),size,'black')
        m.item('shielded endpoint instrumentation',i)
        s=dims(F['shielded endpoint instrumentation'])
        crate(m,(ex,.29,.10),s,'white')
        for j in range(4):
            m.item('connector and lug set',4*i+j)
            m.box((ex+(j%2-.5)*.43,(j//2-.5)*.13,.10),dims(F['connector and lug set']),'copper','pole lug')
        m.item('node sleeve and captive pins',0 if not i else NB*3)
        if i:
            # A sliding host shoe is an illustrative interface within the last node.
            for sign in (-1,1):
                m.box((x-.64,sign*.42,-.012),(TRAVEL+.09,.052,.04),'black','travel guide')
                m.box((x-.63,sign*.42,-.064),(.50,.042,.04),'aluminum','host adapter rail')
                m.rod((x-.83,sign*.42,-.044),(x-.83,sign*.42,-.008),.019,'titanium','guide standoff')
                m.box((x-.64,sign*.42,-.038),(.09,.07,.025),'titanium','sliding shoe')
    return m
def cable_section():
    m=Model('cable_detail',[])
    # A 19-wire patch preserves the specified metal section. Strand lay is illustrative.
    n=19;radius=CORE/sqrt(n)
    for i,dist in [(1,0),(6,2*radius),(12,4*radius)]:
        for j in range(i):
            y=dist*cos(tau*j/i);z=dist*sin(tau*j/i)
            m.item('positive pole')
            m.rod((0,y,z),(.041,y,z),radius,'aluminum','exposed strand')
    m.item('positive jacket')
    # The loose lay fits inside the 17 mm OD jacket.
    r=CORE*5/sqrt(n)
    tube(m,(.020,0,0),(.058,0,0),r+.00065,r+.00016,'dielectric','glass polyimide liner')
    tube(m,(.032,0,0),(.059,0,0),JACKET/2,r+.00067,'return','outer braid')
    for k in range(10):
        x=.034+k*.0023
        tube(m,(x,0,0),(x+.00032,0,0),JACKET/2+.00006,JACKET/2,'gold','braid witness line')
    return m
def radiator(m,center,size):
    x,y,z=center;l,w,h=size
    m.box(center,size,'white','radiator module')
    for k in range(14):
        m.trim((x+(k-6.5)*l/14,y,z+h*.508),(.004,w*.97,.0005),'aluminum')
    for sign in (-1,1):
        m.box((x,y+sign*w*.48,z-h*.65),(l,.025,.018),'carbon','rear header')
def endpoint():
    base=HARD['dedicated_optical_cost_floor_parts']
    panel=next(r for r in base if r['name']=='radiator modules')
    point=next(r for r in N['feeder_operating_points'] if r['source_W']==T['reference_feeder']['source_W'])
    q=point['endpoint_panel_count_4m2']
    rows=[dict(panel,count=q,total_kg=q*panel['unit_kg'])]
    m=Model('endpoint_radiators',rows)
    skin_mm,skin_mass=spec_values(r'two ([\d.]+) mm Al skins \(([\d.]+) kg\)')
    gauge=skin_mm/1000
    l,w,h=dims(panel)
    for k in range(q):
        x=(k%2-.5)*(l+.05);y=(k//2-.5)*(w+.05)
        m.item(panel['name'],k)
        for sign in (-1,1):
            m.box((x,y,sign*(h-gauge)/2),(l,w,gauge),'white','coated Al face')
            m.box((x,y+sign*(w/2-.022),0),(l,.044,h-2*gauge),'aluminum','internal header')
        for j in range(9):
            u=x+(j-4)*l*.106
            m.box((u,y,0),(.003,w-.088,h-2*gauge),'titanium','internal rib')
            m.rod((u+.015,y-w/2+.04,0),(u+.015,y+w/2-.04,0),.009,'copper','embedded heat pipe')
        for i in (-1,1):
            for j in (-1,1):
                m.box((x+i*l*.45,y+j*w*.42,0),(.08,.06,h-2*gauge),'carbon','mount shoe')
        for j in range(10):
            m.trim((x+(j-4.5)*l*.095,y,h/2+.0001),(.003,w*.92,.0002),'aluminum')
    near_mass=2*l*w*gauge*2700
    assert abs(near_mass-skin_mass)<.001
    return m
def regional():
    rows=HARD['regional_fixed_source_parts'];m=Model('regional_source',rows)
    for row in rows:
        name=row['name'];s=dims(row)
        for i in range(row['count']):
            m.item(name,i)
            if name.startswith('fixed passive'):
                D,h=s
                m.sector(0,D/2,h,0,360,0,'carbon','stationary face backing')
                m.sector(D/2-.025,D/2,h*.20,h,360,0,'aluminum','edge ring')
                # Generic face finish only. Mesh grid is illustrative material coverage.
                for k in range(-16,17):
                    offset=k*D/36
                    chord=sqrt((D*.48)**2-offset**2)*2
                    for rot in (0,90):
                        m.trim((offset if rot else 0,0 if rot else offset,h+.001),(chord,.008,.001),'gold',rot)
            elif name.startswith('fixed bracket'):
                l,w,h=s
                for side in (-1,1):
                    m.box((0,side*w*.43,-h),(l,.065,.055),'aluminum','support rail',hollow=True)
                    for j in (-1,1):
                        m.rod((j*l*.47,side*w*.43,-h),(j*l*.35,side*w*.39,.0),.022,'titanium','bracket stay')
                for j in (-1,1):m.box((j*.53,0,-h),(.055,w,.045),'carbon','cross rail')
            elif name=='radiator':
                radiator(m,((i-.5)*2.12,1.55,-.42),s)
            elif name.startswith('heat pipes'):
                x=(i-.5)*.78
                m.box((x,0,-.51),s,'aluminum','cold plate')
                for j in (-1,1):m.rod((x+j*.13,.18,-.51),(x+j*.13,1.1,-.44),.013,'copper','sealed heat pipe')
            elif name.startswith('power meter'):
                m.rod((-1,-.3,-.51),(1,-.3,-.51),s[1]/2,'return','protected loom')
                m.box((.85,-.30,-.51),(.13,.08,.06),'white','meter')
            else:
                x,y={'stationary':(-.41,0),'feed':(.38,.06),'converter':(.30,-.33)}[name.split()[0]]
                crate(m,(x,y,-.49+s[2]/2),s,'gold' if name.startswith('stationary') else 'black')
    return m
def optical():
    rows=HARD['dedicated_optical_cost_floor_parts'];m=Model('optical_payload',rows)
    for row in rows:
        name=row['name'];d=dims(row)
        for j in range(row['count']):
            m.item(name,j)
            if name.startswith('passive'):
                l,w,h=d
                for y in (-w/2+.04,w/2-.04):
                    for z in (.035,h-.035):
                        m.box((0,y,z),(l,.080,.07),'carbon','service envelope rail',hollow=True)
                    for s in (-1,1):m.rod((s*(l/2-.04),y,.035),(s*(l/2-.04),y,h-.035),.035,'titanium','envelope upright')
                for x in (-l/2+.04,l/2-.04):
                    for z in (.035,h-.035):m.box((x,0,z),(.08,w-.16,.07),'aluminum','end rail')
                m.sector(0,min(l,w)*.43,.075,.32,360,0,'mirror','passive assembly envelope')
            elif name.startswith('radiator'):
                radiator(m,(4.0+(j%3)*2.06,(j//3-1)*2.06,.1),d)
            elif name.startswith('brackets'):
                m.box((0,-3.02,.10),d,'carbon','services beam',hollow=True)
            else:
                x,y={'commercial':(-.73,-3.02),'acquisition':(-1.75,1.90),'conversion':(.02,-3.02),'coolant':(.99,-3.02)}[name.split()[0]]
                crate(m,(x,y,.275+d[2]/2),d,'white' if name.startswith('commercial') else 'gold')
    return m
def bay(tiles=True):
    kind='rf_space'
    src=BAYS[kind];n=round(src['side_m']/P['receivers']['tile_side_m'])
    rows=[r for r in src['parts'] if r['name'] in BAY_NAMES]
    tile='removable RF tile'
    side=P['receivers']['tile_side_m']
    tile_row=dict(name=tile,material='packaged receive tile, see rf_space',dimensions_m=f'{side} x {side} plan',
                  count=n*n,unit_kg=RECEIVERS[kind]['unit_tile_mass_kg'])
    if tiles:rows=rows+[tile_row]
    m=Model('rf_bay' if tiles else 'bay_backbone',rows)
    for row in rows:
        name=row['name'];s=dims(row)
        for k in range(row['count']):
            m.item(name,k);edge=src['side_m']/2
            if name in ('longitudinal rib','cross rib'):
                l,h,w=s
                wall=float(re.search(r'([\d.]+) mm wall',row['material']).group(1))/1000
                profile=Box(l,w,h)-Box(l*1.001,w-2*wall,h-2*wall)
                xy=(k-n/2)*side
                from build123d import Rot
                if name.startswith('long'):m.add(Pos(0,xy,-.18)*profile,'aluminum','hollow box rib')
                else:m.add(Pos(xy,0,-.28)*Rot(0,0,90)*profile,'titanium','hollow cross rib')
            elif name.startswith('rear diagonal'):
                sign=(-1,1)[k]
                m.rod((-edge,-sign*edge,-.34),(edge,sign*edge,-.34),s[1]/2,'carbon','rear tie')
            elif name=='bay node':
                m.box(((k%(n+1)-n/2)*side,(k//(n+1)-n/2)*side,-.226),s,'titanium','intersection block')
            elif 'pair' in name:
                trunk=name.startswith('bay trunk')
                for j in (-1,1):
                    p=(j*.018+(edge-.08),0,-.33) if trunk else (0,(k+.5-n/2)*side+j*.018,-.16)
                    radius=sqrt(s[1]*1e-6/pi)+.001
                    if trunk:m.rod((p[0],-edge,p[2]),(p[0],edge,p[2]),radius,'copper','trunk core and jacket')
                    else:m.rod((-edge,p[1],p[2]),(edge,p[1],p[2]),radius,'copper','row core and jacket')
                if not trunk:m.box((edge-.15,(k+.5-n/2)*side,-.20),(.10,.065,.05),'ceramic','illustrative protected branch joint')
            elif name.startswith('isolation'):
                crate(m,(edge-.15,-edge+.19,-.38),s,'gold')
            elif name.startswith('mechanical'):
                m.box(((1 if k%2 else -1)*(edge-.1),(1 if k//2 else -1)*(edge-.1),-.39),s,'aluminum','host foot')
            else:
                x=(k%n+.5-n/2)*side;y=(k//n+.5-n/2)*side
                m.box((x,y,-.062),(side,side,.12),'carbon','tile package proxy')
                for u in range(4):
                    for v in range(4):
                        m.trim((x+(u-1.5)*side/4,y+(v-1.5)*side/4,0),(side*.245,side*.245,.001),'dielectric')
                for j in (-1,1):
                    m.trim((x+j*side*.493,y,.001),(.014,side,.003),'aluminum')
                    m.trim((x,y+j*side*.493,.001),(side-.028,.014,.003),'aluminum')
    return m
def independent_bus():
    rows=HARD['independent_bay_extra_parts'];m=Model('independent_bay_kit',rows)
    for row in rows:
        name=row['name'];s=dims(row)
        for j in range(row['count']):
            m.item(name,j)
            if name.startswith('hotel'):
                x=(j-.5)*(s[0]+1.04)
                m.box((x,0,.12),s,'pv','hotel PV')
                for k in range(12):m.trim((x+(k-5.5)*s[0]/12,0,.12+s[2]/2),(.009,s[1]*.95,.001),'gold')
            else:
                loc={'spacecraft':(0,0,0),'battery':(0,0,.42),'retirement':(0,-.63,0)}[name.split()[0]]
                crate(m,loc,s,'gold' if name.startswith('spacecraft') else 'white')
    return m
