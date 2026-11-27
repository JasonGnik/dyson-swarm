"""Round 2 plate text. Dimensions and ratings are from the producer revision."""
from detail import *
F=rowmap(T['feeder_parts']);FD=T['reference_feeder'];RR=HARD['regional_fixed_source_parts']
OPT=RECEIVERS['optical_space'];OP=rowmap(OPT['tile_parts'])
RF=RECEIVERS['rf_space'];RP=rowmap(RF['tile_parts'])
B=BAYS['rf_space'];S=N['structure_and_bay_bus'];REG=P['round2']['regional']
heat=HARD['regional_source_waste_W'];regional_m=HARD['regional_source_mass_kg']
ref=next(x for x in N['feeder_operating_points'] if x['source_W']==FD['source_W'])
def kw(w):return f'{w/1000:g} kW'
def kg(row):return f"{row['unit_kg']:g} kg"
def mm(row):return f'{dims(row)[-1]*1000:g} mm'
def plate(title,subtitle,key,stats,caveat,bar,aux=None):
    return dict(title=title,subtitle=subtitle,key=key,stats=stats,caveat=caveat,bar=bar,aux=aux)
V={
 'feeder_hero':plate('100 m DC feeder','Optional separation kit  /  receiving end and full installed span',[
 ('chord','Triangular carrier','Three aluminum chords carry load between existing hosts.'),
 ('poles','Isolated DC pair','Red marks the positive pole and teal the return. Ceramic standoffs keep them separated.'),
 ('shoe','Sliding attachment',f'{TRAVEL*1000:g} mm shoe travel accommodates {S["axial_free_expansion_m"]*1000:g} mm of trial free expansion.'),
 ('tray','Isolated user converter','Eight cassettes share two plates at the receiving end.')],
 [('Installed kit',f"{T['installed_feeder_kg']:.2f} kg"),('Reference source',kw(FD['source_W'])),('At user meter',f"{FD['conditioned_user_W']/1000:.2f} kW"),('Bus voltage',f"{T['voltage_V']/1000:g} kV")],
 'End and span use separate scales. Thin outlines show 3 × 2 m host interface patches. The selected four-metre host orders zero feeder kits.',1),
 'feeder_exploded':plate('One triangular truss bay','100 m carrier  /  exploded structural repeat',[
 ('chord','Longitudinal chords','Three hollow tubes per bay. Adjacent bays share their transverse frames.'),
 ('web','Alternating diagonals','Each face has one diagonal. Handedness reverses in the next bay.'),
 ('tie','Transverse frame','Three hollow ties make each one-metre triangle.'),
 ('pin','Sleeve and captive pin','A node sleeve joins chord and web members at each corner.'),
 ('poles','Separated conductors','The standoffs carry positive and return poles inside the frame.')],
 [('Bays in span',str(F['space truss chord']['count']//3)),('Chord tubes',str(F['space truss chord']['count'])),('Diagonals',str(F['space truss diagonal']['count'])),('Cross ties',str(F['triangular transverse tie']['count']))],
 'Tube and node sizes to scale. Members displaced for access. The installation includes 51 shared transverse frames.',.5),
 'feeder_cutaway':plate('Feeder service interfaces','Receiving end  /  sectioned cassette and conductor',[
 ('cassette','Opened cassette','The cover lifts off the packaged core and thermal spreader.'),
 ('pad','Contact surface','The spreader seats against the liquid plate.'),
 ('plate','Cold plate','Four cassettes occupy each plate in two rows.'),
 ('coolant','Coolant handoff','The load host accepts converter heat. Separate panels apply when that interface is unavailable.')],
 [('Metal per pole',f"{dims(F['phase conductors'])[1]:g} mm²"),('Jacket diameter',mm(F['double insulation and braid'])),('Converter heat',f"{FD['converter_heat_W']/1000:.2f} kW"),('Optional panels',f"{ref['endpoint_panel_count_4m2']} · {ref['additional_endpoint_cooling_kg']} kg")],
 'Independent scale bars. Jacket layers are stepped back to expose the metal. Strand lay, seals and coolant routing are illustrative.',.25),
 'transmitter_hero':plate('Fixed regional RF source','Independent instrument test  /  optional fixed broad face',[
 ('face','Passive radiating face','A stationary mesh and honeycomb package sits on a fixed bracket.'),
 ('radiator','Heat rejection','Two one-sided radiators serve the source and its converter.'),
 ('bracket','Mounting rail','Bracket and struts close the mechanical load path to the test host.'),
 ('source','Packaged source','The sealed enclosure and cold plate are beneath the face.')],
 [('Physical aperture',f"Ø {REG['emitting_diameter_m']:g} m"),('Bus input',kw(REG['launched_W']/REG['dc_launch_eff'])),('Launched test',kw(REG['launched_W'])),('Installed source',f'{regional_m:g} kg')],
 'Installed envelopes to scale. Face grid is a material illustration. Fixed, docked and dispersed options have equal emitting area.',.5),
 'transmitter_exploded':plate('Fixed source assembly','Regional test  /  separated mechanical packages',[
 ('face','Face and backing','The passive face lifts as one package.'),
 ('radiator','Two radiator panels','The rear headers couple to the source cold side.'),
 ('bracket','Fixed bracket','Rails and braces locate the broad face relative to the host.'),
 ('source','Sealed enclosure','The source, feed enclosure and DC converter are separate service packages.')],
 [('Source enclosure',kg(RR[0])),('Passive face',kg(RR[1])),('Heat to reject',kw(heat)),('Installed source',f'{regional_m} kg')],
 'Package dimensions to scale. Assembly gaps expanded to expose mounts and thermal interfaces.',.5),
 'tile_cutaway':plate('Regional source cold side','Service detail  /  broad face and radiator panels removed',[
 ('plate','Equipment cold plate','Two cold-plate packages accept heat from the electronics.'),
 ('converter','Protected DC input','The disconnect and bus converter occupy a separate package.'),
 ('pipe','Heat pipe','Sealed pipes lead toward the rear panel headers.'),
 ('source','Lifted enclosure','The purchased source is shown at its external dimensions.')],
 [('Source waste',kw(heat)),('Panel capacity',f"{HARD['regional_radiator_one_face_capacity_W']/1000:.2f} kW"),('Radiator count',str(RR[-2]['count'])),('Radiator mass',f"{RR[-2]['total_kg']:g} kg")],
 'Service envelopes to scale. Lift distance and heat-pipe routing are illustrative. Panel capacity assumes the designer’s sink conditions.',.25),
 'receiver_hero':plate('Instrument receiver bay','Host-mounted RF field  /  100 removable tiles and local collection',[
 ('tile','Lifted service tiles','Four cartridges are raised to expose the bay structure.'),
 ('edge','Orthogonal ribs','Eleven longitudinal ribs cross eleven transverse ribs.'),
 ('ties','Rear diagonal ties','Two ties brace the rear plane. Four feet attach the bay to its host.'),
 ('trunk','48 V bay trunk','Ten protected row pairs feed a common metered output.')],
 [('One bay',f"{B['side_m']} × {B['side_m']} m"),('RF bay installed',f"{B['mass_kg']:.3f} kg"),('Trial bus limit',kw(S['bus_max_power_trial_W'])),('Wiring loss at limit',f"{S['conservative_row_and_trunk_loss_W']:.2f} W")],
 'Bay and tile plan dimensions to scale. Lift distances expanded. The two field insets use independent plan scales.',2),
 'relay_or_coronal_emitter':plate('Dedicated optical payload','Optional space instrument  /  separately priced source hardware',[
 ('cabinet','Industrial laser cabinet','The 250 kg cabinet occupies 430 × 808 × 900 mm.'),
 ('passive','Optics service envelope','The open 5.4 × 5.4 × 2.2 m envelope reserves clearance for passive optics.'),
 ('skid','Coolant skid','The filled skid and separate power services account for local conversion losses.'),
 ('radiator','Radiator bank','Nine one-sided panels occupy 36 m² of emitting area.')],
 [('Cost-floor mass',f"{HARD['dedicated_optical_cost_floor_kg']} kg"),('Source DC',f"{HARD['dedicated_optical_source_DC_W']/1000:.2f} kW"),('Optical exit',kw(HARD['dedicated_optical_post_train_W'])),('Heat load',f"{HARD['dedicated_optical_heat_W']/1000:.2f} kW")],
 'Component envelopes to scale. Placement and optical surface are illustrative. The standard collector carries zero optical heads.',1),
 'receiver_cutaway':plate('Optical receiving tile','Removable space module  /  stepped section',[
 ('face','Optical submodules',f"Silica-covered InGaAs. Each {dims(OP['PV submodule'])[0]*1e3:g} mm square carries {DIES} die/carrier units."),
 ('bond','Spreader pads',f"{mm(OP['spreader bond pad'])} graphite and adhesive conduct heat into the rear skin."),
 ('skin','Radiator skin',f"{mm(OP['rear radiator skin'])} coated aluminum sheet spans the tile."),
 ('electronics','Isolated DC output','Bypass packages, paired output leads and two temperature coupons serve the tile.'),
 ('louver','Rear louver','Bimetal hinges vary the exposed radiating area.')],
 [('Installed tile',f"{OPT['unit_tile_mass_kg']:.3f} kg"),('Face packages',str(OP['PV submodule']['count'])),('Skin mass',kg(OP['rear radiator skin'])),('Submodule',f"{OP['PV submodule']['unit_kg']*1e3:g} g")],
 f'Plan dimensions to scale. Optical face, bond and skin thickness ×{SKIN_MAG}. Layer gaps expanded; blades and connectors illustrative.',.25,'card_optical'),
 'rf_section':plate('Space rectenna tile','Receive-only RF face  /  stepped section',[
 ('face','Rectifier card',f"{RP['patterned receive and rectifier card']['count']} cards each hold {RF_PACKAGES} receiving packages."),
 ('bond','Card spacer',f"{mm(RP['card spacer and rear screen'])} honeycomb spacer and rear screen."),
 ('skin','Rear skin',f"{mm(RP['rear radiator skin'])} aluminum sheet rejects heat through the louver cassette."),
 ('electronics','DC interface','Isolated board and paired leads feed the user bus.'),
 ('louver','Space mount','Hinge rails and struts support the replaceable thermal cassette.')],
 [('Installed tile',f"{RF['unit_tile_mass_kg']:.3f} kg"),('Packages per tile',str(RF_PACKAGES*RP['patterned receive and rectifier card']['count'])),('Rear screen sections',str(RP['card spacer and rear screen']['count'])),('Card mass',f"{RP['patterned receive and rectifier card']['unit_kg']*1000:g} g")],
 f'Plan dimensions to scale. Card package and skin thickness ×{SKIN_MAG}. Layer gaps expanded. Copper islands show coverage only.',.25,'card_rf'),
 'rf_mounts':plate('Rectenna mounting options','Common receiving face  /  four installed configurations',[
 ('space','Instrument rack','Two deployable struts support the louvered space tile.'),
 ('mercury','Mercury pedestal','Alumina / titanium pedestals, ground-facing IR skirt and regolith shoes.'),
 ('moon','Lunar anchor','Aluminum legs terminate at two sintered-regolith blocks.'),
 ('earth','Earth rack','Ballast feet, bonded steel rack and an external weather cover.')],
 [(s.capitalize()+' tile',f"{RECEIVERS['rf_'+s]['unit_tile_mass_kg']:.3f} kg") for s in ('space','mercury','moon','earth')],
 'All four mounts use a common scale. Gaps between alternatives and mounting hardware details are illustrative.',.5),
}

V['bay_rear']=plate('Receiver collection frame','Rear service plane  /  tile faces removed',[
 ('branch','Row branch isolation','Ten paired branches collect tile DC. Ceramic blocks illustrate row overcurrent isolation.'),
 ('meter','Bay output boundary','The paired trunk terminates at the isolated meter. External distribution is host-owned.')],
 [('Backbone',f"{B['mass_kg']-100*RF['unit_tile_mass_kg']:.3f} kg"),('Row circuits','10'),('Output bus',f"{S['bus_V']:g} V"),('Row current at limit',f"{S['row_A']:.2f} A")],
 'Frame dimensions to scale. Branch protection packaging and termination routing are illustrative. Tile hardware is shown on its own section plates.',2)
