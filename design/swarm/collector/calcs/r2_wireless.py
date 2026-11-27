"""Optional diffuse service power across an electrically isolated gap. No optical pointing mechanism."""
from r2_publish import *
def run(peers):
    parts=[]
    def part(n,mat,d,c,u,side):
        parts.append(dict(name=n,material=mat,dims=d,count=c,unit_mass_kg=u,mass_kg=c*u,subsystem=side,import_fraction=.9 if mat=='board' else .1))
    part('Wide-angle red LED package','board','4 × 4 × 3 mm; four at 0.5 W DC',4,.00035,'source')
    part('Insulated low voltage driver and emitter PCB','board','60 × 60 × 12 mm; current-limited 5 V branch',1,.035,'source')
    part('Flat opal diffuser and retaining clip','glass','60 × 60 × 1.5 mm',1,.014,'source')
    part('Source extrusion and conductively bonded flange','Al','100 × 100 × 12 mm ribbed housing',1,.12,'source')
    part('Fused 5 V service pair','cable','two 0.25 mm² × 1.4 m including jacket and two plugs',1,.018,'source')
    part('Shaded receiver Si segments','Si','96 × 96 × 0.15 mm; two strings of four',8,.00322,'receiver')
    part('PV cover','glass','400 × 200 × 0.6 mm',1,.118,'receiver')
    part('Receiver tile support','Al','400 × 200 × 1 mm perforated leaf with cleats',1,.188,'receiver')
    part('Receiver energy harvester and storage','board','45 × 35 × 10 mm, 10 mF 3 V store',1,.020,'receiver')
    part('Service pallet strain and temperature logger','board','40 × 30 × 9 mm',1,.012,'receiver')
    part('Optically black shroud','Al','400 × 200 mm opening × 60 mm deep, three 0.3 mm folded sides',1,.042,'receiver')
    part('Nonconducting service clip and wire','PI','four 40 × 18 × 4 mm clips plus 0.4 m internal flex',1,.018,'receiver')
    emitted=2*.35*.9;diam=math.sqrt(.08*4/math.pi)
    # Circular equal-area view factor F = R²/(z²+R²); square edge approximation checked against exact integral.
    from scipy.integrate import dblquad
    def cap(z):return dblquad(lambda y,x:z*z/(math.pi*(z*z+x*x+y*y)**2),-.2,.2,lambda x:-.10,lambda x:.1)[0]
    scenarios=[]
    for z in [1.,2.,3.]:
        optical=cap(z)*emitted*.9
        user=optical*(.096**2*8/.08)*.20*.75-.000030
        scenarios.append(dict(gap_m=z,fraction=cap(z),received_optical_W=optical,net_rail_W=user,
            logger_load_W=.00025,heat_on_receiving_user_W=optical,
            successful=user>=.00025))
    beam=peers['BEAM_network']['receiver_and_optional_source_BOM']
    allocation={k:v for k,v in beam.items() if isinstance(v,(int,float)) and ('mass_kg' in k or 'waste_W' in k or 'cost_floor_kg' in k or 'capacity_W' in k)}
    put('wireless_host',dict(BEAM_owned_optional_packages=allocation,BEAM_component_reference='../../beaming/out/beaming.json#receiver_and_optional_source_BOM',
        external_field_status='zero baseline source heads; external host BOM and receiver waste budgets are optional allocations',product='optional service-pallet power witness, co-manifested source and isolated receiver',
        port_id='COL-r2-shaded-witness',transmitter_type='fixed uncollimated diffuse optical head, engineering assumptions',
        aperture_m=.060,source_DC_W=2/.9,delivered_to_emitter_W=2,P_beamed_W=emitted,baseline_generator_increment_kg=total([x for x in parts if x['subsystem']=='source']),
        matched_receiver_increment_kg=total([x for x in parts if x['subsystem']=='receiver']),parts=parts,materials_by_mass_kg=materials(parts),scenarios=scenarios,
        requires='existing common civil service pallet with fixed opposing pads; direct solar occulted, dark-background differential check, receiver cold start and radiation testing unverified',
        remote_engine_Earth_Moon_firm_W=0,commissioned_W=0,nominal_life_yr=5,
        net_energy_at_named_logger_Wh_in_5yr_at_80pct=.00025*HOURS*5*.8,
        assumed_embodied_input_kWh=total(parts)*604,external_receiver_recovery_unqualified=True))
if __name__=='__main__':run(capture())
