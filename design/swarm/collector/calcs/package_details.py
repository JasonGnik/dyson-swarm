"""Non-additive engineering allocations for CAD cutaways of selected service hardware."""
import json
from element import D, output

# name, material, envelope in mm, pieces per parent, kg per piece
PACKAGES = {
    'Battery module': [
        ('Prismatic cell','LiFePO4 / graphite, Al can','130 × 55 × 165, 3.2 V × 78.1 Ah',16,1.86),
        ('Fire partitions and compression blades','ceramic fibre and Al','two formed end plates and 15 interlayers in 565 × 370 cassette',1,2.4),
        ('Module shell and feet','Al alloy','600 × 400 × 240 formed shell, approximately 2.5 mm walls',1,4.6),
        ('Monitoring and balance board','copper-clad PCB','180 × 90 × 15',1,.42),
        ('Insulated bus bar and fuse set','Cu and polyimide','440 × 38 × 20 equivalent assembly',1,1.22),
        ('Contactors and connector','Cu, steel and ceramic','95 × 62 × 50',2,.80)],
    'MPPT module': [
        ('Base and cooling interface','Al alloy','400 × 300 × 160 hollow shell with 5 mm base',1,2.55),
        ('Switch bridge and gate driver','SiC / AlN / Cu','85 × 65 × 12',2,.30),
        ('High frequency transformer and inductor tray','ferrite, Cu, polyimide','210 × 125 × 65',1,2.10),
        ('Input and output filter cassette','film capacitor, Al and Cu','150 × 85 × 70',1,.9),
        ('Control and isolation card','populated PCB','220 × 90 × 25',1,.43),
        ('Lugs, internal bus and feedthroughs','Cu and ceramic','two 170 mm laminated bars plus feedthrough pair',1,.42)],
    'Bay pump cartridges': [
        ('Volute and pressure can','Al alloy and stainless','250 × 160 × 160 envelope, hollow',1,1.45),
        ('Motor stator and drive','Cu windings, steel and Si','OD 105 × 75',1,1.1),
        ('Impeller and rotor','Al alloy and steel','OD 88 × 80',1,.55),
        ('Bearings, end seals, plug','SiC and steel','two OD 32 × 16 journals plus 55 × 38 plug',1,.50)],
    'Lockstep flight computer': [
        ('Base enclosure','Al alloy','300 × 240 × 120, ribbed wall 2.5 mm equivalent',1,1.65),
        ('Processor, memory and watchdog card','FR-4 equivalent, Cu and Si','215 × 160 × 22',1,.72),
        ('Isolated power card','ferrite, Cu and PCB','140 × 105 × 35',1,.61),
        ('Independent IO and cross-lane voter','PCB, Si and connectors','200 × 140 × 26',1,.73),
        ('Cold wedge, backplane, harness','Al and Cu','240 × 55 × 35',1,.79)],
    'Star tracker with baffle': [
        ('Light baffle and barrel','blackened Al alloy','OD 150 × 220, wall 1–2 mm',1,.75),
        ('Lens train','optical glass','OD 65 × 80 envelope',1,.48),
        ('Focal plane and processor','ceramic/Si/PCB','85 × 80 × 28',1,.48),
        ('Case, mount and connector','Al and Ti','180 × 180 × 65 hollow',1,1.29)],
    'Optical data crosslink terminal': [
        ('Data telescope and baffle','optical glass and Al','OD 180 × 260 barrel',1,2.75),
        ('Gimbal and mount','Al, bearings and windings','240 × 190 × 95 including mount flanges',1,2.15),
        ('Modem and time-tag board','PCB / Si','155 × 120 × 28',1,.75),
        ('Optoelectronic transceiver','optical package and Al','110 × 95 × 55',1,.95),
        ('Isolated power card, case and thermal strap','Al and Cu','160 × 120 × 80',1,1.90)],
    'Reaction wheel incl drive': [
        ('Rotor ring','steel','OD 430, ID 355, axial 39 equivalent',1,14),
        ('Spindle and bearing pair','steel','OD 60 × 130',1,1.8),
        ('Motor and drive','Cu and Si','OD 165 × 60',1,2.1),
        ('Wheel enclosure and mounts','Al alloy','OD 520 × 220 hollow envelope',1,6.1)],
    'Ion thruster with neutralizer': [
        ('Discharge chamber and case','Al and ceramic','OD 400 × 430 hollow',1,6.9),
        ('Ion grids and insulating spacer','Mo and ceramic','OD 360 × 15 stack envelope',1,2.3),
        ('Discharge cathode package','refractory metal / ceramic','OD 42 × 130',1,1.15),
        ('Neutralizer and keeper assembly','refractory metal / ceramic','OD 48 × 145',1,1.30),
        ('Magnetic circuit and harness','steel and Cu','OD 350 × 65 equivalent annulus',1,3.35)],
    'Propulsion processing unit': [
        ('Power case and cold spreader','Al alloy','550 × 320 × 180 hollow',1,5.0),
        ('Isolated output power train','Cu and ferrite','240 × 200 × 105',1,5.8),
        ('Bias, discharge and neutralizer cards','PCB, windings and Si','240 × 155 × 55',2,2.10),
        ('Input filter, control and connectors','Al and Cu','270 × 95 × 95',1,3.0)],
    'Flow regulator and isolation': [
        ('Manifold','stainless steel','270 × 180 × 120 valve envelope with drilled galleries',1,1.45),
        ('Series isolation valves','steel and metal bellows','OD 33 × 80',2,.33),
        ('Flow metering head','steel/ceramic','OD 43 × 95',1,.57),
        ('P/T feedthrough and loom','steel and Cu','65 × 40 × 30',2,.16)],
    'Clock, network switch and fibre': [
        ('Dual-homed network card and case','Al and PCB','220 × 160 × 80',1,1.35),
        ('Ovenized oscillator and timestamp card','quartz, PCB and Al','90 × 65 × 35',1,.42),
        ('Dual-path fibre reel and strain relief','silica and polymer','220 m × approximately 2 mm OD clad fibre and termination',1,1.43)],
    'IMU package': [
        ('Rate gyro and accelerometer blocks','Si, ceramic, interface electronics','50 × 38 × 18',3,.15),
        ('Temperature-compensated readout','populated PCB','85 × 75 × 20',1,.25),
        ('Alignment cube, cover and connector','Al alloy','120 × 120 × 100',1,.80)],
    'Switchgear and isolated hotel converter': [
        ('Double pole interrupters and isolation','SiC, Cu and ceramic','115 × 75 × 26',2,.38),
        ('Service converter and EMI filter','Cu and ferrite','150 × 105 × 55',1,.95),
        ('Fuse, precharge and leakage monitor card','ceramic and PCB','140 × 80 × 35',1,.39),
        ('Bonded housing and terminals','Al and Cu','380 × 220 × 150 hollow',1,1.30)],
    'Drain sweep gas and separator kit': [
        ('Nitrogen charge','N2','150 bar nominal bottle charge; size at qualified temperature',1,1.64),
        ('Gas vessel and bosses','high-strength Al alloy','OD 180 × 550',1,3.40),
        ('Coalescer, regulator and return valves','Al alloy and stainless','OD 150 × 175 plus 120 × 80 valve block',1,2.60),
        ('Recoverable membrane and connections','polymer, metal tubing','two 0.45 m × OD 12 hoses with couplers',1,.56)]
}

def publish():
    element=json.loads((D/'out/element.json').read_text())
    parents={q['name']:q for q in element['parts']}
    details=[]
    for group,rows in PACKAGES.items():
        parent=parents[group]
        assert abs(sum(row[3]*row[4] for row in rows)-parent['unit_mass_kg'])<1e-8,group
        for name,material,dims,count,unit in rows:
            details.append(dict(parent=group,name=name,material=material,dimensions_mm=dims,
                            per_parent_count=count,whole_element_count=count*parent['count'],
                            unit_mass_kg=unit,mass_per_parent_kg=count*unit))
    output('assembly_details.json',dict(status='UNVERIFIED packaging allocations, nested inside parent mass, not additional procurement',
           parents=len(PACKAGES),parts=details))
    return details

if __name__=='__main__':
    print(len(publish()),'nested service package details')
