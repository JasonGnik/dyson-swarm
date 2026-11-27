"""Incident exposure and material-loss screens. Numerical assumptions are named in FILM.md."""
from math import erf, exp, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.constants import Avogadro, electron_mass, elementary_charge, proton_mass
from scipy.constants import physical_constants

YEAR = 365.25 * 86400
AL_MOLAR_KG = 0.0269815386
AL_ATOM_KG = AL_MOLAR_KG / Avogadro
WHI_URL = "https://lasp.colorado.edu/lisird/latis/dap/whi_ref_spectra.csv"


def electron_face(density_m3, drift, temperature_eV):
    """First and third positive normal-velocity moments of a drifting Maxwellian."""
    sigma = sqrt(temperature_eV * elementary_charge / electron_mass)
    z = drift / sigma
    phi = exp(-z*z/2) / sqrt(2*pi)
    prob = (1+erf(z/sqrt(2)))/2
    first = drift*prob + sigma*phi
    third = (drift**3 + 3*drift*sigma**2)*prob + (drift**2+2*sigma**2)*sigma*phi
    energy = electron_mass/2 * (third/first + 2*sigma**2)
    return dict(incident_cm2_s=density_m3*first/1e4, incident_mean_eV=energy/elementary_charge,
                incident_J_m2_yr=density_m3*first*energy*YEAR)


def wind(radius, area, al_density, years):
    # Table 3 mean normalized mass flux and alpha/proton number flux, McComas et al.
    # Second case uses the NASA Minow and McWilliams engineering inputs to bracket slower wind.
    cases = [('polar', 2.4e8/(1+4*.0445), .0445, 758, 768),
             ('slow_reference', 3.2e8, .038, 450, 450)]
    result = {}
    for name, proton_1au, ratio, vp, va in cases:
        p = proton_1au / radius**2
        a = ratio*p
        electron_net = p+2*a
        ions = {}
        for species, flux, velocity, mass in [('proton', p, vp, proton_mass),
                ('alpha', a, va, physical_constants['alpha particle mass'][0])]:
            energy = .5*mass*(velocity*1e3)**2
            ions[species] = dict(flux_cm2_s=flux, energy_keV=energy/elementary_charge/1e3,
                                 fluence_cm2={y:flux*YEAR*y for y in years},
                                 incident_J_m2_yr=flux*1e4*energy*YEAR)
        n_e = (p/(vp*1e5)+2*a/(va*1e5))*1e6
        drift = electron_net*1e4/n_e
        front, back = (electron_face(n_e, sign*drift, 15.) for sign in [1,-1])
        assert np.isclose(front['incident_cm2_s']-back['incident_cm2_s'], electron_net)
        for face in (front, back):
            face['fluence_cm2'] = {y:face['incident_cm2_s']*YEAR*y for y in years}
        erosion = (p+a)*1e4*.05*AL_ATOM_KG*YEAR/al_density*1e9
        skin_mass = al_density*100e-9
        eq_dose = (sum(x['incident_J_m2_yr'] for x in ions.values())+
                   front['incident_J_m2_yr'])/skin_mass
        # Rounded nearest-energy comparisons. Polar 12.2 keV He lies outside these
        # tables/plots: report H-only as a partial contribution, with no extrapolation.
        polar=name=='polar'
        yields={'Al':(.0105 if polar else .012, None if polar else .120, 1.),
                'Al2O3':(.014 if polar else .020, None if polar else .16,
                         (2*26.98154+3*15.999)/(5*26.98154)),
                'graphitic_C':(.0038 if polar else .0064, None if polar else .0745,12.011/26.98154)}
        normal={}
        for target,(yp,ya,mass_ratio) in yields.items():
            emitted=(p*yp + (a*ya if ya is not None else 0))*mass_ratio
            rate=emitted*1e4*AL_ATOM_KG*YEAR/al_density*1e9
            normal[target]=dict(H_atoms_per_ion=yp,He_atoms_per_ion=ya,
                Al_equivalent_nm_yr=rate,partial_H_only=polar)
        result[name] = dict(normal_incidence_room_temp_screen=normal,ions=ions, electron_net_flux_cm2_s=electron_net,
            electron_core_assumed_eV=15., neutral_plane_electron_front=front,
            neutral_plane_electron_back=back, front_incident_energy_per_100nm_Al_mass_Gy_yr=eq_dose,
            absorbed_polymer_dose_Gy=None, al_proxy_yield_atoms_per_ion=.05,
            exposed_Al_erosion_proxy_nm_yr=erosion, cap_Al_ejecta_kg_s=area*al_density*erosion*1e-9/YEAR,
            years_to_DLR_test_INCIDENT_fluence=2.2e17/(p*YEAR))
    return result


