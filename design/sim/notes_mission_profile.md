# V3 thrust profiles under the eight-planet screen

The screen limits peak eccentricity-vector change to **0.007** and peak plane change to **0.7°** across all eight planets. These are 70% of the project limits. Polar caps cover both signs of the J2000 ecliptic pole. The Alpha Cen trips use the specified sky direction and reverse it for straight braking.

## One-million-year reference

The recommended v3 command is ecliptic north at up to **3.785 × 10⁻¹¹ m/s²** for a 1 Myr window, with 100 kyr linear ramps at each edge and zero thrust afterward. This cap is the lowest across the four tested 1 Myr polar schedules. At that cap the ramped mission gains **1.075 km/s** and covers **1.793, 34.07 and 356.8 ly** at 1, 10 and 100 Myr. The 1 Myr displacement is about 75% of the v2 Case R reference of 2.38 ly supplied in the task.

The recommended schedule bounds the peak eccentricity-vector change at 0.006951 and the peak plane change at 0.1622°. Neptune's eccentricity response sets the bound.

| 1 Myr total command window | Step cap (m/s²) | 10 kyr linear cap (m/s²) | 100 kyr linear cap (m/s²) | 100 kyr cosine cap (m/s²) |
| --- | ---: | ---: | ---: | ---: |
| Polar push then coast | 3.788 × 10⁻¹¹ | 3.787 × 10⁻¹¹ | 3.794 × 10⁻¹¹ | 3.785 × 10⁻¹¹ |
| Alpha Cen straight push then coast | 1.511 × 10⁻¹² | 1.515 × 10⁻¹² | 1.547 × 10⁻¹² | |
| Alpha Cen straight push and brake | 1.519 × 10⁻¹² | 1.545 × 10⁻¹² | 1.847 × 10⁻¹² | |

The 1 Myr polar step coasts at 1.195 km/s and covers 1.994, 37.88 and 396.8 ly at the same epochs. At this duration changing the polar ramp mostly changes impulse. For a 1 Myr Alpha Cen brake pair, 100 kyr ramps at each edge of each half reduce the peak orbital response at a fixed amplitude and also shorten the effective impulse of each half. The JSON reports kinematics for each shape and duration.

## Long polar profiles

| Horizon (Myr) | Best verified profile in each family | Peak thrust acceleration (m/s²) | Velocity gain at horizon (km/s) | Distance at horizon (ly) |
| ---: | --- | ---: | ---: | ---: |
| 10 | **9 Myr step, then coast** | 3.675 × 10⁻¹¹ | 10.437 | **191.48** |
| 10 | Continuous step through horizon | 3.456 × 10⁻¹¹ | 10.905 | 181.88 |
| 10 | Period-timed pulses | 2.923 × 10⁻¹¹ | 7.352 | 132.53 |
| 100 | **80 Myr step, then coast** | 1.955 × 10⁻¹¹ | 49.358 | **9,878.51** |
| 100 | Continuous step through horizon | 1.746 × 10⁻¹¹ | 55.088 | 9,187.66 |
| 100 | Period-timed pulses | 2.141 × 10⁻¹¹ | 44.173 | 7,661.68 |

The nominal slow apsidal period is **2.042645 Myr**, computed from the inherited model. The pulse grid allows on and off windows of half, one or two periods. Only complete pulses are fired, with zero thrust for any remaining time. The strongest screened pulse train at 10 Myr uses two-period burns, half-period coasts and 100 kyr linear ramps. At 100 Myr the strongest train uses two-period burns and one-period coasts with step edges. Neither train exceeds the full-window burn's distance. For polar thrust the first-order response mixes apsidal and nodal modes at their frequency differences, so a whole number of nominal g₈ cycles alone cannot cancel it. The alternate model and g₈ variation also change those phases.

For continuous 100 Myr thrust with 100 kyr edge ramps, the verified peak limits are 1.705 × 10⁻¹¹ m/s² for linear ramps and 1.704 × 10⁻¹¹ m/s² for cosine ramps. These profiles cover 8,965 and 8,957 ly, respectively. A 75 Myr burn with 100 kyr linear ramps and a 25 Myr coast passes at 1.907 × 10⁻¹¹ m/s² and covers 9,397 ly.

## Alpha Cen displacement with braking

Each row covers the project benchmark of **4.37 ly** with terminal velocity below 3 × 10⁻¹² m/s relative to the unforced trajectory. The fraction is the larger of the peak eccentricity change divided by 0.01 and the peak plane change divided by 1°. The ceiling on this fraction is 0.70.

| Command | Ramp at each leg edge | Time (Myr) | Peak thrust acceleration (m/s²) | Worst fraction bound |
| --- | ---: | ---: | ---: | ---: |
| Straight push and brake | Step | 11.927 | 1.167 × 10⁻¹² | 0.6953 |
| Straight push and brake | 10 kyr | 11.937 | 1.167 × 10⁻¹² | 0.6954 |
| Straight push and brake | 100 kyr | 12.008 | 1.171 × 10⁻¹² | 0.6954 |
| Rescaled steering | Step | 10.527 | 4.536 × 10⁻¹¹ | 0.6953 |
| Rescaled steering | 10 kyr | 10.515 | 4.616 × 10⁻¹¹ | 0.6971 |
| Rescaled steering | 100 kyr | 10.464 | 5.419 × 10⁻¹¹ | 0.6972 |

