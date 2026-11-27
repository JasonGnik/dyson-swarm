"""Installed line items. Geometry and packaging allocations are engineering assumptions.
Mixes count elemental metals and a few purchased compounds without decomposing them twice.
"""
import math
from collections import Counter

AL = {'Al': .97, 'Mg': .02, 'Si': .01}
TI = {'Ti': .90, 'Al': .06, 'V': .04}
CFRP = {'C': .67, 'resin': .33}
STEEL = {'Fe': .70, 'Cr': .18, 'Ni': .12}
GLASS = {'Si': .4674, 'O': .5326}
PCB = {'Al': .38, 'Cu': .22, 'Si': .12, 'O': .10, 'resin': .10, 'Fe': .04, 'Sn': .035, 'Au': .005}
LOOM = {'Cu': .68, 'polyimide': .32}
BATT = {'Al': .20, 'Cu': .12, 'Li': .025, 'Fe': .19, 'P': .09, 'O': .22, 'C': .095, 'electrolyte_separator': .06}
TX_MIX = [
    {'Si': .70, 'C': .30}, {'C': .42,'resin': .18,'Al': .40}, AL,
    {'Al': .50,'Si': .15,'O': .16,'Cu': .12,'rare_earth_glass_dopants': .01,'other_electronics': .06},
    PCB, {'Al': .91,'working_fluid_UNVERIFIED': .09}, {'Fe': .59,'Cr': .15,'Ni': .10,'working_fluid_UNVERIFIED': .16},
    {'Al': .80,'Si': .0935,'O': .1065}, AL, LOOM, TI]
# Key by name, so a supplier reordering the BOM cannot silently change composition.
TX_NAMES = ['primary reflector assembly','backplane sectors','terminal support yoke','sealed conversion head',
            'DC isolation and instrumentation box','liquid cold plate','quick disconnect line set',
            'instrument enclosure and passive cover','light baffle sectors','power and data loom','mounting feet']
TX = dict(zip(TX_NAMES, TX_MIX))

