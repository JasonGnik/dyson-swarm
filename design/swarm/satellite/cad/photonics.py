"""Hierarchical physical cell/string assembly and thermal paint by exposed face."""
from geometry import *
from functools import lru_cache
THICK=P["selective_finish"]["dry_gauge_mm"]
PAINT="AZ410"
for row,group,n in (("MPPT fin selective finish","generator PMAD",40),("Endpoint fin selective finish","local compute host",8)):
    ROWS[row]={"name":row,"count":n,"mass_kg":n*2*THICK*DENSITY[PAINT]/1000,"unit_mass_kg":2*THICK*DENSITY[PAINT]/1000,"subsystem":group}
def sheet(w,h,windows=()):
    # Using a face with inner wires preserves sharp masks and avoids a BOP against every pad.
    outer=cq.Workplane("XY").rect(w,h).val()
    holes=[cq.Workplane("XY").center(x,y).rect(dx,dy).val() for x,y,dx,dy in windows]
    return cq.Solid.extrudeLinear(outer,holes,cq.Vector(0,0,THICK)).translate((0,0,-THICK/2))
def layer(g,row,name,w,h,p,windows=(),rot=(0,0,0)):
    g.stock(row,PAINT,sheet(w,h,windows),p,rot,name=name,finish="radiator")
@lru_cache(None)
def two_cells(last=False):
    g=Group("Terminal silicon cell pair" if last else "Bonded silicon cell pair");pitch=62.5
    holes=[(dx,yy,.9,3.2) for dx in (-22,-20) for yy in (-14,14)]
    # Tiled faces of the one continuous carrier expose the laser-opened rear-contact feedthroughs.
    for ix in range(2):
        x=(ix-.5)*pitch
        for row,material,w,t,z in [("Rear dielectric emitter","coating",pitch,.012,-.031),
            ("Blanket carrier","PI",pitch,.025,-.0125),("Cell bond pads","epoxy",60,.020,.010)]:
            g.stock(row,material,plate(w,w,t,windows=holes),(x,0,z),name=row+" with via windows")
        g.stock("Diced active cells","silicon",box(60,60,.060),(x,0,.050),finish="cells")
        g.stock("Segmented cover slips","glass",box(61,61,.050),(x,0,.105),finish="cellglass")
        for yy in (-14,14):
            for dx in (-22,-20):
                g.stock("Serpentine traces","Cu",box(.9,3.2,.105),(x+dx,yy,-.0325),name="Cell rear contact via")
            if last and ix==1:continue
            # Two parallel tabs between the positive land of this cell and negative land of the next.
            mid=(pitch-2)/2
            line=[(-.45,0),(mid-1.,0),(mid-.4,-1.6),(mid+.4,-1.6),(mid+1.,0),(pitch-2+.45,0)]
            outline=line+[(xx,zz-.06) for xx,zz in reversed(line)]
            ribbon=cq.Workplane("XZ").polyline(outline).close().extrude(1.6).val()
            g.stock("Serpentine traces","Cu",ribbon,(x-20,yy+.8,-.085),name="Formed cell interconnect")
    g.part("Bypass semiconductor block","Bypass dies with bonds","equipment",box(4,4,1),(0,18,-.65),allowance=1,finish="dark")
    # Wire bonds terminate on the input of cell 1 and the positive output of cell 2.
    g.rod("Bypass input bond","Serpentine traces","Cu",(-53.25,14,-.135),(-2,18,-.65),.16)
    g.rod("Bypass output bond","Serpentine traces","Cu",(2,18,-.65),(11.25,14,-.135),.16)
    return g
@lru_cache(None)
def row_of_cells():
    g=Group("Eighty-cell row")
    for i in range(40):g.add(two_cells(i==39),((i-19.5)*125,0,0))
    return g
@lru_cache(None)
def solar_string():
    g=Group("320-cell silicon string");row=row_of_cells()
    for j in range(4):
        y=(j-1.5)*62.5;sgn=1 if j%2==0 else -1
        g.add(row,(0,y,0),(0,0,0 if sgn==1 else 180))
        if j<3:
            for yy in (-14,14):
                a=(sgn*(2468.75-20),y+yy,-.113)
                b=(sgn*(2468.75+22),y+62.5+yy,-.113)
                g.rod("Series row return","Serpentine traces","Cu",a,b,.36)
    g.part("Encapsulated string fuse","String blocking and fuse","equipment",box(18,8,3),(-2470,90,-2),allowance=1,finish="dark")
    g.rod("Fuse input ribbon","Serpentine traces","Cu",(-2448.75,107.75,-.113),(-2461,90,-2),.50)
    return g
def populate_cassette(g,x,y):
    lo,hi=-594.,595.
    for pole,xx in [(-1,-2490.75),(1,-2469.)]:
        # 8 mm wide × 0.3 mm flat copper strip on segregated rear tracks.
        g.stock("Serpentine traces","Cu",box(8,hi-lo,.3),(xx,(hi+lo)/2,-4.0),name="Cassette rear collector bar")
        g.rod("Collector lug "+str(pole),"Serpentine traces","Cu",(xx,pole*6,-4),(-2440,pole*6,-10.1),2.1)
    for j in range(5):
        yc=(j-2)*250;g.add(solar_string(),(0,yc,0))
        for yy in (-14,14):
            g.rod("String negative terminal","Serpentine traces","Cu",(-2490.75,yc-93.75+yy,-.113),(-2490.75,yc-93.75+yy,-4),.52)
        g.rod("String fuse output","Serpentine traces","Cu",(-2479,yc+90,-2),(-2469,yc+90,-4),.52)

def coat_tile(g):
    n="Emitter finish and dielectric";land=245
    mask=[((ix-1.5)*248,(iy-1.5)*248,land,land) for ix in range(4) for iy in range(4)]
    layer(g,n,"Rack exposed plate face",1000,1000,(0,0,.6+THICK/2),mask)
    for s in (-1,1):layer(g,n,"Rack back face either side of band",1000,485,(0,s*257.5,-.6-THICK/2))
    layer(g,n,"Rack spine band finish",1000,30,(0,0,-1.35-THICK/2))
def coat_card(g):
    # Actual card occupies 35% of its footprint. Exposed thermal land includes the 65% windows.
    row="Emitter finish and dielectric";s=245;a=s*math.sqrt(.65)/2
    windows=[(ix*s/4,iy*s/4,a,a) for ix in (-1,1) for iy in (-1,1)]
    pads=[(0,-s/4),(0,s/4),(-s/4,0),(s/4,0)]
    body=sheet(s,s,windows+[(0,0,12,10)])
    g.stock(row,PAINT,body,(0,0,5.1+THICK/2),name="Paint on card grid with probe mask",finish="radiator")
    for x,y,ww,hh in windows:
        window=box(ww,hh,THICK)
        for px,py in pads:
            tool=move(box(32,32,THICK+2),(px-x,py-y,0));window=window.cut(tool)
        g.stock(row,PAINT,window,(x,y,-.025+THICK/2),name=f"Radiator paint beneath window {int(x)} {int(y)}",finish="radiator")
