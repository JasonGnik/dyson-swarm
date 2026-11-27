"""Flux-dependent receiver sensitivity. Each lookup is for a homogeneous equivalent face."""
import math
import numpy as np
from scipy.optimize import brentq
from physics import P

def efficiency(kind, flux):
    p=P['low_flux']
    cap=P['receivers']['kinds'][kind][0]
    if flux <= 0:
        return 0.
    if kind!='optical_space':
        if flux<p['rf_flux_W_m2'][0]:
            return p['rf_eff'][0]*flux/p['rf_flux_W_m2'][0]
        return min(cap, float(np.interp(math.log(flux),np.log(p['rf_flux_W_m2']),p['rf_eff'])))
    thermal_voltage=p['ideality']*1.380649e-23*300/1.602176634e-19
    jphoto=p['responsivity_A_W']*flux
    voc=p['assumed_Voc_at_ref_V']
    shunt=p['shunt_ohm_m2']
    dark=(p['responsivity_A_W']*p['ref_flux_W_m2']-voc/shunt)/math.expm1(voc/thermal_voltage)
    def current(v):
        return jphoto-dark*math.expm1(v/thermal_voltage)-v/shunt
    def slope(v):
        return current(v)-v*(dark*math.exp(v/thermal_voltage)/thermal_voltage+1/shunt)
    vm=brentq(slope,0,thermal_voltage*math.log1p(jphoto/dark))
    return min(cap,p['module_factor']*vm*current(vm)/flux)
