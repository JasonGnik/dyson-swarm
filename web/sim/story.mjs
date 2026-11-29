// A proposed construction sequence. The numerical mission begins after emplacement.
export const guide=[
  ['Catch the sunlight','A single panel catches little light. Put a great many in orbit around the Sun and their power adds up.','Why a swarm?','Separate wings can turn toward the Sun while leaving room for their neighbors to pass.',['sun','collector']],
  ['Send light to the pole','The collectors power beams of light. Relay dishes turn those beams toward the same patch near the Sun’s north pole.','A bend in the beam','The blue line traces infrared light. A relay near the Sun’s edge can reach a patch that a collector cannot see directly.',['collector','relay','pole']],
  ['Let the gas escape','Where the beams meet, solar gas heats up. If the gas gains enough energy, it can climb out of the Sun’s gravity and keep going.','Why one hot patch?','Gas escaping in every direction would give the Sun little net push. Here the escaping stream carries momentum north.',['relay','pole','sun']],
  ['Push the Sun south','The gas carries momentum north. The Sun picks up momentum south, like a skater who throws a weight forward and rolls backward.','Follow the opposite motions','The pale arrow follows the Sun. The dashed line stays behind as a reference. The displacement is enlarged so you can see it.',['pole','sun']],
  ['Bring the planets along','As the Sun moves, its gravity still bends the planets’ paths. The helpers give them a matching push and correct small changes in their orbits.','Why planets need help','Light pushes masses in orbit around each rocky planet. Their gravity tugs the planet itself. The giant planets also use gas jets.',['relay','receiver','Earth']],
  ['Keep comets on course','Far outside the planets, the Sun’s grip is weak. A shepherd attached to a comet uses its ice to nudge it away from a path into the inner system.','A small push, early','The two tracks show how a gentle nudge can change where a comet goes. The design still needs a way to find nearly every dangerous body.',['collector','shepherd']]
];
export const overview=['A star in motion','In this proposed engine, sunlight powers a stream of gas from one pole. The escaping gas pushes the Sun the other way.',['collector','relay','pole']];
export const roadmap=[
 ['Launch the first tools','Starship and other reusable rockets would carry the first tools off Earth. Cheaper flights would make it easier to send spares and people.',6,['Earth']],
 ['Make things off Earth','Lunar workshops would test how to work local rock. Near Mercury, abundant sunlight could power larger furnaces and machine shops.',4,['Earth','Mercury']],
 ['Grow the factories','A workshop would have to make parts for another workshop as well as its own spares. That is how production could grow beyond what Earth can launch.',0,['Mercury','collector']],
 ['Fill the collector orbits','Factories would turn thin sheets into collecting wings. Tugs would carry the folded craft inward and release them into separate orbits.',0,['sun','collector']],
 ['Put relays in position','Tugs would deliver the relay dishes. Each dish would unfold, find its neighbors and practice sending light at low power.',1,['collector','relay','pole']],
 ['Deliver the helpers','Carriers would take receiver heads and ballast to the planets. The heads would join local rings before anyone tried to move the Sun.',4,['relay','receiver','Earth']],
 ['Reach the distant comets','Survey craft would find the nuclei first. Carriers would match their paths and leave thrusters anchored to the ice, long before ignition.',5,['collector','shepherd']],
 ['Light the engine','With the planet and comet systems working, the relays could bring the polar beams up slowly. Gas would begin to escape and the Sun would start to move.',2,['collector','relay','pole','sun']]
];
const format=n=>n.toLocaleString('en-US',{maximumFractionDigits:1});
export function articles(p){
 const v=p.active.visuals,e=p.active.events[1];
 const info={
 collector:{title:'Sunlight collector',kind:'Hardware',what:'Four broad wings catch sunlight. This reference craft turns it into electricity. The engine would need a lighter version built for sending power.',connection:'Sun → collector → relay',ids:['sun','collector','relay'],shot:0,
 why:'Thin wings catch a lot of light for the mass we have to move. The central body steers them, and radiator leaves shed waste heat.',
 build:'The proposed factories would assemble cells in wing cassettes. A tug would release the folded craft into its own solar orbit, where the wings would open.',
 us:'A scattered fleet could keep supplying power while individual craft are replaced.',
 stats:[['Projected aperture',format(p.reference_collector_m2)+' m²','reference_collector_m2'],['Wet mass',format(p.collector_kg)+' kg','collector_kg']]},
 relay:{title:'Polar relay',kind:'Hardware',what:'A dish intercepts light from the swarm and redirects it onto the Sun’s working pole.',connection:'Collector → relay → heated pole',ids:['collector','relay','pole'],shot:1,
 why:'Separate steerable sectors keep the light on target as the craft move. Radiators carry away heat that the optics absorb.',
 build:'Factories would assemble the dish in sections. A tug would deliver it to a clear line of sight around the Sun’s edge, where crews or robots could align it at low power.',
 us:'Many small streams of light can heat the same patch of gas.',
 stats:[['Light wavelength',format(v.beam_wavelength_m*1e6)+' μm','active.visuals.beam_wavelength_m'],['Optical delivery',format(p.polar_conversion.optical_delivery*100)+'%','polar_conversion.optical_delivery']]},
 pole:{title:'Heated pole & exhaust',kind:'Solar process',what:'Light arriving at the pole gives gas enough energy to escape. The escaping gas carries momentum away from the Sun.',connection:'Relay → hot gas → push on the Sun',ids:['relay','pole','sun'],shot:2,
 why:'A narrow stream puts most of the gas’s momentum in one direction. The design assumes the Sun’s magnetic field can guide that much hot gas.',
 build:'The patch forms in the Sun itself. After the relays are in place, operators would raise beam power gradually and measure where the gas goes.',
 us:'This exhaust is the push that could move our whole solar system. Radiation reaching Earth is still an open question.',
 stats:[['Exhaust speed at infinity',format(e.primary_infinity_m_s/1000)+' km/s','active.events.1.primary_infinity_m_s'],['Plume half-angle',v.plume_envelope_half_angle_deg+'°','active.visuals.plume_envelope_half_angle_deg']]},
 receiver:{title:'Planet helper',kind:'Hardware',what:'Light pushes a receiver on a mass orbiting a planet. A small shift of that mass changes how its gravity pulls on the planet.',connection:'Relay → receiver → planet',ids:['relay','receiver','Earth'],shot:4,
 why:'The receiver stays off the surface so its waste heat can escape into space. Multiple rings let the pull change direction.',
 build:'The proposed factories would ship receiver heads to each planet. Tugs would put them on ballast in local orbits. The giant planets would also need separate atmospheric jets.',
 us:'A small correction over a long time helps keep Earth close to its usual orbit and sunlight.',
 stats:[['Inner Earth ring',format(v.ring_radii_m.EMB[0]/1000)+' km','active.visuals.ring_radii_m.EMB.0'],['Earth rings',v.ring_radii_m.EMB.length,'active.visuals.ring_radii_m.EMB']]},
 shepherd:{title:'Comet shepherd',kind:'Hardware',what:'A small craft anchors to a comet, takes in local ice and fires it out as gas. The recoil nudges the comet onto a different path.',connection:'Swarm power → shepherd → comet',ids:['collector','shepherd'],shot:5,
 why:'Using ice already on the comet saves hauling fuel there. A local controller can act while a message from the inner system is still on its way.',
 build:'Surveyors would map each nucleus. A carrier would travel outward, match the comet’s speed and set down the anchor, receiver film and thrust head before the Sun starts moving.',
 us:'An early nudge could prevent a later close pass. How many real comets the survey would miss remains unknown.',
 stats:[['Reference push',format(p.shepherd_unit_force_N)+' N','shepherd_unit_force_N'],['Planned survey stations',format(p.active.comet_defense.guard_observatories),'active.comet_defense.guard_observatories']]},
 sun:{title:'The Sun',kind:'Stellar globe',what:'The Sun supplies both the sunlight and the gas for this engine. Its gravity keeps the planets in orbit as it moves.',connection:'Sun → collector · escaping gas → Sun',ids:['sun','collector','pole'],shot:3,
 why:'Using a star’s own gas avoids lifting a mission’s worth of fuel from Earth. A long, gentle push accumulates into a change of course.',
 build:'The Sun is already here. The construction task is to place collectors, relays and orbit helpers around it before switching on the beams.',
 us:'Earth would travel with its star. The model tracks a trip along the solar axis, including braking. Keeping the biosphere safe is a separate, unresolved problem.',
 stats:[['Radius',format(p.R_sun_m/1000)+' km','R_sun_m'],['Modeled journey',p.target_ly+' light-years','target_ly']]}
 };
 for(const [i,planet] of p.planets.entries()){
  const name=planet.name,rocky=i<4;
  info[name]={title:name,kind:'Planetary globe',shot:4,ids:['relay','receiver',name],connection:'Relay → local helper → '+name,
   what:rocky?'Gravity keeps '+name+' circling the Sun. Nearby weighted rings can pass a small extra pull to the planet.':name+' travels with the Sun. Its helpers trim the orbit, and jets that expel a little atmospheric gas supply a shared push.',
   why:rocky?'Sending light to hardware in orbit keeps most of the added heat away from the surface.':'Using local gas for the steady push lowers the power that would otherwise have to arrive as light.',
   build:'The planet is already in orbit. Carriers would deliver the receiver heads, then tugs would assemble the local rings.'+(rocky?'':' The gas drivers would have to be installed and tested separately.'),
   us:name==='Earth'?'Keeping Earth’s orbit steady helps preserve the sunlight our climate depends on.':'Keeping '+name+' on course also limits changes in its gravitational pull on neighboring worlds.',
   stats:[['Mean orbit size',format(planet.elements[0])+' AU','planets.'+i+'.elements.0'],['Inner helper ring',format(v.ring_radii_m[name==='Earth'?'EMB':name][0]/1000)+' km','active.visuals.ring_radii_m.'+(name==='Earth'?'EMB':name)+'.0']]};
 }
 return info;
}
