"""Child-level purchases and machining input. No elemental proxy for a purchased SKU."""
import csv
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent
# Assumed finished chemistry, gross-to-finished yield and route for local manufacture.
MATERIAL={
 "AlMg":({"Al":.97,"Mg":.025,"Si":.005},.87,"cast, roll or machine and inspect"),
 "Al99":({"Al":.995,"Si":.005},.90,"refine, draw and resistance test"),
 "FeSi":({"Fe":.985,"Si":.015},.80,"cast, grind and inspect"),
 "Alumina":({"Al":.52925,"O":.47075},.84,"grade oxide, press and sinter"),
 "Magnesia":({"Mg":.603,"O":.397},.82,"separate oxide and sinter"),
 "Silica":({"Si":.4674,"O":.5326},.85,"purify, draw or cast glass"),
 "Si":({"Si":1},.65,"zone refine, deposit and electrically bin")}
# Dedicated replaceable kits; assumed calendar lives at 3500 productive hours per year.
WEAR={
 'mine':('bearing and cutting insert',9,3500,7), 'refinery':('hot-face seal and electrode insert',14,2500,6),
 'fab':('die bearing mask and contact kit',6,3800,6),'assembly':('optical fiducial actuator and filter',4,5500,8),
 'power':('drive contacts and protection',1.1,9500,8),'thermal':('seal film and fluid cartridge',1.5,10000,8),
 'general':('spindle bearing or calibrated electronics',8,6500,8),'civil':('alignment and service fittings',1,12000,12),
 'port':('load-cell and lift bearing kit',5,6500,8),'reserve':('seal and leak witness',1.5,8500,10)}
WEAR_ARTICLES=[
 'drum teeth and drive bearing','cart track pin and dust seal','jaw inserts and eccentric bearing','feeder belt and load-cell flexure',
 'retort hot seal and condenser filter','anode insert and liner patch','bus contact and switching module','tap plug and caster seal',
 'zone source and vacuum seal','gas-trap filter and oxygen-compatible valve seat','roll bearings and gap encoder',
 'deposition mask and feed nozzle','bond tool and optical fiducial','die insert and seam wheel','draw die and cutter edge',
 'filter cartridge and pump shaft seal','test socket and inspection lamp','robot joint bearing and encoder',
 'chamber flange gasket and thermometry coupon','fold-hinge pad and fixture gauge','lamp and leak-reference cartridge',
 'PV gimbal connector and position pickup','DC switch contact and fuse','battery management board and bus fuse',
 'trunk contactor and insulation sleeve','hot manifold seal and emissivity repair film','cold-loop seal and radiator repair film',
 'pump face seal and accumulator fluid','reflective film and coupling seal','spindle bearing and position encoder',
 'reference sensor and calibration target','clean gas filter and regulating valve','roof fastener and membrane patch',
 'crane rope and motor brake','survey alignment pin and anchor witness','cargo-door rollers and brush seal',
 'lift bearing and brake lining','calibrated load cell and checking mass','tool-crib desiccant and seal',
 'vault isolation seat and thermal switch']
def inventory():
    with (HERE/'parts.csv').open() as stream:
        out={r['item']:dict(name=r['item'],line=r['group'],count=int(r['count']),each_kg=float(r['each_kg']),
                            envelope_m=[float(r[k]) for k in ['length_m','width_m','height_m']]) for r in csv.DictReader(stream)}
    local=Counter(); purchases={}; finished=Counter(); wear={}; categories=Counter()
    for i,line in enumerate((HERE/'r2_machine_parts.tsv').read_text().splitlines()):
        if line.startswith('#'):continue
        name,items=line.split('\t')
        r=out[name]; r['id']=f'M{i:02d}'; children=[]
        for j,item in enumerate(items.split(';')):
            title,mat,m,dims=item.split('|'); m=float(m); total=m*r['count']; sku=f'{r["id"]}-{j+1:02d}'
            child=dict(sku=sku,name=title,material=mat,kg_per_machine=m,dimensions=dims)
            if mat=='P':
                purchases[sku]=total
                child.update(route='purchased finished and incoming-inspected',yield_fraction=1)
            else:
                comp,y,route=MATERIAL[mat]
                child.update(route=route,yield_fraction=y,elemental_fractions=comp)
                for el,v in comp.items():
                    local[el]+=total*v/y;finished[el]+=total*v
            categories[r['line']]+=total;children.append(child)
        assert abs(sum(x['kg_per_machine'] for x in children)-r['each_kg'])<1e-6,name
        r['children']=children
        title,unit,hours,expiry=WEAR[r['line']]; wid=r['id']+'-W'
        wear[wid]=dict(sku=wid,machine=name,subsystem=r['line'],kit=WEAR_ARTICLES[len(wear)],unit_kg=unit,
                       life_run_h=hours,shelf_yr=expiry,installed_count=r['count'],delivery_lead_yr=2)
    assert len(out)==len(wear)==40 and abs(sum(finished.values())+sum(purchases.values())-100000)<.0001
    return dict(machines=list(out.values()),purchases_kg_per_cell=purchases,finished_local_elements_kg=finished,
                local_shop_feed_elements_kg=local,net_machining_reject_kg=sum(local.values())-sum(finished.values()),
                wear=wear,line_mass_kg=categories,local_fraction=sum(finished.values())/100000)
