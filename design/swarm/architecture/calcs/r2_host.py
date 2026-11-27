"""Attached compute at the customer-side DC boundary. All package allocations are assumptions."""
from r2_io import *

def host(drawers=24):
    parts=[]
    def line(n,c,m,d,mat,life,imp,basis):
        parts.append(dict(name=n,count=c,unit_kg=m,total_kg=c*m,dimensions=d,material=mat,
                          replacement_yr=life,import_mass_fraction=imp,basis=basis))
    line('replaceable compute card',drawers*4,.64,'0.28 × 0.18 × 0.024 m','Si packages, Cu planes, polyimide PCB',5,.95,'4 boards per bay; 1042 W useful per board assumed')
    line('spot shield and vault',drawers,4.25,'0.66 × 0.44 × 0.12 m shell, 2.4 mm nominal','Al 6061',20,.12,'Al housing; proton displacement and SEU qualification open')
    line('card spreader and interface',drawers*4,.48,'0.28 × 0.18 × 0.0035 m plus pads','Cu vapor spreader, graphite and TIM',10,.32,'package allowance; 0.020 K/W per card maximum')
    line('radiator face sheets',drawers*2,4.32,'2 × 4 m × 0.20 mm','Al with white ceramic finish',20,.08,'sheet area × thickness × 2700 kg/m³')
    line('radiator core',drawers,2.88,'2 × 4 × 0.012 m honeycomb','Al foil honeycomb, 30 kg/m³ apparent',20,.10,'core volume × assumed apparent density')
    line('radiator coated finish',drawers,.64,'two coated 2 × 4 m faces','white ceramic/polymer',10,.6,'0.04 kg/m² per face; emissivity and absorptance unqualified')
    line('radiator transport pipe',drawers*8,.41,'two-metre 14 mm OD tube, 0.45 mm wall plus wick/fill','Al envelope, sintered wick, ammonia',10,.35,'8 channels per bay, alternating evaporator and condenser strips; 600 W/pipe trial')
    line('isolating card converter',drawers,.84,'0.22 × 0.15 × 0.06 m, 4.5 kW','SiC, Cu, AlN, Al',10,.8,'96.5% trial at load')
    line('bay fuse and branch harness',drawers,.78,'4 m twin 3 mm² copper plus 0.12 m breaker','Cu, ceramic, polyimide',10,.35,'5 A nominal at 1 kV; assumed protected packaging')
    line('hinge latch and flexible jumper',drawers,1.8,'0.18 × 0.14 × 0.12 m kit','Al, Ti, Cu braid',20,.3,'mechanical and electrical connection per bay')
    line('ladder panel deployment spines',4,12.6,'24 m deployed, four 6 m segments, 80 mm OD, 1.2 mm wall','CFRP and Al splice nodes',20,.4,'assumed 0.525 kg/m installed including joints')
    line('bus to rack insulating standoff',2,4.2,'3 m × 0.10 m OD/2 mm wall incl end shoes','CFRP, ceramic and Al',20,.35,'shadow clearance and galvanic isolation')
    line('root feeder and connectors',2,1.82,'3 m, 50 mm² conductor each with lug, jacket, plug','Cu, polyimide, Al',10,.4,'short 1 kV source/customer interface; package allowance')
    line('root breaker and metering',2,2.7,'0.32 × 0.24 × 0.14 m','SiC, Cu, ceramic',10,.8,'200 A rated, duty/spare')
    line('network switch and optical data port',2,5.2,'0.38 × 0.27 × 0.13 m','Si, glass, Al, Cu',5,.9,'redundant data transport; no power-beam entitlement')
    line('data and timing harness',1,6.4,'2 × 24 m duplex fiber trunk plus local branches','silica, polyimide, Cu',10,.7,'allocated bundle')
    line('panel root drive and angle encoder',2,5.4,'0.35 × 0.28 × 0.24 m','steel, Al, magnets, Si',10,.65,'counter-rotating radiator banks keep faces edge-on')
    line('standby restart battery',2,6.0,'0.26 × 0.18 × 0.14 m each','Li-ion, Al enclosure',5,.85,'0.60 kWh each, 80% usable; rack is interruptible')
    mass=sum(x['total_kg'] for x in parts)
    rate=drawers*(100000/24)
    return dict(parts=parts,drawers=drawers,mass_kg=mass,import_kg=sum(x['total_kg']*x['import_mass_fraction'] for x in parts),
        load_design_W=rate,radiator_planform_m2=8*drawers,radiator_emissivity=.85,radiator_SW_alpha=.18,
        rated_surface_K=320,assumed_card_to_sheet_K_W=.020,active_card_limit_K=350,
        converter_eta=.965,root_resistance_ohm=2*3*2.1e-8/(50e-6)+.0009,
        root_voltage_V=1000,network_aux_W=1200.,standby_W=420.,usable_battery_Wh=960,
        pipe_design_W=600,per_bay_channel_count=8,single_pipe_out_W=7*600,
        supply_boundary='incremental ARCH user, excluding COL generator. Replaces the optional COL customer assembly; source internal PMAD remains in COL. All package life, process energy and import allocations unqualified. Does not represent a workload or delivered FLOPS guarantee.')
if __name__=='__main__':put('service_host',host())
