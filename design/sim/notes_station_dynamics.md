# S3 · Power-limited dry-station hover

**Model.** Three-dimensional relative dynamics at 0.4 AU use the design’s 10¹⁴ kg dry station in both R and R0. The controller includes gravity compensation, force saturation and integral back-calculation. At fixed hydrogen flow `ṁ`, the relativistic thrust cap is `sqrt(2ṁP + P²/c²)`. R debits primary kinetic power before capping the return. R0 uses its dedicated solar return budget. The available nominal thrust equals the required hover thrust in both cases. [Design ledger](../calcs/out/02_engine.json)

**Validation.** Tests cover analytic photospheric free fall, the radial instability rate, barycentric momentum conservation, dry hover equilibrium, disk-limited aiming, the power–momentum relation, and momentum stored in a prefilled beam during shutdown. The dry e-fold is 10.399 days, 1.000002× design. The balanced return thrust and settled solar acceleration each reproduce the design to six decimal places.

## Review fixes

| Dry-station disturbance | R | R0 |
| --- | --- | --- |
| Return absent for 1 h, primary on | Impact at 363 s before restart | Impact at 771 s before restart |
| Return absent for 10 s, primary on | Restart, impact at 1.83 h | Restart, impact at 8.25 h |
| Primary momentum +1% | Hover exceeds cap, impact at 30 min | Hover exceeds cap, impact at 2.14 h |
| Lateral offset of approximately 60,000 km, with and without disk limit | Recovered in 11.55 days | Recovered in 11.55 days |
| Fixed return pointing bias of 1 mrad | Unsettled and beam misses within 30 days | Unsettled and beam misses within 30 days |

Recovery means staying within 100 km and 1 m/s at subsequent samples. Lateral recovery takes 11.1× the nominal 1.04-day controller time. The outage diagnostics track momentum in flight and apply nominal deposition delays of 10.5 h for R and 41.1 h for R0 to the Sun’s acceleration. Station trajectories neglect the resulting small solar backreaction. The model uses fixed rather than speed-dependent transit times, complete capture, and ray intercepts as a geometry diagnostic.

**Operating-point checks.** Attached R requires at least 7.9 × 10²⁶ W at zero primary momentum, 2.82× the 2.8 × 10²⁶ W available. With the design’s fixed cooling and fusion assumptions, radiator weight alone is 1.68× the maximum return force at any throughput. The S1/S5 thermal feed estimate of 6.6 × 10⁵ kg/s is 0.42× the dry zero-primary requirement of 1.6 × 10⁶ kg/s, even with complete collection.

**Verdict.** CONFIRMS ideal dry force balance and the attached-R exclusion. WEAKENS dry control robustness under the published power budget. The S1/S5 feed case BREAKS dry hover under its thermal and fusion assumptions. [Control plot](out/station_control.png) · [Numerical output](out/station_dynamics.json)
