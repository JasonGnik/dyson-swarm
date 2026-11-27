"""Millimetre concept solids. BOM distinguishes stock volume estimates, owner allocations and fixtures."""
import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path

import build123d as b
import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / 'exports'
ACC = HERE.parents[2] / 'swarm/massdriver/accelerator'
P = yaml.safe_load((ACC/'params.yaml').read_text())
REVIEW = json.loads((ACC/'out/review.json').read_text())
# Nominal procurement densities used for geometric screens, all ASSUMPTIONS.
# kg/m3, display RGB, proposed conditional local metal on Mercury or lunar surface.
MAT = {'alloy':(2700,(.58,.69,.74),True), 'oxide':(2600,(.72,.74,.68),True),
       'steel':(7850,(.28,.37,.42),False), 'liner':(1200,(.085,.18,.22),False),
       'lock':(2700,(.90,.46,.10),False), 'instrument':(1650,(.065,.31,.33),False),
       'court':(0,(.155,.185,.20),False)}
CENTER=b.Align.CENTER
BASE=(CENTER,CENTER,b.Align.MIN)

@lru_cache(None)
def primitive(shape, dims):
    if shape=='box':
        return b.Box(*dims,align=BASE)
    if shape=='tube':
        L,W,H,t=dims
        # Rectangular section extruded vertically, open through both ends.
        return b.Box(L,W,H,align=BASE) - b.Box(L-2*t,W-2*t,H,align=BASE)
    if shape=='ported_header':
        l,w,h,t,n,pitch,channel_w,channel_h,sign=dims
        header=b.Box(l,w,h,align=BASE)-b.Box(l-2*t,w-2*t,h-2*t,align=BASE).moved(b.Location((0,0,t)))
        # End closures are integral. Slots open the channel-side wall into the gallery.
        slots=[b.Box(channel_w,4*t,channel_h,align=BASE).moved(b.Location(((i+.5)*pitch-l/2,sign*(w/2-t),h-channel_h-.5))) for i in range(int(n))]
        flange_hole=b.Cylinder(23,2*t,align=BASE).moved(b.Location((sign*-4600,0,-t)))
        return header.cut(*slots,flange_hole)
    if shape=='duct_y':
        w,l,h,t=dims
        return b.Box(w,l,h,align=BASE)-b.Box(w-2*t,l,h-2*t,align=BASE).moved(b.Location((0,0,t)))
    if shape=='duct_x':
        l,w,h,t=dims
        return b.Box(l,w,h,align=BASE)-b.Box(l,w-2*t,h-2*t,align=BASE).moved(b.Location((0,0,t)))
    if shape=='disc':
        return b.Cylinder(*dims,align=BASE)
    if shape=='ring':
        R,r,h=dims
        return b.Cylinder(R,h,align=BASE)-b.Cylinder(r,h,align=BASE)
    raise ValueError(shape)

class Drawing:
    def __init__(self,name):
        self.name=name
        self.parts=[]
        self.rows=[]
    def item(self,label,shape,dims,x,y,z,mat,rot=0):
        master=primitive(shape,tuple(dims))
        obj=master.moved(b.Location((x,y,z),(0,0,rot)))
        obj.label=label
        obj.color=b.Color(*MAT[mat][1])
        self.parts.append(obj)
        self.rows.append(dict(part=label,geometry=shape,dim_mm=list(dims),material=mat,
                              geometric_kg=master.volume*MAT[mat][0]*1e-9,
                              mercury_bulk_candidate=MAT[mat][2]))
    def finish(self,role):
        root=b.Compound(label=self.name,children=self.parts)
        assert b.export_step(root,OUT/f'{self.name}.step',write_pcurves=False)
        assert b.export_stl(root,OUT/f'{self.name}.stl',tolerance=.45,angular_tolerance=.18)
        assert b.export_gltf(root,OUT/f'{self.name}.glb',binary=True,linear_deflection=.45,angular_deflection=.18)
        grouped=[]
        for key,count in Counter((r['part'],r['geometry'],tuple(r['dim_mm']),r['material']) for r in self.rows).items():
            label,shape,dims,mat=key
            each=primitive(shape,dims).volume*MAT[mat][0]*1e-9
            grouped.append(dict(part=label,count=count,geometry=shape,dimensions_mm=dims,
                                material=mat,unit_kg=each,total_kg=count*each,
                                mercury_bulk_candidate=MAT[mat][2]))
        mass=sum(r['total_kg'] for r in grouped)
        data=dict(name=self.name,role=role,materials_density_assumptions_kg_m3={k:v[0] for k,v in MAT.items()},
                  dimensions_note='box L W H; rectangular tube L W H thickness; disc radius height; ring outer radius inner radius height',
                  # Context solids depict reserved volume rather than manufacturing stock.
                  components=grouped,geometric_kg=mass if self.name not in ('moon_court','mercury_block') else None,
                  modeled_solids=len(root.solids()),bounds_mm=list(root.bounding_box().size))
        if self.name=='mercury_block':
            import csv
            owner=list(csv.DictReader((ACC.parent/'out/blk1_terminal_parts.csv').open()))
            names=['Radiator panel envelope','Pump and shade station envelope','Isolation skid envelope','Receipt hall envelope','Handling cart envelope','Return store envelope','Trench envelope']
            items={name:r for name,r in zip(names,owner,strict=True)}
            for row in grouped:
                ref=items[row['part']]
                assert row['count']==int(ref['count_per_block'])
                row.update(unit_kg=float(ref['each_kg']),total_kg=float(ref['each_kg'])*row['count'],earth_kg=float(ref['district_earth_kg'])/6,material=ref['material'])
                del row['mercury_bulk_candidate']
            data['owner_kg']=sum(row['total_kg'] for row in grouped)
        if self.name=='moon_court':
            data['owner_kg']=9100
            data['owner_conditional_local_kg']=2*670+30*74
            data['owner_items']=[dict(item='Packing bench',count=2,unit_kg=2300),dict(item='Stillage',count=30,unit_kg=150)]

            data['source_court']='CAD2 named freight_yard STEP, including thirty stillages and two benches; inherited mass 9100 kg.'
        (OUT/f'{self.name}_bom.json').write_text(json.dumps(data,indent=2)+'\n')
        print(self.name,len(self.parts),round(mass,2),flush=True)
        return data

