## VERDICT — holds with fixes

The main result survives as a calculation in the stated eight-planet secular model. I reproduce Neptune’s **0.19108** excursion toward Alpha Centauri, Earth’s **0.003969**, the baseline polar pass, and both saved control schedules. The most consequential failure is the sensitivity of the 6.52 Myr schedule to a small change in Neptune’s slow apsidal frequency.

I used fresh Python supplied on stdin because `/tmp` was read-only. The independent secular calculation used adaptive quadrature and DOP853, with the saved thrust commands as inputs for schedule verification. I reran the 4 kyr REBOUND pair using the project integrator. No files were modified.

## BLOCKING issues

- **None for the stated secular benchmark.** A physical safety claim for the 6.52 Myr schedule would require validation across a defensible range of secular dynamics. The two tested matrices establish feasibility for those matrices.

## MAJOR

1. **The 6.52 Myr schedule has a narrow frequency margin.** Holding the nominal eigenvectors and all other frequencies fixed, reducing \(g_8\) alone by **0.5%** raises Neptune’s terminal excursion to **0.0100312**. A **1%** reduction gives **0.0102057**. The two published matrices move \(g_8\) from 0.63447 to 0.67302 arcsec/yr, so both tests miss this direction. Call the result a *two-model feasible schedule* and report this sensitivity. Table 3 contains frequencies extracted from the La2004 numerical solution, so call the substitution **La2004-frequency sensitivity**. [Laskar et al., Table 3](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2)
2. **The 0.191 result is a formal secular peak.** Keeping LL gravity and replacing the truncated thrust terms with the exact orbit-averaged Stark vector terms gives **0.18976**, so that particular truncation leaves the verdict intact. This test says little about nonlinear mutual gravity. The 80 kyr REBOUND check covers only **3.9%** of the 2.04 Myr slow-mode period. Keep the numerical peak scoped to the secular model and the control result scoped to a feasible profile. The duration search and conservative linear-program constraints establish an upper bound on feasible time.
3. **The generic control novelty is already claimed by prior art.** Singer and Seering developed frequency-based command shaping for endpoint residuals, and Singh and Heppler treated robust minimum-time rest-to-rest maneuvers of multimode flexible spacecraft. The publishable distinction is the eight-planet forcing model, the **throughout-flight** orbital bounds, and the resulting numerical profile. The equal-brake squared filter is the standard two-pulse difference applied to an apsidal mode. [Singer and Seering patent](https://patents.google.com/patent/US4916635A/en), [Singh and Heppler](https://code.eng.buffalo.edu/jrnl/Robust_Topt.pdf)

## MINOR

- The saved nominal terminal \(v_z\) residual is **\(2.63\times10^{-13}\) m/s**, above the stated \(2\times10^{-13}\). Direct summation of the saved commands gives about **\(4\times10^{-13}\) m/s**, consistent with floating-point cancellation. Report it as order \(10^{-13}\) m/s. [Saved schedules](/workspace/dyson-swarm/research/novel/B_planets/out/secular.json)
- REBOUND validation uses the **projected** eccentricity vector and a distance in inclination coordinates. Name those metrics. My rerun with full 3D eccentricity vectors gives Neptune **0.124658** at peak and **0.00112425** at the endpoint, so the distinction is numerically small there. The two Earth polar values in §3 *are* both scalar eccentricity changes. Their difference comes from the models. [Validation code](/workspace/dyson-swarm/research/novel/B_planets/validate.py), [Prior Earth screen](/workspace/dyson-swarm/research/speedup/SPEEDUP.md)

## Independent recomputation table

| Claim | Reported | Referee value |
|---|---:|---:|
| Earth impulse to \(e=0.01\), in plane / Alpha Cen | 198.57 / 270 m/s | 198.568 / 269.762 m/s |
| Formal radial impulse, Earth / Neptune | 31.19 / 5.69 km/s | 31.1905 / 5.6881 km/s |
| Neptune four-leg residual, \(\lVert\delta e\rVert/\lVert\delta j\rVert\) | \(9.59\times10^{-7}/1.00\times10^{-4}\) | \(9.58933\times10^{-7}/9.99875\times10^{-5}\) |
| Slowest apsidal frequency / Neptune static response per \(10^{-10}\) m/s² | 0.6345 arcsec/yr / 0.311 | 0.634472 arcsec/yr / 0.310999 |
| Neptune \(g\tau=1\) / \(ka=g\), m/s² | \(3.93/3.53\times10^{-10}\) | \(3.9280/3.5296\times10^{-10}\) |
| 1 Myr Alpha Cen limits, step then brake, each at 0.01 / 0.05, in \(10^{-12}\) m/s² | 2.23 / 11.2, 2.32 / 11.6 | 2.23017 / 11.15496, 2.31552 / 11.58073 |
| 1 Myr south-pole limits, same order and units | 60.2 / 175, 44.5 / 167 | 60.1591 / 174.528, 44.5267 / 166.784 |
| Baseline polar peak eccentricity excursion / tilt | 0.00648 / 0.100° | 0.0064765 / 0.099865° |
| Baseline Alpha Cen Neptune / Earth eccentricity excursion | 0.191 / 0.00397 | 0.191076 / 0.0039687 |
| Straight two-leg reference | 11.18 Myr at \(1.33\times10^{-12}\) m/s² | 11.17620 Myr at \(1.32944\times10^{-12}\) m/s², tilt 0.00525° |
| Nominal schedule, nominal / alternate eccentricity peaks | 6.47 Myr, 0.00991 / 0.01023 | 6.47204 Myr, 0.00991257 / 0.01023417 |
| Two-model schedule, nominal / alternate eccentricity | 6.52 Myr, upper bounds 0.009863 / 0.009210 | 6.51793 Myr, sampled peaks 0.00986227 / 0.00920879 |
| 4 kyr Neptune peak / terminal REBOUND eccentricity excursion | 0.12465 / 0.001124 | 0.124658 / 0.00112425, full 3D |

**Equation checks.** With heliocentric perturbation \(\mathbf F=-\mathbf a\), the Kepler time average gives \(\langle\mathbf r\rangle=-3a_{\rm orb}\mathbf e/2\). Averaging \(\mu\dot{\mathbf e}=\mathbf F\times\mathbf h+\mathbf v\times(\mathbf r\times\mathbf F)\) gives \(3\mathbf F\times\mathbf h/2\) because \(\langle r_i v_j\rangle=\epsilon_{ijk}h_k/2\). The torque then gives the companion \(\dot{\mathbf j}\) equation with the same sign and \(k=3/(2v)\). Thus \(k\Delta v\) is dimensionless and \(e^2\) oscillates at twice the vector rotation frequency. Ordered composition gives the loop sign \(k^2(\mathbf Q\times\mathbf P)\). Projecting the cross products onto the ecliptic gives \(+iKa_+\) and the two \(-ia_zK\) couplings.

Integrating the modal forcing with \(e^{-igt}\) over the positive and negative legs gives \(b(e^{ig\tau}-1)^2/(ig)\) after restoring the endpoint phase. Its leading term is \(ibg\tau^2\) and is first order in thrust at fixed \(\tau\). Integrating the commanded acceleration twice gives \(d=a\tau^2\) for equal legs. Both saved schedules integrate to a 4.37 ly displacement along the specified direction.

## Novelty verdict per claim

| Claim | Verdict and closest prior art |
|---|---|
| Fixed-axis impulse invariant, vector-frequency normalization, and circular peak | **KNOWN.** Fig. 3 tests equal impulse for distinct time histories. Eqs. 25–27 give the \(e^2\) and circular-orbit frequencies. [Namouni 2005](https://arxiv.org/pdf/astro-ph/0503593), [Namouni & Guzzo 2007](https://arxiv.org/pdf/0705.3219) |
| Noncollinear rectangular loop | **PARTLY KNOWN.** The commutator is standard and rotating stellar thrust was studied. The specific Neptune loop appears to be a new worked example. [Blanes et al.](https://arxiv.org/abs/0810.5488), [Namouni 2005, §4](https://arxiv.org/pdf/astro-ph/0503593) |
| Interacting secular forcing and braking residual | **PARTLY KNOWN.** Namouni and Zhou already give the coupled two-planet system and \(3A/(2na)\). The explicit equal-brake application and eight-planet projections appear new. [Namouni & Zhou 2006, Eqs. 3–8](https://d-nb.info/1238673295/34), [Singer and Seering patent](https://patents.google.com/patent/US4916635A/en) |
| Eight-planet thresholds, Neptune weak link, and Earth-only comparison | **LIKELY NEW.** Earlier stellar-engine work supplies the acceleration scale and steering context. The local Earth study supplies the one-mode screen. I found no matching eight-planet calculation. [Caplan 2019](https://doi.org/10.1016/j.actaastro.2019.08.027), [Vidal 2024](https://cris.vub.be/ws/portalfiles/portal/120958587/2411.05038v1.pdf), [Prior Earth screen](/workspace/dyson-swarm/research/speedup/SPEEDUP.md) |
| 6.47 and 6.52 Myr orbital-constraint benchmarks | **LIKELY NEW** as numerical applications. Robust multimode rest-to-rest command shaping is **KNOWN**. [Singh and Heppler](https://code.eng.buffalo.edu/jrnl/Robust_Topt.pdf) |

**Additional source checks.** JPL Table 1 supplies fitted position elements at J2000, the DE440 page supplies the system GMs, and Akeson Table 9 supplies the AB barycenter coordinates at J2019.5. Caplan’s manuscript Eq. 7 gives \(3.0\times10^{-7}\epsilon(\langle v\rangle/c)(M/M_\odot)^{2.3}\) m/s², or \(1.2\times10^{-9}\) m/s² for the benchmark inputs. [JPL elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html), [JPL GMs](https://ssd.jpl.nasa.gov/astro_par.html), [Akeson et al.](https://arxiv.org/pdf/2104.10086), [Caplan manuscript](/workspace/dyson-swarm/research/papers/caplan2019.txt)

**Prior-art query log** (verbatim)

- `stellar engine planetary orbit stability acceleration braking eccentricity Caplan Alpha Centauri optimal control planetary orbits stellar engine`
- `stellar engine planetary orbits uniform acceleration eccentricity Shkadov dynamical stability moving solar system Laplace Lagrange`
- `input shaping zero vibration multimode actuator acceleration bang bang residual vibration Singer Seering 1990 Fourier`
- `"stellar engine" planets "orbits" acceleration dynamical stability planetary orbital numerical Caplan Shkadov`
- `"Preshaping Command Inputs" Singer Seering DOI robust vibration`
- `accelerated Kepler zero net impulse commutator orbital eccentricity Magnus rectangular thrust loop`
- `stellar engine planetary eccentricity acceleration star dynamical evolution Namouni Shkadov Caplan propulsion orbital limits Neptune`
- `stellar engines moving entire solar system planetary orbit eccentricity acceleration asymmetrical jet planetary preservation optimum steering planetary system`
- `time optimal control flexible spacecraft maneuver path constraints multimode robust command shaping Singh Heppler time optimal`
- `Caplan 2019 stellar engines pdf equation 7 Caplan planet Jupiter orbital mechanics stellar engines`
- `"stellar engine" planetary orbits "acceleration" eccentricity Shkadov Badescu Cathcart Criswell planetary motion`