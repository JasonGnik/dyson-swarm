# S5 · Case R hotspot lift

**Review fixes.** Applied S1’s radiance ceiling to full-power caps, swept deposition through 100%, inverted the closure for 50% lift, and scoped the radial grey result to a cold electron-scattering benchmark.

**Model.** Uniform full-power caps cover projected radii of 0.479–1.0 R☉ and satisfy the necessary passive radiance limit. A radial isothermal Parker flow at prescribed quiet-Sun base electron densities of $10^{14}$–$2\times10^{14}$ m⁻³ balances deposited heat against a normalized $T^{7/2}$ loss and binding work. Efficiency divides binding work above the background wind by incremental delivered optical power. The quiet-Sun deposition fraction $10^{-5}$–$10^{-4}$ is an assumption. The earlier $3.54\times10^{-8}$–$8.34\times10^{-6}$ range was a sensitivity under that prescription and included optically excluded pairs.

| Input or pathway | Lift efficiency | Sim / 0.50 |
|---|---:|---:|
| Quiet-Sun deposition, radiance-limited full-power caps | 3.12e−8–5.90e−6 | 6.25e−8–1.18e−5 |
| Quiet-Sun deposition, S1 $0.10R_\odot$ spot | 3.01e−8–1.18e−6 | 6.03e−8–2.36e−6 |
| Full deposition, quiet-Sun base densities | 1.48e−4–2.41e−3 | 2.96e−4–4.83e−3 |
| Cold radial electron scattering | 0 | 0 |

At quiet-Sun densities, the full-power efficiency spans 3.38e−5–8.34e−5 at 0.1% deposition, 1.47e−4–7.25e−4 at 1%, and 1.48e−4–2.41e−3 at the sampled fractions from 10% through 100%. The sonic-base cap limits the mass supply. At the radiance ceiling, reaching 0.50 requires more than 50% deposition to cover losses. The inversions for 51%, 60%, 75% and 100% each require $n_e\approx3.38\times10^{17}$ m⁻³, about 1,690× the larger prescribed quiet-Sun density. These imposed conditions are an extrapolation of the closure. The S1 spot supplies 2.19e−10–8.57e−9 of the design’s gross mass flow under the quiet-Sun prescription, before collection.

**Verdict.** **BREAKS** 0.50 within the adopted prescription. No modeled pathway with the prescribed quiet-Sun base densities supports that efficiency. **WEAKENS** a broader exclusion, which remains unresolved pending radiation-MHD. The cold radial benchmark **CONFIRMS** failure to launch by electron scattering even with intrinsic and added flux counted outward, giving $\Gamma_e\le5.86\times10^{-5}$. The half-tiring benchmark uses total outward flux and is outside the passive optical range.

**Validation and limits.** Tests cover the Parker critical point, energy-limited lift, the unheated photosphere, electron Eddington and half-tiring limits, optical eligibility, and the incremental efficiency and density inversion. The closure leaves signed spectral transfer, finite-patch expansion, heating along the flow, enthalpy, terminal energy, magnetic geometry and collection unresolved. [Results](out/hotspot_lift.json) · [Plot](out/hotspot_lift.png)
