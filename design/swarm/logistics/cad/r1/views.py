"""Camera scenes and annotation anchors, in shared CAD metres."""
from detail import *
from geometry import xy
WORK.mkdir(exist_ok=True)
bom=load(EXPORT/'cad_bom.json')
if bom['inputs_sha256']!=hashes():
    raise SystemExit('Designer inputs changed. Regenerate build.py before drawing.')
bus=['spine','drives','ion','processors','xenon','radiators','utility','dish','blankets']
land=['deck','fuel','oxid','descent','helium','legs','landerav','landwings','hoist']
ST=str(EXPORT/'seed_transporter.glb')
AS=str(EXPORT/'lunar_ascent.glb')
FL=str(WORK/'fleet.glb')
def spec(file,groups=None,base=(0,0,0),moves=None):
    return dict(file=file,groups=groups,base=base,moves=moves or {})
def camera(direction,assets,anchors,**opts):
    return dict(direction=direction,assets=assets,anchors=anchors,**opts)
scale_x=71
fleetpos={'cargo':(-66,0,0),'tanker':(-51,0,0),'hls':(-36,0,0),
          'package':(57,0,0),'human':(68,0,0)}
moves={'ion':(0,0,-2.1),'processors':(0,0,-1.35),'xenon':(0,0,2.1),
       'dish':(0,0,2.85),'blankets':(0,0,3)}
landmoves={'descent':(0,0,-1.7),'helium':(0,0,.8),'oxid':(0,0,1.1),
           'deck':(0,0,2.0),'landwings':(0,0,2),'landerav':(0,0,2),'hoist':(0,0,2)}
views={
 'hero':camera((.56,-1.32,.90),[spec(ST)],{
    'wing':(-18,-PITCH*2.5,3.48),'thermal':(1,-(CHORD/2+1),-3.1),
    'payload':(1,-2.68,PAY+5.7),'shield':(1.6,-1.8,TOP+.49),'dish':(3.65,-2.5,6.2),
    'sun':(0,0,TOP+1),'thrust':(0,0,-.8)}),
 'exploded':camera((.31,-1.8,.61),[
     spec(AS,base=(-21,0,.1),moves={'ascentengine':(0,0,-1.2),'ascenttank':(0,0,1.25)}),
     spec(ST,[g for g in bus if g!='radiators'],(-7,0,0),moves),spec(ST,land,(7,0,-LAND_Z+1.5),landmoves),
     spec(ST,['rack','payload','shield'],(20,0,-PAY),{'shield':(0,0,1.6)})],{
     'ascent':(-21,0,5),'ion':(-7,-2.9,-2.8),'xenon':(-7+XE_RADIUS*.78,-XE_RADIUS*.63,6.77),
     'descent':(8,-2.1,.05),'oxid':(8.36,-1.36,HI-LAND_Z+2.6),'rack':(20,-2.68,9),
     'ascentbase':(-21,0,-1.25),'busbase':(-7,0,-3),'landbase':(7,0,-.30),'rackbase':(20,0,-.1)}),
 'section':camera((.45,-1.7,.46),[spec(ST,land,(-4.9,0,-LAND_Z)),
              spec(ST,['rack','payload'],(6.9,0,-PAY))],{
     'fuel':(-4.9-1.36,-1.36,LO-LAND_Z),'oxid':(-4.9+1.36,-1.36,HI-LAND_Z),
     'helium':(-4.9,-2.64,(HI+LO)/2-LAND_Z),'descent':(-4.9-2.30,0,.34),
     'vessel':(6.9-1.0,-2.55,1.1),'hold':(6.9+2.66,-2.66,9.6)},
     cut={'plane_y':-(TANK_D+.07)/2,'xmid':-4.9,'d':TANK_D,
          'id':spec_values(r'Mercury tank inner diameter ([\d.]+) m')[0],
          'lo':LO-LAND_Z,'hi':HI-LAND_Z}),
 'fleet':camera((.015,-1,.092),[spec(FL,moves=fleetpos),spec(ST,base=(8,0,dims('Shadowed radiator panel')[1]-1.1+.06))],{
     **{k:(p[0],0,0) for k,p in fleetpos.items()},'shipref':(-66,0,SHIP_H),'bus':(8,0,.10)}),
}
(WORK/'views.json').write_text(json.dumps(views,indent=2))
views['service']=camera((.57,-1,-1.10),[spec(ST,['ion','processors','xenon','utility','dish','blankets'])],{
    'ion':(2.56,-2.39,-.80),'ppu':(1.62,-.94,1.05),
    'bottle':xy(XE_RADIUS,6,7,2.55,math.pi/14),'dish':(-3.65,-2.50,6.20)})
(WORK/'views.json').write_text(json.dumps(views,indent=2))