def solar_uv(radius, mean_gain, max_gain, years):
    # Three WHI epochs at 1 AU. Each tabulated sample is the center of a 0.1 nm bin.
    data = np.loadtxt(Path(__file__).parent/'data/whi.csv.gz', delimiter=',', skiprows=1)
    wave = data[:,0]
    assert np.allclose(wave, np.arange(.05,2400,.1)) and np.all(data[:,1:4] >= 0)
    bands = {}
    for name, lo, hi in [('EUV_10_121',10,121),('VUV_10_200',10,200),
                         ('FUV_121_200',121,200),('UV_200_400',200,400)]:
        bins = (wave>=lo)&(wave<hi)
        irradiance = data[bins,1:4].sum(axis=0)*.1
        flux = irradiance/radius**2
        bands[name] = dict(epoch_1au_W_m2=irradiance.tolist(), direct_W_m2=flux.tolist(),
            direct_J_m2={y:(flux*y*YEAR).tolist() for y in years},
            gray_mean_cap_W_m2=(flux*mean_gain).tolist(),
            gray_peak_cap_W_m2=(flux*max_gain).tolist())
    return dict(source=WHI_URL, original_sha256='68e6307aed96472c02f682da117500993d3a24546d0699022535e3c73feefcb9',
                epochs_2008=['Mar25-29','Mar30-Apr04','Apr10-16'], bands=bands,
                equivalent_direct_sun_hours={y:y*YEAR/3600/radius**2 for y in years})


def dust(radius, panel_area, years):
    # Radial beta stream observed by PSP. Local polar angular distribution unknown.
    beta = np.array([.4e-4,.8e-4])/radius**2
    # Grün A3 in grams, one side of a randomly oriented plate at 1 AU, m^-2 s^-1.
    def grun(m):
        return ((2200*m**.306+15)**-4.38 + 1.3e-9*(m+1e11*m**2+1e27*m**4)**-.36
                +1.3e-16*(m+1e6*m**2)**-.85)
    edges=np.geomspace(1e-6,10,281)
    bins=grun(edges[:-1])-grun(edges[1:])
    diam=(6*np.sqrt(edges[:-1]*edges[1:])*1e-3/(pi*2500))**(1/3)
    hole_area=np.sum(bins*pi*(1.093*diam/2)**2)
    larger=[]
    for factor in [.1,1.,10.]:
        hits=grun(1e-6)*factor*YEAR
        larger.append(dict(assumed_combined_face_flux_relative_to_1au_plate=factor,
            ge_1microgram_hits_per_panel_yr=hits*panel_area,
            direct_holes_area_fraction_50yr_1microgram_to_10g=-np.expm1(-hole_area*factor*YEAR*50),
            max_catastrophic_10m_bay_loss_probability_per_hit_for_1pct_in_50yr=
                -np.log(.99)/(hits*100*50)))
    return dict(beta_proxy_hits_m2_s=beta.tolist(), beta_proxy_hits_per_panel_yr=(beta*YEAR*panel_area).tolist(),
        beta_effective_hole_diameter_for_1pct_loss_um={y:(2*np.sqrt(-np.log(.99)/(pi*beta*YEAR*y))*1e6).tolist()
                                                      for y in years},
        large_projectiles=larger, high_latitude_combined_face_flux_measured=False)
