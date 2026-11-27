"""Round 2 service export. The legacy R1 transmission function remains available to old callers."""
import math
import sys
sys.dont_write_bytecode = True
from interface import HERE, Q_, load_params, save_json
ROOT = HERE.parent
CFG = load_params(HERE/'params.yaml')['round2']

def publish(name, data):
    path = HERE/'out'/name
    tmp = path.with_suffix('.part')
    save_json(tmp, data)
    tmp.replace(path)

def feeder(available, length=100):
    if not math.isfinite(available) or not math.isfinite(length) or available<0 or length<0:
        raise ValueError('Feeder power and length must be finite and nonnegative')
    f=CFG['feeder']
    source=min(available,f['voltage_V']*f['continuous_current_A'])
    current=source/f['voltage_V']
    resistance=(2*Q_(length,'m')*Q_(f['resistivity_hot_ohm_m'],'ohm*m')/Q_(f['conductor_mm2'],'mm^2')).to('ohm').magnitude
    wire=current**2*resistance
    joints=current**2*f['joint_resistance_loop_ohm']
    received=source-wire-joints
    output=received*f['receiver_converter_eff']
    return dict(source_W=source, conditioned_user_W=output, available_unused_W=available-source,
                current_A=current, length_m=length,hot_loop_ohm=resistance,
                conductor_heat_W=wire,joint_heat_W=joints,converter_heat_W=received-output,
                total_loss_W=source-output,efficiency=output/source if source else 0)

def r2_interface():
    f=CFG['feeder']
    parts=[dict(name=a,material=b,dimensions_m=c,count=n,unit_kg=m,installed_kg=n*m,import_fraction=i,life_years=y)
           for a,b,c,n,m,i,y in f['parts']]
    for row in parts:
        n=row['count']; unit=row['unit_kg']; life=row['life_years']
        spares=math.ceil(n*.05); replacements=n*((20-1)//life)
        shipped=unit*(n+spares+replacements)
        row.update(commissioning_spares_count=spares,replacements_before_20yr_retirement=replacements,
                   accepted_through_life_kg=shipped,packaging_through_life_kg=.06*shipped,
                   gross_factory_feed_kg=shipped/.92,retired_hardware_kg=unit*(n+replacements))
    return dict(revision='r2',interface_version=2,type='wired DC customer port',baseline_optical_head_count=0,
                baseline_transmitter_mass_kg=0,baseline_beam_W=0,firm_external_W=0,
                aperture_m=None,wavelength_m=None,frequency_Hz=None,pointing_requirement=None,phasing_requirement=None,time_sync_requirement=None,mass_per_launched_W_kg_W=None,external_dimensions_m=None,installed_mass_kg=0,dc_to_beam_efficiency=None,
                voltage_V=f['voltage_V'],continuous_current_A=f['continuous_current_A'],
                reference_feeder=feeder(f['reference_source_W']),feeder_external_dimensions_m=[100,1,0.866],feed_connector='regulated 1 kV, conditional 350 A; cold plate and support are separate from source inventory',feeder_parts=parts,
                installed_feeder_kg=sum(r['installed_kg'] for r in parts),
                first_fill_feeder_import_kg=sum(r['installed_kg']*r['import_fraction'] for r in parts),
                boundary='PV bus supplies regulated 1 kV DC; price source-side conversion separately if COL bus differs. Load converter cold plate exports heat to host. Full 100 m support included.',
                legacy_optical_comparator='../notes/round1/transmitter_spec.json',
                wireless_hardware='optional separate payload, no automatic scaling or manufacturing debit on COL')

def main():
    spec=r2_interface()
    publish('transmitter_spec.json',spec)
    from integration_r2 import build
    export=build(spec,feeder)
    publish('beaming.json',export)

if __name__=='__main__':
    main()
