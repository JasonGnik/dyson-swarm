from matplotlib import patches as mp
from style import *

def element(d):
    g=d.g; pilot=d.pilot; parts=d.parts
    p=Plate('FLIGHT HARDWARE','Inside one Mercury-built generator',
        'Four solar wings feed the computer. Reflective tip vanes steer with sunlight, with magnesium thrusters available for corrections.',
        'Source  ·  COL industrial_generator.json, element.json and hosts.json  ·  Plan-view schematic; root spacing, hub and detail symbols enlarged.')
    # A folded blanket cassette is subdivided into a 5-by-5 wing array.
    root_count=parts['Wing root gimbal and bearing']['count']
    num_cassettes=parts['Blanket carrier']['count']
    cells=int((num_cassettes/root_count)**.5)
    assert cells*cells*root_count==num_cassettes
    p.text(55,221,'DEPLOYED PLAN VIEW',16,TEAL,mono=True)
    L=304;B=L/4; y1=374;y2=470;left=86;right=495
    for xx in (left,right):
        for yy in (y1,y2):
            p.rect(xx,yy,L,B,'#254d61',TEAL,1.15)
            for i in range(1,cells*4):
                u=xx+L*i/(cells*4)
                p.line([(u,yy),(u,yy+B)],TEAL if i%4==0 else '#396679',.85 if i%4==0 else .42)
            for j in range(1,cells):
                v=yy+B*j/cells
                p.line([(xx,v),(xx+L,v)],'#6b9ca9',.61)
            # Sun-facing cells and the perimeter spars share a single plane in this projection.
            for v in (yy,yy+B):p.line([(xx,v),(xx+L,v)],'#bad7d8',1.5)
            root=xx+L if xx==left else xx
            mid=yy+B/2
            p.line([(root,mid),(421 if xx==left else 467,461)],AMBER,3.3)
            p.dot(root,mid,5,AMBER)
    p.rect(420,438,49,49,'#a9c1c9',INK)
    p.rect(429,450,30,25,DARK);p.dot(444,463,5,TEAL)
    # The customer heat sheets stand edge-on to sunlight on opposite sides of the hub.
    for y0,end_y in [(309,438),(487,616)]:
        p.rect(440,y0,8,end_y-y0,'#406c63',TEAL)
        for yy in range(y0+8,end_y,10):p.line([(440,yy),(448,yy)],TEAL,.65)
    p.line([(434,459),(434,423),(440,423)],TEAL,1.6)
    for tip,sgn in [(left,-1),(right+L,1)]:
        for yy in (y1+12,y1+B-12,y2+12,y2+B-12):
            p.line([(tip,yy),(tip+sgn*14,yy)],DIM,.9)
            p.rect(tip+sgn*21-6,yy-6,12,12,'#a8c0ca',INK)
    # The two pods extend above and below the PV plane and overlap in plan.
    for xx in (430,456):p.dot(xx,463,5,AMBER,INK)
    def call(points,title,sub,x,y,color=INK):
        p.line(points,MUT,1);p.dot(*points[0],3.7,TEAL)
        p.text(x,y,title,22,color,bold=True);p.text(x,y+27,sub,18,DIM)
    call([(207,392),(207,340),(89,340)],'Silicon blankets','Turn light into electricity.',85,282)
    call([(820,386),(820,340),(607,340)],'Reflective tip vanes','Steer by changing the light pressure.',495,284)
    call([(171,543),(171,590),(84,590)],'Tensioned frame','Keeps the thin sheets flat.',84,620)
    call([(456,463),(479,600),(496,600)],'Magnesium pods','Above and below the hub; offsets enlarged.',493,626)
    call([(444,612),(422,673),(336,673)],'Computer & radiator leaves',
         'Two edge-on sheets carry the chips and radiate their heat.',336,699,TEAL)
    p.line([(847,221),(847,740)],GRID)
    x=880
    p.text(x,226,'INDUSTRIAL GENERATOR',17,TEAL,mono=True)
    p.text(x,278,f'{fmt(g["area_m2"])} m²',45,INK,bold=True)
    p.text(x,322,f'{root_count} wings   ·   {num_cassettes} replaceable blankets',22,DIM)
    for i,(label,val) in enumerate([('Current-grade wet mass',f'{g["mass_kg"]:,.1f} kg'),('Peak electrical output',power(g['P_electric_W'])),
                     ('Power at the computer',power(g['P_named_load_W'])),('Localized wet mass',f'{d.local["mass_kg"]:,.1f} kg')]):
        yy=385+51*i;p.text(x,yy,label,22,DIM);p.text(1384,yy,val,24,TEAL,bold=True,ha='right');p.line([(x,yy+26),(1384,yy+26)],GRID,.7)
    alt=d.inputs['architecture/out/dawn_dusk.json']['altitude_km']
    p.text(x,615,f'Near-Earth pilot · {alt:g} km dawn–dusk orbit',24,BLUE,bold=True)
    p.text(x,679,f'{pilot["baseline_PV"]} cells  ·  {pilot["mass_kg"]:,.1f} kg wet\n{power(pilot["P_electric_W"])} peak in sunlight at {pilot["orbit_radius_AU"]:g} AU.',22,DIM)
    wing_len=g['aperture_m'];wing_w=g['area_m2']/root_count/wing_len
    p.text(54,794,f'Each wing is {wing_w:g} × {wing_len:g} m. The quoted {wing_len:g} m aperture is the side of a square with the same total area as the four wings.',20,DIM)
    p.compare(f'{d.q["live_elements"]} industrial flight articles commissioned', f'{parts["Vane reflective foil"]["count"]} steering vanes · {parts["Mg propulsion head"]["count"]} Mg pods · {g["materials_by_mass_kg"].get("Xe",0):g} kg xenon')
    p.save('diagram_one_element')
