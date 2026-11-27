"""Dimensional engineering cross-checks, using only the fresh photon trace as an input."""
import json
from pathlib import Path
import numpy as np
from pint import UnitRegistry
from scipy.special import ndtr

u = UnitRegistry()
here = Path(__file__).resolve().parent
cases = json.loads((here/"optics.json").read_text())
q = u.Quantity
G = q(6.67430e-11, "m^3/kg/s^2")
mu = q(1.3271244e20,"m^3/s^2")
sun = (mu/G).to("kg")
L = q(3.828e26,"W")
c = q(299792458,"m/s")
au = q(149597870700,"m")
r = .688*au
e0 = q(6.957e8,"m")
year = q(365.25,"day")
ly = year*c
Myr = year*1e6
rad = np.deg2rad
sense = (L/(4*np.pi*c*mu)).to("g/m^2")
g = mu/r**2
fill = (1/1.1)**2
shade_density = q(4.2,"g/m^2")
shade_ref = q(4.7e12,"m^2")
def mag(x, unit):
    return x.to(unit).magnitude

def field(case, distance):
    n = case["bins"]
    z = np.cos(rad(case["rim_deg"]))+(1-np.cos(rad(case["rim_deg"])))*(np.arange(n)+.5)/n
    angles = 2*np.pi*(np.arange(512)+.5)/512
    h = np.sqrt(1-z*z)
    x = h[:,None]*np.cos(angles)*.688-distance
    y = h[:,None]*np.sin(angles)*.688
    height = np.broadcast_to(.688*z[:,None], x.shape)
    weight = np.array(case["ring_mass_kg"])[:,None]/(x*x+y*y+height*height)**1.5
    return [mag(G*q(np.sum(weight*component)/512,"kg")/au**2,"m/s^2") for component in (x,height)]

def mission(case):
    force = q(case["force_N"],"N")
    a = force/sun
    t = (4*4.37*ly/a)**.5
    s = q(case["mass_kg"],"kg")/.95
    rate = s/(50*year)
    virgin = lambda recovery: (s+rate*10*Myr*(1-recovery))/.1
    mercury = q(3.3011e23,"kg")
    shade = shade_ref*(case["block"]/.018)
    data=dict(a_m_s2=mag(a,"m/s^2"), displacement_ly=[mag(.5*a*(v*Myr)**2/ly,"") for v in (1,10,100)],
              ideal_trip_Myr=mag(t/Myr,""),trip_midpoint_speed_m_s=mag(a*t/2,"m/s"),
              shade_area_m2=mag(shade,"m^2"),shade_mass_kg=mag(shade*shade_density,"kg"),
              shade_count=mag(shade/(np.pi*q(.3,"m")**2),""),
              force_N_per_W_intrinsic=mag(force/L,"N/W"),force_N_per_W_first_hit=mag(force/(L*case["active_sky"]),"N/W"),
              stock_kg=mag(s,"kg"),turnover_kg_s=mag(rate,"kg/s"),ore_Mercury_0recovery=mag(virgin(0)/mercury,""),
              ore_Mercury_999recovery=mag(virgin(.999)/mercury,""),
              min_recovery=1-mag((.1*mercury-s)/(rate*10*Myr),""),
              cap_accel_x_z_m_s2={str(d):field(case,d) for d in (0,.387,1.,30.07)})
    for yrs, distance in zip((1,10,100),data["displacement_ly"]):
        assert abs(mag((a*yrs*Myr)**2/(2*a*ly),"")/distance-1)<1e-12
    # shade energy at Earth
    assert abs(case["direct_gain"]*(1-case["block"])+sum(case["ir_inner_outer"])-1)<1e-12
    return data

flow=q(1e12,"kg/s")
primary=.25*flow*.004*c
slow=.75*flow*.0001*c
v=primary/(.75*flow)
power=.5*.75*flow*v**2
power0=.5*.75*flow*(.0001*c)**2
inlet=(primary-slow)/flow
work=mu/e0
critical=L/(work+power/flow)
assert abs(mag(.75*flow*v/primary,"")-1)<1e-14
result=dict(absorber_g_m2=sense.magnitude,mirror_g_m2=2*sense.magnitude,
            rho90_g_m2=1.9*sense.magnitude, slot_average_g_m2=1.9*fill*sense.magnitude,
            pitched_5deg_g_m2=sense.magnitude*(.1*np.cos(rad(5))+1.8*np.cos(rad(5))**3),
            flux_W_m2=mag(L/(4*np.pi*r**2),"W/m^2"), gravity_m_s2=mag(g,"m/s^2"),
            sun_mass_kg=mag(sun,"kg"), solar_half_angle_deg=np.rad2deg(np.arcsin(mag(e0/r,""))),
            bare_control_ceiling_g_m2=sense.magnitude*1.9*.98,
            paired_return_probability_upper=ndtr((np.tan(np.arcsin(mag(e0/r,"")))-np.tan(rad(1)))/np.hypot(.002,.0001)),
            runs=[mission(row) for row in cases],
            jet=dict(primary_N=mag(primary,"N"),slow_N=mag(slow,"N"),ratio=mag(slow/primary,""),
                     balance_km_s=mag(v,"km/s"),input_km_s=mag(inlet,"km/s"),
                     input_power_L=mag(.5*flow*inlet**2/L,""),correct_power_W=mag(power,"W"),
                     slow_power_L=mag(power0/L,""),correct_power_L=mag(power/L,""),power_ratio=mag(power/power0,""),
                     ratio_to_paper_rounded=mag(power/L,"")*1e6,
                     combined_cap_kg_s=mag(critical,"kg/s"),
                     combined_cap_a=mag(primary/flow*critical/sun,"m/s^2"),
                     ideal_lift_only_a=mag(primary/flow*L/work/sun,"m/s^2")))
(here/"mission.json").write_text(json.dumps(result,indent=2)+"\n")
