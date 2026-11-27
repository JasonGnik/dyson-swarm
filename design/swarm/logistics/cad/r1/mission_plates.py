"""Schematic route and phase ledger. Orbit scales from JPL J2000 elements,
https://ssd.jpl.nasa.gov/planets/approx_pos.html ; positions are illustrative.
No flight trajectory or encounter ephemeris is implied.
"""
from plates import *
from math import sin,cos,pi
def dash(d,points,color=GOLD,step=7,w=2):
    acc=0
    for p,q in zip(points,points[1:]):
        dx=q[0]-p[0];dy=q[1]-p[1];length=math.hypot(dx,dy)
        if not length:continue
        t=0
        while t<length-.00001:
            n=min(length-t,step-acc%step)
            if n<1e-5:n=min(.001,length-t)
            if int(acc/step)%2==0:
                line(d,[(p[0]+dx*t/length,p[1]+dy*t/length),(p[0]+dx*(t+n)/length,p[1]+dy*(t+n)/length)],color,w)
            t+=n;acc+=n
def arrow(d,tip,direction,color,rad=9):
    x,y=tip;a=direction
    d.polygon([(x,y),(x-rad*math.cos(a-.52),y-rad*math.sin(a-.52)),(x-rad*math.cos(a+.52),y-rad*math.sin(a+.52))],fill=color)
def orbit(a,e,peri,E):
    x=a*(cos(E)-e);y=a*math.sqrt(1-e**2)*sin(E);p=math.radians(peri)
    return (x*cos(p)-y*sin(p),x*sin(p)+y*cos(p))
def map_plate():
    im,d=plate(5,'ROUTE','From lunar staging to Mercury','The flight budget calls for gravity assists and electric propulsion. The curve below illustrates the route class.')
    # Equal heliocentric AU scale on both axes. Flatten orbital inclinations.
    cx,cy,unit=580,538,281
    def pt(x,y):return cx+x*unit,cy-y*unit
    elements={'Earth':(1.00000261,.01671123,102.93768193),'Venus':(.72333566,.00677672,131.60246718),'Mercury':(.38709927,.20563593,77.45779628)}
    cols={'Earth':'#769aab','Venus':'#a3997c','Mercury':'#889e9b'}
    for p,(a,e,w) in elements.items():
        path=[pt(*orbit(a,e,w,2*pi*i/360)) for i in range(361)]
        line(d,path,cols[p],2)
    # Schematic inward arc, with endpoints placed exactly on their respective
    # ellipses. No intermediate point is designated a timed flyby.
    start=orbit(*elements['Earth'],math.radians(-66))
    end=orbit(*elements['Mercury'],math.radians(142))
    t0=math.atan2(start[1],start[0]);t1=math.atan2(end[1],end[0])+2*pi
    delta=t1-t0+2*pi
    tr=[]
    for i in range(560):
        u=i/559;step=u*u*(3-2*u)
        rr=math.hypot(*start)*(1-step)+math.hypot(*end)*step
        angle=t0+delta*u
        tr.append(pt(rr*cos(angle),rr*sin(angle)))
    dash(d,tr,TEAL,7,3)
    for i in (178,407):arrow(d,tr[i],math.atan2(tr[i][1]-tr[i-1][1],tr[i][0]-tr[i-1][0]),TEAL,15)
    for (x,y),col,r in [(pt(*start),TEAL,7),(pt(*end),GOLD,7),((cx,cy),'#f7c985',10)]:
        d.ellipse((x-r,y-r,x+r,y+r),fill=col)
        d.ellipse((x-r-5,y-r-5,x+r+5,y+r+5),outline=col,width=1)
    def call(target,k,sub,x,y,side=False):
        xx=x+210 if side else x-10; yy=y+15
        line(d,[target,(xx+(15 if side else -15),yy),(xx,yy)],DIM,1)
        txt(d,(x,y),k,27,INK,'bold')
        txt(d,(x,y+36),sub,16,DIM,'mono')
    call(pt(*start),'Earth / Moon','1.000 AU',899,307)
    call(pt(*end),'Mercury arrival','0.387 AU',103,654,True)
    call(pt(*orbit(*elements['Venus'],math.radians(28))),'Venus orbit','0.723 AU',110,354,True)
    txt(d,(cx+24,cy-15),'Sun',22,GOLD,'bold')
    line(d,[(96,806),(96+unit*.25,806)],TEAL,3)
    for x in (96,96+unit*.25):line(d,[(x,801),(x,811)],TEAL,2)
    txt(d,(96,819),'0.25 AU',16,TEAL,'mono')
    txt(d,(275,824),'Ecliptic plan view  /  illustrative positions  /  orbit sizes to scale',17,DIM)
    line(d,[(1120,221),(1120,853)],RULE)
    txt(d,(1158,231),'CISLUNAR HANDOFF',17,TEAL,'mono')
    txt(d,(1158,266),'Two consignments meet in lunar orbit',33,INK,'bold')
    # Double route with common origin and common endpoint.
    def node(x,y,label,sub,color=TEAL):
        d.ellipse((x-7,y-7,x+7,y+7),fill=color)
        txt(d,(x+23,y-23),label,26,INK,'bold')
        txt(d,(x+23,y+13),sub,18,MUTE)
    node(1182,362,'Earth departure','Refill cargo ships at the orbital depot.')
    line(d,[(1182,374),(1182,414),(1556,414)],DIM,2)
    for x in (1196,1556):
        line(d,[(x,414),(x,455)],DIM,2)
        arrow(d,(x,455),pi/2,TEAL,10)
    txt(d,(1180,472),'Direct freight',27,INK,'bold')
    wrap(d,(1180,515),f"{M['earth_to_NRHO_net_per_seed_t']:.2f} t of bus, lander and fluids.",290,19,MUTE,27)
    txt(d,(1540,472),'Lunar surface',27,INK,'bold')
    wrap(d,(1540,515),f"{M['mercury_payload_capacity_t']:g} t of factory cargo lifts from the Moon.",272,19,MUTE,27)
    for x in (1196,1556):line(d,[(x,589),(x,612),(1376,612)],DIM,2)
    line(d,[(1376,612),(1376,641)],DIM,2)
    arrow(d,(1376,641),pi/2,GOLD,10)
    node(1182,684,'High lunar staging orbit',f"{M['NRHO_departure_wet_t']:.2f} t departs for Mercury.",GOLD)
    wrap(d,(1158,752),'The encounter sequence, launch epoch and arrival speed still require a trajectory solution.',672,21,MUTE,29)
    band(d,[('Cruise allowance',f"{M['transfer_years_allowance']} years"),('Electric velocity budget',f"{M['flyby_assisted_SEP_allocation_km_s']:.1f} km/s"),('Arrival speed ceiling',f"{M['Mercury_flyby_arrival_vinf_ceiling_kms']:.2f} km/s excess"),('Capture + descent',f"{P['mission']['mercury_capture_kms']:.2f} + {P['mission']['mercury_descent_kms']:.2f} km/s")])
    footer(d,'JPL J2000 orbit dimensions, flattened to one plane. Body sizes, transfer curve and lunar inset are schematic.')
    save(im,'trajectory_map')

