"""Finite-Sun optics, thermal balance and control screens for Case S."""
import argparse
import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import log_ndtr, ndtri
from scipy.stats import qmc

from simcommon import OUT, load_calc, load_params, save_json


# JPL approximate positions (J2000) and DE440 GM, including Earth's Moon.
PLANETS = {
    "Mercury": (.38709927, .20563593, 7.00497902, 22031.868551),
    "Venus": (.72333566, .00677672, 3.39467605, 324858.592),
    "Earth": (1.00000261, .01671123, .00001531, 403503.235625),
    "Mars": (1.52371034, .09339410, 1.84969142, 42828.375816),
    "Jupiter": (5.202887, .04838624, 1.30439695, 126712764.1),
    "Saturn": (9.53667594, .05386179, 2.48599187, 37940584.8418),
    "Uranus": (19.18916464, .04725744, .77263783, 5794556.4),
    "Neptune": (30.06992276, .00859048, 1.77004347, 6836527.100580),
}


def eq34(luminosity, c, rim):
    return luminosity * np.sin(rim / 2)**2 / c


def disk_factor(q):
    """Mean radial direction cosine for photons weighted by planar irradiance."""
    mu = np.sqrt(1 - q*q)
    return (2 / 3) * (1 + mu + mu*mu) / (1 + mu)


def ring_frame(mu):
    sine = np.sqrt(1 - mu**2)
    zero = np.zeros_like(mu)
    return np.column_stack((sine, zero, mu)), np.column_stack((mu, zero, -sine))


def ray_bundle(samples, q, rim, slope, jitter):
    """Disk-uniform projected radiance, with Gaussian normal errors per axis."""
    mu = 1 - (1 - np.cos(rim))*samples[:, 0]
    radial, tangent = ring_frame(mu)
    phi = 2*np.pi*samples[:, 2]
    across = q*np.sqrt(samples[:, 1])
    incident = (np.sqrt(1 - across**2)[:, None]*radial
                + (across*np.cos(phi))[:, None]*tangent)
    incident[:, 1] = across*np.sin(phi)
    # Independent slope and pointing errors combine in quadrature in slope space.
    offsets = np.hypot(slope, jitter)*ndtri(samples[:, 3:5])
    normal = radial + offsets[:, :1]*tangent
    normal[:, 1] = offsets[:, 1]
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    reflected = (incident - 2*np.sum(incident*normal, axis=1)[:, None]*normal
                 if q or slope or jitter else -radial)
    return mu, radial, incident, reflected


def sphere_hit(radial, outward, q):
    """Hit flag and first surface impact, using a cap radius of one."""
    toward = -np.sum(radial*outward, axis=1)
    impact = np.cross(radial, outward)
    b2 = np.sum(impact**2, axis=1)
    hit = (toward >= 0) & (b2 <= q*q)
    # Compute perpendicular offset without subtracting nearly equal radial vectors.
    closest = np.cross(outward, impact)
    point = closest - np.sqrt(np.maximum(0, q*q - b2))[:, None]*outward
    return hit, point


def trace(samples, q, rim, slope, jitter, bins):
    mu, radial, incident, reflected = ray_bundle(samples, q, rim, slope, jitter)
    returned, landing = sphere_hit(radial, reflected, q)
    _, origin = sphere_hit(radial, -incident, q)
    source = ring_index(origin[:, 2]/q, -1, bins)
    target = ring_index(landing[returned, 2]/q, -1, bins)
    panel = ring_index(mu, np.cos(rim), bins)
    return returned, source, target, panel, radial, incident, reflected


def ring_index(mu, lower, bins):
    return np.clip((bins*(mu - lower)/(1 - lower)).astype(int), 0, bins - 1)


def optical_balance(rays, bins, L, rho, absorptance, f, c, local):
    returned, source, target, panel, radial, incident, reflected = rays
    if local:
        kernel = np.bincount(target*bins + source[returned], minlength=bins*bins)
        kernel = (rho*f*bins/len(source))*kernel.reshape(bins, bins)
        brightness = np.linalg.solve(np.eye(bins) - kernel, np.ones(bins))
    else:
        brightness = np.full(bins, 1/(1 - rho*f*returned.mean()))
    weights = brightness[source]
    panel_counts = np.bincount(panel)

    def ring_mean(values):
        return np.bincount(panel, weights=values)/panel_counts

    momentum = incident - rho*reflected
    force_factor = ring_mean(weights*np.sum(momentum*radial, axis=1))
    _, tangent = ring_frame(radial[:, 2])
    lateral_factor = ring_mean(weights*np.sum(momentum*tangent, axis=1))
    illumination = ring_mean(weights)
    solar_pz = (2/3)*np.mean(brightness*(-1 + (np.arange(bins) + .5)*2/bins))
    missed_pz = rho*f*np.mean(weights*reflected[:, 2]*(~returned))
    cap_pz = f*np.mean(weights*incident[:, 2])
    return dict(
        return_fraction=np.sum(weights[returned])/np.sum(weights),
        gain=float(weights.mean()),
        emitted_luminosity_over_L=float(brightness.mean()),
        returned_power_W=rho*f*L*np.mean(weights*returned),
        missed_reflected_power_W=rho*f*L*np.mean(weights*(~returned)),
        solar_plus_specular_thrust_N=L/c*(cap_pz - solar_pz - missed_pz),
        absorbed_power_W=absorptance*f*L*weights.mean(),
        brightness=brightness, illumination=illumination, force_factor=force_factor,
        lateral_factor=lateral_factor,
    )


