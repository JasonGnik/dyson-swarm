## VERDICT

**Holds with fixes.** The cold-feed ceiling, the mass-flux inequality, and the headline numerical results survive independent recomputation. The strongest contribution is the use of the inequality to exclude a specific engine class. Its observational validity depends on bounding both the power available before interception and the total escaping flow, including any unseen component.

## BLOCKING issues

None for the conditional theorem. For an exclusion of a real target, an emergent luminosity measurement and a line nondetection alone are insufficient. The test needs a defensible upper bound on available power and an outflow limit that covers the proposed exhaust.

## MAJOR

1. **Make the observational inputs explicit.** The \(L\) in \(P=\epsilon L\) is the luminosity available before the engine diverts it. At the ideal full-capture solar optimum, \(3.828\times10^{26}\) W goes into lift and terminal kinetic energy, leaving zero power in the original escaping starlight in the model. Substituting that emergent luminosity would falsely exclude the benchmark. Likewise, an upper limit on one tracer only excludes a jet if it bounds the total escaping mass across the allowed geometry, ionization, and composition. A useful worked example would carry both upper limits through the inequality. The distinction between base and emergent luminosity also appears in photon-tiring simulations. [Van Marle, Owocki & Shaviv](https://arxiv.org/abs/0812.0242)

2. **Separate the Gaia calculation from catalog reach.** I recover \(1{,}093.55\ \mu\mathrm{as\,yr^{-2}}\) and the 81.7 pc intercept. Lindegren’s \(20\)–\(30\ \mu\mathrm{as\,yr^{-1}}\) is a median proper-motion precision for \(G=9\)–14. Taking the other end of that range alone moves the intercept to 54.5 pc. Halbwachs applies significance, fit-quality, and parallax cuts. Huang’s near-unity searchable fraction at \(2.60\times10^{-4}\ \mathrm{m\,s^{-2}}\) is an uncertainty-model proxy for a selected sample. Its value is already only 7% at \(1.08\times10^{-5}\ \mathrm{m\,s^{-2}}\), close to the MIST peak. Label the plotted intercepts as sensitivity scales throughout. [Lindegren et al.](https://arxiv.org/abs/2012.03380) · [Halbwachs et al.](https://arxiv.org/pdf/2206.05726) · [Huang et al., §§III.6 and IV.3](https://arxiv.org/html/2608.16060v1)

3. **Narrow the priority claim.** Owocki & Gayley already print \(\dot M(v_{\rm esc}^2+v_\infty^2)/2<L_*\). Substituting a perfectly aligned momentum flux \(F=\dot M v_\infty\) immediately gives the fixed-flow recoil inequality and its quadratic roots. Namouni also used observed jet mass loss and speed to estimate stellar recoil in 2007. The strongest surviving candidate is the specific use of a **lower acceleration bound, an upper mass-flux bound, and an upper available-power bound** to veto cold-feed engines. Huang discusses plasma exhaust and the photon-equivalent power \(Ma_\perp c\), with no cold-feed inversion in §§II.4 or V.2. [Owocki & Gayley](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B8F373C1313567D2F5359FCE557811B2/S0074180900201794a.pdf/the-dynamics-of-wolf-rayet-winds.pdf) · [Namouni, Eq. 1](https://arxiv.org/pdf/astro-ph/0701225) · [Huang et al.](https://arxiv.org/html/2608.16060v1)

## MINOR

- The shared-budget photon example is correctly labeled conservative. At the half-ceiling lower root, \(u=3.732w\approx2{,}305\) km/s. The marginal recoil from matter there is \(1/u\), about 130 times the photon return per watt. The **tight** shared-budget minimum is therefore the matter-only \(1.34423\times10^{14}\) kg/s, compared with \(1.33233\times10^{14}\) kg/s for the stated conservative shortcut.
- Caplan’s full text confirms §3.2, footnote 9 and Eq. 7. The \(0.004c\) in §3.1 is an oxygen **thermal speed**, and using it as the directed speed of the entire gross lifted flow reproduces the printed headline. Describe the 3.88× comparison as a comparison to Eq. 7. [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027)
- The \(0.98\,M_\odot\) track leads the \(0.96\,M_\odot\) track by only 340 pc over 10 Gyr, or 0.037%. The saved upper bound for \(0.96\,M_\odot\) is 924,332 pc, above the feasible 920,027 pc at \(0.98\,M_\odot\). “Best sampled feasible displacement” is supported. The actual maximizing mass is unresolved by these bounds.

## Independent recomputation

For a steady isolated control volume, momentum conservation gives retained-system recoil opposite the outgoing momentum. For a flow of mass rate \(q\) and net matter thrust \(F_m\), Cauchy–Schwarz gives \(F_m^2\le q\int u^2\,dq\). Adding the lift work gives \(P_m\ge b_*q+F_m^2/(2q)\). Both terms are watts. Minimizing over \(q\) gives \(q=F_m/\sqrt{2b_*}\) and \(P_m\ge F_m\sqrt{2b_*}\). Equality requires aligned exhaust, equal lift and kinetic power, and terminal speed \(w=\sqrt{2b_*}\). Energy conservation at the nozzle gives launch speed \(\sqrt2\,w\). For Hipparcos–Gaia, the chord averages the two endpoint velocities under constant acceleration, giving the factor \(1/2\).

I used fresh Python with the specified interpreter, reading the cached MIST archive directly and matching its recorded SHA-256. For the lifetime runs I solved the marginal thrust condition in exhaust speed and bisected the mass-budget multiplier. The sandbox rejected temporary-file creation, so I ran the code from standard input in `/tmp`. No files were modified.

| Claim | Reported | Independent value |
|---|---:|---:|
| Nominal Sun, full capture | \(3.117\times10^{-10}\) m/s² | \(3.1167804\times10^{-10}\) m/s² |
| Cold optimum flow, terminal speed, gain over photons | \(1.003\times10^{15}\) kg/s, 618 km/s, 485× | \(1.0033496\times10^{15}\) kg/s, 617.675 km/s, 485.357× |
| Half-ceiling minimum, matter / conservative photons | \(1.34/1.33\times10^{14}\) kg/s | \(1.34423/1.33233\times10^{14}\) kg/s |
| H+He to O, 100% / 25% usable energy | 33,397 / 16,699 km/s | 33,397.475 / 16,698.737 km/s |
| H+He to O, same lift throughput | \(3.37/1.69\times10^{-8}\) m/s² | \(3.37047/1.68523\times10^{-8}\) m/s² |
| Cold / 25%-fusion, 1% burn and 1 Gyr total | 6.21 / 168 km/s, 6.35 / 172 kpc | 6.20784 / 167.828 km/s, 6.34683 / 171.613 kpc |
| MIST track count; ZAMS and main-sequence peaks | 196, 189 complete; \(1.92\times10^{-6}\), \(1.34\times10^{-5}\) m/s² | 196, 189 complete; \(1.91592\times10^{-6}\) at \(300\,M_\odot\), \(1.34243\times10^{-5}\) at \(55\,M_\odot\), 12,078.86 K |
| Best full-life distance, matter / mixed | \(3.01\times10^8/2.13\times10^9\) pc | \(3.00633\times10^8/2.13493\times10^9\) pc, both at \(0.1\,M_\odot\) |
| Best 10 Gyr or TAMS distance, matter / mixed | \(9.20\times10^5/1.95\times10^6\) pc | 920,027 / 1,954,511 pc at \(0.98/1.0\,M_\odot\) |
| Remaining solar analogue, matter / mixed | 90.4 / 255 km/s, 489 / 885 kpc | 90.426 / 254.909 km/s, 489.474 / 885.072 kpc |
| Cold Sun, Gaia / HG intercept and decade RV drift | 0.00190 / 0.187 pc, 9.84 cm/s | 0.0018974 / 0.186857 pc, 9.83581 cm/s |

## Novelty verdict per claim

| Claim | Verdict |
|---|---|
| Cold escape-plus-kinetic budget and escape-speed optimum | **PARTLY KNOWN** publicly, **KNOWN** within the project. The published wind budget already implies the optimum for aligned flow. [Owocki & Gayley](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B8F373C1313567D2F5359FCE557811B2/S0074180900201794a.pdf/the-dynamics-of-wolf-rayet-winds.pdf) · [SPEEDUP §4](/workspace/dyson-swarm/research/speedup/SPEEDUP.md) |
| Acceleration–mass-flux–power veto | **LIKELY NEW** as a specific observational exclusion. The algebra follows from published wind energetics. [Owocki et al.](https://arxiv.org/pdf/astro-ph/0409573) · [Huang et al.](https://arxiv.org/html/2608.16060v1) |
| Momentum closure between stellar recoil and ejecta | **KNOWN** as recoil accounting, including estimates from observed asymmetric jets. [Namouni](https://arxiv.org/pdf/astro-ph/0701225) |
| Fusion and lifetime constraints | **PARTLY KNOWN**. Fusion recoil and feed budgets precede this work. The specific solar mixture examples and prescribed-track optimization are numerical extensions. [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027) |
| MIST extrema, equal-capture normalization, and cold-envelope sensitivity overlays | **LIKELY NEW** as numerical comparisons. Gaia stellar-engine acceleration searches are **KNOWN**. [MIST](https://arxiv.org/abs/1604.08592) · [Huang et al.](https://arxiv.org/html/2608.16060v1) |

**Prior-art queries logged**

- `stellar engine maximum thrust equal escape velocity optimal exhaust luminosity Caplan photon tiring`
- `stellar engine acceleration mass loss luminosity constraint exhaust momentum Gaia Huang technosignature`
- `stellar wind asymmetric recoil acceleration mass loss thrust energy luminosity observational constraint star jet rocket`
- `stellar wind "maximum momentum" "photon tiring" escape speed mass loss momentum luminosity stellar wind`
- `Namouni on the flaring of jet sustaining accretion disks asymmetric jet acceleration arxiv`
- `"stellar engine" "mass loss" acceleration exhaust observational signature Fogg Vidal Lingam Loeb`