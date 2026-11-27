"""Design-to masses. Each row is an installed line, not unit mass. No vendor prices."""
from collections import Counter
import math

# Mass recipes are procurement estimates. Composite buckets are exclusive of elemental bins.
M = dict(graphite={'C':1},Al={'Al':1}, Si={'Si':1}, Cu={'Cu':1}, Ag={'Ag':1}, PI={'polyimide':1},
         glass={'Si':.467,'O':.533}, epoxy={'resin':1}, Ti={'Ti':1},
         steel={'Fe':.71,'Cr':.18,'Ni':.11}, CFRP={'C':.65,'resin':.35},
         board={'Si':.14,'Cu':.25,'Al':.31,'O':.14,'resin':.12,'other_electronics':.04},
         magnet={'Fe':.64,'Cu':.20,'rare_earths':.10,'resin':.06},
         cable={'Cu':.65,'polyimide':.35}, silicon={'Si':.995,'Ag':.005},
         ELO={'Ga':.18,'As':.23,'In':.045,'P':.025,'Ni':.40,'Cu':.10,'Au':.02},
         CIGS={'Cu':.16,'In':.25,'Ga':.06,'Se':.38,'Mo':.15},
         perovskite={'Pb':.30,'I':.55,'other_electronics':.15},
         LiFePO4={'Fe':.24,'Li':.025,'P':.13,'O':.28,'C':.09,'Al':.1,'Cu':.065,'electrolyte_separator':.07},
         Xe={'Xe':1}, coating={'O':.34,'Si':.28,'Al':.25,'resin':.13},
         AlN={'Al':.658,'N':.342}, ceramic={'Al':.529,'O':.471}, spring={'Fe':.96,'Cr':.04})
TECH={'Si':(.174,-.0036,.51,320,'silicon',.1398),'III-V':(.302,-.0023,2.35,80,'ELO',.132),
      'CIGS':(.103,-.0029,.53,200,'CIGS',.015),'perovskite':(.20,-.0020,.90,160,'perovskite',.012)}