def face_radiosity(illumination, f, bare_flux, absorptance, eps):
    """Inner radiosity includes reflected IR. The exterior has no incident IR."""
    inner_eps = eps/2
    absorbed = absorptance*bare_flux*illumination
    # J = eps_in*sigma*T^4 + (1-eps_in)*f*mean(J).
    mean_radiosity = (inner_eps/eps)*absorbed.mean()/(1 - f*(1 - inner_eps/2))
    shell_emission = (absorbed + inner_eps*f*mean_radiosity)/eps
    inner = inner_eps*shell_emission + (1 - inner_eps)*f*mean_radiosity
    outer = inner_eps*shell_emission
    return shell_emission, inner, outer


def earth_cap_ir(inner, outer, mu_edges, radius_ratio, fill, bare_earth):
    """Lambertian irradiance on Earth's intercepting disk, normalized to bare sunlight.

    Integrate panel solid angle at the equatorial observer. For an inward ray
    the second shell crossing can be in the slotted cap or in open sky.
    """
    if not 0 < radius_ratio < 1:
        raise ValueError("Earth must be outside the shell")
    # Integrate in equal-area coordinates, splitting azimuth at each visibility edge.
    nodes, weights = np.polynomial.legendre.leggauss(12)
    phi_nodes, phi_weights = np.polynomial.legendre.leggauss(32)
    mu_lo, mu_hi = mu_edges[0], mu_edges[-1]
    width = np.diff(mu_edges)
    mu = (mu_edges[:-1, None] + width[:, None]*(1+nodes)/2).ravel()
    sine = np.sqrt(1-mu**2)
    r = radius_ratio
    ir = dict(inner=0., outer=0.)
    # For v = Earth - panel (in Earth orbital radii), v.n = n_x - r.
    # Far-side rays exit the shell at z/R = mu*(1-r²)/|v|².
    cuts = [np.zeros_like(mu), np.full_like(mu, np.pi)]
    x_cuts = [np.full_like(mu, r)]
    for edge in (mu_lo, mu_hi):
        if edge > 0:
            x_cuts.append((1+r*r-mu*(1-r*r)/edge)/(2*r))
    cuts += [np.arccos(np.clip(x/sine, -1, 1)) for x in x_cuts]
    edges = np.sort(cuts, axis=0)
    mu_weight = (width[:, None]*weights/2).ravel()
    for left, right in zip(edges[:-1], edges[1:]):
        span = right-left
        phi = left[:, None]+span[:, None]*(1+phi_nodes)/2
        nx = sine[:, None]*np.cos(phi)
        distance2 = 1+r*r-2*r*nx
        projected = (nx-r)/distance2**1.5
        exit_mu = mu[:, None]*(1-r*r)/distance2
        transmission = 1-fill*((exit_mu >= mu_lo) & (exit_mu <= mu_hi))
        for face, J, view in (("outer", outer, np.maximum(projected, 0)),
                              ("inner", inner, np.maximum(-projected, 0)*transmission)):
            # Azimuth reflection symmetry cancels the half-interval factor.
            integral = np.sum(mu_weight*np.repeat(J, len(nodes))*span*(view@phi_weights))
            ir[face] += float(fill*r*r*integral/(np.pi*bare_earth))
    return ir


