"""Scalar aperture comparison, thermal and coronal bounds. SI internally."""
import math
import sys
sys.dont_write_bytecode = True
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import j0, j1, jn_zeros
from interface import C, Q_, HERE, load_params

P = load_params(HERE / 'params.yaml')
AU = C.AU.to('m').magnitude
C_M_S = C.c.to('m/s').magnitude
SIGMA = C.sigma_SB.to('W/m^2/K^4').magnitude
MATCH = P['link']['capture']
CORE = P['link']['usable_core']
BROAD = P['link']['spot_broadening']
OFFSET = P['terminal']['max_centroid_offset_over_receiver_radius']

def energy(x):
    return 1 - j0(x)**2 - j1(x)**2

def x_for(target):
    return brentq(lambda x: energy(x)-target, 0., 200.)

IDEAL = 2*x_for(MATCH)/math.pi
GUARDED = 2*x_for(MATCH/CORE)*BROAD/(math.pi*(1-OFFSET))

def area_product(wavelength_m, distance_m, factor=GUARDED):
    return (factor*Q_(wavelength_m, 'm')*Q_(distance_m, 'm')).to('m^2').magnitude

def offset_energy(radius, displacement):
    """Independent radial quadrature of an offset disk through an Airy intensity."""
    def integral(r):
        if r <= radius-displacement:
            azimuth_fraction = 1.
        else:
            cosine = (r*r + displacement**2-radius**2)/(2*r*displacement)
            azimuth_fraction = math.acos(max(-1., min(1., cosine)))/math.pi
        return 2*j1(r)**2/r * azimuth_fraction if r else 0.
    return quad(integral, 0, radius+displacement, points=[radius-displacement], epsabs=1e-10)[0]

def trade():
    rows = []
    for name, band, tx, rx in P['link']['modes']:
        wavelength = band if band>0 else C_M_S/(-band*1e9)
        # Endpoints of the same path/time error, never separate allowances.
        sigma_path = wavelength*math.sqrt(-math.log(.9))/(2*math.pi)
        rows.append(dict(mode=name, wavelength_m=wavelength, dc_to_launched=tx, aperture_intercept_to_dc=rx,
                         conditioned_dc_over_tx_dc=tx*MATCH*rx*P['link']['bus_eff'],
                         path_rms_for_90pct_coherent_gain_m=sigma_path,
                         equivalent_delay_s=sigma_path/C_M_S,
                         aperture_product=[dict(distance_AU=d, ideal_m2=area_product(wavelength,d*AU,IDEAL),
                                                guarded_m2=area_product(wavelength,d*AU))
                                           for d in P['link']['distances_AU']]))
    r = x_for(MATCH/CORE)/(1-OFFSET)
    exact = CORE*offset_energy(r,OFFSET*r)
    first = float(energy(jn_zeros(1,1)[0]))
    assert first < MATCH <= exact
    assert math.isclose(offset_energy(r,0),energy(r),rel_tol=1e-10)
    return dict(rows=rows, ideal_product_over_lambda_L=IDEAL, guarded_product_over_lambda_L=GUARDED,
                ideal_tau=math.pi*IDEAL/4,guarded_tau=math.pi*GUARDED/4,
                first_null_capture=first,offset_quadrature_capture=exact,
                guaranteed_capture=CORE*energy(r*(1-OFFSET)),
                bounded_disk_offset_fraction=OFFSET,one_axis_jitter_over_max_offset_at_99_7pct=1/math.sqrt(-2*math.log(.003)))

def coronal(parent, engine):
    radio=engine['radio_cases']
    f=parent['rf_lift']['frequency_Hz']
    wavelength=(C.c/Q_(f,'Hz')).to('m').magnitude
    shell=1.1*C.R_sun.to('m').magnitude
    trial=radio['central']['incident_RF_W_m2']
    shell_area=4*math.pi*shell**2
    rows=[]
    for radius in [.05,.1,.23,.4,.688,.7]:
        d=radius*AU-shell
        sun=(C.L_sun/(4*math.pi*Q_(radius*AU,'m')**2)).to('W/m^2').magnitude
        rows.append(dict(source_radius_AU=radius, axial_path_AU=d/AU, incident_sun_W_m2=sun,
                         shield_equilibrium_K=(.15*sun/(.85*SIGMA))**.25,
                         max_solar_absorbed_fraction_at_320K=(.72*SIGMA*(320**4-120**4))/sun,
                         apertures=[dict(column_diameter_m=diameter,
                                         ideal_tx_m=area_product(wavelength,d,IDEAL)/diameter,
                                         guarded_tx_m=area_product(wavelength,d)/diameter,
                                         incident_W=trial*math.pi*(diameter/2)**2) for diameter in [2e6,2e7,2e8]]))
    return dict(status='conditional open-column research envelope; no baseline allocation',rows=rows,
                frequency_Hz=f,wavelength_m=wavelength, shell_radius_m=shell,
                source_basis='design/v3/out/lift_compare.json and design/params.yaml',
                delivered_to_lift={k:v['eta_delivered'] for k,v in radio.items()},
                central_slab_flux_W_m2=trial,trial_incident_W=1e25,full_shell_area_m2=shell_area,
                required_area_over_full_shell=1e25/trial/shell_area,
                central_full_shell_feed_ceiling_kg_s=engine['central_supply_if_all_surface_open_kg_s'],
                baseline_committed_RF_W=0,
                native_200MHz_sunlight_to_incident_trial=parent['rf_lift']['eta_chain'],
                optical_gateway_txDC_to_column_before_parasitics=P['terminal']['dc_to_launched']*MATCH*
                    P['receivers']['kinds']['optical_space'][0]*P['link']['bus_eff']*.50*.80)
