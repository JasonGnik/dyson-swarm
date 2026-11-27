"""Industrial-only delta; reference process kits carry their own geometry, mass and chemistry."""
import math
from copy import deepcopy
from r2_inventory import M
REMOVE={'Electric propulsion head and processing unit','Dual xenon bottles','Tank fill usable plus trapped heel','Regulator valves filters and sensors','Tank to thruster capillaries','48 V battery to PPU feeder pairs'}
MIX=dict(M,water={'H':.1119,'O':.8881},Mg={'Mg':1.},film_finish={'Si':.467,'O':.533},emitter={'W':.55,'Al':.23,'O':.19,'other_electronics':.03},
         cartridge={'Al':.70,'Mg':.12,'Fe':.18},Hall={'Fe':.46,'Al':.18,'Cu':.13,'ceramics':.20,'other_electronics':.03},
         oxide={'Al':.529,'O':.471}, aluminosilicate={'Si':.30,'Al':.15,'O':.52,'Mg':.03},iron={'Fe':.95,'Si':.05},traces={'Al':.99,'Si':.01})
def body(old,fill=60):
    rows=[deepcopy(p) for p in old['parts'] if p['name'] not in REMOVE]
    for p in rows:
        if p['name']=='Battery modules':
            p.update(unit_mass_kg=5.,mass_kg=20.,dims='four isolated 210 × 135 × 105 mm, 5 kg charge-limited LiFePO4 packs; sunlit EP only')
    def new(name,g,material,dims,n,one,imp=0.,life=20):
        rows.append(dict(name=name,subsystem=g,material=material,dims=dims,count=n,unit_mass_kg=one,mass_kg=n*one,import_fraction=imp,exchange_interval_yr=life,package='generator'))
    g='photon control'
    new('Vane reflective foil',g,'Al','3 × 3 m × 12 µm rolled foil; quadrant seams and 25 mm free edge',8,9*12e-6*2700)
    new('Vane rear oxide emitter and optical overcoat',g,'film_finish','3 × 3 m, 6 µm equivalent opaque-back emitter plus 0.1 µm front protection',8,9*6.1e-6*2400,.03)
    new('Vane edge rails',g,'Al','3 m × 20 mm OD × 0.30 mm; four sliding rails per sail',32,math.pi*.0197*.0003*3*2700)
    new('Vane radial battens',g,'Al','two 2.12 m semicrosses each axis, 16 mm OD × 0.35 mm',32,math.pi*.01565*.00035*2.12*2700)
    new('Vane outrigger and telescoping sleeve',g,'Al','folded struts, 4 × 4.0 m and 4 × 7.5 m tubes, 44 mm OD × 0.65 mm; average includes collars',8,1.68,.05)
    new('Vane root azimuth and elevation set',g,'magnet','two Ø75 × 50 mm geared motors, encoder, flexure and bearings in 0.22 × 0.16 × 0.12 m yoke',8,1.25,.65,10)
    new('Vane tip driver and sun-angle resolver',g,'board','70 × 50 × 20 mm sealed board plus two sun diodes',8,.20,.90,10)
    new('Vane feed and telemetry loom',g,'cable','35 m per tip × two 0.16 mm² Cu power wires plus twisted data and insulation',8,.27,.65)
    new('Vane folding latches and cleats',g,'steel','eight 50 × 12 × 5 mm pieces per vane including cloth-edge clips',8,.21,.1)
    g='metal propulsion'
    new('Mg propulsion head',g,'Hall','Ø180 × 180 mm field yoke, discharge channel and evaporator; 1.2 kW total pod input incl heaters',2,4.5,.85,10)
    new('Dry electron emitter insert',g,'emitter','four Ø18 × 42 mm tungsten-based inserts per pod, isolated heater contacts',8,.074,.9,10)
    new('Solid feed cartridge housing',g,'cartridge','Ø225 × 660 mm slotted can, followers, dust seal, 205 mm usable bore',2,2.6,.45,10)
    new('Magnesium feedstock',g,'Mg',f'Ø200 mm billet at 1740 kg/m³, {1000*(fill/2)/(1740*math.pi*.1**2):.1f} mm long; 10% unavailable heel allowance',2,fill/2,1)
    new('Heater shutter and feed drive',g,'board','145 × 100 × 80 mm baseplate, metering insert and motor',2,1.15,.8,10)
    new('Power processor and isolation',g,'board','260 × 180 × 90 mm; protected 1 kV supply, 1.2 kW each',2,2.8,.8,10)
    new('Pod balancing gimbal',g,'magnet','Ø225 × 170 mm two-axis fork with harness loops, limited to outward hemisphere',2,2.2,.7,10)
    new('Axial telescoping pod mast',g,'Al','5 m × 80 mm OD × 1.1 mm wall with keyed collars',2,4.2,.05)
    new('Propulsion HV feeder pair',g,'Al','two 2 mm² Al × 6.2 m each pod, at 1 kV',2,2*2e-6*6.2*2700)
    new('Propulsion isolation jacket and shield',g,'PI','6.2 m × 2 poles plus telemetry overbraid each pod',2,.18,.8)
    new('Pod radiator petals',g,'Al','four 0.5 × 1 m × 2.5 mm skins per pod, emitter both faces',8,.5*.0025*2700)
    new('Pod solid spreader straps',g,'graphite','0.18 m × 0.40 m × 3 mm per petal; distributed heat sources at root',8,.18*.4*.003*2000,.75)
    new('Pod radiator coating and root clamps',g,'coating','2 faces per petal, 30 µm film; 0.4 m keyed bent-edge clamp',8,.16,.3)
    new('Sealed Ti water heat pipe and wick',g,'Ti','1.1 m x 12.7 mm OD x 0.5 mm wall, Ti screen wick; two per petal',16,.135,1.)
    new('Water charge in heat pipes',g,'water','20 mL deionized per independent sealed tube',16,.020,1.)
    for p in rows:
        p['composition']=MIX[p['material']].copy()
        # Operational procurement rule from MERC r2, conservative for new magnesium until qualification.
        local=1-p['import_fraction'] if p['material'] in ('Al','glass') else 0.
        p['current_mercury_fraction']=local
    return rows

