"""Aft bus detail and explanatory sections."""
from plates import *
def draw():
    im,d=plate(7,'SERVICE DETAIL','The electric drive and its heat path','The aft-facing view isolates the electrical propulsion hardware. Each ion head has its own protected power processor.')
    p,s=embed(im,'service',(118,250,944,811))
    for i,(key,dx,dy) in enumerate([('ion',88,44),('ppu',74,-39),('bottle',-92,-25),('dish',-57,-46)],1):marker(d,p[key],i,(dx,dy))
    scale(d,76,842,s,1)
    line(d,[(1000,219),(1000,855)],RULE)
    for i,(h,b) in enumerate([
        ('Gridded head',f"{P['mission']['sep_heads_on']} heads thrust at {P['mission']['sep_head_kW']} kW each. Eight installed heads stay cold."),
        ('Power processor','Four feed sectors isolate individual head failures. The processor cases sit forward of the engine rings.'),
        ('Xenon storage',f"Two seven-bottle decks carry {M['sep_xenon_t']:.2f} t of xenon at departure."),
        ('Radio boom','The X/Ka antennas sit beyond the upper load ring. Mount and feed routing are illustrative.')],1):
        row=(i-1)//2;col=(i-1)%2
        note(d,1026+col*418,232+row*154,i,h,b,400)
    line(d,[(1026,549),(1852,549)],RULE)
    txt(d,(1026,569),'WING FEATHERING',17,TEAL,'mono')
    txt(d,(1450,569),'RADIATOR SECTION',17,TEAL,'mono')
    angle=M['perihelion_sun_angle_deg']; cx,cy=1150,680
    line(d,[(cx-74,cy),(cx+67,cy)],GOLD,2);arrowpos=(cx-30,cy)
    d.polygon([(cx-30,cy),(cx-42,cy-5),(cx-42,cy+5)],fill=GOLD)
    # Sun direction is horizontal. Feathered wing normal is nearly vertical,
    # so the blanket edge appears nearly parallel to the sunlight.
    dy=65*math.tan(math.radians(90-angle))
    line(d,[(cx-68,cy+dy),(cx+68,cy-dy)],'#6d8fbc',12)
    line(d,[(cx,cy),(cx-6,cy-64)],TEAL,2)
    txt(d,(1236,cy-24),f'{angle:.1f}°',33,INK,'bold')
    wrap(d,(1026,742),'Sun angle is measured from the wing normal. Drives feather the blanket near Mercury perihelion.',368,18,MUTE,24)
    d.rounded_rectangle((1460,651,1815,701),radius=6,fill='#a7b7bd',outline='#ecdec0',width=2)
    for j in range(6):
        x=1490+j*58
        d.ellipse((x-8,666,x+8,682),fill='#5c7780',outline='#e1af7b',width=3)
    line(d,[(1460,648),(1815,648)],'#f0f0da',5)
    wrap(d,(1450,742),'Optical reflector, honeycomb panel and embedded heat pipes. Layer depths and pipe spacing are exaggerated.',399,18,MUTE,24)
    band(d,[('Installed heads',f"{count('Gridded ion head and gimbal')} on two rings"),('Thruster input',f"{M['SEP_input_kW']:.0f} kW"),('Cruise heat load',f"{M['thrusting_heat_rejection_kW']:.1f} kW"),('Radiator capacity',f"{M['radiator_net_kW']:.1f} kW modeled")])
    footer(d,'Aft hardware at one scale. Frame and appendages omitted for access. Thermal and feathering insets are schematic.')
    save(im,'propulsion_detail')
if __name__=='__main__':draw()