The source 16-leg steering schedule takes 6.52 Myr with a thin two-model margin. Stretching its clock by a factor of s and scaling all accelerations by 1/s² preserves displacement and zero terminal velocity. A symmetric ramp on each equal-width leg of duration w reduces its area by the factor 1−r/w, so the solver divides by that factor to preserve the velocity and displacement moments. It searches the clock stretch and re-evaluates the full coupled trajectories including coast, because clock stretch changes the secular phasing. This screening used the stored steering vectors and did not run a new optimizer. The fastest screened steered variant adds about 3.94 Myr to the published result, and is about 12% shorter than the fastest screened straight trip. [B_planets steering result and schedule](../../research/novel/B_planets/RESULT.md)

At the astrometric distance of **4.344 ly**, the two fastest 4.37 ly schedules also pass at the same durations when their amplitudes are lowered in proportion to distance. The straight trip takes 11.927 Myr at 1.160 × 10⁻¹² m/s² with worst fraction 0.6912. The steered trip takes 10.464 Myr at 5.387 × 10⁻¹¹ m/s² with worst fraction 0.6932. These are verified same-clock alternatives. The shorter-distance trip times were not minimized again. [Alpha Cen AB astrometry](https://arxiv.org/pdf/2104.10086)

## What the calculation bounds

The calculation uses the eight-planet Laplace–Lagrange plus Stark dynamics at fixed solar mass. In each of the nominal and alternate frequency models it perturbs only the slowest apsidal eigenvalue, g₈, over the whole ±2% interval with its eigenvectors held fixed. The unforced control uses the same perturbed frequencies as the forced trajectory. Pulse timing uses the period from the nominal model. The alternate model inherits the frequency substitution based on the apsidal and nodal values in Table 3. [Project model and benchmarks](../../research/novel/B_planets/RESULT.md), [Laskar et al., Table 3](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2), [JPL elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html), [JPL parameters](https://ssd.jpl.nasa.gov/astro_par.html)

The code propagates the full coupled secular state by modal exponentials on intervals with constant commands. A second-derivative bound covers times between samples. After final shutdown, the sum of the magnitudes of the projected residual free modes bounds the response at all coast times. That sum can overestimate the attainable peak because the phases need not align. Explicit coasts between pulses are propagated as part of the mission.

To cover the frequency interval, the solver interpolates the complex forced-minus-free state at Chebyshev–Lobatto points. Weighting the state makes the free and polar-coupled generators skew-Hermitian after multiplication by i. The generator derivative with respect to the normalized frequency perturbation is i times 0.02g₈ times the weighted orthogonal projector of the slow mode. Iterating Duhamel's formula bounds the high-order derivative in this norm. The code multiplies the derivative bound by the Lobatto node-product bound and bounds the interpolating polynomial between angular grid points using its cosine coefficients. It applies the same argument to the terminal residual in the fixed free-mode basis before taking the coast envelope.

Burn windows include both ramps. A zero ramp gives the abrupt step. A one-sided ramp duration of r gives impulse a(T−r) for either a linear or raised cosine profile of total duration T. The secular solve uses mean commands over ramp cells. Integration by parts in the weighted norm bounds the error due to using the cell mean, including during a partially traversed cell. Kinematics integrate the smooth command directly. The acceleration search brackets a crossing from low thrust for each sampled burn window. The reported operating caps include a numerical reserve and pass the continuous-interval bound within the secular model. The duration and pulse-timing searches cover finite grids.

## Using the profiles in calcs

Use the [JSON profiles](out/mission_profile.json) and [comparison figure](out/mission_profile.png). The recommended profile gives a scalar cap, direction, ramp and coast. With a steady engine capability, command the smaller of the engine acceleration and the cap, multiplied by the specified ramp window. Pulse vectors use J2000 ecliptic coordinates per unit peak command, so steered vectors can have a norm below one. Gaps and the final coast have zero thrust. Retiming burns, clipping steering legs independently or introducing outages can change the orbital response. Screen the altered history if those changes are needed.

The script exposes ramp_value, kinematics, normalized_peak, acceleration_cap and verified. For a fixed template the velocity and displacement scale exactly with amplitude. The orbital calculation retains the thrust-dependent coupling, so proportionality of the orbital peaks is a weak-thrust approximation. For a step of duration T, the velocity change is aT. At epoch H ≥ T, displacement is aT(H−T/2). Symmetric ramps replace aT by a(T−r) and preserve the impulse centroid at T/2. For an equal push and brake pair ending at T, the terminal velocity is zero and the displacement is a(T/2)(T/2−r). These formulas use consistent time units.

The 100 Myr calculation is a fixed-mass secular comparison and free-space displacement estimate. Engine lifetime, thrust delivery, mass loss, Galactic dynamics, minor-body retention and encounter hazards are outside its scope. The Alpha Cen calculation measures displacement relative to the unforced Solar System trajectory with a fixed target direction. The present-distance check uses the astrometric distance of 1.3319 pc for Alpha Cen AB. [Akeson et al., §3.2 and Tables 8–9](https://arxiv.org/pdf/2104.10086)

## Reproduction

    MPLCONFIGDIR=/tmp/mission-mpl PYTHONDONTWRITEBYTECODE=1 .venv-dyson/bin/python sim/mission_profile.py
    MPLCONFIGDIR=/tmp/mission-mpl PYTHONDONTWRITEBYTECODE=1 .venv-dyson/bin/python -m pytest -p no:cacheprovider sim/tests/test_mission_profile.py -q