def tray():
    a=Drawing('lunar_tray')
    L,W,H=(v*1000 for v in P['moon_depot']['tray_m'])
    a.item('Folded sidewall','tube',(L,W,H-8,1.2),0,0,4,'alloy')
    a.item('Bottom skin','box',(L,W,1.5),0,0,2.5,'alloy')
    a.item('Lid skin','box',(L,W,1.2),0,0,H-4,'alloy')
    a.item('Top hem','tube',(L,W,2.8,8),0,0,H-2.8,'alloy')
    for x in (-173,173):
        a.item('Replaceable underside runner','box',(36,W-18,2.5),x,0,0,'liner')
        a.item('Lid stiffening strip','box',(30,W-20,3),x,0,H-7,'alloy')
    for x in (-157,157):
        for s in (-1,1):
            a.item('Side catch','box',(37,7,32),x,s*(W/2-4.7),H-38,'lock')
    for i in range(5):
        a.item('Interleaf for ceramic','box',(405,254,2),0,0,9+i*52,'liner')
    a.item('Recessed lot plate','box',(83,1,22),0,-W/2+2.1,140,'instrument')
    # Serialized strip flush to the exterior. It stays inside the max handling envelope.
    return a.finish('Depot-resident assay tray for four loose 12.5 kg glass pavers. Internal interleaves shown empty; assembled. Additional to MOON depot budget.')

def drum():
    a=Drawing('magnesium_drum')
    R=P['cargo']['drum_clear_radius_m']*1000
    H=P['cargo']['drum_clear_height_m']*1000
    a.item('Bulk Mg bin wall','ring',(R+3,R,H),0,0,115,'alloy')
    a.item('Bottom closure','disc',(R+3,5),0,0,110,'alloy')
    a.item('Removable cover','disc',(R+6,4),0,0,115+H,'alloy')
    a.item('Cover seat','ring',(R+18,R+3,10),0,0,115+H-10,'alloy')
    for z in (260,635,1005):
        a.item('Rolled external hoop','ring',(R+10,R+3,24),0,0,z,'alloy')
    for i in range(12):
        ang=i*math.pi/6
        a.item('Captive lid dog','box',(41,18,12),(R+3)*math.cos(ang),(R+3)*math.sin(ang),115+H+4,'lock',i*30)
        a.item('Dog pin','disc',(4.8,4),(R+10)*math.cos(ang),(R+10)*math.sin(ang),115+H+16,'steel')
    for x in (-320,320):
        a.item('Skid bearing strip','box',(110,790,9),x,0,0,'liner')
        for y in (-320,320):
            a.item('Skid post','tube',(90,90,90,4),x,y,9,'alloy')
        a.item('Skid load spreader','box',(155,850,11),x,0,99,'alloy')
    a.item('Lot plate','box',(132,3,65),0,-R-5,460,'instrument')
    return a.finish('Ordinary solids transport drum. Static handling envelope. In MERC cruise tare. Geometry excludes feed equipment and payload.')

