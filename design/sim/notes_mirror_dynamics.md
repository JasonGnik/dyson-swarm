# S2 · Mirror dynamics

**Model.** DOP853 propagates 1,600 independent square mirrors for five Julian years under solar gravity and point-source radiation pressure. The flat plate absorbs incident momentum and transfers specular recoil along its normal. Nominal pointing reflects toward the local sub-mirror photospheric spot, so the normal tracks the radius. Case R supplies the aperture for ≈4.50 × 10¹⁵ mirrors. With no specified slots, the sampled annulus spans 0.396–0.404 AU in semimajor axis, with eccentricities 0–0.005, inclinations 5–20°, and randomized nodes, periapses and phases. Axisymmetric cells restore the full Case R number density statistically. Local relative velocities come from propagated pairs. A swept-box Monte Carlo counts sphere entries with randomized local pair offsets, and a parallel-plate estimate uses radial crossing speed and a 4-area overlap cross section.

**Validation.** Seven tests passed. They cover the zero-SRP Kepler period within 10⁻⁶, modified Kepler periods within 10⁻⁹, energy and angular momentum to 10⁻⁸ over ten eccentric orbits, an isotropic periodic-box encounter rate within 10%, oblique plate force, and exact neutral hover with a radial offset. The swarm sphere estimate agrees with the local kinetic calculation within 0.58 Monte Carlo standard deviations.

| Metric | Simulation | Reference or comparison |
|---|---:|---|
| Nominal lifting beta and period | 0.2424555214 and 106.165729 d | Sim/design ratios 1.000000000 and 1.000000000 |
| Pointing control | 6.85 × 10⁻⁷ rad/s circular tracking spin, zero centered SRP torque | Peak eccentric tracking torque 2.40 × 10⁻⁶ N·m for a uniform square. An in-plane center-of-pressure offset adds 53.9 N·m per meter at nominal radius |
| One day edge-on, then nominal pointing | +21,487 km in semimajor axis, −1.93° in phase after five years | 2.25 million km separation from the continuously tracking orbit |
| Full-density local encounters | Mean density 2.43 × 10⁻¹⁶ m⁻³, mean relative speed 7.88 km/s | Latitude dominates velocity dispersion, 6.65 km/s versus 0.085 km/s radial |
| Centers pass within 1.414 km | 378 ± 2.72 per mirror-year | Kinetic 380 per mirror-year, sim/kinetic 0.996 |
| Aligned radial plate impacts | 2.94 per mirror-year | 2.96 with half-width radial cells |
| Case S at 0.5592 AU | Beta 1.0, zero nominal displacement, 1 km radial offset persists | Sim/design beta 1.0. Radial tracking leaves a lateral offset neutral, so a 1 m/s kick drifts 158,000 km in five years. An inertially fixed normal gives a 157 d lateral oscillation, 0.999985 times the linear period |

**Verdict. CONFIRMS** the nominal lifting orbit and ideal Case S radial force balance. **WEAKENS** passive full-density operation for this annulus. The period matches the design while phase and radial separation accumulate after feathering. The randomized orbit geometry yields frequent close approaches and plate crossings even though individual orbits remain bound.

**Limitations.** Density and encounter estimates assume local phase mixing and ignore slot correlations, avoidance, impacts and depletion. The sphere rate measures proximity. Actual plate collisions depend on roll, deformation and control. The annulus does not implement an ecliptic sightline corridor. Attitude is prescribed with instantaneous feathering and a uniform rigid-plate inertia screen. The model omits actuator limits, finite-disk optics, shading, planetary perturbations and mutual gravity. Case S holds the recycled illumination gain fixed and models one segment, so the lateral response does not predict collective cap stability.