def thermal_balance(illumination, samples, rim, f, bare_flux, absorptance, eps, sb, c, hole=0):
    """Diffuse gray IR exchange for the inner cap face, with equal face emissivities."""
    ring_count = len(illumination)
    shell_emission, inner, outer = face_radiosity(illumination, f, bare_flux, absorptance, eps)
    mu0 = np.cos(rim)
    mu1 = np.cos(hole)
    first_mu = mu1 - (mu1 - mu0)*samples[:, 0]
    second_mu = mu1 - (mu1 - mu0)*samples[:, 5]
    first, _ = ring_frame(first_mu)
    second, _ = ring_frame(second_mu)
    phi = 2*np.pi*samples[:, 6]
    second[:, 1] = second[:, 0]*np.sin(phi)
    second[:, 0] *= np.cos(phi)
    length_floor = np.finfo(float).tiny
    displacement = second - first
    length = np.maximum(length_floor, np.linalg.norm(displacement, axis=1))
    emitter = np.minimum(((1-samples[:, 0])*ring_count).astype(int), ring_count-1)
    receiver = np.minimum(((1-samples[:, 5])*ring_count).astype(int), ring_count-1)
    ir_pz_per_area = (2/3)*np.mean((outer[emitter] - inner[emitter])*first_mu)
    ir_pz_per_area -= f*np.mean(inner[emitter]*displacement[:, 2]/length)
    incoming = f*np.bincount(receiver, weights=inner[emitter]*length/2)
    incoming /= np.bincount(receiver)
    pressure = ((2/3)*(inner - outer) + incoming)/c
    return (shell_emission/sb)**.25, pressure, ir_pz_per_area


def direct_brightening(brightness, parallax, latitude):
    """Photospheric irradiance relative to the bare Sun at the observer."""
    mu = -1 + (np.arange(len(brightness)) + .5)*2/len(brightness)
    phi = 2*np.pi*(np.arange(512) + .5)/512
    cosine = (mu[:, None]*np.sin(latitude) + np.sqrt(1 - mu[:, None]**2)
              * np.cos(latitude)*np.cos(phi))
    weight = np.maximum(0, cosine - parallax)/(1 + parallax**2 - 2*parallax*cosine)**1.5
    return float(np.sum(weight*brightness[:, None])/np.sum(weight))


def planet_screen(radius, rs, au, rim, slope, jitter, brightness, rho):
    """Geometric clearance, conservative specular tails and differential gravity."""
    results = {}
    cap_lat = np.pi/2 - rim
    for name, (a, e, inclination, gm_km) in PLANETS.items():
        lo, hi = a*(1 - e)*au, a*(1 + e)*au
        inc = np.deg2rad(inclination)
        gap = cap_lat - inc
        closest_orbit = np.clip(radius*np.cos(gap), lo, hi)
        separation = np.hypot(radius*np.sin(gap), closest_orbit - radius*np.cos(gap))
        # Absolute acceleration triangle bound, tightened for external planets
        # using the integrated gravity gradient along the Sun-to-panel line.
        gm = gm_km*1e9
        tide = gm*(1/separation**2 + 1/lo**2)
        if lo > radius:
            tide = min(tide, 2*gm*radius/(lo*(lo - radius)**2))
        direct_clearance = (np.rad2deg(gap - np.arcsin(rs/radius))
                            if lo > radius else None)
        # The cap-to-planet ray makes at least this angle with the radial axis.
        offset = np.arcsin(lo*np.sin(gap)/(radius + lo))
        error = max(0, (offset - np.arcsin(rs/radius))/2)
        scale = np.hypot(slope, jitter)
        # Gaussian 2-D slope tail, multiplied by maximum source radiance and
        # an upper bound on projected cap solid angle and irradiance.
        omega = min(4*np.pi, 2*np.pi*radius**2*(1 - np.cos(rim))/separation**2)
        prefactor = rho*float(max(brightness))*omega/(np.pi*(rs/hi)**2)
        log_glint = (float((np.log(prefactor) - .5*(np.tan(error)/scale)**2)/np.log(10))
                     if scale else None)

        vane_error = max(0, error - np.deg2rad(5))
        log_vane = (float((np.log(.1*prefactor) - .5*(np.tan(vane_error)/scale)**2)
                          /np.log(10)) if scale else None)
        results[name] = dict(
            minimum_cap_separation_m=separation, tide_bound_m_s2=tide,
            direct_disk_clearance_deg=direct_clearance,
            interior_orbit=bool(hi < radius), glint_minimum_normal_error_deg=np.rad2deg(error),
            log10_specular_glint_over_bare_sun_upper_bound=log_glint,
            log10_tilted_vane_glint_over_bare_sun_upper_bound=log_vane,
            photospheric_irradiance_over_bare_at_south_equator_north=[
                direct_brightening(brightness, rs/(a*au), latitude)
                for latitude in (-inc, 0, inc)
            ],
        )
    return results


