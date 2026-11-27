"""MOON critical-section mass allocations upgrade a weighed parent to its children."""
from ledger import close, leaf

SOURCE='moon/notes/cad_spec.md#critical-physical-sections'
PLATE_URL='https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1014/Kaiser_Aluminum_2219_Sheet_Coil_and_Plate.pdf'
# Lower bounds from 2219 composition limits. The remaining fraction stays unassigned.
# Al is the remainder after *upper* limits on all impurities/alloying elements.
MAX_NON_AL=sum([.20,.30,6.8,.40,.02,.10,.10,.15,.25,.15])/100
ALLOY={'Al':1-MAX_NON_AL,'Cu':.058,'Mn':.002,'Ti':.0002,'V':.0005,'Zr':.001}
ALLOY['2219 composition tolerance']=1-sum(ALLOY.values())

SECTIONS={
    'Laminated cell wing': [('cells and coverglass',1,15,'Si cells and coverglass'),('films and adhesive',1,7,'polymer laminate'),
                            ('traces and bypasses',1,4,'Al traces and diode packages')],
    'Twin test cartridge and furnace': [('insulated liner',2,35,'refractory and insulation'),('electrodes and feeds',1,25,'Mo, Ir-facing and feeds'),
                                       ('shields and heaters',1,70,'thermal shields and Mo heater'),('hood and tap',1,45,'gas hood and tap'),
                                       ('cooled frame and jacket',1,115,'frame and coolant jacket')],
    'Batch glass kiln and press':[('crucible and liner',1,100,'refractory hot face and liner'),('insulation and heater',1,105,'insulation and Mo elements'),
                                 ('press',1,155,'mechanical press'),('frame and transfer hardware',1,240,'frame and transfer hardware')],
    'Oxygen buffer sphere':[('welded hemisphere',2,109.25/2,'2219 Al alloy'),('boss and doubler',1,8,'pressure fittings'),
                           ('clean valves and regulator',1,7,'oxygen-compatible metal and seals'),
                           ('relief and transducer',1,5,'pressure protection and instrumentation'),
                           ('mounting cradle',1,14,'structural cradle'),('tubing, harness and allowance',1,6.75,'tube and wiring')],
    'Sealed coupon deposition bench':[('chamber and lock',1,155,'vacuum chamber'),('sources and masks',1,105,'Si source and masks'),
                                      ('heated platen',1,65,'heated substrate table'),('pumps',1,115,'dry and high-vacuum pumps'),
                                      ('handler and supports',1,100,'mechanical handling and supports')]
}
for temperature in ('Warm','Cold'):
    SECTIONS[temperature+' radiator tile and header']=[
        ('radiating face and tubes',1,54,'Al'),('header and frame',1,22,'header and frame'),
        ('coating, fittings and mounts',1,14,'high-emittance coating and attachment hardware')]


def expand(rows):
    out=[]
    for r in rows:
        entries=SECTIONS.get(r['part'],[])
        # R1 reference and R2 may have different unit sizes. Only reuse a detail at identical mass.
        if not entries or abs(sum(n*w for _,n,w,_ in entries)-r['unit_mass_kg'])>1e-8:
            out.append(r)
            continue
        for name,n,each,material in entries:
            chem=ALLOY if material=='2219 Al alloy' else None
            out.append(leaf(r['subsystem'],r['assembly']+' / '+r['part'],name,n*r['count'],
                            each,material,SOURCE,body=r['source_body_mass_fraction'],chem=chem,mjkg=r['production_MJ_per_kg'],
                            energy_basis=r['energy_basis'],unit='piece' if n>1 else 'assembly'))
    close(sum(r['total_mass_kg'] for r in rows),sum(r['total_mass_kg'] for r in out),'MOON nested bill')
    return out
