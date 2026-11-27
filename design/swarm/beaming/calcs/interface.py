"""Publish the collector-facing per-terminal interface, independent of peer outputs."""
import math
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'calcs'))
from swarm_common import C, Q_, load_params, save_json

def legacy_interface():
    t = load_params(HERE / 'params.yaml')['terminal']
    mass = sum(row[3] * row[4] for row in t['parts'])
    dc = t['dc_input_W']
    beam = dc * t['dc_to_launched']
    return dict(schema_version=1, status='ASSUMPTION; sizing interface, unqualified, independent space-to-space terminal',
                type='packaged near-IR optical terminal', frequency_Hz=(C.c / Q_(t['wavelength_m'], 'm')).to('Hz').magnitude,
                wavelength_m=t['wavelength_m'], aperture_m=t['diameter_m'], dc_nameplate_W=dc,
                launched_W=beam, dc_to_beam_efficiency=t['dc_to_launched'], waste_heat_W=dc-beam,
                installed_mass_kg=mass, mass_per_dc_input_W_kg_W=mass/dc, mass_per_launched_W_kg_W=mass/beam,
                mass_boundary='Includes filled local cold plate and connections. COL owns external pumps, distribution, radiators, spacecraft bus, and system mass reserve.',
                heat_interface='26 kW at full load; design target plate 320 K, radiator 310 K; demonstrate junction and fluid temperature drops.',
                pointing_requirement='Total centroid displacement <= 0.10 receiver radius, conditional capture bound. Angle in rad <= 0.05 * receiver diameter / range (common length unit).',
                phasing_requirement='Independent intensities; no inter-collector carrier phase or RF/optical clock lock required.',
                time_sync_requirement='Contact scheduling and local receiver readiness only; absolute scheduling accuracy depends on link occultation and operational margin.',
                external_dimensions_m=t['envelope_m'], projected_disk_area_m2=math.pi*t['diameter_m']**2/4,
                cad_parts=[dict(name=a,material=b,dimensions_m=c,count=n,unit_kg=m) for a,b,c,n,m in t['parts']],
                aggregation='N installed terminals times nameplate, constrained by host DC, heat rejection and deck clearance. Do not scale down fixed hardware mass at part load.')

def interface():
    from service_r2 import r2_interface
    return r2_interface()

if __name__ == '__main__':
    from service_r2 import publish, r2_interface
    publish('transmitter_spec.json', r2_interface())
