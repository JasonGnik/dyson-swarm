# S4 · Secular planets, belt retention, and Oort consequences

**Model and validation.** The eight-planet Laplace–Lagrange + Stark model compares forced and matched free evolution on a 50 yr output grid with exact command edges. Tests cover the isolated Stark slope and reversal, the zero-force limit in both frequency models, the published REBOUND benchmark, and a circular Kepler orbit in the retention integrator. A 200 kyr REBOUND check gives Neptune’s projected xy peak at 1.007× nominal secular.

## Review fixes

**Design criteria.** During the primary +90° 1 Myr burn, Earth’s peak scalar Δe is 0.000247 in the nominal model, 0.0247× the requirement and 5.75× the design’s g₃ estimate. The design’s circular rings at 30 and 50 AU stayed bound. In the new retention run, all 18 massless particles with 40 or 50 AU initial aphelia stayed bound through the design’s 1 kyr ramp, 1 Myr burn and 0.25 Myr coast. The minimum binding margin `1 − v²/v_escape²` is 0.400 and changes by at most 0.000032 when halving the step to 0.25 yr. This tests a single mass-varying Sun with sampled phases, eccentricities and inclinations. The direct planetary run separately finds all eight planets bound at saved burn epochs. [Direct planetary output](out/nbody.json)

**Additional all-planet screen.** Each cell gives the peak projected eccentricity-vector difference and the verdict under the joint 0.01 vector and 1° tilt limits. Neptune leads every vector peak, and all tilt peaks are below 0.27°. Step + coast switches off at 1 Myr. Brake reverses at 0.5 Myr and switches off at 1 Myr. Both coast histories track through 4 Myr. Earth scalar Δe passes in every row.

| Pole | Frequencies | Step + coast | Brake | Brake + coast |
| --- | --- | ---: | ---: | ---: |
| +90° primary | Nominal | .00815 PASS | .01048 FAIL | .01052 FAIL |
| +90° primary | Alternate | .00778 PASS | .01044 FAIL | .01056 FAIL |
| −90° | Nominal | .00767 PASS | .01014 FAIL | .01018 FAIL |
| −90° | Alternate | .00735 PASS | .01028 FAIL | .01042 FAIL |

**Oort proxy.** Log-acceleration interpolation gives about 76% operationally unbound and 4.6 × 10³ times the depleted tide-only direct passages inside 1 AU. At 2.3 × 10⁻¹¹ and 1.18 × 10⁻¹⁰ m/s² the forward stripping fractions are 61% and 97%. The 1 AU passage nodes are 6.9 × 10³ (backward, approximate 95% sampling interval 6.4–7.4 × 10³) and 1.3 × 10³ (forward, 0.71–1.8 × 10³). The experiment uses 2 kyr steps and 0.5 Myr passage bins over 3 Myr thrust and 2 Myr coast. Passage intervals measure sampling variation at the nodes. Interpolation error, reservoir and tide sensitivity, and the 1 Myr mission passage rate remain unquantified. The 2.0 × 10⁻¹⁴ m/s² reference is the largest tested passing point in the weak-field twofold check, not a ceiling. [Numerical output](out/planets8.json)

**Verdict.** CONFIRMS the sampled primary Earth scalar pass and test-particle retention. BREAKS the equal-leg brake on the additional screen in both first-order models. WEAKENS quantitative Oort extrapolation. Full belt retention remains open because the particle grid omits planetary perturbations, tides, encounters, and broader initial conditions.
