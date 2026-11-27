"""Static, circular Sun–Earth shade screens. Independent of the mission ledgers."""
import math
from scipy.optimize import brentq

from v4_params import CONST, SHADE


def equilibrium(direct_gain):
    """One-dimensional rotating-frame balance. SI. Cap IR and perturbations omitted.

    Assumptions: uniform, unshadowed incidence, inverse-square photospheric field,
    4.2 g/m² target loading and Angel's effective reflectivity range.
    Earth GM: JPL DE440, https://ssd.jpl.nasa.gov/astro_par.html.
    """
    solar_mu = CONST['GM_sun_m3_s2']
    earth_mu = 398600.435507e9
    distance = CONST['AU_m']
    mu = earth_mu/(solar_mu+earth_mu)
    omega2 = (solar_mu+earth_mu)/distance**3
    loading = SHADE['areal_density_g_m2']*.001

    def required_reflectivity(d):
        r = distance-d
        inward = solar_mu/r**2 - earth_mu/d**2 - omega2*(r-mu*distance)
        irradiance = CONST['L_sun_W']*direct_gain/(4*math.pi*r**2)
        return inward*CONST['c_m_s']*loading/(2*irradiance)

    def solve(reflectivity):
        return brentq(lambda d: required_reflectivity(d)-reflectivity,1e9,3e9)

    return {'reference_R':required_reflectivity(SHADE['reference_earth_distance_m']),
            'nominal_m':solve(.045),'control_bounds_m':[solve(.035),solve(.055)]}


def random_overlap(screen_area, diameters):
    """Large uniform Poisson field, parallel rays and opaque projected disks."""
    footprint = math.pi*diameters[0]*diameters[1]/4
    tau = screen_area/footprint
    return tau,1+math.expm1(-tau)/tau
