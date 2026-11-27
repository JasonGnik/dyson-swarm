# S6 · Finite-Sun statite cap

The 75° cap leaves every modeled planetary solar sightline clear. At the archived design radius of 0.55916 AU, tight optics deliver thrust of order $4\times10^{17}$ N and exceed 400 K in both photospheric redistribution limits once film infrared exchange is included. A fixed loading and radial-only force balance leave no disturbance margin for formation flight. The original screen uses the project constants and assumed optical properties in `archive_v2/params.yaml`.

## Return optics and thrust

The trace samples 524,288 Sobol rays per case, uniformly in cap area and over the projected disk of a Lambertian photosphere of angular radius 0.47653°. Mirror slope and pointing jitter are independent, Gaussian per-axis errors in normal slope. The sweep uses 0.1 mrad pointing RMS throughout the imperfect cases. A coherent pointing excursion or a non-Gaussian scattering wing requires a different model.

For the ideal concentric sphere, with unit radial normal $n$, reflection changes $d$ to $d-2(d\cdot n)n$. Hence $n\times d$ is unchanged and all reflected rays intersect the Sun at their original impact parameter. A point-source ray returns to the center. An extended-source ray generally lands on the opposite side of the local radial axis from its emission point. The tests verify both statements.

| Slope σ (mrad) | Return, uniform | Return, local | Uniform cap gain | Local cap gain | Uniform thrust (10¹⁷ N) | Local thrust (10¹⁷ N) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, zero jitter | 100% | 100% | 1.500 | 1.988 | 4.533 | 3.938 |
| 0.1 | 97.29% | 97.61% | 1.480 | 1.957 | 4.579 | 4.006 |
| 0.5 | 90.25% | 91.03% | 1.431 | 1.862 | 4.696 | 4.201 |
| 1 | 80.86% | 81.80% | 1.369 | 1.729 | 4.839 | 4.458 |
| 2 | 62.74% | 63.36% | 1.265 | 1.495 | 5.083 | 4.885 |
| 5 | 25.39% | 25.43% | 1.093 | 1.152 | 5.485 | 5.458 |

