"""BEAM assembly builders. ILLUSTRATIVE concept detail, not sized by calcs. All unspecified placements and routing are illustrative."""
from math import cos, sin, radians, sqrt, isqrt
from build123d import Box, Pos
from detail import *
from geometry import Model, crate, polar

def receiver(kind, cut=False):
    rows=RECEIVERS[kind]['tile_parts']
    m=Model(kind+('_section' if cut else ''),rows)
    parts=rowmap(rows)
    optical=kind.startswith('optical')
    side=P['receivers']['tile_side_m']
    mount=kind.split('_')[1]
    def start(name,i=0):
        m.item(name,i)
        return dims(parts[name])
    card='PV submodule' if optical else 'patterned receive and rectifier card'
    base='spreader bond pad' if optical else 'card spacer and rear screen'
    zface=.26 if cut else 0
    for i in range(parts[card]['count']):
        l,w,h=start(card,i)
        n=isqrt(parts[card]['count'])
        x,y=((i%n+.5)*l-side/2,(i//n+.5)*w-side/2)
        if cut and (i%n>=n//2 and i//n<=1): continue
        thick=h*(SKIN_MAG if cut else 1)
        m.box((x,y,zface-thick/2),(l,w,thick),'pv' if optical else 'dielectric','card package')
        dots=isqrt(DIES if optical else RF_PACKAGES)
        for u in range(dots):
            for v in range(dots):
                dx=x+(u+.5-dots/2)*l/dots
                dy=y+(v+.5-dots/2)*w/dots
                if optical:
                    m.trim((dx,dy,zface+.00003),(DIE_MM[0]/1000,DIE_MM[1]/1000,DIE_MM[2]/1000),('cell','cell2')[(u+v+i)%7==0])
                else:
                    m.trim((dx,dy,zface+.00008),(l/dots*.70,w/dots*.70,.0001),'copper')
                    m.trim((dx,dy,zface+.00065),(.008,.008,.001),'black')
        for sign in (-1,1):
            m.trim((x+sign*l*.486,y,zface+.00014),(l*.012,w*.97,.00015),'gold')
    padtop=.10 if cut else -dims(parts[card])[2]
    for i in range(parts[base]['count']):
        l,w,h=start(base,i)
        n=isqrt(parts[base]['count'])
        x,y=(i%n+.5)*l-side/2,(i//n+.5)*w-side/2
        if cut and i%n==n-1 and i//n==0:
            if optical: continue
            # Leave an exposed ledge under the cutaway in the upper cards.
            x-=l/4
            l/=2
        thick=h*(SKIN_MAG if cut and optical else 1)
        m.box((x,y,padtop-thick/2),(l,w,thick),'carbon' if optical else 'titanium','spreader or spacer')
        if not optical:
            for j in range(13):
                m.trim((x,y+(j-6)*w/13,padtop+.0001),(l*.99,.002,.00015),'black')
    l,w,h=start('rear radiator skin')
    skintop=-.035 if cut else padtop-dims(parts[base])[2]
    m.box((0,0,skintop-h*(SKIN_MAG if cut else 1)/2),(l,w,h*(SKIN_MAG if cut else 1)),'white','radiator skin')
    rear=skintop-(h*SKIN_MAG if cut else h)
    for i in range(4):
        l,w,h=start('edge frame',i)
        # Mitered joints keep full rail length and avoid overlapping corners.
        from build123d import Face, Wire, Solid, Axis, Pos
        pts=[(-l/2,-side/2,0),(l/2,-side/2,0),(l/2-w,-side/2+w,0),(-l/2+w,-side/2+w,0)]
        s=Solid.extrude(Face(Wire.make_polygon(pts)),(0,0,h))
        m.add(Pos(0,0,rear-h)*s.rotate(Axis.Z,90*i),'aluminum','mitered edge rail')
    dz=-.14 if cut else -.022
    for name,points in [
        ('isolated DC board',[(.32,-.34)]),('bypass and disconnect',[(.17,-.36),(.11,-.37)]),
        ('temperature coupon',[(-.44,-.45),(.43,.45)])]:
        for i,(x,y) in enumerate(points):
            sz=start(name,i)
            m.box((x,y,rear+dz-sz[2]/2),sz,'gold' if 'board' in name else 'ceramic','package')
    for i in range(2):
        sz=start('DC loom and plug',i)
        m.box((0,(-.31,-.335)[i],rear+dz),sz,'copper','DC lead')
        m.box((.49,(-.31,-.335)[i],rear+dz),(.02,.018,.014),'black','plug')
    lower=rear+(-.22 if cut else -.06)
    if mount=='space':
        l,w,h=start('passive emissivity louver cassette')
        for j in range(20):
            m.box(((j-9.5)*l/20,0,lower),(l/22,w*.96,h*.31),'aluminum','louver blade')
        for sign in (-1,1):
            m.rod((-l/2,sign*w*.485,lower),(l/2,sign*w*.485,lower),h*.28,'gold','hinge rail')
        for i in range(2):
            l,od=start('deployable hinge and strut',i)
            x=(-.43,.43)[i]
            m.rod((x,-l/2,lower-.022),(x,l/2,lower-.022),od/2,'carbon','mount tube')
    else:
        for i in range(2):
            x=(-.37,.37)[i]
            leg={'mercury':'pedestal','moon':'anchored leg','earth':'rack and ground bond'}[mount]
            sz=start(leg,i)
            if mount=='earth':
                m.box((x,0,lower),sz,'titanium','rack rail',90,True)
                z=lower-sz[-1]/2
            else:
                l,od=sz
                m.rod((x,0,lower-l),(x,0,lower),od/2,'ceramic' if mount=='mercury' else 'aluminum','leg')
                z=lower-l
            basekey={'mercury':'anchoring shoe','moon':'anchor block','earth':'ballast foot'}[mount]
            sz=start(basekey,i)
            m.box((x,0,z-sz[2]/2),sz,'ground','mount foot')
        if mount in ('earth','mercury'):
            sz=start('weather cover' if mount=='earth' else 'ground IR skirt')
            m.box((0,0,.0016 if mount=='earth' else lower-.10),sz,'ceramic' if mount=='earth' else 'gold','protective sheet')
    return m

def card_detail(optical):
    rows=nested_rows(optical)
    m=Model('optical_submodule' if optical else 'rf_receive_card',rows)
    parts=rowmap(rows)
    def add_item(name,i=0):
        m.item(name,i)
        return dims(parts[name])
    if optical:
        l,w,h=add_item('carrier')
        m.box((0,0,h/2),(l,w,h),'carbon','carrier')
        d=parts['GaAs carrier patch']
        for i in range(d['count']):
            a,b,t=add_item('GaAs carrier patch',i)
            n=isqrt(d['count'])
            x,y=(i%n+.5)*l/n-l/2,(i//n+.5)*w/n-w/2
            m.box((x,y,h+t/2),(a,b,t),'black','GaAs carrier')
            a,b,e=add_item('InGaAs film',i)
            m.box((x,y,h+t+e/2),(a,b,e),'cell','epitaxial patch')
        s=add_item('cover')
        m.box((0,0,h+t+e+s[2]/2),s,'glass','cover')
        add_item('edge contacts and seal')
    else:
        l,w,h=add_item('core')
        m.box((0,0,h/2),(l,w,h),'dielectric','substrate')
        for i in range(2):
            a,b,t=add_item('patterned copper',i)
            z=(-t/2,h+t/2)[i]
            # Discrete islands indicate metal coverage. No matching/antenna pattern is specified.
            for j in range(RF_PACKAGES):
                n=isqrt(RF_PACKAGES)
                x,y=((j%n+.5)/n-.5)*a,((j//n+.5)/n-.5)*b
                m.box((x,y,z),(a/n*.71,b/n*.71,t),'copper','coverage island')
        for i in range(RF_PACKAGES):
            a,b,t2=add_item('receiving package',i)
            n=isqrt(RF_PACKAGES)
            m.box((((i%n+.5)/n-.5)*l,((i//n+.5)/n-.5)*w,h+t+t2/2),(a,b,t2),'black','receive package')
        add_item('edge connector and bond')
    for sgn in (-1,1):
        m.box((sgn*l*.497,0,h/2),(l*.004,w,h),'gold','edge contact allowance')
    return m
