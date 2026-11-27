# Stellar-engine research survey and a surface-ejection bound

The [candidate survey](CANDIDATES.md) ranks 13 open questions. Oort-cloud stripping and comet injection ranked first (100/125), followed by planet-safe rendezvous (80/125). These scores are editorial judgments. The numerical work here covers the energy–momentum bound and the Sun–thrust force-balance scale. None of the candidates has yet produced a publishable discovery.

## Derived result

Let (M) be the retained system mass (approximately the stellar mass), (R) the launch radius, (L) the instantaneous stellar luminosity and (P=epsilon L) the available mechanical power. Assume a Newtonian, approximately spherical, nonrotating star. Propellant starts with negligible usable mechanical energy at the surface. There is no additional power, internal propellant energy release, or external momentum exchange. Use quasisteady accounting in the instantaneous stellar rest frame. (u) is the exhaust speed at infinity relative to the star in this approximation, far enough away that the propellant is gravitationally decoupled and the engine state has changed negligibly during transit.

With (v_e=sqrt{2GM/R}), each unit of escaping mass requires at least ((v_e^2+u^2)/2) in specific work. A perfectly directed jet gives (Ma=dot m u), so

[
 a le rac{2epsilon L}{M}rac{u}{v_e^2+u^2}
    = rac{epsilon L}{M v_e}rac{2x}{1+x^2},qquad x=u/v_e .
]

The dimensionless factor peaks at one because (1+x^2-2x=(x-1)^2). Thus (u=v_e) maximizes thrust and (a_{max}=epsilon L/(M v_e)). Binding and terminal kinetic work each use half the budget. For ballistic launch from the surface the required local speed at that optimum is (sqrt{2},v_e).

The result applies to mixed streams as well. For each mass element (dm), the energy cost is at least (v_e|mathbf u|,dm), and the vector sum of escaping momenta has magnitude at most the sum of the magnitudes. Internal captures, returns and gravitational pulls change where the recoil is applied. Only momentum crossing the system boundary contributes to the net stellar-engine impulse in steady state. Co-directed outflow at a single optimal speed attains the ideal inequality in the model. If power is split with an outward photon beam, that portion yields at most (P_gamma/c) of thrust, compared with (P_mathrm{jet}/v_e) for the surface ejecta. Here (v_e<c).

For a single direction and a mass-flow ceiling (q_{max}>0), there is a useful extension. For fixed (u), the flow can reach at most the smaller of (q_{max}) and (2P/(v_e^2+u^2)). If (q_{max}ge P/v_e^2), the unconstrained optimum survives. Otherwise the two ceilings meet at (u_*=sqrt{2P/q_{max}-v_e^2}>v_e). Thrust rises linearly with speed on the flow-limited branch and falls on the power-limited branch above the intersection. The resulting maximum is (sqrt{2Pq_{max}-v_e^2q_{max}^2}). This is a Newtonian result and its large-speed extrapolation is outside scope.

### Literature and novelty

- **KNOWN.** The launch-to-wind energy accounting is the photon-tiring budget. Caplan’s §3.2 and Eq. 7 include lifting work and use fusion for the primary jet. His headline therefore has a different power budget. [van Marle et al., §§2.2–2.3, photon-tiring and steady outflow](https://arxiv.org/html/0812.0242) · [Caplan, §3.2 and Eq. 7](https://doi.org/10.1016/j.actaastro.2019.08.027)
- **PARTLY KNOWN.** The fixed-power terminal momentum optimization follows directly from photon tiring. The same ideal solar ceiling already appears in the project’s C-family case. This survey supplies a compact proof, a mixed-stream argument and a single-direction flow-cap extension. A credible note would need a stronger result that handles architecture constraints. [Existing project outputs](../../speedup/out/speedup.md)
- **KNOWN.** The H-return speed ratio and the corresponding engineering concern predate this survey. The 7.5% number follows from comparing the two stated relative speed and mass ratios in the simplified zero-inflow station balance. [Svoronos, introduction](https://doi.org/10.1016/j.actaastro.2020.07.005) · [Project rederivation](../../caplan_jet_error.md)
- **LIKELY NEW.** A stellar-engine-specific Oort-cloud injection/escape comparison across thrust schedules is an open candidate after the searches. Accelerated Kepler trajectories and Galactic-tide injection are established. [Namouni and Guzzo](https://arxiv.org/abs/0705.3219) · [Search log](prior_art.md)

## Numerically verified

With nominal solar (GM), (R) and (L), the surface escape speed is **617.675 km/s**. The ideal photospheric luminosity-only ceiling is **3.11678 × 10⁻¹⁰ m/s²** at full mechanical use of the nominal luminosity, or **3.11678 × 10⁻¹¹ m/s²** at 10%. At the ideal full-power optimum the escaping flow is **1.00335 × 10¹⁵ kg/s**. A bounded scalar numerical optimization returned (u/v_e=0.999999999712) and a normalized maximum of (1.000000000000). Direct flow and acceleration agreed with the normalized expression within the asserted tolerance for all ten tabulated cases. All 500 sampled mixed jets respected the bound. Those samples test the implementation; the inequality supplies the general proof. [Prša et al., Table 1](https://arxiv.org/abs/1605.09788) · [CODATA gravitational constant entry](https://physics.nist.gov/cgi-bin/cuu/Value?bg)

![Dimensionless thrust bound for ideal surface ejection. The peak is at terminal speed equal to the surface escape speed.](out/bounds.png)

The same script evaluates the **known** Stark force-balance scale (r_b=sqrt{GM/a}). The project’s corrected baseline, plausible, stretch and model-ceiling tiers give **16,050**, **7,086**, **1,934** and **432 au**, respectively. These are instantaneous radii where uniform thrust acceleration and solar gravity match in magnitude. A comet's fate depends on its orbital phase, orientation, energy, forcing history and Galactic tides. The scale motivates a survey of injection and escape, and supplies a useful nondimensionalization for testing that simulation. [Namouni and Guzzo, §§5–6](https://arxiv.org/abs/0705.3219) · [Project tier inputs, first table](../../speedup/out/speedup.md) · [JPL Astrodynamic Parameters, astronomical-unit row](https://ssd.jpl.nasa.gov/astro_par.html)

## Scope and reproduction

The bound assumes that surface extraction and terminal kinetic energy share the stated luminosity budget. Pre-energized winds, rotation, fusion, stored energy, external mass or momentum, and launch from a different potential require a revised cost model. The ideal equality ignores stationkeeping and transport losses, and acceleration is instantaneous as mass and luminosity evolve. The force-balance calculation assumes uniform instantaneous recoil relative to small bodies and omits external tides. It yields no comet flux estimate. No stellar structure, plasma, catalogue completeness or eight-planet survival simulations were run.

Run from this directory.

```bash
/workspace/dyson-swarm/research/novel/venv/bin/python -B bounds.py
```

[Python source](bounds.py) · [Generated markdown tables](out/bounds.md) · [JSON](out/bounds.json) · [Figure](out/bounds.png) · [Search log](prior_art.md)
