"""Raster network drawing for the CAD worker; coordinates are layout pixels."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def draw_network(data,path):
    canvas=Image.new('RGB',(1800,930),'#f7f8f5')
    pen=ImageDraw.Draw(canvas)
    fonts=Path('/usr/share/fonts/truetype/dejavu')
    def label(x,y,text,size,color='#253739',bold=False):
        font=ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
        pen.text((x,y),text,font=font,fill=color)
    def box(x,y,w,title,lines,tint):
        pen.rounded_rectangle((x,y,x+w,y+100),radius=9,fill=tint,outline='#b9c7c3',width=2)
        label(x+16,y+10,title,23,bold=True)
        for i,line in enumerate(lines):
            label(x+16,y+46+23*i,line,18)
    def arrow(xa,xb,y):
        pen.line((xa,y,xb-10,y),fill='#617977',width=3)
        pen.polygon([(xb,y),(xb-12,y-6),(xb-12,y+6)],fill='#617977')
    label(42,28,'Power delivery from a collector ring',44,bold=True)
    label(45,99,'Power during a clear contact. Solar input, receiver housekeeping and user output have distinct accounting boundaries.',23)
    xs=[45,465,890,1335]
    for x,h in zip(xs,['Destination','Collector terminals','Receiving gateway','User interface']):
        label(x,179,h,22,'#486461',True)
    routes=data['links']
    for i,r in enumerate(routes):
        y=220+i*114
        names=dict(compute='Separated compute',station_demo='Station auxiliary',mercury='Mercury factory',moon='Moon factory',earth='Earth ground site')
        box(xs[0],y,355,names[r['destination']],[f"{r['requested_net_load_W']/1e6:.3g} MW requested DC"],'#e9efeb')
        box(xs[1],y,356,'1064 nm optical',[(f"{r['source_DC_W']/1e9:.3g} GW input DC" if r['source_DC_W']>=1e9 else f"{r['source_DC_W']/1e6:.3g} MW input DC"),f"{r['geometry']['design_range_AU']:.4g} AU optical path"],'#e5edf6')
        rx=r['optical_receiver']
        if 'gateway' in r:
            box(xs[2],y,375,'Optical PV → RF',[f"{rx['projected_square_side_m']/1000:,.3g} km optical face side",f"{r['gateway']['launched_rf_W']/1e6:.3g} MW RF launched"],'#f2eadf')
            box(xs[3],y,420,'2.45 GHz rectenna',[f"{r['final_hop_m']/1000:,.0f} km last hop",f"{r['surface_or_station_receiver']['projected_square_side_m']/1000:.3g} km RF face side"],'#e4efe9')
        else:
            box(xs[2],y,375,'Optical PV',[f"{rx['projected_square_side_m']} m optical face side",f"{rx['incident_W']/1e6:.3g} MW intercepted"],'#f2eadf')
            box(xs[3],y,420,'Local DC bus',['Conditioned electricity to load'],'#e4efe9')
        arrow(xs[1]+356,xs[2]-4,y+50)
        arrow(xs[2]+375,xs[3]-4,y+50)
    pen.line((45,812,1755,812),fill='#b9c7c3',width=2)
    label(45,832,'Passive Shkadov cap',23,bold=True)
    label(45,870,'0 W propulsion feed at 0.688 AU',22)
    label(775,832,'Conditional coronal research branch',23,bold=True)
    label(775,870,'Separate 200 MHz payload  →  open coronal column. Baseline allocation 0 W.',22)
    canvas.save(path)
