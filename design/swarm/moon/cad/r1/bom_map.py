"""Connect CAD names to the landed seed schedule without inventing component masses."""
from source import PARTS

SCHEDULE = {
    'Sheltered spares':['Sheltered spare stores'],
    'Tool-change bench':['Bench, robot and tool changer'],
    'Separation bench':['Coupon electrorefining and separation bench'],
    'Work apron':['Service apron pavers'],
    'Tracker':['Laminated cell wing','Pantograph and battens','Azimuth head and elevation yoke','Telescopic lattice mast','Anchor shoe blocks'],
    'Radiator tile':['Warm radiator tile and header','Cold radiator tile and header','Shade and strut set','Radiator foot tiles'],
    'Energy rack':['Cell strings with pack monitoring','Heated pack enclosure'],
    'Converter':['Converter and protection rack'],
    'MRE cell':['Split vessel and flange','Hot cartridge with electrode shoe','Thermal shield and heater pack','Tap, drive and oxygen hood'],
    'Rectifier':['Isolated rectifier and leads'],
    'Oxygen receiver':['Oxygen buffer sphere'],
    'Opposed drum excavator':['Drums with teeth','Arms and sealed drum drives','Chassis with power and avionics','Wheel and drive'],
    'Transfer lock':['Dirty/clean transfer lock'],
    'Metrology rack':['Metrology and electrical test racks'],
    'Regolith hauler':['Tipping body and lid','Chassis, pack and actuators','Wheel and motor'],
    'Mobile manipulator':['Mobile crane and manipulator','Removable base counterweight'],
    'Anneal tunnel':['Annealing tunnel and conveyor'],
    'Diamond tooling':['Diamond saw, mill and fixture bed'],
    'Fluid recovery':['Clean-fluid recovery skid'],
    'Gas conditioning':['Filter, cooler, analyzer, oil-free compressor'],
    'Thermal pump':['Pump and heat exchanger rack'],
    'Regolith prep':['Enclosed receiving hopper and screen','Screw feeder and airless transfer sleeve'],
    'Glass press':['Melt and press furnace'],
    'Clean canopy':['Sealed clean canopy and pump set'],
    'Deposition skid':['Deposition and activation cluster'],
    'Zone trial':['Directional freeze and zone trial station'],
    'Service gallery':['Service gallery shell modules'],
    'Relay terminal':['Terminal and mast'],
    'Service gantry':['Offload gantry and winch bridge','Crane ground pads'],
    'Stock bay':['Stock bays with replaceable liner'],
    'Return stillage':['Lidded export stillage'],
    'Scale cart':['Scale and pallet handling cart'],
}

def tie_schedule(geometry):
    assert set(geometry)==set(SCHEDULE)
    linked=set()
    for unit,names in SCHEDULE.items():
        assert set(names)<=PARTS.keys()
        geometry[unit]['owner_schedule_rows']=names
        linked.update(names)
    return sorted(set(PARTS)-linked)
