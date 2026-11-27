"""Reuse the eight-planet IAS15 integration; report references and real impulse budgets."""
from math import sqrt
import r2_orbits as orbit
from r2_io import AU, GM, L, LIGHT, YEAR, peer
from r3_engine import config, export


def calculate():
    bands=config()['outer_bands_AU']
    orbit.RADII=[(lo+hi)/2 for lo,hi in bands]
    gen=peer('collector/out/industrial_generator.json')
    control=peer('collector/out/industrial_control.json')
    mass=gen['reference_mass_kg']+gen['host_incremental_kg']
    records=[]
    for epoch in [0,7,19]:
        records.extend(orbit.service_tracks(epoch,gen['area_m2']/mass))
    for row in records:
        r=row['r_AU']*AU
        # Differential SRP stress, one uncorrected dark assembly next to a lit neighbor.
        acc=L/(4*orbit.np.pi*r*r*LIGHT)*1.14*gen['area_m2']/mass
        row['untrimmed_SRP_m_s2']=acc
        row['seconds_to_consume_half_4m_nominal_gap_from_rest']=sqrt(4/acc)
        row['one_percent_SRP_residual_m_s_per_yr']=.01*acc*YEAR
        row['planet_plus_1pct_SRP_peak_m_s_yr']=max(row['ideal_planet_dv_m_s_yr'])+.01*acc*YEAR
    return dict(trajectories=records,owner_20yr_available_dv_m_s=control['reference_available_delivered_delta_v_m_s'],
        equivalent_annual_dv_m_s=control['reference_available_delivered_delta_v_m_s']/20,
        definition='Three epochs, three years each, eight perturbers and massless SRP-biased circular test particles at 8 degrees. Fixed ideal track upper-control comparison, no self-gravity or individual collision validation. One percent SRP residual is an assumption; full shadow tests time from rest.',
        source='JPL J2000 mean elements and GM via inherited sim/nbody.py.')
if __name__=='__main__':export('reference_orbits',calculate())
