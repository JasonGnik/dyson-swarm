"""R2 camera plan; xyz metres in the assembled orientation."""
from geometry import *
if load(EXPORT/'cad_bom.json')['inputs_sha256'] != hashes():
    raise SystemExit('R2 sources changed. Run build.py before rendering.')
def asset(n,groups=None,at=(0,0,0),moves=None):
    directory=WORK if n in ('public_fleet','tank_sections','rack_detail') else EXPORT
    return dict(file=str(directory/(n+'.glb')),groups=groups,base=at,moves=moves or {})
def view(direction,assets,anchors,**opts):return dict(direction=direction,assets=assets,anchors=anchors,**opts)
tags=[f's{i}' for i in range(1,7)]
land=['landtank','landengine','platform','gear','cargo','cabinet','drawers','cranes','arrays']
n='seed_transporter';z=STATION_Z[-1]
mo={t:(i*9.5,0,i*1.8) for i,t in enumerate(tags)}
mo.update({t:(57,0,10.8) for t in land})
shippos={'cargo':(-66,0,0),'tanker':(-51,0,0),'depot':(-37,0,0),'hls':(-22,0,0),'falcon':(48,0,0),'heavy':(59,0,0),'human':(75,0,0),'orion':(70,0,0)}
views={
'hero':view((.80,-1.95,1.05),[asset(n,at=(-21,0,0)),asset('staging_station',at=(21,2,12)),
    asset('tank_sections',['hydro'],(16,-12,21)),asset('public_fleet',['tanker'],(50,15,0))],
    {'stack':(-21,-STAGE_R[0]*.85,5),'station':(21,-8,10.4),'loose':(13,-12,25),'tanker':(50,10.5,28),'lander':(-21,-LAND_R,z+4)}),
'exploded':view((.40,-1.85,.72),[asset(n,moves=mo)],
    {f's{i+1}':(i*9.5,-r*.86,zz+i*1.8+3) for i,(r,zz) in enumerate(zip(STAGE_R,STATION_Z))}),
'section':view((.55,-1.50,.44),[asset('tank_sections')],{'h2':(-3,0,HY_L-HY_D/2-.06),'lox':(-3,0,OX_D/2+.06),
     'store':(3,0,ST_L-ST_D/2-.06),'valve':(3+.40*ST_D,.31*ST_D,.46*ST_L),'isolate':(3,0,-.26)},section=True),
'workshop':view((.68,-1.65,.87),[asset('landing_platform')],{'battery':(0,3.5,7.2),'crane':(3.15,1.9,7),
    'mill':(-6.7-2*2.9,-5,1),'feet':xy(HAND['stability_half_foot_base_m'],4,6,.12)}),
'power':view((.57,-1.25,.93),[asset('lane_service_unit',at=(-8,-17,0)),asset('lane_service_unit',at=(8,34,0))],
    {'solar':(-8-16,-17-4,0),'host':(-8,-17-15,-5.5),'feed':(-8+.4,-17,-1.7),'pod':(-8,-17-1.9,-9.7)}),
'service':view((.55,-1,-.8),[asset('sep_pod')],{'heads':(.56,-.57,-1.2),'xe':(-1.02,-.51,.32),'leaf':(-4.9,0,.4),'pump':(1.65,0,0)}),
'feeder':view((1,-1,.41),[asset('stand_off_service')],{'wing':(12,-3.8,0),'root':(0,0,-.48),'rack':(0,-10,-102.5),'feed':(.26,0,-48)}),
'fleet':view((.016,-1,.10),[asset('public_fleet',list(shippos),moves=shippos),asset(n,at=(9,0,0)),asset('paired_freight',at=(35,0,0))],
    {**{k:(a[0],0,0) for k,a in shippos.items()},'transporter':(9,0,0),'crates':(35,0,0)}),
'legacy':view((.56,-1.32,.90),[dict(file=str(HERE/'r1/exports/seed_transporter.glb'),base=(0,0,0),groups=['spine','radiators','ion','drives'],moves={})],
    {'plane':(1,-15,-3),'head':(1,-3,-.80)}),
'pilot':view((.64,-1.30,.76),[asset('near_earth_service')],{'solar':(16,-4,0),'host':(0,12,-5.52),'feed':(.4,0,-1.7),'battery':(.43,-.45,-3.92)})}
views['port']=view((.68,-1.4,.82),[asset('optional_port',moves={'exporter':(-12,-3,0)}),asset('optional_receiver',at=(21,0,3))],{'pad':(1,-3,.3),'crane':(-3,-6,2.6),'lift':(-10.1,-16,6),'receiver':(21,0,4)})
views['rack']=view((.85,-1.25,.46),[asset('rack_detail')],{'board':(.45,-.17,.18),'rail':(.11,.46,-.15)})
views['feeder']['roll_deg']=68
(WORK/'views.json').write_text(json.dumps(views,indent=2))