def pallet():
    a=Drawing('transfer_pallet')
    for y in (-910,910):
        a.item('Longeron top flange','box',(3800,110,8),0,y,170,'alloy')
        a.item('Longeron bottom flange','box',(3800,110,8),0,y,68,'alloy')
        a.item('Longeron web','box',(3800,6,94),0,y,76,'alloy')
        for x in (-1570,0,1570):
            a.item('Contact pad','box',(190,108,9),x,y,178,'liner')
    for x in (-1780,-860,0,860,1780):
        a.item('Crossmember web','box',(7,1814,77),x,0,87,'alloy')
        a.item('Crossmember flange','box',(82,1700,6),x,0,164,'alloy')
    for x in (-1720,1720):
        for y in (-910,910):
            a.item('Ground handling foot','box',(200,155,10),x,y,0,'steel')
            a.item('Foot stanchion','tube',(105,95,58,5),x,y,10,'alloy')
            a.item('Outboard keeper base','box',(140,90,12),x,y,178,'alloy')
            a.item('Removable keeper','box',(66,20,74),x,y+math.copysign(30,y),190,'lock')
            a.item('Retained keeper pin','disc',(7.5,12),x,y,190,'steel')
    for y in (-650,650):
        a.item('Wear strip support','box',(3340,72,8),0,y,170,'alloy')
        a.item('Slip pad for cargo rack','box',(3340,68,9),0,y,178,'liner')
    a.item('Pallet serial plaque','box',(210,3,43),0,-916,100,'instrument')
    return a.finish('External rack transfer pallet after rendezvous or on surface. Two in each location. Static concept. Receiver arm, docking unit and carrier are separate.')

def footings():
    a=Drawing('surface_spreaders')
    for x in (-1720,1720):
        for y in (-910,910):
            a.item('Separate bearing pad','box',(250,250,25),x,y,-25,'oxide')
    return a.finish('One four-pad set for one ground pallet, origin at underside of pallet feet. Trial bearing stress limit. Compacted bed, level shims and attachment remain open.')

def cassette():
    c=P['cassette']
    a=Drawing('radiator_cassette')
    pitch=10000/c['revised_channels']
    h,w,t=(1000*c[k] for k in ('channel_height_m','channel_width_m','channel_wall_m'))
    face=c['face_thickness_m']*1000
    for i in range(10):
        a.item('Emitting skin strip','box',(999,10000,face),(i-4.5)*1000,0,120-face,'alloy')
    for i in range(c['revised_channels']):
        a.item('Bonded rectangular flow channel','duct_y',(w,c['active_run_m']*1000,h,t),(i+.5)*pitch-5000,0,120-face-h,'alloy')
    for y in (-4925,4925):
        a.item('Distribution header','ported_header',(10000,50,50,2,c['revised_channels'],pitch,w-2*t,h-2*t,1 if y<0 else -1),0,y,120-face-50,'alloy')
    for x in (-4990,4990):
        a.item('Side stringer','duct_y',(16,9720,85,1.5),x,0,22,'alloy')
    for y in (-4650,-2300,0,2300,4650):
        a.item('Rear rib','duct_x',(9964,25,39,1.3),0,y,120-face-h-39,'alloy')
    for x in (-4550,4550):
        for y in (-4000,4000):
            a.item('Flexure mount foot','box',(200,130,7),x,y,0,'alloy')
            a.item('Flexure mount web','box',(120,5,120-face-h-7),x,y,7,'steel')
    for x,y in ((-4600,-4925),(4600,4925)):
        a.item('Coolant interface flange','ring',(65,23,12),x,y,57.55,'steel')
        for i in range(6):
            angle=i*math.pi/3
            a.item('Flange bolt head','disc',(5.5,4),x+53*math.cos(angle),y+53*math.sin(angle),53.55,'steel')
    return a.finish('Back-face assembly layout, per one 400 kg BLK1 cassette. Port deburring, flow distribution, face joints, braze, optical coating and vacuum leak qualification remain open.')

def surface():
    a=Drawing('moon_court')
    yard=b.import_step(HERE.parent/'moon/exports/freight_yard.step')
    yard.label='CAD2 packing benches and thirty stillages'
    a.parts.append(yard)
    bb=yard.bounding_box()
    a.item('Court extent only','box',(32000,18000,90),0,0,-100,'court')
    a.finish('One Connecting Ridge campus freight court, flat local datum. CAD2 installed inventory. Court boundary is a context marker.')
    a=Drawing('mercury_block')
    for bank in range(20):
        col,row=bank%5,bank//5
        x0,y0=col*75000,row*65000
        for i in range(20):
            x=x0+(i%5)*12000
            y=y0+(i//5)*12000
            a.item('Radiator panel envelope','box',(10000,10000,120),x,y,1000,'oxide')
        for i in range(4):
            a.item('Pump and shade station envelope','box',(6000,4000,3000),x0+i*13500,y0+46200,0,'instrument')
    for i in range(2):
        a.item('Receipt hall envelope','box',(24000,12000,6000),i*38000,-27000,0,'alloy')
        a.item('Return store envelope','box',(12000,8000,5000),i*38000+86500,-27000,0,'oxide')
    for i in range(4):
        a.item('Isolation skid envelope','box',(3000,2000,2000),i*13000+155000,-27000,0,'lock')
        a.item('Handling cart envelope','box',(5000,3000,2000),i*11500,-13800,0,'instrument')
        a.item('Trench envelope','box',(50000,1000,1000),i*55000+15000,-6500,-1000,'court')
    return a.finish('One BLK1 utility block. Individual item envelopes on assumed local grade. Capital 276 t/block per owner; exclusive of site preparation and external services.')

if __name__=='__main__':
    tray()
    drum()
    pallet()
    cassette()
    footings()
    surface()
