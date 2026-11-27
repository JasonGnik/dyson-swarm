"""Physical articles incremental to the COL, BEAM and ARCH customer bills. kg, m."""
def item(name,n,kg,material,size,owner):
    return dict(name=name,count=n,each_kg=kg,total_kg=n*kg,material=material,dimensions_m=size,owner=owner)
def items(owner,entries):return [item(*row,owner) for row in entries]
surface=items('landed logistics, outside 10 t net',[
 ('dark battery drawers',32,200,'LiFePO4, Al, BMS','0.85 × 0.70 × 0.40'),
 ('independent crane/winch',2,600,'Al box boom, steel line and brake','3.5 telescoped to 8 m × 0.55 × 0.60'),
 ('insulated keep-alive cabinet',1,650,'Al vacuum vessel, MLI, G10 standoffs','3.8 × 3.2 × 2.2'),
 ('shipping base frame',1,840,'Al truss','5.2 × 4.6 × 0.40'),
 ('restraint and transit boxes',6,85,'Al/aramid','up to 3.0 × 2.0 × 0.12 open restraint trays, adjustable rails'),
 ('outrigger/leveler',6,180,'Ti pivot, Al honeycomb pad','4.5 m folded, 2 m diameter foot'),
 ('array and deployment',4,150,'Si/glass/Al','6 × 8 × 0.035 extended; 2 × 1.5 × 0.7 folded'),
 ('inverter and umbilical',2,140,'SiC, Cu, Al','0.8 × 0.7 × 0.5'),
 ('deck sensors and lights',2,70,'Al, silica, electronics','0.6 × 0.4 × 0.3')])
work=items('10 tonne useful process workcell',[
 ('enclosed mill and fixtures',1,2450,'steel bed, carbide cutter, bought servo','2.5 × 1.45 × 1.65'),
 ('heated alloy coupon press',1,1950,'steel platen, graphite die and refractory','1.7 × 1.5 × 1.8'),
 ('stock and calibration coupons',8,200,'Al, Fe, witness standards','0.9 × 0.60 × 0.45 each'),
 ('optical and dimensional metrology',2,290,'silica optics, Invar frame','1.2 × 0.8 × 0.85'),
 ('process robot and interchangeable grippers',2,405,'Al, steel, motors','1.45 × 0.8 × 0.9'),
 ('dust enclosure, foldout benches',1,680,'Al frame, metal foil walls','1.8 × 1.2 × 1.35'),
 ('drive cabinet and converter',2,270,'SiC, Cu, Al','0.95 × 0.7 × 1.35'),
 ('replacement cutter, spindle, controls',1,620,'steel tools, bearings, electronics','1.4 × 1.1 × 0.95'),
 ('chiller and process heat exchanger',1,770,'Al, ammonia heat pipes','2.2 × 1.3 × 1.4; 24 m² deployed')])
service=items('flight services per generator outside peer BOM',[
 ('exchange manipulator and tool dock',1,70,'Al, motors, steel couplers','2.4 m reach × 0.20 × 0.22'),
 ('spares locker and fasteners',1,32,'Al honeycomb','1.7 × 0.85 × 0.65'),
 ('mate spine and isolation bracket',1,42,'CFRP/Al','3.4 × 0.6 × 0.4'),
 ('service radio and tracking',2,9,'Al, silica, Si','0.40 × 0.35 × 0.22')])
ion=items('ring delivery SEP pod per generator',[
 ('gridded ion assembly',15,14,'Mo grids, Ti gimbal, ceramic insulators','0.50 Ø × 0.68'),
 ('power processor and isolator',15,10,'SiC, Al cold plate, Cu','0.42 × 0.38 × 0.16'),
 ('Xe pressure sphere',5,38,'Ti liner/carbon overwrap','0.96 Ø; 400 kg usable per sphere assumed'),
 ('gas regulator and plumbing',2,12,'Ti, stainless','1.2 × 0.12 × 0.15'),
 ('pod truss and harness',1,63,'Al, Cu','3.4 × 2.4 × 1.1'),
 ('radiator leaf and loop',6,13,'Al heat pipe, optical solar reflector','2.0 × 3.0 × 0.025; two faces'),
 ('radiator root pump and hinge',2,13,'Al, steel, motor','0.42 × 0.30 × 0.26')])
def total(rows):return sum(r['total_kg'] for r in rows)
assert total(surface)==11700 and total(work)==10000
