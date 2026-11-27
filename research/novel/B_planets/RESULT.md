# What an accelerating Sun does to the planets

**Eight-planet secular calculation for Jason King’s stellar-engine study**

The fixed-axis `Δv` invariant is established Stark dynamics. Mutual gravity breaks it even at first order in thrust and leaves a residual after braking. In the eight-planet model, the baseline 4.37 ly trajectory passes the eccentricity and inclination bounds when aimed along the ecliptic pole. Aiming the same drive toward Alpha Centauri produces a Neptune eccentricity-vector excursion of **0.191**. The Earth-only screen passes this case. A constrained trajectory search finds ways to redistribute the thrust in time and keep Neptune within the 0.01 limit.

## 1. Isolated planet

**Derived.** Let `a(t)` be the Sun’s acceleration vector, `a_orb` the semimajor axis, `v = n a_orb`, `k = 3/(2v)`, and `j = √(1−e²) ĥ`. The inertial force per unit mass in the heliocentric frame is `−a`. The disturbing potential per unit mass is `a·r`. A Keplerian time average gives `⟨r⟩ = −3a_orb e/2`. With the usual right-hand rotation convention,

```text
d j/dt = −k a × e                     d e/dt = −k a × j
d(j+e)/dt = −k a × (j+e)              d(j−e)/dt = +k a × (j−e).
```

