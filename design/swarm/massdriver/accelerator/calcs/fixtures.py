"""Static rack-pallet screen and depot acceptance. Not a vehicle load rating."""
import json
from procurement import parts
from review import OUT,p,q

def main():
    rows=parts('transfer_pallet')['components']
    dims={r['part']:r['dimensions_mm'] for r in rows}
    _,B,tf=q(dims['Longeron top flange'],'mm').to('m')
    _,tw,hw=q(dims['Longeron web'],'mm').to('m')
    inertia=(B*(hw+2*tf)**3-(B-tw)*hw**3)/12
    trial=p['pallet_screen']; g=q(trial['gravity_m_s2'],'m/s**2')
    mass=q(p['cargo']['static_interface_kg']+parts('transfer_pallet')['geometric_kg'],'kg')
    # Two bearing lines 3.44 m apart in CAD. Bound all vertical weight as a central point on two beams.
    span=q(3.44,'m'); load=mass*g/2
    bending=load*span/4
    stress=bending*(hw/2+tf)/inertia
    deflection=load*span**3/(48*q(trial['elastic_modulus_GPa'],'GPa')*inertia)
    L,W,_=q(dims['Ground handling foot'],'mm')
    pressure=(mass*g/(4*L*W)).m_as('kPa')
    req=(mass*g/(3*q(trial['bearing_allowance_kPa'],'kPa'))).m_as('m**2')
    # Proposed external hall support plates, 0.25 x 0.25 square. Compare footprints, no bearing-strength credit.
    actual=(mass*g/(3*q(.25,'m')**2)).m_as('kPa')
    out=dict(assumed_gross_static_kg=mass.magnitude,beam_max_stress_MPa=stress.m_as('MPa'),
             midspan_deflection_mm=deflection.m_as('mm'),nominal_four_foot_kPa=pressure,
             required_area_per_three_effective_feet_m2=req,three_250mm_square_pads_kPa=actual,
             free_thermal_growth_mm=(q(3.8,'m')*trial['expansion_per_K']*trial['temperature_swing_K']).m_as('mm'))
    assert pressure>trial['bearing_allowance_kPa']>actual
    (OUT/'pallet_load.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':
    main()