def mercury_glint(samples, q, radius, au, rim, brightness, rho, slope, jitter):
    """Importance-sampled reciprocal specular irradiance at four orbit-envelope corners."""
    a, e, inclination, _ = PLANETS["Mercury"]
    radial, tangent = ring_frame(1 - (1 - np.cos(rim))*samples[:, 0])
    phi = samples[:, 1]*2*np.pi
    scale = np.hypot(slope, jitter)
    standard = ndtri(samples[:, 3:5])
    results = []
    f = np.sin(rim/2)**2
    for orbital_radius in (a*(1 - e)*au/radius, a*(1 + e)*au/radius):
        for latitude in np.deg2rad((-inclination, inclination)):
            planet = orbital_radius*np.column_stack((np.cos(latitude)*np.cos(phi),
                        np.cos(latitude)*np.sin(phi), np.full_like(phi, np.sin(latitude))))
            displacement = radial - planet
            distance = np.linalg.norm(displacement, axis=1)
            reverse_incident = displacement/distance[:, None]
            radial_cosine = np.sum(reverse_incident*radial, axis=1)
            bisector = np.column_stack((np.sum(reverse_incident*tangent, axis=1),
                                        reverse_incident[:, 1]))/(1 + radial_cosine[:, None])
            # Center proposal near the nearest disk edge in normal-slope space.
            offset = np.linalg.norm(bisector, axis=1)
            shift = bisector*np.maximum(0, 1 - .5*q/np.maximum(offset, 1e-15))[:, None]
            tilted = shift + scale*standard
            normal = radial + tilted[:, :1]*tangent
            normal[:, 1] = tilted[:, 1]
            normal /= np.linalg.norm(normal, axis=1)[:, None]
            projection = np.sum(reverse_incident*normal, axis=1)
            reflected = reverse_incident - 2*projection[:, None]*normal
            hit, origin = sphere_hit(radial, reflected, q)
            # Exclude rays to the planet that first pass through the Sun.
            blocked, _ = sphere_hit(radial, -reverse_incident, q)
            use = hit & ~(blocked & (distance > radial_cosine))
            # Panel packing uses nominal area; a slope projects the facet by n dot n0.
            weight = np.exp(-.5*np.sum((tilted[use]/scale)**2 - standard[use]**2, axis=1))
            source = ring_index(origin[use, 2]/q, -1, len(brightness))
            estimate = rho*4*f*(orbital_radius/q)**2*np.sum(
                weight*brightness[source]*projection[use]
                / (distance[use]**2*np.sum(radial[use]*normal[use], axis=1)))/len(samples)
            results.append(dict(radius_AU=orbital_radius*radius/au,
                                latitude_deg=np.rad2deg(latitude),
                                estimated_glint_over_bare_sun=estimate))
    return results


def control(g, loading, rho, planets, au, radius, intensity_span, lateral_bias, segment_side):
    """Linear PD response with bounded actuators and an illustrative error model."""
    vane_fraction, max_tilt = .10, np.deg2rad(5)
    gain = g*vane_fraction*2*rho/(1 + rho)
    lateral_max = gain*np.cos(max_tilt)**2*np.sin(max_tilt)
    wind = 2e-9*(au/radius)**2/loading  # illustrative 1 AU pressure
    tsi = .001*g
    tide = sum(p["tide_bound_m_s2"] for p in planets.values())
    disturbance = wind + tsi + tide
    radial_trim = .02*g
    omega = 1/600  # critically damped, illustrative 600 s time constant
    duration = np.linspace(0, 7200, 361)

    def response(initial, acceleration, authority):
        def rhs(_, state):
            x, v = state
            command = np.clip(-omega**2*x - 2*omega*v, -authority, authority)
            return v, acceleration + command
        return solve_ivp(rhs, (0, duration[-1]), initial, t_eval=duration,
                         rtol=1e-7, atol=1e-9).y[0]

    lateral = response((0, 1), tide + lateral_bias, lateral_max)
    radial = response((0, 0), disturbance, radial_trim)
    sigma_tilt = 1e-4  # per-panel, residual quasistatic vane-angle bias
    sigma_x = gain*sigma_tilt/omega**2
    sigma_rel = np.sqrt(2)*sigma_x
    slot_pitch = segment_side + 100
    # Per mirror upper bound with six nearest neighbors, one independent trial
    # per disturbance interval. A projected overlap is necessary for contact.
    trials = 365.25*86400/3600
    log_rate = (np.log(6*trials) + log_ndtr(-100/sigma_rel))/np.log(10)
    return dict(
        g_m_s2=g, vane_area_fraction=vane_fraction, max_vane_tilt_deg=5,
        lateral_m_s2_per_deg=gain*np.pi/180, lateral_limit_m_s2=lateral_max,
        radial_trim_limit_m_s2=radial_trim,
        radial_full_vane_tilt_trim_span_m_s2=gain*(1 - np.cos(max_tilt)**3),
        tide_sum_bound_m_s2=tide,
        solar_wind_m_s2=wind, tsi_m_s2=tsi, worst_step_m_s2=disturbance,
        local_solar_lateral_bias_bound_m_s2=lateral_bias,
        steady_vane_tilt_linear_deg=(tide + lateral_bias)/(gain*np.pi/180),
        local_radiation_accel_span_over_mean=intensity_span,
        natural_five_year_kick_drift_m=5*365.25*86400,
        lateral_kick_max_excursion_m=float(max(lateral)),
        radial_step_max_excursion_m=float(max(radial)),
        radial_step_steady_offset_m=disturbance/omega**2,
        slot_pitch_m=slot_pitch, edge_gap_m=100, panel_side_m=segment_side,
        capped_active_area_fraction=(segment_side/slot_pitch)**2,
        vane_error_sigma_rad=sigma_tilt, relative_slot_drift_sigma_m=sigma_rel,
        log10_close_approaches_per_panel_year_upper_bound=log_rate,
        sample_period_assumption_s=3600, time_s=duration.tolist(), lateral_m=lateral.tolist(), radial_m=radial.tolist(),
    )


