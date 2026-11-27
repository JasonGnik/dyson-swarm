"""Scale sketches of nominal geometry only. No plume or landing simulation."""
from plates import *
def draw():
    im,d=plate(8,'CLEARANCES','Clearance in cruise and at touchdown','Two geometric checks on the concept layout. Flight acceptance still needs plume data, mass properties and landing dynamics.')
    txt(d,(67,226),'01    BUS AFT CLEARANCE',19,TEAL,'mono')
    txt(d,(1043,226),'02    LANDER SUPPORT POLYGON',19,TEAL,'mono')
    line(d,[(987,224),(987,836)],RULE)
    # Side section looking along the deployed span. x on sheet is bus Y.
    scale_m=23;cx,cy=507,484
    def side(y,z):return (cx+y*scale_m,cy-z*scale_m)
    def box(a,b,fill,outline=None):d.rectangle([side(a[0],b[1]),side(b[0],a[1])],fill=fill,outline=outline,width=2)
    y_rad=CHORD/2+1
    rw,rl,rt=dims('Shadowed radiator panel');rd,rh=dims('Gridded ion head and gimbal')
    for sign in [-1,1]:
        y=sign*y_rad
        line(d,[side(y,1.1),side(y,1.1-rl)],INK,4)
        line(d,[side(0,1.1),side(y,1.1)],DIM,2)
    box((-CHORD/2,3.4),(CHORD/2,3.50),'#7997bb')
    box((-SPINE_D/2,0),(SPINE_D/2,SPINE_H),'#52616d',DIM)
    for k in range(7):
        y=(k-3)*(THRUST_OD/7)
        box((y-rd/2,-rh),(y+rd/2,0),'#627e87',MUTE)
    r=THRUST_OD/2+rd/2;gap=y_rad-rt/2-r;drop=rl-1.1-rh
    for sign in [-1,1]:
        dashpts=[side(sign*r,-rh),side(sign*y_rad,1.1-rl)]
        for j in range(0,28,2):
            px=np.array(dashpts[0]); path=np.array(dashpts[1])-px
            line(d,[tuple(px+path*j/28),tuple(px+path*(j+1)/28)],GOLD,2)
    txt(d,(116,306),'PV bank in edge view',24,INK,'bold')
    line(d,[(254,341),side(-8,3.45)],DIM)
    txt(d,(574,300),'Bus spine',24,INK,'bold')
    line(d,[(603,337),side(1.7,5.5)],DIM)
    txt(d,(286,569),'Geometric limit rays',22,GOLD,'bold')
    txt(d,(76,701),'Outboard radiator',24,INK,'bold')
    line(d,[(160,688),side(-y_rad,-5.7)],DIM)
    txt(d,(564,701),'Outboard radiator',24,INK,'bold')
    line(d,[(749,688),side(y_rad,-5.7)],DIM)
    scale(d,81,815,scale_m,5)
    # Landed plan view. The centered cross identifies the geometric reference only.
    x,y,sm=1312,532,43;rfoot=FOOT/2
    pts=[(x+rfoot*sm*math.cos(i*math.pi/3),y+rfoot*sm*math.sin(i*math.pi/3)) for i in range(6)]
    d.polygon(pts,fill='#23323b',outline=TEAL,width=2)
    rr=dims('Primary deck and cargo rails')[0]*sm/2
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=DIM,width=2)
    for a,b in pts:
        d.ellipse((a-8,b-8,a+8,b+8),fill=GOLD,outline=INK,width=1)
    line(d,[(x-11,y),(x+11,y)],INK,2);line(d,[(x,y-11),(x,y+11)],INK,2)
    line(d,[(x,y-6),(x,y-rfoot*sm*math.cos(math.pi/6))],GOLD,2)
    txt(d,(x+15,y-106),f'{rfoot*math.cos(math.pi/6):.2f} m',19,GOLD,'mono')
    txt(d,(1547,369),'Six foot centers',27,INK,'bold')
    wrap(d,(1547,411),'The hexagon bounds the nominal support area on level ground.',285,19,MUTE,27)
    txt(d,(1547,524),'Deck center',27,INK,'bold')
    wrap(d,(1547,566),'A measured center of mass must project inside the support polygon. Pad settlement shifts the boundary.',290,19,MUTE,27)
    scale(d,1048,815,sm,2)
    angle=math.degrees(math.atan2(gap,drop))
    band(d,[('Head edge to radiator plane',f'{gap:.1f} m lateral'),('Reference ray to aft axis',f'{angle:.0f}° geometric limit'),('Deployed foot circle',f'Ø {FOOT:g} m'),('Level-ground inradius',f'{rfoot*math.cos(math.pi/6):.2f} m')])
    footer(d,'Separate drawing scales. Thin edges and marker sizes enlarged. Dashed rays show geometry. Actual plume spread and CoM are unknown.')
    save(im,'clearance_detail')
if __name__=='__main__':draw()
