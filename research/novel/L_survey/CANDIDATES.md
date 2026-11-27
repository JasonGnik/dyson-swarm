# Open stellar-engine research questions

Thirteen candidate notes for Jason King’s stellar-engine study. Each estimate is in focused researcher-days for a small team to reach a defensible first result. The higher end includes validation and writing. These are planning estimates. Novelty verdicts concern the proposed contribution. **LIKELY NEW** means the searches found related work but no direct match for the specified result. **PARTLY KNOWN** means a central component has already appeared. The [search log](prior_art.md) records the limitations of this screen.

## 1. A thrust bound with a closed energy and momentum budget

How much instantaneous thrust can a star generate when sunlight pays for both lifting originally bound surface material and accelerating it? The simple bound checks out under stated assumptions. A publishable question is how much of the ideal envelope can survive a finite exhaust-mass budget, a prescribed angular plume, a finite-radius engine and required momentum transfer back to the star. Derive architecture-independent inequalities within each energy class and construct equality cases. This distinguishes a better engine from one that taps additional energy. The first milestone is the analytic and numerical check in [RESULT.md](RESULT.md).

**PARTLY KNOWN · 3–6 days · Wow 4/5.** Photon tiring gives the energy budget, and Caplan compares the allocation to lifting versus acceleration. The terminal-momentum optimum is a direct corollary. The full constrained envelope is the research target. [van Marle et al., §2](https://arxiv.org/abs/0812.0242) · [Caplan, §3.2 and Eq. 7](https://doi.org/10.1016/j.actaastro.2019.08.027)

## 2. Rendezvous with a moving star under planetary eccentricity limits

Can a bounded, steerable engine match both position and velocity of Alpha Centauri AB while limiting the peak eccentricity excursions of each planet? Solve a reduced optimal-control problem using piecewise thrust and a linear secular propagator. Include the target’s Galactocentric motion, engine turn-rate and mass budgets, and test peak excursions between control knots and after cutoff. Compare fixed-axis braking, slow steering and mode-aware scheduling on the same endpoint. This tests whether planetary safety changes mission time or even feasibility. The existing project’s Earth-only, one-mode envelope is a baseline.

**LIKELY NEW · 8–15 days · Wow 5/5.** Accelerated orbits and multiplanet constraints have precedent. The search found no moving-target stellar-engine rendezvous with peak planetary eccentricity constraints. [Namouni and Guzzo](https://arxiv.org/abs/0705.3219) · [Namouni](https://arxiv.org/abs/astro-ph/0503593) · [Kervella et al., Table 2](https://arxiv.org/abs/1611.03495)

## 3. Self-consistent Caplan engine at finite standoff

What steady thrust is attainable once the launch, capture, fusion, exhaust and return streams are charged to one budget? Track both station and star reactions, work against gravity along each stream, incident momentum, exhaust at infinity, return deposition, and station and reactor mass. Map admissible operation versus standoff, capture velocity and transfer efficiency, then test whether a one-dimensional perturbation of the hover point is controllable under finite power. A valuable result is a feasible region or quantified failure condition for a specified architecture. The supplied corrected baseline already closes a simplified balance.

**PARTLY KNOWN · 5–10 days · Wow 4/5.** Svoronos explicitly gives the one-third return-speed ratio and notes the energy cost and coupling uncertainty. The project’s 7.5% diagnostic is arithmetic under light-station, negligible-inflow assumptions. A full accounting and conditional stability map would extend that work. [Caplan, Fig. 3, §§3.2–3.3](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Svoronos, introduction](https://doi.org/10.1016/j.actaastro.2020.07.005)

## 4. A Galactic reachable-star catalogue

Which nearby stars can the Sun encounter or rendezvous with given thrust, time and mass budgets? Propagate a vetted local sample with Galactic gravity and astrometric covariance. Screen using a linearized reachable set before optimizing full trajectories for survivors. Tabulate encounter and velocity-matched rendezvous separately, retain no-thrust controls, and report sensitivity to the Galactic model and missing radial velocities. A shortlist with uncertainty is a concrete deliverable that straight-line displacement cannot provide.

**PARTLY KNOWN · 7–14 days · Wow 5/5.** Controlled Galactic displacements and unforced Gaia encounter catalogues already exist. Their combination with engine-constrained terminal velocity matching is the proposed contribution. [Bădescu and Cathcart, §§4–5](https://doi.org/10.1007/1-4020-4604-9_12) · [Bailer-Jones, Gaia DR3 encounter paper](https://bailer-jones.www3.mpia.de/stellar_encounters_gdr3/stellar_encounters_gdr3.pdf) · [McMillan, Galactic potential](https://arxiv.org/abs/1608.00971)

## 5. Detectability and confusion for an engine on a nearby star

What detectability region survives when one orientation and energy budget predict projected astrometric curvature, RV drift and possible jet lines, transit morphology and infrared excess jointly? Inject signals into realistic time sampling, including a fit for parallax and proper motion, and compare against unresolved companions, perspective acceleration, activity and dust. Separate instantaneous acceleration from integrated peculiar velocity and barycentric motion from photocentre changes. The short-note result would be sensitivity limits or a demonstration that particular channels cannot support an engine search in the project’s regime.

**PARTLY KNOWN · 6–12 days · Wow 5/5.** Forgan’s 2013 transit paper exists. Its RV follow-up helps constrain the transiting planet and is distinct from measuring a secular acceleration. Gaia already fits acceleration in binary solutions, and Hephaistos searches for infrared excess. A joint engine-specific injection/recovery analysis is the contribution proposed here. [Forgan](https://arxiv.org/abs/1306.1672) · [Gaia DR3 acceleration solutions](https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu4nss/sec_cu4nss_astrobin/ssec_cu4nss_astrobin_acceleration.html) · [Pepe et al., ESPRESSO](https://arxiv.org/abs/2010.00316) · [Hephaistos II](https://arxiv.org/abs/2405.02927)

## 6. Solar structure during an engine-driven mass-loss cycle

How does a calibrated present-Sun model respond to the same total mass extracted at different rates and duty cycles? Reproduce a published star-lifting track first. Use one-dimensional stellar evolution to find where radius, luminosity or reaccommodation time limits sustainable thrust, then turn the luminosity history and adiabatic orbital expansion into a planetary irradiation constraint. Compare against a no-extraction evolved Sun and check timestep and mesh convergence. This replaces a static mass–luminosity power law with an evolving source for mission studies.

**PARTLY KNOWN · 8–16 days · Wow 4/5.** The Lazarus Stars study already models artificial mass removal, orbit expansion and constant-flux lifetime extension. The incremental contribution would be thermal transients under engine-limited duty cycles and the associated excursions away from constant irradiation. Details of Criswell’s original treatment remain **UNVERIFIED**. [Scoggins and Kipping, §§2.1–2.2 and 3](https://arxiv.org/abs/2210.02338) · [Caplan, §3.2](https://doi.org/10.1016/j.actaastro.2019.08.027)

## 7. Thermal response to a persistent asymmetric solar hotspot

Can externally redirected flux sustain a local surface perturbation through solar rotation, reradiation and lateral redistribution? Start with radiative and thermal diffusion limits and bracket the response with a depth-dependent column and horizontal transport model. Sweep spot angular size, deposition depth and duty cycle, and quantify how much incident power could remain available to an outflow. This determines where a lift-efficiency assumption first loses physical support. A full nonlinear solar MHD stability claim would require follow-up.

**PARTLY KNOWN · 8–15 days · Wow 4/5.** Irradiated low-mass binaries already supply models of blocked intrinsic flux and stellar response. Solar hotspot forcing by a moving mirror field, coupled to an energy-limited lift budget, is the specific extension. [Ritter, Zhang and Kolb](https://arxiv.org/abs/astro-ph/0005480) · [Caplan, §3.2](https://doi.org/10.1016/j.actaastro.2019.08.027)

## 8. How much sunlight can a mirror swarm put on a solar hotspot?

For passive reflectors, what is the strongest bound on delivered power as a function of receiver patch size, swarm orbit, angular coverage and allowed shading? Bound incident flux through conservation of radiance, integrate the admitted projected solid angle at the patch, and ray trace the finite solar disk to quantify how far a buildable layout falls below it. Recover the single-concentrator limit, enforce mutual shadowing and exclude double counting of intercepted photons. This can give a firm upper limit even with uncertain stellar plasma physics.

**PARTLY KNOWN · 4–8 days · Wow 4/5.** Concentration limits and swarm reflection exist in the literature. The proposed contribution is an engine-specific bound with explicit angular and shading constraints and a saturability test. [Winston, geometric concentration](https://opg.optica.org/josa/abstract.cfm?uri=josa-60-2-245) · [Caplan, §3.2](https://doi.org/10.1016/j.actaastro.2019.08.027)

## 9. Oort-cloud stripping and comet injection under sustained thrust

When the Sun accelerates, does the distant cloud mainly escape, or do thrust ramps and reversals push a meaningful share of bound comets into the planetary region? Combine the accelerated Kepler problem with differential Galactic tides, sample orbital phases and orientations, and compare abrupt, smooth and reversing schedules at equal impulse. Count one-way perihelion crossings and escapes, with Kuiper-belt cohorts and zero-thrust controls. Use the balance radius sqrt(GM/a) as a diagnostic scale and test escape with actual trajectories. The same engine might leave the eight planets intact and reshape the comet supply.

**LIKELY NEW · 5–10 days · Wow 5/5.** Stark stability, anisotropic mass-loss perturbations and Galactic comet injection are established individually. The searches found no engine-tier-dependent stripping and injection map with controlled reversals and Galactic tides. A comet injection fraction is a proxy for entry into the planetary region. Impacts would require further modelling. [Namouni and Guzzo](https://arxiv.org/abs/0705.3219) · [Veras, Hadjidemetriou and Tout](https://arxiv.org/abs/1308.0599) · [Heisler and Tremaine](https://www.sciencedirect.com/science/article/pii/0019103586900606)

## 10. Survival of the eight planets under engine forcing

Which secular modes set the acceleration and duty-cycle limits for the real Solar System? Calculate modal overlap with a fixed, reversing and slowly turning thrust, include present-day eccentricity and inclination and Mercury’s relativistic precession, and validate against ensemble eight-planet integrations. Report peak eccentricity, close approaches and orbital losses for the selected horizon. The comparison to the project’s Earth-only g₃ screen could identify the actual limiting planet or a forcing resonance.

**PARTLY KNOWN · 7–12 days · Wow 4/5.** Multiplanet secular response to stellar acceleration and unforced eight-planet secular dynamics already exist. A calibrated engine-specific stability atlas with nonlinear cross-checks is the extension. [Namouni](https://arxiv.org/abs/astro-ph/0503593) · [Laskar, eight-planet secular system](https://adsabs.harvard.edu/pdf/1988A%26A...198..341L)

## 11. Does an active stellar engine have a visible exhaust or wake?

Can mass continuity and momentum balance constrain the column or kinetic power of a collimated escaping plume enough to motivate a spectral or resolved-wake search? Sweep opening angle, inclination and duty cycle, then use limiting ionization states to separate robust column bounds from model-dependent lines. Compare with natural winds and bow shocks. This is a plume and interstellar-interaction problem, with the resulting forward model available to the survey in candidate 5.

**LIKELY NEW · 6–12 days · Wow 4/5.** Caplan proposes kinematic selection, and stellar-wind interaction has measured spectral signatures. The screen found no tailored Caplan plume detectability calculation. A reliable plasma-line prediction would require ionization and radiative transfer beyond a momentum estimate. [Caplan, §3.4](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Wood et al., astrospheric measurements](https://arxiv.org/abs/astro-ph/0506401)

## 12. Passive thrust versus waste heat and planet lighting

What joint photon thrust, waste-heat luminosity and usable planet illumination can a passive or hybrid swarm achieve? Optimize the outgoing radiation’s dipole moment over energy-conserving angular distributions with allowed redirection, absorption, thermal emission and protected directions. Compare an ideal envelope to realizable Class A and Class C geometries. A rigorous answer might identify which signals are guaranteed under specified engineering assumptions and which fall away in the lossless limit.

**PARTLY KNOWN · 4–8 days · Wow 3/5.** Class C already combines useful power and thrust, and Dyson thermodynamics already treats waste heat and observational consequences. The constrained thrust–lighting–infrared frontier is the targeted extension. [Bădescu and Cathcart, §3](https://doi.org/10.1007/1-4020-4604-9_12) · [Wright](https://arxiv.org/abs/2309.06564)

## 13. Thrust scheduling under a stellar spin budget

How much angular momentum would an engine remove or return with its linear impulse? Compare polar and off-axis liftoff, finite magnetic lever arms and off-axis return deposition under a common surface rotation model. Ask whether matched extraction regions can cancel transverse torque while retaining linear thrust, and bound the long-term spin change for the uncancelled axial torque. This gives an independent operating limit or a reason why angular momentum barely matters in preferred geometries.

**LIKELY NEW · 4–8 days · Wow 3/5.** Wind braking and its magnetic lever arms are established. The screen found no stellar-engine spin-versus-thrust budget spanning extraction and return. Wind torque scalings are analogues and require validation for engineered flow. [Matt et al., magnetized wind torque](https://arxiv.org/abs/1206.2354) · [Caplan, Fig. 3](https://doi.org/10.1016/j.actaastro.2019.08.027)

## Ranking

Each axis is a subjective 1–5 score. Novelty scores 4 for a specific likely-new result and 3 for a partly known problem with a defined extension. Rigor rates the proposed **first result** under the stated scope. Wow rates the impact of an interpretable positive or null result. Products determine rank, with ties broken by how independently the project can reach its first result.

| Rank | Candidate | Novelty | Rigor | Wow | Product | Days |
|---:|---|---:|---:|---:|---:|---:|
| 1 | 9 · Oort-cloud stripping and comet injection | 4 | 5 | 5 | 100 | 5–10 |
| 2 | 2 · Planet-safe moving-target rendezvous | 4 | 4 | 5 | 80 | 8–15 |
| 3 | 4 · Galactic reachable-star catalogue | 3 | 4 | 5 | 60 | 7–14 |
| 4 | 8 · Optical delivery to a solar hotspot | 3 | 5 | 4 | 60 | 4–8 |
| 5 | 1 · Surface-ejection thrust bounds | 3 | 5 | 4 | 60 | 3–6 |
| 6 | 5 · Multichannel detectability | 3 | 4 | 5 | 60 | 6–12 |
| 7 | 3 · Self-consistent Caplan engine | 3 | 4 | 4 | 48 | 5–10 |
| 8 | 10 · Eight-planet survival | 3 | 4 | 4 | 48 | 7–12 |
| 9 | 11 · Exhaust and wake signatures | 4 | 3 | 4 | 48 | 6–12 |
| 10 | 13 · Stellar spin budget | 4 | 4 | 3 | 48 | 4–8 |
| 11 | 12 · Photon thrust and waste heat | 3 | 5 | 3 | 45 | 4–8 |
| 12 | 6 · Engine-driven stellar evolution | 3 | 3 | 4 | 36 | 8–16 |
| 13 | 7 · Asymmetric solar heating | 3 | 2 | 4 | 24 | 8–15 |

Candidate 9 offers the clearest first paper. Its smallest useful result is an equal-impulse comparison of smooth, abrupt and reversed thrust, with converged injection and escape fractions against a tide-only control. Candidate 2 offers the most direct payoff for Jason’s mission and depends on the forced secular model in candidate 10. Candidate 8 is the strongest independent engineering result to test before assuming a hotspot can process the intercepted luminosity.
