"""Derive the pilot BOM from the retained supplier envelopes. Added lines are estimated."""
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent
COLUMNS=['assembly','part','count','dimensions_m','material_or_contents','kg_each','local_copy']
# Per-line quantities; the remaining large-factory equipment belongs to the comparison.
COUNTS={
'Laminated cell wing':20,'Pantograph and battens':20,'Azimuth head and elevation yoke':20,
'Telescopic lattice mast':20,'Anchor shoe blocks':80,'Cell strings with pack monitoring':9,
'Heated pack enclosure':9,'Feeder reel':4,'Converter and protection rack':2,'Fiber and sensor reel':2,
'Drums with teeth':2,'Arms and sealed drum drives':2,'Chassis with power and avionics':1,'Wheel and drive':4,
'Tipping body and lid':1,'Chassis, pack and actuators':1,'Wheel and motor':4,'Screw feeder and airless transfer sleeve':1,
'Replaceable hopper tiles':12,'Casting dies':2,'Kiln plinth blocks':8,'Oxygen buffer sphere':1,
'Cold radiator tile and header':10,'Warm radiator tile and header':4,'Shade and strut set':14,
'Radiator foot tiles':56,'Service apron pavers':24,'Terminal and mast':1,'Local mesh node':3,
'Lidded export stillage':2,'Crane ground pads':4,'Fixture ballast blanks':4}
EXTRA=[
('Survey','Manipulator service crawler',1,'2.5 x 1.6 x 1.3; 2 m arm','Al truss, gear motors, stereo head, drawbar',750,'import'),
('Survey','Core and grade package',1,'0.8 x 0.6 x 1.1','steel drill and sampler, XRF, contamination blanks',320,'import'),
('Deployment','Foldout ramp and winch',1,'5.0 x 1.9 x 0.18 ramp; 2.4 m packed','Al honeycomb, cable, powered capstan, lander sockets',625,'import'),
('Deployment','Knockdown A-frame',1,'3.4 x 2.8 x 3.4; four ground shoes','Al tubular legs, steel winch, load cell',380,'import'),
('Deployment','Black-start station',1,'1.1 x 0.7 x 0.7','isolated 12 kWh Li-ion pack, auxiliary PV charge input, 48 V bus',120,'import'),
('Prep','Sample crusher and screen',1,'1.4 x 1.1 x 1.4','steel jaws, ceramic screen, sealed Al hopper',370,'import'),
('Glass shop','Batch glass kiln and press',1,'1.6 x 1.2 x 1.6; 0.30 m bore','refractory pot, Mo elements, steel die press, load cells',600,'import'),
('Glass shop','Anneal and inspection bench',1,'1.7 x 0.8 x 1.2','steel frame, ceramic oven, polarimeter, gauges',280,'import'),
('MRE cells','Twin test cartridge and furnace',1,'1.2 x 0.8 x 1.1; two 0.16 m bore pots','MgO liner, Mo plates, Ir faced anodes, ceramic spacers, Mo heater',325,'import'),
('MRE cells','Isolated programmable supplies',2,'0.5 x 0.45 x 0.36; 0-10 V, 50 A','SiC, laminated Cu bus and floating measurement leads',38,'import'),
('Gas shop','Gas cleanup and metering skid',1,'1.0 x 0.65 x 1.1','oxygen-clean steel trap, oil-free compressor, analyzer, valves',170,'import'),
('Machine shop','Repair fixture and grinding bench',1,'1.7 x 1.0 x 1.4','diamond cutter, steel frame, clamp and gauge blocks',495,'import'),
('Assay and fab','Sealed coupon deposition bench',1,'1.6 x 1.1 x 1.5; one 0.25 m2 carrier','steel lock, Si source, masks, dry pumps, thermal stage',540,'import'),
('Assay and fab','Wired assay and inspection drawer',1,'1.4 x 0.8 x 1.5; 8 kW DC receptacle','XRF, optical microscopy, IV, mass spectrometer, computer, cold plate',410,'import'),
('Thermal','Loop pump and drainback package',2,'1.1 x 0.7 x 1.0; two pumps per package','metal pump, exchanger, drainback tank, glycol or silicone oil',165,'import'),
('Thermal','Twin tube branch kit',4,'35 m supply/return x 0.04 jacket','Al pipe, flexible steel joints, insulation and coolant',65,'import'),
('Civils','Portable service canopy',1,'4.2 x 3.2 x 2.6','Al truss, dust shutters and foil skins',320,'import'),
('Freight handling','Receipt scale and rack',1,'1.5 x 1.1 x 0.8','Al rack, load cells, QR tag reader and clamp',105,'import'),
('Maintenance','Hot cartridge and electrode pack',4,'0.32 x 0.24 x 0.30','MgO, Mo, Ir-facing, oxygen-compatible seals',25,'import'),
('Maintenance','Spares, targets and fluids lockers',4,'0.85 x 0.65 x 0.75','drives, pump, contact parts, Si, seals, wash water and standards',160,'import')]
def build():
    with (HERE/'r1_parts.tsv').open() as f:
        rows=[dict(r,count=COUNTS[r['part']]) for r in csv.DictReader(f,delimiter='\t') if r['part'] in COUNTS]
    for r in rows:
        if r['part']=='Oxygen buffer sphere':
            r['dimensions_m']='1.65 max equipment envelope; 1.600 bore, 1.610 pressure shell OD'
        if r['part']=='Shade and strut set':
            r['dimensions_m']='4.4 x 2.8 folded perimeter shade; 0.22 m lip all four edges'
    rows.extend(dict(zip(COLUMNS,row)) for row in EXTRA)
    return rows
if __name__=='__main__':
    rows=build()
    with (HERE/'parts.tsv').open('w') as f:
        w=csv.DictWriter(f,COLUMNS,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
    print(len(rows),sum(int(r['count'])*float(r['kg_each']) for r in rows))