def build(bx, by, w, spec, p, blank=0):
    side = p['geometry']['side_m']
    assert side % bx == side % by == 0
    n = (side//bx)*(side//by)
    a = n*w*by
    rad = n*(bx-w-1-blank)*by
    rows = []
    def add(name, sub, material, dims, count, unit, mix, basis='allocated installed unit'):
        assert count == int(count) and count>0 and unit>0 and abs(sum(mix.values())-1)<1e-7, name
        rows.append(dict(name=name,subsystem=sub,material=material,dims=dims,count=int(count),
                         unit_mass_kg=unit,mass_kg=count*unit,composition=mix,basis=basis))
    def film(name, material, thickness_um, density, mix, size=.096, count=a*100):
        add(name,'PV',material,f'{size:g} × {size:g} m × {thickness_um:g} µm',count,
            size**2*thickness_um*1e-6*density,mix,'area × thickness × assumed bulk density')
    film('Window and antireflection layer','oxide equivalent',.15,3000,GLASS)
    film('Top junction','GaInP',1.2,4500,{'Ga':.286,'In':.459,'P':.255})
    film('Middle junction','GaAs',3,5320,{'Ga':.482,'As':.518})
    film('Bottom junction','InGaAs',3.5,5500,{'In':.198,'Ga':.324,'As':.478})
    film('Graded buffer and tunnel interconnects','III–V equivalent',2.3,5300,{'Ga':.45,'In':.05,'As':.50})
    film('Rear contact and foil handle','Ni',9.2,8900,{'Ni':1})
    film('Front collection grid equivalent','Ag',.30,10490,{'Ag':1})
    film('Segmented coverglass','fused silica',50,2200,GLASS)
    film('Glass adhesive','silicone',15,1100,{'silicone':1})
    film('Rear carrier sheet','polyimide',50,1420,{'polyimide':1},1,a)
    film('Structural bond','silicone',20,1100,{'silicone':1},1,a)
    film('Rear high-emittance coating','alumina-filled ceramic equivalent',12,2700,{'Al':.529,'O':.471},1,a)
    add('Serpentine cell links','PV','Ag-plated Cu','12 × 2 × 0.08 mm',a*200,.012*.002*.00008*8900,{'Cu':.98,'Ag':.02})
    add('String protection package','PMAD','Si diode + Cu tab','15 × 12 × 3 mm, bypass per 10 cells; blocking per 50',a*12,.0018,PCB)
    add('Card pair of low voltage leads','PMAD','insulated Cu','2 × 1.5 m; 4 mm² Cu per leg',a,2*1.5*4e-6*8960/.80,{'Cu':.8,'polyimide':.2})
    add('PV row collector and return','PMAD','insulated Al','2 × 16 m per 10-card strip, metal 15 × 2 mm; 10 m tapped and 6 m feeder',a//10,2*16*30e-6*2700/.85,{'Al':.85,'polyimide':.15})
    add('String combiner harness','PMAD','Cu and polyimide','1 m card edge, 25 × 6 mm header + potted fuses',a,.060,LOOM)
    add('Rad strip skins','thermal','welded Al alloy','1 × 1 m tile, two 0.40 mm skins; developed area factor 1.10',rad,2*.0004*2700*1.10,AL,'developed sheet volume')
    add('Radiator front optical finish','thermal','silvered silica laminate','1 × 1 m; 50 µm silica, 0.12 µm Ag, 15 µm adhesive',rad,.110+.001259+.0165,
        {'Si':.110*.4674/.127759,'O':.110*.5326/.127759,'Ag':.001259/.127759,'silicone':.0165/.127759})
    add('Radiator rear ceramic finish','thermal','alumina equivalent','1 × 1 m × 20 µm',rad,.054,{'Al':.529,'O':.471})
    add('Channel working fluid','thermal','liquid ammonia','20 channels × 1 m per tile, ID 4 mm',rad,20*math.pi*.002**2*600,{'NH3':1},'liquid hold-up')
    add('Paired row header and working fluid','thermal','Al tube + ammonia','2 × 1 m OD 16 mm, ID 13 mm per tile',rad,
        2*math.pi/4*((.016**2-.013**2)*2700+.013**2*600),
        {'Al':(.016**2-.013**2)*2700/((.016**2-.013**2)*2700+.013**2*600),
         'NH3':.013**2*600/((.016**2-.013**2)*2700+.013**2*600)})
    add('Tile isolation fittings','thermal','Al and steel','4 × OD 25 × 40 mm body per tile',4*rad,.026,{'Al':.70,'Fe':.23,'Ni':.03,'Cr':.04})
    add('Bay pump cartridges','thermal','canned motor and impeller','0.25 × 0.16 × 0.16 m; duty / standby',2*n,3.6,{'Al':.55,'Fe':.2,'Cu':.20,'resin':.05})
    add('Bay manifold trunk and liquid','thermal','Al + ammonia','two 10 m tubes, 45 mm OD, 40 mm ID',n,2*10*math.pi/4*((.045**2-.040**2)*2700+.040**2*600),
        {'Al':(.045**2-.040**2)*2700/((.045**2-.040**2)*2700+.040**2*600),
         'NH3':.040**2*600/((.045**2-.040**2)*2700+.040**2*600)})
    drain_volume=1.2*((rad/n)*(20*math.pi*.002**2+2*math.pi*.0065**2)+20*math.pi*.020**2+.005)
    radius=(3*drain_volume/(4*math.pi))**(1/3)
    add('Drainback accumulator','thermal','Al alloy diaphragm vessel','sphere OD %.3f m, 8 mm wall; 4 MPa design'% (2*radius+.016),n,4*math.pi*radius**2*.008*2700+3,AL)
    add('Drain sweep gas and separator kit','thermal','Al-lined pressure vessel, N2, steel and membrane','0.18 m OD × 0.55 m, 15 MPa gas bottle; 0.15 m OD coalescer and dry coupling',n,8.2,{'Al':.60,'Fe':.14,'N2':.20,'polyimide':.06})
    add('Drain heat trace and bay temperature string','thermal','Ni alloy and polyimide','12 m × 12 mm flexible strip, 8 resistance thermometers',n,.8,{'Ni':.55,'Cr':.15,'polyimide':.30})
    add('External PMAD cold strap and valves','thermal','Al Cu and steel','0.5 × 0.3 × 0.03 m plate, 0.4 m bypass block',n,5,{'Al':.65,'Cu':.15,'Fe':.20})
    add('MPPT module','PMAD','potted SiC switches, winding, housing','0.4 × 0.3 × 0.16 m; two 25 kW modules per bay',2*n,7.0,PCB)
    add('Switchgear and isolated hotel converter','PMAD','electronics assembly','0.38 × 0.22 × 0.15 m',n,3.4,PCB)
    add('300 V feeder including insulation','PMAD','Al ribbon, polyimide','2 × 6 m; 14 × 3 mm metal, 0.5 mm jacket',n,.000042*12*2700/.84,{'Al':.84,'polyimide':.16})
    add('Housekeeping / propulsion distribution spines','PMAD','insulated Al','8 × 52 m, 50 mm² conductor per lead',8,52*50e-6*2700/.82,{'Al':.82,'polyimide':.18})
    seg=2*(side//10+1)*(side//10)
    def tube(name,d,length,t,count):
        add(name,'structure','CFRP',f'{length:g} m × OD {1000*d:g} mm × wall {1000*t:g} mm',count,
            math.pi*(d*t-t*t)*length*1550,CFRP,'tube wall volume')
    tube('Grid truss chords',.08,10,.0018,seg*4)
    tube('Grid truss diagonal battens',.035,math.sqrt(2**2+1.2**2),.001,seg*10)
    tube('Grid truss transverse ties',.035,1.2,.001,seg*12)
    add('Grid couplers and latch bolts','structure','Al alloy and Ti','0.15 × 0.14 × 0.12 m socket',8*seg,.68,{'Al':.95,'Ti':.05})
    add('Bay side rails and trays','structure','Al extrusions','2 × 10 m, 45 × 35 mm U, 1 mm wall',rad//10+a//10,(.045+2*.035)*.001*20*2700,AL)
    add('Blanket edge tensioners','structure','Ti and steel','0.18 m adjuster × OD 35 mm, four per 1 × 10 m strip',4*a//10,.22,{'Ti':.65,'Fe':.35})
    add('Roller deployment mandrel','structure','Al hollow','1.05 m × OD 100 mm, 1 mm wall + end bearings',a//10,1.35,{'Al':.8,'Fe':.2})
    add('Terminal / panel saddle','structure','Al alloy','6 × 0.15 × 0.15 m, 2 mm hollow plus lugs',2*n,22,AL)
    for row in spec['cad_parts']:
        add('Terminal '+row['name'],'transmitter',row['material'],row['dimensions_m']+' (SI)',n*row['count'],row['unit_kg'],TX.get(row['name'],{'supplier_unspecified':1}),'BEAM unit mass; composition estimate')
    trim=n*by
    if blank:
        add('Passive deck film','structure','aluminized polyimide','1 × 1 m, 25 µm PI and 0.15 µm Al; reinforced selvedge',blank*n*by,.052,{'polyimide':.93,'Al':.07})
    add('Force trim strips','ADCS','Al on polyimide with electrode laminate','1 × 1 m × 0.15 mm composite',trim,.22,{'Al':.18,'polyimide':.42,'liquid_crystal_laminate':.40})
    add('Trim hinge and driver','ADCS','Al Ti + electronics','1 × 0.08 × 0.06 m rail',trim,1.2,{'Al':.80,'Ti':.05,'Cu':.10,'Si':.05})
    for name,sub,mat,dims,count,unit,mix in [
        ('Hub and pallet shell','bus','Al ribbed plate','3 × 3 × 1.6 m, 4 mm equivalent walls and ribs',1,560,AL),
        ('Service grapple and docking ports','bus','Ti alloy','0.45 m OD × 0.28 m',4,9,TI),
        ('Battery module','PMAD','LiFePO4 pack','0.6 × 0.4 × 0.24 m, 4 kWh nameplate',p['power']['battery_modules'],40,BATT),
        ('Reaction wheel incl drive','ADCS','Fe rotor and Al case','OD 0.52 × 0.22 m; rotor 14 kg at mean R 0.20 m',4,24,{'Fe':.60,'Al':.28,'Cu':.10,'Si':.02}),
        ('Star tracker with baffle','avionics','optics and electronics','0.18 × 0.18 × 0.28 m',3,3.0,{'Al':.55,'Si':.18,'O':.17,'Cu':.10}),
        ('Coarse sun heads','avionics','Si and Al','45 × 45 × 25 mm',8,.12,{'Si':.15,'Al':.85}),
        ('IMU package','avionics','ceramic PCB','0.12 × 0.12 × 0.1 m',2,1.5,PCB),
        ('Lockstep flight computer','avionics','rad-tolerant PCB box','0.30 × 0.24 × 0.12 m',3,4.5,PCB),
        ('Dose monitor and array witness','avionics','Si detectors','0.12 × 0.10 × 0.05 m',4,.7,PCB),
        ('Optical data crosslink terminal','avionics','optical glass Al and electronics','0.18 m aperture × 0.38 m barrel',4,8.5,{'Al':.6,'Si':.18,'O':.12,'Cu':.1}),
        ('Backup radio and patch','avionics','Al and RF electronics','0.30 × 0.22 × 0.08 m',2,2.8,PCB),
        ('Clock, network switch and fibre','avionics','PCB, silica fibre','0.22 × 0.16 × 0.08 m + 220 m jacketed fibre',2,3.2,PCB),
        ('Avionics vault and MLI','avionics','Al-equivalent shielding','0.9 × 0.65 × 0.4 m, 5 mm Al plus mounting',1,38,{'Al':.96,'polyimide':.04}),
        ('Ion thruster with neutralizer','propulsion','ceramic Mo grid assembly','0.40 m OD × 0.52 m',12,15,{'Al':.4,'Mo':.25,'ceramics':.22,'Cu':.13}),
        ('Thruster gimbals','propulsion','Ti alloy','0.50 × 0.50 × 0.19 m',12,6,TI),
        ('Propulsion processing unit','propulsion','electronics and magnetics','0.55 × 0.32 × 0.18 m',12,18,PCB),
        ('Flow regulator and isolation','propulsion','steel manifold, metal bellows','0.27 × 0.18 × 0.12 m',12,3,STEEL),
        ('Xenon tanks','propulsion','CFRP overwrapped Al liner','sphere ID 1.18 m, 14 mm wrap, 2 mm liner + 9 kg bosses, 12 MPa',8,math.pi*1.18**2*(.014*1550+.002*2700)+9,{'C':.496,'resin':.244,'Al':.26}),
        ('Hub thermal bus and insulation','thermal','Al, ammonia and film','4 × 50 m lines OD 22 mm, saddles, isolation and MLI',1,90,{'Al':.60,'NH3':.25,'polyimide':.15}),
        ('Hub battery cold plates and trim heaters','thermal','Al and harness','0.6 × 0.4 × 0.018 m hollow plate',p['power']['battery_modules'],2.4,{'Al':.85,'Cu':.10,'polyimide':.05}),
        ('Bay instrumentation and data drop','avionics','sensor PCB and wires','0.12 × 0.1 × 0.05 m + 18 m cable',n,1.6,PCB),
    ]: add(name,sub,mat,dims,count,unit,mix)
    dry=sum(q['mass_kg'] for q in rows)
    m=p['mission']
    dv=(m['lifetime_yr']*m['dv_slot_m_s_yr']+m['dv_commission_m_s']+m['dv_disposal_m_s'])/m['vector_eff']
    z=math.exp(dv/m['exhaust_m_s'])
    prop=dry*(1+m['mass_growth_fraction'])*(z-1)/(1-z*m['propellant_residual_fraction'])
    add('Loaded xenon','propulsion','Xe','8 spherical tanks, ID 1.18 m each; inlet state to be qualified',8,prop/8,{'Xe':1},'rocket equation sized on grown dry mass')
    materials=Counter()
    for row in rows:
        for k,v in row['composition'].items():materials[k]+=v*row['mass_kg']
    for key in ('Si','Al','Fe','Mg','Ti','Cu','C','O','polyimide','Ga','In','Ge','Ag'): materials.setdefault(key,0.)
    return rows,dict(materials),dry,prop