The torque equation follows directly from `⟨r⟩ × (−a)`. The eccentricity equation follows from the same averaged potential using the angular-momentum and eccentricity vector brackets. The norm of each sum/difference and the orbit-averaged semimajor axis are conserved. For fixed axis `u` and signed acceleration `a = f(t)u`, the rotations have signed angles `∓k∫f dt`. The commonly quoted `3|a|/v` is the frequency of the oscillatory term in **e²**. The vector rotation uses **3|a|/(2v)**. **KNOWN** for the invariant and normalization, including arbitrary longitudinal time dependence within orbital averaging. [Namouni 2005, §3, Eqs. 4 and 7–9 and Fig. 3](https://arxiv.org/pdf/astro-ph/0503593), [Namouni & Guzzo 2007, §5.2, Eqs. 21–27](https://arxiv.org/pdf/0705.3219)

For a circular orbit tilted by an angle `I₀` between its angular momentum and thrust, `e(t) = sin I₀ |sin(kΔv)|`. In the ecliptic plane approximation, `sin I₀ = |cos β|`. For Earth, `v = 29.785 km/s` gives **198.57 m/s** to reach 0.01 from circular with in-plane thrust, or **270 m/s** at −42.6°. These are isolated, impulsive-relative-to-precession results. The near-radial value `Δv = πv/3` holds for circular orbits with thrust in their orbital plane, giving **31.19 km/s** for Earth and **5.69 km/s** for Neptune. A tilted circular orbit peaks at `sin I₀`. A general eccentric orbit can attain `e = 1` in the averaged model only if `u·j₀ = 0`; the phase then depends on its initial eccentricity vector. The radial limit is a formal prediction of orbit averaging. **KNOWN.** [Namouni & Guzzo 2007, §5.2, Eqs. 25–27](https://arxiv.org/pdf/0705.3219)

For a changing axis the first variation is `δe = −k Δv_vec × j₀` and `δj = −k Δv_vec × e₀`. The sign is for the **Sun’s** velocity change. Write `[u]×` for the operator `x ↦ u × x`. Then `[[b]×,[a]×]=[b×a]×`. To second order the logarithm of either rotation has the same commutator term,

```text
Ω₂ = (k²/2) ∫₀ᵀ dt ∫₀ᵗ ds [a(t) × a(s)]×.
```

An ordered four-leg loop with impulses `P,Q,−P,−Q` has zero net impulse and leaves `δ(e,j) = k² (Q×P) × (e₀,j₀) + O((kΔv_leg)³)`. At 0.01 rad per leg in the worked Neptune loop, the exact residuals are **9.59×10⁻⁷ in e** and **1.00×10⁻⁴ in j**. The norm of the error after removing the analytic quadratic term drops by ≈8× per step halving. This is a common rotation at second order, so scalar eccentricity has no quadratic change on a closed loop. For a circular orbit the leading vector eccentricity residual also vanishes at that order. **PARTLY KNOWN.** The Magnus formula is standard and rotating thrust was already studied. The impulse-loop application was not found in the search. [Blanes et al., §2](https://arxiv.org/abs/0810.5488), [Namouni 2005, §4](https://arxiv.org/pdf/astro-ph/0503593)

## 2. Mutual gravity and the braking residual

**Derived model.** For each planet set `z = e exp(iϖ)` and `w = −i I exp(iΩ)`, the first-order in-plane projections of the eccentricity and orbital-normal vectors. Let `A,B` be the eight-planet Laplace–Lagrange apsidal and nodal matrices, `K = diag(k)`, and `a₊ = aₓ + i aᵧ`.

```text
ż = iAz + i K (a₊ 1 − a_z w)          ẇ = iBw − i a_z K z
A_ij = −F_ij b^(2)₍₃/₂₎(α)          B_ij = F_ij b^(1)₍₃/₂₎(α), i≠j
F_ij = n_i m_j α ᾱ / [4(M☉+m_i)]    A_ii = Σ_j≠i B_ij, B_ii = −A_ii.
```

Here `α = min(a_i,a_j)/max(a_i,a_j)` and `ᾱ = α` if planet `i` is inner, otherwise 1. The Laplace coefficient is `(1/π)∫₀²π cos(mψ)(1−2α cosψ+α²)^(−3/2)dψ`. The Stark terms keep the constant in-plane drive and the polar eccentricity–inclination coupling. Products of thrust with second and higher powers of the orbital perturbation variables are dropped. Pure polar forcing can still tilt eccentric orbits and change the apsidal phase through feedback. The computed apsidal frequencies in arcsec/yr are **0.6345, 2.7075, 3.7317, 5.4616, 7.3466, 17.3321, 18.0056, 22.5116**. The nodal frequencies are **−25.987, −18.747, −17.637, −6.571, −5.201, −2.909, −0.6788, 0**. The zero mode is a common plane tilt. **PARTLY KNOWN.** The coupled equations generalize the published two-planet model. [Namouni & Zhou 2006, §2, Eqs. 3–8](https://doi.org/10.1007/s10569-006-9011-3), [Laskar et al. 2004, Eqs. 16–17 and Table 3](https://doi.org/10.1051/0004-6361:20041335)

For a horizontal step, let `q = V⁻¹ δz` where `A V = V diag(g)`. Its forcing vector is `b = i a₊ V⁻¹ K1`. Then

```text
q̇ₘ = i gₘ qₘ + bₘ
qₘ(t) = bₘ (exp(i gₘt) − 1)/(i gₘ),        qₘ,stationary = −bₘ/(i gₘ)
qₘ(2τ) = bₘ (exp(i gₘτ) − 1)²/(i gₘ)      (+bₘ then −bₘ, equal legs).
```

The dipole response is initially proportional to impulse when `|gₘ|t ≪ 1`. When `|gₘ|t ≳ 1`, precession sets a steady offset proportional to `a/|gₘ|`, with an additional free oscillation for a step. A gradual turn-on can suppress that homogeneous transient. The stationary eccentricity is a sum over modes with projection weights. Neptune’s slow mode contributes **0.311 per 10⁻¹⁰ m/s² of horizontal acceleration** to its stationary `z`. Earth’s largest contribution is **0.00720**, from the 3.73 arcsec/yr mode. The crossover for Neptune’s slow mode is `1/g ≈ 0.325 Myr` (period 2.04 Myr). For a zero-terminal-velocity displacement `d=4.37 ly` with half-time `τ=√(d/a)`, `gτ=1` corresponds to **3.93×10⁻¹⁰ m/s²**. The strength crossover `ka=g` for Neptune is **3.53×10⁻¹⁰ m/s²**. These are distinct, mode-dependent scales. **PARTLY KNOWN** for mode suppression. The eight-planet values are **LIKELY NEW**. [Namouni & Zhou, §§2–4](https://doi.org/10.1007/s10569-006-9011-3)

**Echo.** An isolated collinear reversal is exact within averaging. The excursion is symmetric in time for equal constant legs and peaks at mid-trip if its first Stark maximum has yet to occur. With LL precession, an equal-brake pair instead gives the squared transfer function above. A mode returns at integer precession periods per leg, has its largest residual at odd half-periods, and can peak during braking. For short legs `qₘ(2τ) ≈ i bₘ gₘ τ²`; the residual is **first order in acceleration** at fixed leg duration. For arbitrary in-plane forcing the endpoint is proportional to the Fourier component of the acceleration at the mode frequency. The zero-frequency kinematic cancellation is therefore insufficient. A polar perturbation at first order mixes free apsidal and nodal modes through integrals at their frequency differences. The full coupled evolution also shifts phases over long burns. **PARTLY KNOWN** for reversal and precession. The explicit braking filter and loop comparison are **LIKELY NEW** in this stellar-engine setting. [Prior Earth screen, §5](../../speedup/SPEEDUP.md), [Namouni & Zhou, §2](https://doi.org/10.1007/s10569-006-9011-3)

## 3. Eight-planet thrust limits

**Numerical model.** Elements use JPL Table 1 at J2000 and the masses use JPL DE440 system GMs, including the Earth–Moon barycenter. The map holds thrust longitude at **239.452°**, derived from the Akeson et al. AB barycenter and J2000 obliquity. This gives latitude −42.601°, rounded to the project’s −42.6° in mission calculations. The thresholds apply to `|z_fired−z_free|` and `|w_fired−w_free|` at the same elapsed time, the latter in radians. These bound the respective scalar excursions within the linear variables and include changes in apsidal direction or orbital plane. `out/secular.json` also reports scalar excursions. [JPL position model, Table 1](https://ssd.jpl.nasa.gov/planets/approx_pos.html), [JPL DE440 GMs and time units](https://ssd.jpl.nasa.gov/astro_par.html), [Akeson et al., Table 9](https://arxiv.org/pdf/2104.10086), [IAU AU, Resolution B2](https://syrte.obspm.fr/iau/IAU_resolutions/Res_IAU2012_B2.pdf), [USNO Almanac K6](https://aa.usno.navy.mil/downloads/publications/Constants_2021.pdf)

![Eight-planet fixed-direction acceleration limits](out/safe_map.png)

Each cell gives the first sampled threshold crossing as amplitude rises from zero, for a single step or an equal-duration sign reversal. Each limit enforces the 1° plane-change criterion as well as the stated eccentricity threshold. Duration spans 1 kyr–3 Myr. The root solves the full piecewise LL+Stark equations via modal exponentials. Time-grid refinement by 4× changed the 32 checked limits by at most **1.9 parts per million**. This checks time sampling at those points. It does not verify the physical model or resolve arbitrary disconnected islands in acceleration. **LIKELY NEW.**

| 1 Myr total burn | Alpha Cen, Δe < 0.01 | Alpha Cen, Δe < 0.05 | South pole, Δe < 0.01 | South pole, Δe < 0.05 |
|---|---:|---:|---:|---:|
| Single step | 2.23×10⁻¹² | 1.12×10⁻¹¹ | 6.02×10⁻¹¹ | 1.75×10⁻¹⁰ |
| Accelerate + brake | 2.32×10⁻¹² | 1.16×10⁻¹¹ | 4.45×10⁻¹¹ | 1.67×10⁻¹⁰ |

Units are m/s². Neptune sets the 0.01 limit in **956 of 1,000** grid cells. Uranus sets it in the other 44, including the Alpha Cen reversal window near 0.29–0.57 Myr. Neptune, Uranus and Mercury can set the 1° limit under the looser eccentricity criterion. Substitution of Laskar Table 3 frequencies, holding LL eigenvectors fixed and matching modes by sorted frequency, changes the Alpha Cen braking limit at 1 Myr from **2.32 to 2.27 ×10⁻¹² m/s²** and at 3 Myr from **1.34 to 1.52 ×10⁻¹² m/s²**. This is a phase sensitivity check. **LIKELY NEW.** [Laskar et al., Table 3](https://doi.org/10.1051/0004-6361:20041335)

### Project engines over 4.37 ly, with braking

Project tiers are scenario inputs. The code re-derives their rounded accelerations to within 0.4%. With `e_L=GM☉/R☉`, jet speed `v_j=0.004c`, helium fraction `f=0.25`, and return speed `u=fv_j/(1−f)`, the baseline is `0.1 L☉ f v_j/[M☉(e_L+(1−f)u²/2)] = 2.302×10⁻¹¹ m/s²`. For full-capture all-exhaust flow, `L☉v_j/(M☉e_L)=1.210×10⁻⁹ m/s²`. Caplan’s rounded Eq. 7 coefficient gives `3.0×10⁻⁷ × 0.004 = 1.2×10⁻⁹ m/s²`. For the other tiers the code uses the corresponding lift rates and the project's initial specific momenta to recompute thrust divided by solar mass. The duration here is `2√(d/a)` at fixed mass and thrust amplitude. The polar comparison uses an equal displacement along the pole. [Prior tier derivations, §§2–4](../../speedup/SPEEDUP.md), [Jet correction](../../caplan_jet_error.md), [Caplan §3.2 Eq. 7](https://doi.org/10.1016/j.actaastro.2019.08.027), [IAU 2015 B3](https://arxiv.org/abs/1605.09788), [CODATA G](https://physics.nist.gov/cgi-bin/cuu/Value?bg), [Prior case data](../../speedup/out/speedup.json)

| Tier | Myr | Polar max vector Δe / tilt | Alpha Cen max vector Δe / tilt | Alpha Cen Earth vector Δe |
|---|---:|---:|---:|---:|
| Baseline, 2.30×10⁻¹¹ | 2.687 | 0.00648 / 0.100° | 0.191 / 0.479° | 0.00397 |
| Fastest plausible, 1.18×10⁻¹⁰ | 1.186 | 0.0280 / 0.615° | Outside linear regime | 0.0219 |
| Caplan Eq. 7, 1.21×10⁻⁹ | 0.371 | 0.0344 / 5.34° | Outside linear regime | Outside linear regime |
| Stretch, 1.59×10⁻⁹ | 0.323 | 0.0361 / 4.53° | Outside linear regime | Outside linear regime |
| Model ceiling, 3.18×10⁻⁸ | 0.072 | 0.169 / 13.7° | Outside linear regime | Outside linear regime |

The baseline passes both tolerances poleward. The fastest plausible case passes polar at 0.05 and 1°. The larger tiers exceed the polar tilt bound. All tilted tiers cross the 0.01 and 0.05 eccentricity bounds in the model. Once an excursion grows large, the model cannot predict its magnitude or the system’s survival. Raw formal outputs, including values outside the domain of linear variables, are in JSON. **LIKELY NEW.**

The prior Earth study’s two-body early slope, **0.117 per Myr at 10⁻¹⁰ m/s²** at the Alpha Cen tilt, agrees with `k a cos β`. Its `g₃` reversal envelope reproduces **0.00128** for baseline and **0.00656** for fastest plausible. The full LL computation gives **0.00397** and **0.0219** for the Earth vector, respectively. The one-mode envelope omits slower forcing projections. For the baseline polar case our Earth scalar eccentricity change is **1.48×10⁻⁴**, which uses mutual gravity and a different metric from its `2.01×10⁻⁵` isolated-Stark estimate. **PARTLY KNOWN** for the Earth screen and **LIKELY NEW** for the comparison. [Prior Earth screen, §5](../../speedup/SPEEDUP.md), [Laskar et al., Table 3](https://doi.org/10.1051/0004-6361:20041335)

## 4. Constrained displacement toward Alpha Cen

**Assumed.** Free-space relative displacement `d u` toward the specified sky direction, with zero initial and terminal velocity relative to the unforced trajectory. The engine can throttle up to the stretch-tier amplitude. This is a displacement benchmark, with the target treated as a fixed vector.

**Computed.** Minimize `T` with `∫a dt=0`, `∫(T−t)a dt=d u`, `|a|≤1.59×10⁻⁹ m/s²`, and both orbital tolerances. Use 16 equal-time constant vectors in the target meridian. At fixed `T`, SciPy HiGHS solves a linear feasibility problem using the first variation of the coupled model, conservative inscribed polygons for the bounds, and minimum thrust variation to select a feasible profile. Duration is searched externally. Each candidate is checked with full LL+Stark modal evolution. Between-node peaks are bounded by `h² sup|f″|/8` on each same-thrust interval, using absolute modal coefficients to bound the curvature of each free-subtracted component. This gives a continuous-time bound within the adopted secular equations. The duration search and the restriction to a meridian and 16 segments leave global optimality open.

The straight two-leg profile, throttled to meet both constraints, takes **11.18 Myr** at **1.33×10⁻¹² m/s²**. The ballistically fastest stretch-tier two-leg flight would take **0.323 Myr** and crosses the orbital limits. The nominal optimized schedule takes **6.47 Myr**, a **1.73×** speedup over the safe two-leg reference. It uses a mostly polar first segment then alternates the horizontal component to shape the accumulated mode response. Peak thrust is **1.17×10⁻¹⁰ m/s²** and peak sampled excursions are **0.00991** and **0.279°**, with numerical terminal velocity below **2×10⁻¹³ m/s** in each component. The nominal schedule exceeds the strict bound if rerun with the alternate frequencies (**0.01023**). A second search enforces both frequency models. It finds a **6.52 Myr** schedule (**1.71×** versus the nominal two-leg reference), with continuously bounded eccentricity excursions **0.009863** and **0.009210**, respectively. Maximum plane changes are below **0.344°** in both models, and peak thrust is **1.18×10⁻¹⁰ m/s²**. [Two-frequency schedule](out/control_robust.png) **LIKELY NEW.**

![Optimized thrust and eccentricity excursions](out/control.png)

## 5. Validation

**Verified numerically.** Gauss–Legendre quadrature at orders 128 and 256 agrees within 10⁻⁸ rad/Myr in LL matrix entries. The analytic thrust-response kernel agrees with a centered numerical derivative of the full modal propagator to **5.2×10⁻¹¹** in normalized units. An independent RK45 check of the coupled isolated vector ODE matches the rigid-rotation formula to **3.9×10⁻¹⁴** per component. **KNOWN** for the analytic setup and **LIKELY NEW** for these implementation checks.

**REBOUND.** Newtonian Sun and eight planets, WHFast, uniform force applied as a positive external acceleration of the Sun alone. Fired trajectories and unforced controls start at the same JPL elements. Their osculating eccentricity vectors and plane normals are differenced at common times. With `a=10⁻⁸ m/s²`, −42.6° and a 4 kyr total burn, step halving from 0.012 to 0.006 yr changes the response by at most **3.9×10⁻⁸** in eccentricity and **3.2×10⁻⁷ deg** in plane tilt. The REBOUND and secular peak eccentricity-vector excursions agree to **3.1% or better** across the planets. Max time-resolved vector errors are **0.00399** and **0.151°**. Uranus’s peak tilt is **0.159° vs 0.097°**. Neptune’s is **0.450° vs 0.440°**, with noticeable phase/short-period differences. The N-body eccentricity peaks are within 12.5 yr of the 2 kyr switch. Earth’s terminal vector residual is **0.001174 vs 0.001179** and Neptune’s is **0.001124 vs 0.000508**. Saturn ends at **0.00768 vs 0.00614**. These comparisons resolve a nonzero interacting echo and reveal where the secular approximation loses precision. Preliminary 16 kyr stress runs at 3×10⁻⁸ and 10⁻⁷ m/s² failed timestep convergence and were excluded from validation. **LIKELY NEW.** [Rein & Tamayo, §§2–3](https://arxiv.org/abs/1506.01084)

![Earth and Neptune from REBOUND and LL+Stark](out/nbody.png)

Near-threshold longer check. At **80 kyr** and **3.2×10⁻¹¹ m/s²**, both models pass, with Neptune peak eccentricity excursion **0.007991 (N-body) versus 0.008008 (LL)**. Earth gives **0.001359 versus 0.001332**. The largest time-resolved differences are **0.00132** in Saturn’s eccentricity vector and **0.00449°** in plane tilt across the system. Mars’s N-body eccentricity-vector excursion peaks at the endpoint. The longer run tests some inner-planet precession and only a fraction of Neptune’s slow-mode period. **LIKELY NEW.**

**Isolated Neptune in REBOUND.** Equal-impulse flat and front-loaded 4 kyr profiles reach the same secular endpoint to roundoff and differ by **3.59×10⁻⁴** in the unaveraged final eccentricity vector, against a secular excursion of **0.2444**. Across the three profiles the maximum eccentricity-vector discrepancy from exact secular dynamics is **0.00126**. The two-leg echo returns to roundoff in the averaged model and leaves **1.77×10⁻⁴** in the unaveraged final vector after a peak secular excursion of **0.1241**. The orbital-phase terms remain measurable. **KNOWN** for impulse equivalence and **PARTLY KNOWN** for this echo application. [Namouni 2005, Fig. 3](https://arxiv.org/pdf/astro-ph/0503593)

![Isolated equal-impulse histories and braking echo](out/echo.png)

## Limits and reproduction

The map and control model use fixed solar mass, low eccentricities and inclinations, linearized mutual perturbations, no post-Newtonian terms, no mean-motion resonances, and one initial epoch and longitude slice. The shortest burns span only about six Neptune orbital periods. The multi-Myr results can depend on frequency errors and the initial state. The observational-frequency substitution tests one such uncertainty. The force is idealized and phase-independent, with abrupt changes on secular timescales. A real stellar-engine trajectory also depends on mass loss, Galactic gravity, target proper motion and engine constraints. The numerical e and tilt bounds are engineering tolerances. The REBOUND checks cover two profile lengths, with the multi-Myr optimal-control results tested only in secular models. The eight-planet weak-link and constrained-trajectory results are candidates for a short note after longer phase-resolved validation.

```sh
/workspace/dyson-swarm/research/novel/venv/bin/python study.py
/workspace/dyson-swarm/research/novel/venv/bin/python validate.py
```

The installed REBOUND is **5.2.3**. Outputs are [tables](out/tables.md), [validation table](out/validation.md), [secular data and thrust vectors](out/secular.json), and [validation data](out/validation.json). [Search log and source scope](prior_art.md).
