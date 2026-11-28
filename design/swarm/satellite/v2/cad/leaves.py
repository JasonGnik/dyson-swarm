"""Front-service cards with grounded package lids, dry cold plates and positive tile capture."""
from core import *
HOST='Compute and heat rejection'; BUS='Host power distribution'
NX,NY=6,16
@lru_cache(None)
def card():
    g=Group('Withdrawable four-package compute card',HOST)
    # Open board, 4 windows from the original card drawing; four lids align with the web.
    windows=tuple((x,y,94,94) for x in (-61,61) for y in (-61,61))
    g.put('board','Windowed multilayer compute card','FR4',slab(242,242,1.25,5,windows=windows),pose(z=5.025))
    for i,(x,y) in enumerate([(-61,0),(61,0),(0,-61),(0,61)]):
        g.put(f'package{i}','Compute package ceramic lid','ceramic',slab(24,24,3,1),pose(x,y,2.9),'board','package lands')
        g.put(f'tim{i}','Compressed thermal interface pad','TIM',slab(24,24,.2),pose(x,y,1.3),f'package{i}','thermal')
        g.put(f'land{i}','Copper package spreader','Cu',slab(34,34,1.2,2),pose(x,y,.6),f'tim{i}','thermal')
    for pol in (-1,1):
        g.put(f'blade{pol}','Keyed card power blade','Cu',slab(9,12,2,1),pose(pol*9,116,6.65),'board')
    return g

@lru_cache(None)
def tile():
    g=Group('Removable one-square-metre compute tile',HOST)
    pts=tuple((s*477,t*477,6.3) for s in (-1,1) for t in (-1,1))
    feedholes=((-11,-487,8.2),(11,-493,8.2))
    g.put('plate','Dry cold plate and radiator face','Al',slab(998,998,1.4,8,pts+feedholes),pose(z=-.7),style='radiator')
    # White thermal-control finish, masked at each copper land and both mounting faces.
    masks=[]
    for ix in range(4):
        for iy in range(4):
            for dx,dy in ((-61,0),(61,0),(0,-61),(0,61)):
                masks.append(((ix-1.5)*248+dx,(iy-1.5)*248+dy,35,35))
    g.put('finish-front','Masked tile emitter finish','AZ410',slab(998,998,.125,8,pts+feedholes,tuple(masks)),pose(z=.0625),'plate','thermal',style='radiator')
    relief=tuple((x,y,18.2) for x,y,_ in pts)
    g.put('finish-back','Rear tile emitter finish','AZ410',slab(994,994,.125,8,relief+feedholes),pose(z=-1.4625),'plate','thermal',style='radiator')
    for pol in (-1,1):
        g.put(f'isolator{pol}','Ceramic feedthrough insulator','ceramic',ann(4.08,4,2.55),pose(pol*11,-487 if pol<0 else -493,-.7),'plate','isolated feedthrough')
    # On the back: a shallow folded edge and two captive stand-offs. Front remains open for extraction.
    for s in (-1,1):
        g.put(f'rib{s}','Cold plate folded return','Al',slab(985,1,14),pose(0,s*498,-8.4),'plate',style='radiator')
        for t in (-1,1):
            g.put(f'post{s}{t}','Through spacer with shoulder','Al',ann(9,20,3.15),pose(s*477,t*477,-11.4),'plate')
            g.put(f'bolt{s}{t}','Tile captive fastener','Ti',socket(3,28),pose(s*477,t*477,-14),f'post{s}{t}','fastener fit')
    c=card()
    for i in range(4):
        for j in range(4):
            id=f'card-{i+1}-{j+1}'
            g.add(id,c,pose((i-1.5)*248,(j-1.5)*248),'plate','land0','thermal')
            for k in range(1,4):g.link(id+f'/land{k}','plate','thermal')
    for pol in (-1,1):
        # Separate stamped fingers and two lamination planes at the crossing of each header.
        z=8.15 if pol==-1 else 10.15
        yy=-487 if pol==-1 else -493
        for i in range(4):
            x=(i-1.5)*248+pol*9
            rail=f'rail{i}-{pol}'
            g.put(rail,'Card row power finger','Cu',slab(3,982,1),pose(x,-2,z))
            for j in range(4):
                y=(j-1.5)*248+116
                k=f'contact{i}-{j}-{pol}'
                g.put(k,f'Card spring contact {pol}','Cu',ann(2,z-7.65+.5),pose(x,y,(z+7.65)/2),f'card-{i+1}-{j+1}/blade{pol}','electrical')
                g.link(k,rail,'electrical')
        g.put(f'edge{pol}','Card row header','Cu',slab(795,4,1),pose(0,yy,z+1),f'rail0-{pol}','electrical')
        for i in range(1,4):g.link(f'edge{pol}',f'rail{i}-{pol}','electrical')
    return g
@lru_cache(None)
def leaf():
    g=Group('Six-column compute radiator leaf',HOST)
    # Face normal +local Z, long axis +Y. Edge-on to the Sun.
    g.rod('root','Leaf root torsion header','Al',(-2998,0,-48),(2998,0,-48),37,1.6)
    for i in range(NX):
        x=(i-2.5)*1000
        for s in (-1,1):
            xx=x+s*477
            g.rod(f'stringer{i}{s}','Tile support stringer','CFRP',(xx,0,-37.4),(xx,16000,-37.4),16,.9,'root')
        for j in range(NY):
            yy=(j+.5)*1000
            id=f'tile-{i+1}-{j+1:02}'
            g.add(id,tile(),pose(x,yy),'stringer'+str(i)+'-1','post-1-1','tile support')
            for s,t in [(-1,1),(1,-1),(1,1)]:
                g.link(f'{id}/post{s}{t}',f'stringer{i}{s}','tile support')
            # Positive and return conductors routed on insulated substrate at the rear edge.
            for pol in (-1,1):
                yy0=yy+(-487 if pol==-1 else -493)
                z=9.15 if pol==-1 else 11.15
                g.rod(f'feed{i}-{j}-{pol}',f'Insulated tile feed contact {pol}','Cu',(x+pol*11,yy0,-25),(x+pol*11,yy0,z),2.5,None,id+f'/edge{pol}','power')
        for pol in (-1,1):
            xx=x+pol*11
            g.rod(f'bus{i}{pol}','Insulated-leaf power rail','Al',(xx,0,-25),(xx,15500,-25),5.5)
            for j in range(NY):
                g.link(f'feed{i}-{j}-{pol}',f'bus{i}{pol}','electrical')
    for s in (-1,1):
        # Broad wing-shaped latch tongues with a radiused eye clamp around the root header.
        g.put(f'hinge{s}','Leaf trunnion bushing','Ti',ann(45,60,37.08),pose(s*600,0,-48,0,90),'root','bearing')
    return g