def inventory(tech='Si',racks=1):
    rows=[]
    def p(name,g,material,dims,count,unit,imp=0.,life=20,packing='generator'):
        rows.append(dict(name=name,subsystem=g,material=material,dims=dims,count=count,unit_mass_kg=unit,
                         mass_kg=count*unit,import_fraction=imp,exchange_interval_yr=life,package=packing))
    g='PV cassette'
    p('Diced active cells',g,TECH[tech][4],'60 × 60 mm; Si 60 µm; supported ELO 20 µm nominal at 132 g/m²; CIGS/perovskite deposited stack 2.5/3 µm nominal',160000,.0036*TECH[tech][5],0 if tech=='Si' else 1,10)
    p('Segmented cover slips',g,'glass','61 × 61 × 0.050 mm',160000,.061**2*.00005*2450,0,10)
    p('Blanket carrier',g,'PI','1.25 × 5 m × 25 µm',100,6.25*.000025*1420,1,10)
    p('Cell bond pads',g,'epoxy','60 × 60 × 0.020 mm',160000,.0036*.00002*1150,.9,10)
    p('Rear dielectric emitter',g,'coating','1.25 × 5 m × 12 µm',100,6.25*.000012*1550,.3,10)
    p('Serpentine traces',g,'Cu','65 × 1.6 × 0.06 mm; two per cell',320000,.065*.0016*.00006*8950,0,10)
    p('Bypass dies with bonds',g,'board','4 × 4 × 1 mm; one per two cells',80000,.000045,1,10)
    n=160000//TECH[tech][3]
    p('String blocking and fuse',g,'board','18 × 8 × 3 mm; one per string',n,.0009,1,10)
    p('Cassette strain relief and latch',g,'Ti','two 120 × 20 × 3 mm perforated rails and cleats',100,.095,.1,10)
    p('Fold hinge tapes',g,'PI','0.015 × 1.25 m × 0.12 mm; eight per cassette',800,.0032,.9,10)
    g='structure'
    p('Wing longitudinal tube segments',g,'CFRP','2.5 m × 100 mm OD × 0.8 mm wall; twin per wing',80,math.pi*.0992*.0008*2.5*1600,.4)
    p('Deployable battens',g,'CFRP','6.25 m × 35 mm OD × 0.55 mm; two 3.125 m nested halves',24,math.pi*.03445*.00055*6.25*1600,.4)
    p('Keyed sleeve and captive pin',g,'Ti','130 × Ø102 × 0.7 mm split perforated sleeve',80,.088,.1)
    p('Perimeter tension cable',g,'steel','3 mm diameter × 25 m',8,math.pi*.0015**2*25*7800,.1)
    p('Cross ties',g,'CFRP','2 mm diameter × 6.25 m',24,.032,.4)
    p('Spring takeup and load cell',g,'board','120 × 70 × 55 mm with 80 mm stroke',16,.35,.75)
    p('Wing root gimbal and bearing',g,'Al','0.50 m dia × 0.18 m machined ring',4,5.5,.05)
    p('Cant motor encoder and fail-feather spring',g,'magnet','0.18 × 0.14 × 0.12 m',4,2.4,.7,10)
    p('Deployment drums brakes and ratchets',g,'Al','Ø0.24 × 0.32 m',8,1.8,.2)
    p('Hub yoke and panel frames',g,'Al','1.6 × 1.4 × 0.95 m six 2 mm ribbed faces, lightened',1,34,.04)
    p('Grapple sockets and mating guides','repair','Ti','Ø0.08 × 0.14 m hollow 4 mm wall',8,.46,.15)
    p('Cassette edge jumper plug','repair','board','45 × 25 × 12 mm double break',100,.037,.75)
    p('Tether points guide saddles fasteners','repair','steel','Ø12 × 45 mm equivalent per station',400,.018,.1)
    g='generator PMAD'
    p('Wing quadrant MPPT power stages',g,'board','0.32 × 0.20 × 0.055 m; 5 per wing; up to 22 kW each',20,2.5,.85,10)
    p('MPPT cold spreaders',g,'Al','0.55 × 0.40 × 0.004 m per power stage',20,2.376)
    p('MPPT radiating fins',g,'Al','2 × 0.5 m × 0.7 mm folded pairs; edge-on',40,1.89)
    p('MPPT laminated graphite spreader',g,'graphite','eight 0.10 mm sheets over 2 × 0.5 m fin, central clamped pad',40,1.60,.75)
    p('Local cassette tap pair',g,'Al','two 8 mm² × 3.5 m conductors per cassette',100,2*8e-6*3.5*2700)
    p('Wing HV trunk pair',g,'Al','two 30 mm² × 26.5 m up to full quadrant current',4,2*30e-6*26.5*2700)
    p('Trunk and tap insulation',g,'PI','1200 V double wall, equivalent 0.8 mm radial plus saddles',1,8.5,.8)
    p('1 kV rail isolators and bus bars',g,'board','0.20 × 0.16 × 0.09 m',6,1.55,.72,10)
    g='flight services'
    p('Flight and power supervision computer',g,'board','0.19 × 0.13 × 0.055 m redundant isolated lanes',3,.95,.95,8)
    p('Star tracker and baffle',g,'board','Ø95 × 170 mm',2,.85,1,10)
    p('Sun head',g,'board','38 × 24 × 15 mm',8,.038,1,10)
    p('IMU and holdover clock',g,'board','80 × 70 × 40 mm',2,.29,1,8)
    p('Crosslink transceiver with shutter',g,'board','0.14 m aperture × 0.24 m body',2,1.4,1,10)
    p('Wheel motor and rotor',g,'magnet','Ø180 × 85 mm skew tetrahedron',4,1.65,.85,10)
    p('Variable reflectance trim patches',g,'PI','0.50 × 0.50 × 0.00022 m',16,.081,.9,8)
    p('Battery modules',g,'LiFePO4','0.31 × 0.21 × 0.18 m, four independently fused trays',4,19,1,8)
    p('Isolated battery boost and 48 V rails',g,'board','0.24 × 0.17 × 0.08 m, two 1.2 kW lanes',2,1.8,.9,8)
    p('Electric propulsion head and processing unit',g,'board','Ø0.14 × 0.25 m; power processing 0.20 × 0.15 × 0.09 m',4,2.2,1,10)
    p('Dual xenon bottles',g,'Ti','Ø0.34 m spherical each, 2.4 mm equivalent wall plus bosses',2,4.6,.25)
    p('Tank fill usable plus trapped heel',g,'Xe','two 20.6 litre cavities at 17.5 kg each',2,17.5,1)
    p('Regulator valves filters and sensors',g,'steel','0.16 × 0.10 × 0.08 m',2,.76,.95,10)
    p('Tank to thruster capillaries',g,'steel','2.6 m × 3.2 mm OD × 0.4 mm wall; four dedicated lines',4,math.pi*.0028*.0004*2.6*7900,.1)
    p('48 V battery to PPU feeder pairs',g,'Cu','3 m each way × 4 mm² per pole',4,2*3*4e-6*8950)
    p('Local harness telemetry and heater straps',g,'cable','eight 2.5 m looms with 6 mm jacket and bus-bond clips',8,.27,.6,8)
    p('Bus thermal shield and emitter',g,'Al','two 1.4 × 1.6 × 0.001 m plates, stand-offs & MLI',2,7,.15)
    for _ in range(racks):
        g='local compute host'
        def h(name,mat,d,n,u,i=0,life=20):p(name,g,mat,d,n,u,i,life,'compute host')
        h('Radiating tile faceplate','Al','1 × 1 × 0.0012 m, 78 tiles per side leaf',156,3.24)
        h('Emitter finish and dielectric','coating','two 1 m² faces × 25 µm equivalent',156,.075,.3)
        h('Tile ribs and keyed clips','Al','1 m long × 20 mm tall × 0.8 mm; four per tile',624,.055)
        h('Solid TIM and copper spreader','Cu','32 × 32 × 1 mm copper with interface film',9984,.0092,.15,8)
        h('Compute package','board','20 × 20 × 3 mm, 8 × 8 packages per tile',9984,.0048,1,8)
        h('Card SRAM local POL and board','board','0.245 × 0.245 m × 1.1 mm populated, open grid 65% cutout',2496,.058,1,8)
        h('Leaf backbone segments','CFRP','2 m × 70 mm OD × 1 mm wall',42,.70,.4)
        h('Leaf root hinge and service actuator','magnet','0.32 × 0.19 × 0.14 m',4,2.8,.65,10)
        h('Regulated 1 kV to 48 V converter','board','0.40 × 0.28 × 0.11 m; 8 half-loaded conversion cassettes',8,6.5,.70,10)
        h('Converter dry radiator fins','Al','one 1 × 1 m × 1.2 mm fin per converter, isolated solid plate',8,3.24)
        h('Endpoint graphite spreader','graphite','eighteen 0.10 mm plies × 1 × 1 m, clamped and edge-sealed',8,3.60,.75)
        h('Root to endpoint conductor','Al','two 120 mm² × 4 m, 1 kV',2,4*120e-6*2700)
        h('Leaf distribution trunk conductors','Al','2 poles × 2 leaves × 14 m, 420 mm² at 48 V',4,14*420e-6*2700)
        h('Tile 48 V feeds and fuses','cable','2 poles × 1.3 m, 4 mm² Cu; mass includes jacket',156,2*1.3*4e-6*8950/.65,.4)
        h('Rack protected disconnect','board','0.35 × 0.25 × 0.18 m; interlocked',2,4.8,.45,10)
        h('Hub to leaf harness insulation','PI','14 m × 4 sleeves, 1 mm nominal wall',4,.55,1)
        h('Data switch and optical connector','board','0.16 × 0.10 × 0.06 m',8,.45,1,8)
        h('Leaf shielding and service ties','Al','156 edge bumpers 1 m × 0.03 m × 0.7 mm',156,.059)
    for part in rows:
        if part['subsystem']=='PV cassette' and tech=='III-V': part['exchange_interval_yr']=20
    return rows

def total(rows):return sum(x['mass_kg'] for x in rows)
def materials(rows):
    m=Counter({k:0. for k in ['Si','Al','Fe','Mg','Ti','Cu','C','O','polyimide','Ga','In','Ge','Ag']})
    for x in rows:
        assert abs(sum(M[x['material']].values())-1)<1e-8
        for k,v in M[x['material']].items():m[k]+=v*x['mass_kg']
    return dict(m)