Thrust is minus the axial momentum flux of escaping photons. The calculation starts with the full photospheric emission, removes the rays intercepted by the cap, and includes escaping specular misses and film IR. With more misses, more photons escape southward, so thrust can rise even as recycling falls. Badescu and Cathcart Eq. 34 gives zero at 0°, $6.3844\times10^{17}$ N at 90°, and $4.7320\times10^{17}$ N at 75° for lossless optics and uniform redistribution in the point-source limit. The 0.1 mrad uniform result is 2.5% above the v3 recycled-light design value (4.4689 × 10¹⁷ N), including 0.0629 × 10¹⁷ N from the modeled thermal recoil. The local case is 10.4% below the design value. [Badescu and Cathcart, Eq. 34](https://www.dynamical-systems.org/zwicky/stellarengines.pdf)

## Recycling, radiance and heat balance

The cap covers solid-angle fraction $f_\Omega=(1-\cos75^\circ)/2=0.3705905$. With uniform redistribution the per-pass return fraction is $f=\rho f_\Omega P_\mathrm{return}$ and the gain is $1/(1-f)$. Perfect return at reflectivity 0.9 reproduces 1.50044585. At 0.1 mrad slope and jitter the uniform model adds 30.23 MW/m² across the photosphere, giving an effective temperature rise of 595 K. That is 38% of the v2 fixed-source added-flux bound of 78.67 MW/m².

Instantaneous local reradiation is the other limiting model. It maps each emitted photospheric ring to a landing ring and solves $B=1+KB$, where $K$ contains the reflected return probabilities and $B$ gives each ring’s emitted flux in units of the bare photosphere. Its 0.1 mrad cap-mean gain is 1.957. The hottest photospheric ring adds 87.98 MW/m² and rises by about 1,411 K. This exceeds the v2 fixed-source number and exceeds one *bare* Sun locally. The passive limit applies to each reflection with the actual source brightness. The absorbing surface supplies a brighter source on the next pass. Even with the heated source, the single-pass return cannot exceed the brightest source radiance multiplied by reflectivity and the receiving hemisphere’s projected solid angle. At this operating point that ceiling is 135.83 MW/m². The local model validates energy conservation. Independent 32- and 128-ring screens gave gains of 1.9562 and 1.9567, with peak brightness factors of 2.384 and 2.410. Solar energy transport between these limits is UNVERIFIED.

For a uniform projected disk, the radial momentum per unit incident energy has the finite-disk multiplier $(2/3)(1+\mu+\mu^2)/(1+\mu)$, with $\mu=\sqrt{1-(R_\odot/R)^2}$. At the design radius it is 0.999982707, a reduction of 17.3 ppm in direct optical pressure at fixed irradiance. The trace handles the actual local brightness weights. The thermal screen assumes two equal-emissivity faces, each with emissivity 0.225, and diffuse-gray exchange between the inward faces. For a concentric spherical shell the patch-to-patch view factor per receiving area is constant, so a fraction $f_\Omega$ of inner-face diffuse IR first strikes another cap panel. The model includes repeated inner-face reflections, IR pressure and escaping film recoil. It omits solar interception and recycling of film IR, wavelength-dependent surface properties, and optical/structural degradation. No material qualification is implied.

At 0.1 mrad the continuous uniform cap reaches 404.71 K (398.65 K with film exchange omitted), with hover loading 2.182–2.189 g/m². Local reradiation reaches 443.57 K (437.51 K before exchange) and needs 2.617–3.162 g/m² across the cap. At fixed gain the corresponding minimum radii are about 0.572 and 0.688 AU. These are radius rescalings at fixed return efficiency. Re-trace before adopting either radius because the solar disk shrinks as radius increases.

## Control and traffic

A level segment with $\beta=1$ under inverse-square forces has neutral radial balance to leading order. A free 1 m/s lateral kick drifts 157,788 km in five Julian years. The controller uses an assumed 10% vane area, with a ±5° tilt and a saturated, critically damped PD loop with a 600 s time constant. Specular vane tilt gives $3.14\times10^{-5}$ m/s² per degree near zero and $1.55\times10^{-4}$ m/s² at its stop. The eight-planet differential gravity envelope sums to $6.31\times10^{-7}$ m/s². Local photospheric anisotropy adds up to $8.59\times10^{-7}$ m/s² laterally in the tight-optics screen. Together these require about 0.048° of steady tilt in the linear model. The site envelopes use independent perihelion, aphelion and latitude limits and bound planet acceleration relative to the Sun by the triangle inequality and, where tighter, by an integrated gravity-gradient bound. [JPL orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL DE440 gravitational parameters](https://ssd.jpl.nasa.gov/astro_par.html)

The assumed 2 nPa wind pressure at 1 AU scales as inverse square and gives $2.93\times10^{-6}$ m/s² for full momentum coupling. This is an illustrative input, UNVERIFIED as a representative environment. A 0.1% irradiance perturbation gives $1.90\times10^{-5}$ m/s² at nominal gravity. The simulation uses it as a step to test margin. The 0.1% value describes solar-cycle TSI variability. [NASA solar irradiance](https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science) · [NASA OMNI pressure definition](https://spase-metadata.org/NASA/NumericalData/OMNI/HighResolutionObservations/Version2/PT1M)

The worst modeled radial step is $2.25\times10^{-5}$ m/s². Tilt alone across the vane’s entire stroke provides about $2.04\times10^{-5}$ m/s² of downward radial span and less two-sided authority around any bias. The radial response in the plot assumes an independent ±2% optical-force trim, for example a bias-centered switchable transmitting area. That actuator and its optical and thermal effects are UNVERIFIED. Under this assumption the radial step settles at an 8.11 m offset. A 1 m/s lateral kick saturates the vanes and travels 3.25 km before recovery, far beyond a 100 m edge gap. The controller treats the local optical force map as static. It does not model shared radiation feedback, actuator lag or common-mode failures.

For 1 km panels and 1.1 km slots, illustrative independent quasi-static vane errors of 0.1 mrad per segment give relative along-gap displacement σ of 0.091 m. With six neighbors and one independent draw per hour, a union bound gives a practically negligible close-approach rate (log₁₀ of the bound ≈ −259,473 per panel-year). That far-tail extrapolation applies to the assumed Gaussian noise. It says little about outages, insertion errors or debris impulses. The slots reduce optical fill to 82.64%. Homogenizing those gaps reduces the uniform-case thrust to $3.48\times10^{17}$ N and its peak temperature to 395.3 K. The gapped local-reradiation case gives $2.81\times10^{17}$ N and 424.5 K. The slot geometry and full-fill optical outputs therefore describe distinct configurations.

## Planet illumination

A 75° colatitude rim is 15° above the ecliptic. Mercury is wholly inside the cap radius. For the other planets, apparent solar disk clearance is bounded below by the difference between 15°, orbital inclination and the solar angular radius at the shell. Venus gives the smallest such exterior margin, 11.13°. Earth has 14.52° clearance. The Sun remains fully visible. Earth’s photospheric irradiance alone increases by 48.0% (uniform) or 63.2% (local) in the 0.1 mrad cases, before any cap IR contribution. A climate impact assessment is outside this optical screen. [JPL orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html)

For nominal radial panels, the data give per-planet Gaussian-tail bounds using the minimum normal angle required to send any part of the solar disk toward that planet. At 5 mrad slope the local-model Earth bound is about $10^{-49}$ of bare solar irradiance, and the exterior-planet bounds are all below $2\times10^{-19}$. The simple Mercury bound is loose. Reverse-ray importance sampling at independent radius and latitude envelope corners gives a largest sampled Mercury irradiance of about $1.7\times10^{-6}$ of the bare Sun for 5 mrad optics, at perihelion radius and maximum south latitude. This is a sampled envelope-corner estimate, with no all-phase maximum guarantee. Perfect radial panels give zero specular glint. The 5° vane excursion can point specular rays into some planetary sightlines, including Earth’s. Vane glint is UNVERIFIED under actual commands, and the output gives only a geometric Gaussian-tail bound. No diffuse visible scattering law was assumed.

## Verdicts

| S assumption | Verdict | Result |
| --- | --- | --- |
| Perfect concentric finite-disk return | CONFIRMS | All reflected rays hit the Sun. |
| Near-unity return with realistic errors | WEAKENS | 97% at 0.1 mrad and 25% at 5 mrad in the assumed error model. |
| 1.5004 recycling gain | CONFIRMS | Reproduced for uniform redistribution and perfect return. |
| Uniform brightening with a one-extra-bare-Sun ceiling | WEAKENS | Local reradiation exceeds the bare-Sun ceiling while respecting the heated source’s radiance. |
| Design thrust scale | CONFIRMS | Continuous tight-optics cases give 4.01–4.58 × 10¹⁷ N. Slot gaps lower it. |
| 2.18 g/m² fixed hover loading | WEAKENS | Close for the uniform full-fill case. Local irradiation and gaps change the required loading. |
| 400 K at 0.559 AU with continuous tight optics | BREAKS | 404.7–443.6 K in the modeled thermal-exchange cases. |
| Passive neutral hover | CONFIRMS | Leading-order balance at tuned loading. Perturbations require active control. |
| Tilt-only two-sided radial control | BREAKS | Available trim span is smaller than the radial pressure step. |
| Negligible close approaches in a slotted formation | WEAKENS | Confirmed for the assumed small residual errors. The modeled 1 m/s kick crosses the slot gap. |
| Clear ecliptic sightlines at 75° | CONFIRMS | All eight direct sightlines are clear in the J2000 geometry. |
| Negligible change in planetary illumination | BREAKS | Significant direct brightening. Nominal-panel glint is small in the tested cases, with commanded-vane glint open. |

## Candidate inputs for calcs

Values are model outputs at 0.5591569 AU with 0.1 mrad slope and 0.1 mrad jitter. Hover loading includes modeled film IR pressure. The two continuous cases and the gapped local case require larger radius or a thermal change. For local reradiation use the loading range as a spatial profile requirement. Gains are intercept-weighted, and positive thrust is toward the cap pole.

```yaml
statite_S6:
  rim_deg: 75.0
  radius_AU_evaluated: 0.5591569
  slope_sigma_mrad: 0.1
  pointing_sigma_mrad: 0.1
  full_fill_uniform:
    thrust_N: 4.5795e+17
    acceleration_m_s2: 2.3031e-13
    areal_density_g_m2_mean: 2.1855
    recycling_gain: 1.48036
    minimum_radius_AU_at_fixed_gain: 0.57239
  full_fill_local:
    thrust_N: 4.0062e+17
    acceleration_m_s2: 2.0148e-13
    areal_density_g_m2_mean: 2.8886
    areal_density_g_m2_range: [2.6171, 3.1619]
    recycling_gain: 1.95670
    minimum_radius_AU_at_fixed_gain: 0.68761
  slotted_uniform:
    active_area_fraction: 0.82645
    thrust_N: 3.4820e+17
    areal_density_g_m2_mean: 2.0103
    recycling_gain: 1.36644
  slotted_local:
    active_area_fraction: 0.82645
    thrust_N: 2.8054e+17
    areal_density_g_m2_mean: 2.4765
    areal_density_g_m2_range: [2.2783, 2.6771]
    recycling_gain: 1.68338
    minimum_radius_AU_at_fixed_gain: 0.62968
```

## v3 re-trace

At the v3 Case S radius of 0.688 AU, the 75° cap uses 1 km panels on a 1.1 km pitch. The trace represents the slots as a homogenized 82.64% fill. It uses 524,288 Sobol rays, 64 cap rings, and independent 0.1 mrad per-axis RMS slope and pointing errors. The optics are from v3 `params.yaml`, and the radius, fill and procurement loading are from Case S in `calcs/out/01_mirrors.json`.

| Slotted configuration | Reflected power returning to Sun | Cap-mean recycling gain | Northward thrust including film IR (N) | Hover loading min / mean / max (g/m²) | Peak film temperature | Earth brightening |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Local reradiation | 96.982% | 1.67742 | 2.82154 × 10¹⁷ | 2.2708 / 2.4677 / 2.6671 | 382.31 K (pass, 17.69 K below limit) | 1.44334× |
| Uniform redistribution | 96.662% | 1.36322 | 3.49270 × 10¹⁷ | 2.0034 / 2.0055 / 2.0077 | 356.15 K (pass, 43.85 K below limit) | 1.36322× |

Earth brightening is the direct photospheric irradiance relative to the bare Sun for the project's circular, equatorial 1 AU observer, before cap IR, glint or sunshade effects.

**Hover verdict.** The procurement loading of 3.162 g/m² gives a radial radiation-to-gravity ratio of 0.718–0.844 for local reradiation and 0.634–0.635 for uniform redistribution. Both give inward net radial acceleration throughout the cap. To keep 0.688 AU, set the total segment loading by ring using `panel_loading_g_m2` in `out/statite_cap_v3.json`. The corresponding cosine-of-colatitude edges are listed from pole to rim. The ring values include modeled film IR pressure and give static radial balance. The means in the table are area-weighted mass-budget inputs.

Regenerate with `.venv-dyson/bin/python sim/statite_cap.py --v3`.

## V11 operating point

The 0.688 AU table above records the earlier 0.1 mrad reference. V11 adopts 2 mrad slope RMS with 0.1 mrad pointing RMS after screening four local-reradiation traces. The adopted local total hover grade is 1.8318–2.0414 g/m² and the uniform limit gives 1.7321–1.7358 g/m². A different redistribution state requires different ballast. The angular errors are per-axis Gaussian assumptions. Long-term stellar response and commanded-vane glint remain UNVERIFIED. The mission-rim re-trace also uses a separate ring grade. [Four-setting trade and deployment schedule](out/statite_cap_v3.json) · [Mission trace](../calcs/out/alpha_cap_trace.json)

At 1 AU in the equatorial plane, each panel contributes its face radiosity divided by π times its projected solid angle at Earth. A ray leaving the inner face crosses the shell again. The integrator applies slot transmission if that crossing lies within the cap. The receiving area is Earth's projected disk for each arrival direction. The L1 shade attenuates the solar disk, while cap IR arrives from the extended cap. Orbital and spectral modulation, shade extrapolation and climate equivalence remain UNVERIFIED. [Earth budget and shade](../calcs/out/01_mirrors.json)