def schedule_plate():
    im,d=plate(6,'PROGRAM','When the factory freight arrives','Central case from the logistics ledger. Each column is one program phase. Tonnages follow the material across handoffs.')
    phases=FLIGHT['phases'];xx=299;cw=258
    y=233
    labels=['Refilling','Lunar pilot','Lunar factory','Mercury seed','First ring work','Engine support']
    for j,phase in enumerate(phases):
        x=xx+j*cw;s,e=phase['years_half_open']['central']
        txt(d,(x,y),'PHASE '+str(j),16,TEAL,'mono')
        txt(d,(x,y+26),labels[j],31,INK,'bold')
        txt(d,(x,y+76),f'{s}–{e-1}',19,DIM,'mono')
    fields=[('EARTH','Surface freight','earth_to_lunar_surface_cargo_t'),('','Direct to staging','earth_to_lunar_staging_orbit_cargo_t'),
            ('MOON','Rack to staging','moon_surface_to_staging_useful_t'),('','Outbound wet','lunar_staging_to_mercury_gross_t'),
            ('MERCURY','Seed landed','landed_Mercury_seed_this_phase_t'),('','Support landed','landed_Mercury_support_this_phase_t'),
            ('','Ring dispatch','mercury_surface_to_driver_gross_t')]
    for j,(station,label,field) in enumerate(fields):
        y=365+j*51
        if station:line(d,[(66,y-10),(1854,y-10)],RULE);txt(d,(67,y+3),station,14,TEAL,'mono')
        txt(d,(67+(92 if station else 92),y+1),label,20,MUTE,'bold')
        for i,phase in enumerate(phases):
            v=phase[field];txt(d,(xx+i*cw,y),f'{v:,.1f} t' if v else '—',21,INK if v else DIM,'mono')
    line(d,[(66,728),(1854,728)])
    txt(d,(67,750),'CENTRAL FLIGHT DATES',17,GOLD,'mono')
    dat=FLIGHT['seed_departure_years'];arr=FLIGHT['seed_arrival_years']
    txt(d,(67,783),f'{min(dat)}–{max(dat)} leave lunar orbit',33,INK,'bold')
    txt(d,(570,783),f'{min(arr)}–{max(arr)} reach Mercury',33,INK,'bold')
    txt(d,(1106,783),'2115  /  first conditional ring slot',33,INK,'bold')
    for a,b in [(460,535),(990,1070)]:
        dash(d,[(a,808),(b,808)],GOLD,6,2);arrow(d,(b,808),0,GOLD,10)
    ring=FLIGHT['mercury_to_ring']
    band(d,[('Seed receipts',f"{FLIGHT['mercury_seed_t']:g} t on Mercury"),('Ring dispatch',f"{ring['driver_gross_t']:.1f} t gross"),('Ring receipt',f"{ring['ring_useful_t']:.1f} t at {ring['orbit_AU']} AU"),('Firm engine service',f"{FLIGHT['external_firm_service_W']['engine']} W booked")])
    footer(d,'Schedule schematic. Phase columns have equal widths. Mercury dispatch and ring receipt span different years.')
    save(im,'build_sequence')
if __name__=='__main__':
    map_plate();schedule_plate()
