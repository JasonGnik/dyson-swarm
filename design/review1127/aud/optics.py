"""Independent cap transport in units of intrinsic stellar luminosity and cap radius.
Run with the design venv. No historical calculation/simulation imports or output inputs.
Disk-direction and normal errors are sampled in the local panel frame.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import json
from pathlib import Path

import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc
from pint import UnitRegistry

u = UnitRegistry()
L = 3.828e26 * u.W
GM = 1.3271244e20 * u.m**3 / u.s**2
c = 299792458 * u.m / u.s
AU = 149597870700 * u.m
radius = .688 * AU
rs = 6.957e8 * u.m
gravity = (GM/radius**2).to("m/s^2").magnitude
flux = (L/(4*np.pi*radius**2)).to("W/m^2").magnitude
density_unit = (L/(4*np.pi*c*GM)).to("g/m^2").magnitude
thrust_unit = (L/c).to("N").magnitude
fill = (1000/1100)**2
rho = .9
epsilon_face = .225
sigma_sb = 5.670374419e-8
q = (rs/radius).magnitude
directory = Path(__file__).resolve().parent


def index(z, low, n):
    return np.minimum(n-1, np.maximum(0, ((z-low)*n/(1-low)).astype(int)))


def packets(rim, slope, cant, n, exponent, seed, aperture, vane):
    # Transport per unit luminosity from each latitude band. Histogram weighted
    # incident energy, projected pressure and escaping momentum separately.
    lower = np.cos(np.deg2rad(rim))
    fraction = fill*aperture*(1-lower)/2
    back = np.zeros((n,n))
    incident = np.zeros_like(back)
    radial = np.zeros_like(back)
    lateral = np.zeros_like(back)
    escaped_delta = np.zeros(n)
    axial_incident = np.zeros(n)
    miss_power = np.zeros(n)
    generator = qmc.Sobol(7 if vane is not None else 6, scramble=True, seed=seed)
    chunk = min(2**exponent, 2**16)
    count = 2**exponent
    for _ in range(count//chunk):
        points = generator.random(chunk).T
        z = lower + (1-lower)*points[0]
        h = np.sqrt(1-z*z)
        phi = 2*np.pi*points[2]
        b = q*np.sqrt(points[1])
        x, y, w = b*np.cos(phi), b*np.sin(phi), np.sqrt(1-b*b)
        # tangent x points toward increasing cap-axis latitude
        in_z = z*w + h*x
        # Nearest root along the backward line to the source photosphere
        source_z = (z*b*b - h*x*w + in_z*np.sqrt(q*q-b*b))/q
        source = index(source_z,-1,n)
        panel = index(z,lower,n)
        rms = np.hypot(slope,.1)*.001
        nx = rms*ndtri(points[3])
        if vane is not None:
            nx += (points[6]<.1)*np.tan(vane[panel])
        ny = rms*ndtri(points[4]) + np.where(points[5]<.5,-1.,1.)*np.tan(np.deg2rad(cant))
        twice_dot = 2*(x*nx+y*ny+w)/(1+nx*nx+ny*ny)
        rx, ry, rw = x-twice_dot*nx, y-twice_dot*ny, w-twice_dot
        out_z = z*rw+h*rx
        b2 = rx*rx+ry*ry
        hit = (b2 <= q*q) & (rw<0)
        target_z = (z*b2 - rw*h*rx - np.sqrt(np.maximum(0,q*q-b2))*out_z)/q
        target = index(target_z[hit],-1,n)
        np.add.at(back,(target,source[hit]),rho*fraction*n/count)
        np.add.at(incident,(panel,source),n/count)
        np.add.at(radial,(panel,source),(w-rho*rw)*n/count)
        np.add.at(lateral,(panel,source),(x-rho*rx)*n/count)
        np.add.at(axial_incident,source,in_z/count)
        np.add.at(escaped_delta,source[~hit],out_z[~hit]/count)
        np.add.at(miss_power,source[~hit],1/count)
    # Iterate the successive returns as an energy cascade, retain full source anisotropy.
    lum = np.ones(n)
    for _ in range(100):
        update = 1 + back@lum
        if np.max(abs(lum-update))<2e-14:
            break
        lum = update
    assert np.max(abs(lum-1-back@lum))<5e-13
    lighting = incident@lum
    centers = np.linspace(-1+1/n,1-1/n,n)
    solar_axial = 2/3*np.mean(lum*centers)
    specular = rho*fraction*(escaped_delta@lum)
    unobstructed = lum.mean() - fraction*lighting.mean()
    missed = rho*fraction*(miss_power@lum)
    optical_force = fraction*(axial_incident@lum) - solar_axial - specular
    return lower, fraction, lum, lighting, radial@lum, lateral@lum, optical_force, unobstructed, missed


def thermal(lower, fraction, lighting):
    # Solve the two-face gray balance by fixed-point iteration of the interior
    # irradiance. An interior sphere has uniform patch-to-patch view factor per area.
    n = len(lighting)
    absorbed = (1-rho)*lighting*flux
    irradiation = 0.
    for _ in range(100):
        thermal_face = (absorbed+epsilon_face*irradiation)/2
        inner = thermal_face + (1-epsilon_face)*irradiation
        irradiation = fraction*np.mean(inner)
    outer = thermal_face
    assert np.max(abs(absorbed+irradiation-inner-outer))<1.e-8
    z = lower + (np.arange(n)+.5)*(1-lower)/n
    h = np.sqrt(1-z*z)
    angles = 2*np.pi*(np.arange(256)+.5)/256
    dot = z[:,None,None]*z[None,:,None] + h[:,None,None]*h[None,:,None]*np.cos(angles)
    chord = np.sqrt(2*(1-dot))
    # Row emits, column receives. Radial direction cosine at receiver = chord/2.
    deposited = fraction*(inner@chord.mean(axis=2))/(2*n)
    tangent_cos = (z[None,:,None]*dot-z[:,None,None])/(h[None,:,None]*chord)
    ir_lateral = fraction*(inner@tangent_cos.mean(axis=2))/n
    blocked_pz = fraction*np.mean(inner[:,None]*(z[None,:]-z[:,None])*np.mean(1/chord,axis=2))
    escaped_pz = np.mean(2/3*z*(outer-inner))-blocked_pz
    pressure_flux = deposited+2/3*(inner-outer)
    ir_escaped = fraction*np.mean(outer+(1-fraction)*inner)/flux
    return z, inner, outer, pressure_flux, ir_lateral, escaped_pz, ir_escaped, (outer/(epsilon_face*sigma_sb))**.25


def earth_view(lower, lum, inner, outer, aperture):
    # Independent area-midpoint observations, normalize to bare 1 AU.
    mu = -1+2*(np.arange(2048)+.5)/2048
    nx = np.sqrt(1-mu*mu)[:,None]*np.cos(2*np.pi*(np.arange(256)+.5)/256)
    parallax = (rs/AU).magnitude
    weight = np.maximum(nx-parallax,0)/(1+parallax**2-2*parallax*nx)**1.5
    direct = np.average(lum[index(mu,-1,len(lum))],weights=weight.mean(axis=1))
    s = .688
    z = lower+(1-lower)*(np.arange(2048)+.5)/2048
    cos_phi = np.cos(2*np.pi*(np.arange(2048)+.5)/2048)
    sums = np.zeros(2)
    for batch in np.array_split(z,32):
        x = np.sqrt(1-batch**2)[:,None]*cos_phi
        dist = np.sqrt(1+s*s-2*s*x)
        alignment = (x-s)/dist
        # Ray to Earth in cap-radius units. Second sphere intersection (near side).
        z_exit = batch[:,None]*(1+2*s*alignment/dist)
        transmission = np.where(z_exit>=lower,1-fill*aperture,1)
        ring = index(batch,lower,len(inner))
        sums[0] += np.mean(inner[ring,None]*np.maximum(-alignment,0)*transmission/dist**2)/32
        sums[1] += np.mean(outer[ring,None]*np.maximum(alignment,0)/dist**2)/32
    ir = 2*(1-lower)*fill*aperture*sums/flux
    return direct, ir


def run(rim,slope,cant,n,exponent,seed,aperture=1.,vane=None):
    lo, f, lum, lighting, load, optical_lateral, photon_force, direct_power, missed = packets(rim,slope,cant,n,exponent,seed,aperture,vane)
    z, inner, outer, ir_pressure, ir_lateral, pz, ir_escaped, temp = thermal(lo,f,lighting)
    sigma = density_unit*(load+ir_pressure/flux)
    area = (4*np.pi*radius**2*f).to("m^2")
    mass = (area*sigma.mean()*u.g/u.m**2).to("kg").magnitude
    direct, ir = earth_view(lo,lum,inner,outer,aperture)
    block = 1-(1-sum(ir))/direct
    force = thrust_unit*(photon_force-f*pz/flux)
    assert abs(direct_power+missed+ir_escaped-1)<1e-10
    assert 0<force<thrust_unit and np.all(temp<400)
    vane_authority = lighting*2*rho*.1*np.cos(np.deg2rad(5))**2*np.sin(np.deg2rad(5))
    lateral_fraction = np.abs(optical_lateral+ir_lateral/flux)/vane_authority
    return dict(lateral_over_incident=((optical_lateral+ir_lateral/flux)/lighting).tolist(),
                projected_optical_fraction=aperture,
                max_lateral_over_vane_authority=lateral_fraction.max(),
                rim_lateral_components_over_bare=[optical_lateral[0],ir_lateral[0]/flux],
                rim_vane_authority_over_bare=vane_authority[0],
                rim_deg=rim, slope_per_axis_mrad=slope, facet_cant_deg=cant, bins=n,
                sample_power=exponent,seed=seed,active_sky=f,area_m2=area.magnitude,
                force_N=force,film_IR_force_N=-thrust_unit*f*pz/flux,
                escapes_L=[direct_power,missed,ir_escaped],energy_residual_L=direct_power+missed+ir_escaped-1,
                solar_emission_L=lum.mean(),direct_gain=direct,ir_inner_outer=ir.tolist(),block=block,
                max_K=temp.max(),mass_kg=mass,sigma_g_m2=[sigma.min(),sigma.mean(),sigma.max()],
                ring_mass_kg=(area.magnitude*sigma*.001/n).tolist())


if __name__ == "__main__":
    rim_alpha = 42.59-7.1-np.rad2deg(np.arcsin(q))
    scenarios = [(75,2,0,64,17,19),(75,2,0,64,20,7),(75,2,0,96,20,123),
                 (rim_alpha,2,0,64,20,7),(75,4,0,64,18,7),
                 (75,2,1,64,19,7),(75,2,1,96,20,123),(rim_alpha,2,1,64,19,7),
                 (75,2,0,64,19,7,.9877039239531078), (75,2,1,64,19,7,.9877039239531078)]
    cases=[run(*args) for args in scenarios]
    (directory/"optics.json").write_text(json.dumps(cases,indent=2)+"\n")
    for row in cases:
        print(*(row[k] for k in ("rim_deg","facet_cant_deg","force_N","mass_kg","sigma_g_m2","direct_gain","ir_inner_outer","block","max_K")))
