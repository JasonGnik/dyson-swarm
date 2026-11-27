"""Scene selection, engineering datums, camera directions and physical scale bars."""
from sections import *

def bus_cutaway():
    g=Group('Hub service cutaway')
    # The yoke arms extend to 3.875 m. Remove them at the frame boundary in this section.
    orig=bus(True,industrial=True)
    for s in orig.shapes:
        if 'Yoke' in s.name or abs(s.matrix[1,3])>1.0: continue
        if s.name=='Thermal shield' and s.matrix[2,3]>0: continue
        g.shapes.append(s)
    return g

def assembly(name):
    if name in ['hero','exploded']:
        return article(host=True,explode=name=='exploded')
    if name=='pilot_host': return article('III-V',host=True)
    if name=='mppt_fin': return stage()
    if name in ('witness_source','witness_receiver'):
        whole=wireless();g=Group(name)
        for shape in whole.shapes:
            if (shape.matrix[0,3] < .5) != (name=='witness_source'): continue
            if name=='witness_source' and shape.name=='Opal diffuser':
                shape.matrix[0,3]+=.037
            g.shapes.append(shape)
        return g
    if name=='generator': return article()
    if name=='pilot': return article('III-V')
    if name=='compute_host':
        g=Group('Attached host assembly');g.add(bus(industrial=True));add_host_root(g);l=leaf()
        for s in [-1,1]:g.add(l,(0,s,0),0 if s==1 else 180)
        return g
    if name=='detail_radiator': return thermal()
    if name=='cutaway_pv_stack': return pv_section()
    if name=='industrial_hub':return bus_cutaway()
    if name=='detail_bus_avionics_propulsion':return pod(section=True)
    if name=='detail_transmitter': return wireless()
    if name=='stowed':
        g=Group('G, U1 and U2 during unpacking')
        for label,y in [('G',3.4),('U1',0),('U2',-3.4)]:
            g.add(rack(label),(0,y,0))
        g.add(reference(),(2.24,-3.65,0));return g
    if name=='swarm_patch':
        g=Group('Near-neighbor slot glyph');add_control(g,lod=True)
        w=Group('Solar wing glyph')
        w.box('Silicon blanket','pv',(L/2,0,0),(L,W,.02))
        for j in range(6):
            w.box('Station seam','al',(j*CL,0,.022),(.055,W,.04))
        for sx in [-1,1]:
            for sy in [-1,1]:
                oriented(g,w,(sx*XROOT,sy*YC,0),sy*CANT,0 if sx>0 else 180)
        g.box('Hub','trim',(0,0,0),HUB)
        return g
    raise ValueError(name)

# Camera coordinates are unitless directions looking toward the origin.
# Anchors strictly in model coordinates (m). Short callout offsets are selected on the plate.
CAM={
'hero':(.61,-1.24,1.03),'exploded':(.56,-1.4,.88),'generator':(.61,-1.24,1.03),'pilot':(.61,-1.24,1.03),
'compute_host':(1.2,-.62,.53),'cutaway_pv_stack':(.65,-1.20,.61),
'detail_radiator':(.65,-1,1.13),'detail_transmitter':(-.32,-1,.41),
'detail_bus_avionics_propulsion':(.67,-1.14,1.15),'stowed':(1.55,-.80,.87),'swarm_patch':(.73,-1,.96)}
ANCH={
'hero':[(14,-YC,0),(-6,YC,0),(0,0,.46),(0,11.5,.6)],
'exploded':[(20,-5.7,2.3),(14.9,-8.8,-1.1),(-12.2,5.7,-1.35),(0,10,1)],
'generator':[(15,-YC,0)],'pilot':[(15,-YC,0)],
'compute_host':[(0,12.5,1.5),(.35,1.5,1.8),(.045,8,0),(0,-10,-1.4)],
'cutaway_pv_stack':[(.03,.003,.060),(-.037,.003,.045),(.045,-.013,.03),(0,.004,.017),(-.05,-.024,0)],
'detail_radiator':[(.372,-.372,.19),(.40,.38,.046),(-.463,.23,.003),(-.48,-.31,.026)],
'detail_transmitter':[(0,0,0),(1,0,0),(2,-.12,0),(2,.06,.10)],
'detail_bus_avionics_propulsion':[(0,-.38,.09),(.48,-.39,-.12),(-.42,.04,.24),(.92,-.68,-.02)],
'stowed':[(.10,3.56,1.5),(-1.33,-.02,1.44),(.89,-3.4,1.28),(2.24,-3.65,1.61)],
'swarm_patch':[(0,0,0),(0,0,0),(0,0,0)]}

CAM.update(pilot_host=CAM['hero'],mppt_fin=(.77,-1,-.62),witness_source=(1,-.67,.55),witness_receiver=(-1,-.58,.35))
ANCH.update({k:[] for k in ('pilot_host','mppt_fin','witness_source','witness_receiver')})

CAM['industrial_hub']=CAM['detail_bus_avionics_propulsion']
ANCH['industrial_hub']=[]
ANCH['detail_bus_avionics_propulsion']=[(-.15,0,-.25),(0,.20,-.29),(.84,-.13,-.29),(0,0,.09)]
ANCH['hero']=[(14,-YC,0),(VANE_CX,VANE_Y[0],0),(0,0,MAST[0]),(0,11.5,.6)]

# Place callouts on the camera-facing edges so upper layers cannot hide their targets.
ANCH['cutaway_pv_stack']=[(.03,.003,.060),(-.037,-.028,.045),(.045,-.028,.030),(0,-.028,.017),(-.05,-.029,0)]