def run():
    p = load_params(version="v2")
    k, cfg = p["constants"], p["statite"]
    baseline = load_calc("01_mirrors", version="v2")["statite"]
    radius, rs, au = baseline["radius"], k["R_sun_m"], k["AU_m"]
    L, c, sb = k["L_sun_W"], k["c_m_s"], k["sigma_SB"]
    rho, absorption, eps = (cfg[key] for key in
                            ("reflectivity", "absorptance", "total_emissivity"))
    rim = np.deg2rad(cfg["max_rim_deg"])
    f, q = np.sin(rim/2)**2, rs/radius
    area = 4*np.pi*radius**2*f
    bare = L/(4*np.pi*rs**2)
    bare_panel = L/(4*np.pi*radius**2)
    bound = json.loads((OUT/"light_delivery.json").read_text())["radiance_bound_W_m2"]
    g = k["GM_sun_m3_s2"]/radius**2
    bins = 64
    samples = qmc.Sobol(d=7, scramble=True, seed=6).random_base2(19)
    jitter_mrad = .1
    scenarios = []
    for slope_mrad in (0, .1, .5, 1, 2, 5):
        jitter = jitter_mrad*1e-3 if slope_mrad else 0
        slope = slope_mrad*1e-3
        rays = trace(samples, q, rim, slope, jitter, bins)
        scenario = dict(slope_sigma_mrad=slope_mrad, pointing_sigma_mrad=jitter*1e3)
        for name in ("uniform", "local"):
            light = optical_balance(rays, bins, L, rho, absorption, f, c, name == "local")
            brightness = light.pop("brightness")
            illumination = light.pop("illumination")
            force = light.pop("force_factor")
            lateral_factor = light.pop("lateral_factor")
            temp, ir_pressure, ir_pz = thermal_balance(
                illumination, samples, rim, f, bare_panel, absorption, eps, sb, c)
            loading = (force*bare_panel/c + ir_pressure)/g
            bare_temp = (absorption*bare_panel*illumination/(eps*sb))**.25
            ir_thrust = -area*ir_pz/c
            total_thrust = light["solar_plus_specular_thrust_N"] + ir_thrust
            added = (brightness - 1)*bare
            scenario[name] = dict(
                **light, thrust_N=total_thrust, film_ir_thrust_N=ir_thrust,
                acceleration_m_s2=total_thrust/(k["GM_sun_m3_s2"]/k["G_m3_kg_s2"]),
                max_added_photospheric_flux_W_m2=float(max(added)),
                max_added_flux_over_v2_bound=float(max(added)/bound),
                polar_hemisphere_mean_added_flux_W_m2=float(added[bins//2:].mean()),
                peak_to_bare_radiance=float(max(brightness)),
                peak_photosphere_temperature_rise_K=float(((bare/sb)**.25
                                                           *(brightness**.25 - 1)).max()),
                panel_temperature_K=temp.tolist(),
                peak_panel_K_without_ir_exchange=float(max(bare_temp)),
                radius_AU_for_400K_fixed_gain=radius/au*(max(temp)/cfg["temperature_limit_K"])**2,
                solar_lateral_acceleration_m_s2=(lateral_factor*bare_panel/(c*loading)).tolist(),
                panel_loading_g_m2=(loading*1000).tolist(),
                panel_beta_at_design_loading=(loading/baseline["areal_density"]).tolist(),
                photosphere_brightness_over_bare=brightness.tolist(),
                planets=planet_screen(radius, rs, au, rim, slope, jitter, brightness, rho),
            )
            if slope_mrad == 5:
                scenario[name]["mercury_glint_samples"] = mercury_glint(
                    samples, q, radius, au, rim, brightness, rho, slope, jitter)
        scenarios.append(scenario)
    nominal = scenarios[1]["uniform"]
    local = scenarios[1]["local"]
    controls = control(g, baseline["areal_density"], rho, nominal["planets"], au, radius,
                       np.ptp(local["panel_beta_at_design_loading"]),
                       np.max(np.abs(local["solar_lateral_acceleration_m_s2"])),
                       p["lifting_mirror"]["side_m"])
    small_gap_f = f*controls["capped_active_area_fraction"]
    gap_rays = trace(samples, q, rim, .0001, .0001, bins)
    gaps = {}
    for name in ("uniform", "local"):
        gap_light = optical_balance(gap_rays, bins, L, rho, absorption, small_gap_f,
                                    c, name == "local")
        temp, ir_pressure, ir_pz = thermal_balance(
            gap_light["illumination"], samples, rim, small_gap_f, bare_panel,
            absorption, eps, sb, c)
        gap_loading = ((gap_light["force_factor"]*bare_panel/c + ir_pressure)/g)*1000
        gaps[name] = dict(
            gain=gap_light["gain"], peak_panel_K=float(max(temp)),
            radius_AU_for_400K_fixed_gain=radius/au*(max(temp)/cfg["temperature_limit_K"])**2,
            panel_loading_g_m2_min_mean_max=[float(min(gap_loading)), float(gap_loading.mean()),
                                           float(max(gap_loading))],
            thrust_N=gap_light["solar_plus_specular_thrust_N"] - area*controls[
                "capped_active_area_fraction"]*ir_pz/c,
        )
    result = dict(
        radius_AU=radius/au, rim_deg=cfg["max_rim_deg"],
        captured_sky_fraction=f, perfect_uniform_gain=1/(1 - rho*f),
        design_thrust_N=baseline["thrust"], finite_disk_radial_force_factor=disk_factor(q),
        eq34_N=dict(zero=0, rim_75=eq34(L, c, rim), rim_90=eq34(L, c, np.pi/2)),
        photosphere_bare_flux_W_m2=bare, v2_added_radiance_bound_W_m2=bound,
        radiance_single_pass_ceiling_at_peak_local_W_m2=rho*local["peak_to_bare_radiance"]*bare,
        sun_angular_radius_deg=np.rad2deg(np.arcsin(q)),
        samples_per_scenario=len(samples), ring_bins=bins,
        sources=dict(
            eq34="https://www.dynamical-systems.org/zwicky/stellarengines.pdf",
            planet_elements="https://ssd.jpl.nasa.gov/planets/approx_pos.html",
            planet_GM="https://ssd.jpl.nasa.gov/astro_par.html",
            irradiance_variability="https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science",
            wind_pressure_definition="https://spase-metadata.org/NASA/NumericalData/OMNI/HighResolutionObservations/Version2/PT1M",
        ),
        scenarios=scenarios, control=controls, gapped_screen=gaps,
    )
    save_json("statite_cap", result)
    plot(result)
    return result


def slotted_trace(p, rim_deg, slope, *, hole_deg=0, fill=None, models=("local", "uniform"),
                  samples=None, bins=64):
    """Trace the specified annulus, with equal-area panel rings ordered rim to pole."""
    k, cfg = p["constants"], p["statite"]
    if not 0 <= hole_deg < rim_deg <= 90:
        raise ValueError("Expected 0 <= hole < rim <= 90 degrees")
    radius, rs, au = cfg["radius_AU"]*k["AU_m"], k["R_sun_m"], k["AU_m"]
    L, c, sb = k["L_sun_W"], k["c_m_s"], k["sigma_SB"]
    rim, hole = np.deg2rad([rim_deg, hole_deg])
    upper, lower = np.cos(hole), np.cos(rim)
    if fill is None:
        fill = (cfg["side_m"]/cfg["slot_pitch_m"])**2
    f = fill*(upper-lower)/2
    area = 4*np.pi*radius**2*f
    bare_panel = L/(4*np.pi*radius**2)
    g = k["GM_sun_m3_s2"]/radius**2
    if samples is None:
        samples = qmc.Sobol(d=7, scramble=True, seed=6).random_base2(19)
    jitter = cfg["pointing_sigma_mrad"]
    optical_samples = samples
    if hole_deg:
        optical_samples = samples.copy()
        optical_samples[:, 0] = (1-upper + (upper-lower)*samples[:, 0])/(1-lower)
    rays = trace(optical_samples, rs/radius, rim, slope*1e-3, jitter*1e-3, bins)
    if hole_deg:
        panel = np.minimum(((1-samples[:, 0])*bins).astype(int), bins-1)
        rays = (*rays[:3], panel, *rays[4:])
    limit = cfg["temperature_limit_K"]
    earth_radius = k["earth_radius_AU"]
    result = dict(
        radius_AU=radius/au, rim_deg=rim_deg, axial_hole_deg=hole_deg, active_area_fraction=fill,
        active_sky_fraction=f, slope_sigma_mrad=slope, pointing_sigma_mrad=jitter,
        ray_count=len(samples), cap_ring_bins=bins, temperature_limit_K=limit,
        earth_observer_radius_AU=earth_radius, earth_observer_latitude_deg=0,
        cap_ring_cos_colatitude_edges=np.linspace(upper, lower, bins + 1).tolist(),
    )
    for name in models:
        light = optical_balance(rays, bins, L, cfg["reflectivity"],
                                cfg["absorptance"], f, c, name == "local")
        temp, ir_pressure, ir_pz = thermal_balance(
            light["illumination"], samples, rim, f, bare_panel,
            cfg["absorptance"], cfg["total_emissivity"], sb, c, hole)
        loading = (light["force_factor"]*bare_panel/c + ir_pressure)/g*1000
        _, inner, outer = face_radiosity(light["illumination"], f, bare_panel,
                                         cfg["absorptance"], cfg["total_emissivity"])
        ratio = radius/(earth_radius*au)
        earth_ir = earth_cap_ir(inner, outer, np.linspace(lower, upper, bins+1), ratio,
                               fill, bare_panel*ratio**2)
        peak = float(temp.max())
        result[name] = dict(
            return_fraction=light["return_fraction"], gain=light["gain"],
            ring_illumination_over_bare=light["illumination"].tolist(),
            ring_inner_radiosity_W_m2=inner.tolist(), ring_outer_radiosity_W_m2=outer.tolist(),
            earth_cap_ir_over_bare=earth_ir,
            solar_plus_specular_thrust_N=light["solar_plus_specular_thrust_N"],
            film_ir_thrust_N=-area*ir_pz/c,
            thrust_N=light["solar_plus_specular_thrust_N"] - area*ir_pz/c,
            peak_panel_K=peak, temperature_margin_K=limit - peak,
            temperature_limit_pass=peak <= limit,
            panel_loading_g_m2=loading.tolist(),
            panel_loading_g_m2_min_mean_max=[float(loading.min()), float(loading.mean()),
                                           float(loading.max())],
            earth_photospheric_irradiance_over_bare=direct_brightening(
                light["brightness"], rs/(earth_radius*au), 0),
        )
    return result


def dry_loading_requirement(p):
    """All-up dry-mass ceiling, using the configured trim fraction as design headroom."""
    k, cfg = p["constants"], p["statite"]
    bare = 1000*(1+cfg["reflectivity"])*k["L_sun_W"]/(4*np.pi*k["c_m_s"]*k["GM_sun_m3_s2"])
    return bare*(1-cfg["radial_force_trim_fraction"])


def slope_trade(p):
    cfg = p["statite"]
    rows = []
    dry = dry_loading_requirement(p)
    for slope in cfg["slope_trade_mrad"]:
        run = slotted_trace(p, cfg["max_rim_deg"], slope, hole_deg=cfg["axial_hole_half_angle_deg"],
                            models=("local",))
        row = run["local"]
        gain = row["earth_photospheric_irradiance_over_bare"]
        rows.append(dict(slope_sigma_mrad=slope, thrust_N=row["thrust_N"],
                         peak_panel_K=row["peak_panel_K"], return_fraction=row["return_fraction"],
                         panel_loading_g_m2_min_mean_max=row["panel_loading_g_m2_min_mean_max"],
                         hover_feasible=min(row["panel_loading_g_m2"]) >= dry,
                         earth_direct_gain=gain, direct_only_blocking_fraction=1-1/gain,
                         earth_cap_ir_over_bare=row["earth_cap_ir_over_bare"],
                         bolometric_blocking_fraction=1-(1-sum(row["earth_cap_ir_over_bare"].values()))/gain))
    eligible = [row for row in rows if row["peak_panel_K"] <= cfg["temperature_limit_K"]
                and row["hover_feasible"]]
    return dict(rows=rows, pointing_sigma_mrad=cfg["pointing_sigma_mrad"],
                dry_loading_requirement_g_m2=dry,
                status="Static local-reradiation balance with ring-specific ballast. Dry hardware, glint and long-term stellar redistribution UNVERIFIED.",
                best_slope_mrad=max(eligible, key=lambda row: row["thrust_N"])["slope_sigma_mrad"]
                if eligible else None)


def commissioning_sequence(p):
    """Quasistatic distributed infill, with the same occupied fraction in every ring."""
    cfg = p["statite"]
    final_fill = (cfg["side_m"]/cfg["slot_pitch_m"])**2
    dry = dry_loading_requirement(p)
    schedule = []
    for progress in np.linspace(0, 1, 11):
        fill = final_fill*progress
        result = slotted_trace(p, cfg["max_rim_deg"], cfg["slope_sigma_mrad"],
                               hole_deg=cfg["axial_hole_half_angle_deg"], fill=fill)
        stage = dict(fraction_of_final_slots=progress, optical_fill=fill)
        for model in ("local", "uniform"):
            row = result[model]
            supported = np.asarray(row["panel_loading_g_m2"])
            ballast = supported-dry
            stage[model] = dict(gain=row["gain"], equilibrium_loading_g_m2=supported.tolist(),
                                required_ballast_g_m2=ballast.tolist(),
                                dry_supported_in_all_rings=bool(ballast.min() >= 0))
        schedule.append(stage)
    unsupported = {model: [stage["optical_fill"] for stage in schedule
                           if not stage[model]["dry_supported_in_all_rings"]]
                   for model in ("local", "uniform")}
    return dict(schedule=schedule, unsupported_optical_fills=unsupported,
                all_up_dry_ceiling_g_m2=dry,
                ring_order="Equal area, rim to pole. Zero fill is the isolated-panel limit.",
                operation="Distribute lightweight panels over every ring. At insertion match each ring's equilibrium total with removable ballast. Add ballast to in-service panels as occupancy rises.",
                status="BLOCKING OPEN: static support assumes the dry ceiling includes film, structure, vanes and controls. Hardware mass, ballast transfer, force transients and unloading after loss of recycled light are UNVERIFIED.")


def run_v3():
    p = load_params()
    cfg = p["statite"]
    result = slotted_trace(p, cfg["max_rim_deg"], cfg["slope_sigma_mrad"])
    result["slope_trade"] = slope_trade(p)
    result["commissioning"] = commissioning_sequence(p)
    save_json("statite_cap_v3", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v3", action="store_true", help="re-trace the v3 slotted cap")
    if parser.parse_args().v3:
        result = run_v3()
        for name in ("local", "uniform"):
            row = result[name]
            lo, _, hi = row["panel_loading_g_m2_min_mean_max"]
            print(f"{name}: return {row['return_fraction']:.3%}, gain {row['gain']:.5f}, "
                  f"thrust {row['thrust_N']:.5g} N")
            print(f"{name}: hover {lo:.4f}–{hi:.4f} g/m², peak {row['peak_panel_K']:.2f} K, "
                  f"Earth {row['earth_photospheric_irradiance_over_bare']:.5f}×")
        print("Wrote sim/out/statite_cap_v3.json.")
        return

    results = run()
    reference = results["scenarios"][1]["uniform"]
    local = results["scenarios"][1]["local"]
    print(f"Finite disk returns {results['scenarios'][0]['uniform']['return_fraction']:.1%} of perfect reflection.")
    print(f"At 0.1 mrad slope and jitter, uniform return is {reference['return_fraction']:.2%}.")
    print(f"Uniform gain {reference['gain']:.4f}; thrust {reference['thrust_N']:.4g} N.")
    print(f"Local gain {local['gain']:.4f}; peak panel {max(local['panel_temperature_K']):.1f} K.")
    print(f"Controlled kick travels {results['control']['lateral_kick_max_excursion_m']:.0f} m.")
    print("Wrote sim/out/statite_cap.json and sim/out/statite_cap.png.")


def plot(result):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = result["scenarios"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    radians = np.deg2rad(result["rim_deg"])
    bins = result["ring_bins"]
    centers = np.rad2deg(np.arccos(np.cos(radians) +
                         (1 - np.cos(radians))*(np.arange(bins) + .5)/bins))
    for name in ("uniform", "local"):
        slopes = [r["slope_sigma_mrad"] for r in rows]
        axes[0, 0].plot(slopes, [r[name]["return_fraction"] for r in rows], "o-", label=name)
        axes[0, 1].plot(slopes, [r[name]["thrust_N"]/1e17 for r in rows], "o-", label=name)
        nominal = rows[1][name]
        axes[1, 0].plot(centers,
                        nominal["panel_temperature_K"], label=name)
    axes[0, 0].set(xlabel="Slope error σ (mrad per axis)", ylabel="Reflected power returning")
    axes[0, 1].axhline(result["design_thrust_N"]/1e17, c=".4", ls=":", label="archived design")
    axes[0, 1].set(xlabel="Slope error σ (mrad per axis)", ylabel="Northward thrust (10¹⁷ N)")
    axes[1, 0].axhline(400, c=".4", ls=":", label="400 K limit")
    axes[1, 0].set(xlabel="Cap colatitude (deg)", ylabel="Segment temperature (K)")
    control_data = result["control"]
    minutes = np.asarray(control_data["time_s"])/60
    axes[1, 1].plot(minutes, control_data["lateral_m"], label="1 m/s lateral kick")
    axes[1, 1].plot(minutes, control_data["radial_m"], label="radial pressure step")
    axes[1, 1].axhline(control_data["edge_gap_m"], c=".4", ls=":", label="slot edge gap")
    axes[1, 1].set(xlabel="Time (min)", ylabel="Displacement (m)")
    for ax in axes.flat:
        ax.grid(alpha=.2)
        ax.legend()
    fig.savefig(OUT/"statite_cap.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