def reference(current):
    """Each row specifies fabricated local stock and a separately weighed imported insert or consumable remaining aboard.
    Imported plant, rejected stock and recurring deliveries are separate system boundaries.
    """
    ref=[]
    def add(p,mat,new_mass,imports,import_mat,process,bought,dims=None):
        assert 0<=imports<=new_mass
        q=deepcopy(p)
        local_mass=new_mass-imports
        chem={}
        for recipe,kg in [(mat,local_mass),(import_mat,imports)]:
            for el,f in MIX[recipe].items():chem[el]=chem.get(el,0)+kg*f/new_mass
        q.update(mass_kg=new_mass,unit_mass_kg=new_mass/q['count'],local_stock=mat,import_stock=import_mat,
                 material=f'{mat} plus {import_mat} inserts' if imports else mat,composition=chem,
                 import_fraction=imports/new_mass,earth_kg=imports,mercury_kg=local_mass,local_process=process,
                 bought_item=bought,dims=dims or p['dims'])
        ref.append(q)
    for p in current:
        n=p['name'];m=p['mass_kg'];g=p['subsystem']
        if n=='Diced active cells':
            add(p,'Si',m,.24,'silicon','oxide reduction, zone purification, wafering, junction diffusion, Al rear contact; qualify 17.4% AM0 proxy','dopant and contact seed retained; 1.5 mg/cell')
        elif n=='Blanket carrier':
            add(p,'aluminosilicate',625*.000035*2450,.3,'PI','segmented thin glass on articulated neutral plane','hinge corner tabs','100 carriers of 1.25 × 5 m; 35 µm 0.625 m segmented sheets')
        elif n=='Cell bond pads':
            add(p,'glass',15.,.38,'epoxy','glass-frit perimeter pad and compliant mechanical cell edge capture','2.4 mg compliant retainer per cell','60 mm cell; patterned 60 µm pad at 11% coverage with spring stops')
        elif n=='Fold hinge tapes':
            add(p,'Al',3.0,.20,'PI','rolled slotted Al flexure, redundant current loops','insulating stops','1.25 m × 15 mm × 80 µm slotted Al tapes, two straps per seam')
        elif n in ('Rear dielectric emitter','Pod radiator coating and root clamps'):
            add(p,'oxide',m,.02*m,'coating','microtextured Al/ceramic emitter; measure hot absorptance and IR emittance','sealer')
        elif n in ('Serpentine traces','48 V battery to PPU feeder pairs','Propulsion HV feeder pair'):
            add(p,'Al',m*(1.68*2.70/8.95) if p['material']=='Cu' else m,.01,'board','roll/draw Al with at least Cu-equivalent resistance','contact pads','retain routed length; enlarge former copper cross-section 1.68×; existing Al section retained')
        elif p['material']=='CFRP':
            # EI scalable at fixed diameter. 0.8 to 0.9 mm wall on longest member, local 69 GPa Al.
            add(p,'Al',m*1.125*2700/1600,.004*m,'epoxy','extrude, draw and key Al tubes; qualify thermal expansion and dual span stiffness','bearing isolators','retain length and OD; wall 1.125× prior laminate or equivalent Al tie area')
        elif n=='MPPT laminated graphite spreader':
            # k*t preserved at 160 W/(m K) compared with 600 W/(m K) * 0.8 mm.
            add(p,'Al',40*1*.003*2700,.4,'epoxy','braze full-area 3 mm Al spreaders; thermal-vacuum joint qualification','interface film','40 plates 2.0 × 0.5 m × 3.0 mm')
        elif n=='Pod solid spreader straps':
            add(p,'Al',8*.18*.4*.01125*2700,.05,'epoxy','roll Al at equivalent in-plane k*t; isolate hot head and PPU interfaces','interface film','180 × 400 × 11.25 mm per petal')
        elif p['material']=='Mg':
            add(p,'Mg',m,0,'Mg','separate, distil and cast Mg billets; assay inclusions, verify feed rate and lifetime','none')
        elif p['material']=='LiFePO4':
            add(p,'Al',m,m,'LiFePO4','manufacture rack locally; buy complete electrochemical modules','all sealed battery cells, separator and electrolyte')
        elif p['material']=='board':
            # Precision inserts are purchased by total SKU line, independently of outer enclosure/cores.
            imp={'Bypass dies with bonds':1.3,'String blocking and fuse':.18,'Spring takeup and load cell':.28,
                 'Cassette edge jumper plug':.18,'Wing quadrant MPPT power stages':4.6,'1 kV rail isolators and bus bars':.9,
                 'Flight and power supervision computer':2.0,'Star tracker and baffle':.8,'Sun head':.19,'IMU and holdover clock':.48,
                 'Crosslink transceiver with shutter':1.6,'Isolated battery boost and 48 V rails':.72,
                 'Vane tip driver and sun-angle resolver':.42,'Heater shutter and feed drive':.35,'Power processor and isolation':1.4}[n]
            add(p,'aluminosilicate',m,imp,'board','fire thick-film ceramic hybrids with Al tracks, local frames and integrated FeSi magnetics where required; test vacuum, EMI, yield and dielectric','qualified die, capacitors, optics, precision sensors, wirebond and mating inserts')
            # Local hybrid bulk model includes heat spreaders, conductors and transformer cores.
            q=ref[-1];q['local_stock']='ceramic/Al/FeSi hybrid';q['composition']={}
            for mat,kg in [('aluminosilicate',.30*(m-imp)),('Al',.50*(m-imp)),('iron',.20*(m-imp)),('board',imp)]:
                for el,f in MIX[mat].items():q['composition'][el]=q['composition'].get(el,0)+kg*f/m
        elif p['material']=='magnet':
            add(p,'iron',m*1.15,.045*m,'board','wind Al stator and local FeSi reluctance rotor; dynamometer torque and loss acceptance','encoder, commutation switches and bearing balls','retain bounding dimensions; 15% design mass reallocation')
        elif p['material']=='Hall':
            add(p,'iron',m,1.6,'Hall','build FeSi yoke, alumina discharge support and Al coil; endurance and plume test','hot electrodes, discharge inserts and precision insulation')
        elif p['material']=='emitter':
            add(p,'Al',m,m,'emitter','local mount; purchase refractory emitters','gas-free electron emitters including spares')
        elif p['material']=='cartridge':
            add(p,'Al',m,.2,'steel','machine guide, gate and bellows from local stock','seal surfaces')
        elif p['material'] in ('Ti','steel','spring'):
            if 'heat pipe' in n.lower():
                add(p,'Al',m,m,p['material'],'buy sealed pressure envelope and wick until Ti process qualifies','pressure vessel and wick')
            else:add(p,'iron',m*1.3,m*.025,'steel','roll FeSi load stock or form Al/Ti-service equivalent with enlarged section; coupon fracture and fatigue critical','wear face or bearing','same length, up to 30% higher mass; bracket section redesign and fit check')
        elif p['material']=='PI' or p['material']=='cable':
            imp=m if 'reflectance' in n else .05*m
            add(p,'aluminosilicate',m*1.2,imp,'PI','glass braid with Al core, ceramic saddles on harness; RCD electro-optic film bought whole','polymer bends or RCD active laminate')
        elif p['material']=='water':
            add(p,'Al',m,m,'water','buy metered heat-pipe charge','water inventory')
        elif p['material'] in ('Al','glass','film_finish'):
            add(p,p['material'],m,m*.002,'board','form local Al stock / draw and coat glass to flight grade; reject failed coupons','retained seals, pads and metrology tags')
        else:raise ValueError(n)
    return ref
