# Caplan first-order calculation review

Active maximum rows use Caplan Eq. 7 at unit lifting efficiency with all lifted mass escaping at $0.004c$. The H-return variant ejects only 25%. Displacements use constant acceleration in a straight line from zero relative velocity. AGREE means within 25% by ratio, MINOR means within a factor of 3, and DISAGREE means beyond that.

| Check | Paper or author note | Recomputed | Verdict and reason |
|---|---:|---:|---|
| Passive acceleration | ~4 × 10⁻¹³ m/s² | 4.28 × 10⁻¹³ m/s² | AGREE. Uses Caplan’s approximate $2L/(3cM)$. |
| Passive displacement, 225 Myr | ~325 pc | 350 pc | AGREE. The rounded paper acceleration gives 327 pc. |
| Passive displacement, 10 Myr | 0.6 pc | 0.691 pc | AGREE. The rounded paper acceleration gives 0.646 pc. |
| Statite areal density at normal incidence | 1.54 g/m², implied by Eq. 1 | 1.53 g/m² | AGREE. Radiation pressure balances gravity at $L/(2\pi cGM)$. |
| Maximum lift rate | ~10¹⁸ g/s | 2.01 × 10¹⁸ g/s | MINOR. Dividing $L$ by $GM/R$ resolves the order-of-magnitude estimate. |
| Eq. 7 coefficient | 3.0 × 10⁻⁷ m/s² | 3.03 × 10⁻⁷ m/s² | AGREE. The coefficient is $LcR/(GM\,M)$. The mass exponent is $3.5+0.8-2=2.3$. |
| Maximum active acceleration | ~10⁻⁹ m/s² | 1.21 × 10⁻⁹ m/s² | AGREE. Escaping mass flow times exhaust speed divided by solar mass. |
| Active displacement, 1 Myr | ~10 pc | 19.5 pc | MINOR. Even the rounded $10^{-9}$ m/s² gives 16.1 pc. |
| Active displacement, 1 Myr, author note | ~60 ly | 63.7 ly | AGREE. Same perfect-lift, all-exhaust assumptions. [Kurzgesagt sources](https://sites.google.com/view/sources-stellar-engines) |
| Active Δv, 5 Myr | ~200 km/s | 191 km/s | AGREE. Constant acceleration reaches 200 km/s in 5.24 Myr. |
| Maximum stellar mass loss | 10⁻⁸ M☉/yr | 3.18 × 10⁻⁸ M☉/yr | DISAGREE. The precise Eq. 7 lift rate puts it just outside factor 3 for full ejection. |
| Operating time at maximum | Order 100 Myr | 3.14 Myr to lose 0.1 M☉ | DISAGREE. Even a whole solar mass lasts only 31.4 Myr at the fixed initial rate. |
| Mass spent on redirection | 0.1 M☉ | 0.154 M☉ for Δv = 200 km/s | MINOR. Eq. 8 gives this mass cost. Ejecting 0.1 M☉ buys 126 km/s. Ten Myr at the initial maximum rate expels 0.318 M☉. |
| Lift power at 10¹⁵ g/s | ~10²³ W (~10⁻³ L☉) | 1.91 × 10²³ W (4.98 × 10⁻⁴ L☉) | MINOR. Uses the surface-to-infinity binding energy. |
| H-return power at the quoted speed | ~10⁻⁶ L☉ | 8.80 × 10⁻⁷ L☉ | AGREE. Kinetic power at $10^{-4}c$ matches the estimate. |
| H-return speed for thrust balance | ~10⁻⁴ c | 1.33 × 10⁻³ c | DISAGREE. At the quoted speed the return jet supplies only 7.5% of primary thrust. |
| Rocket Δv, eject 25% | 340 km/s | 345 km/s | AGREE. $v\ln(1/0.75)$. |
| Rocket Δv, eject half | 900 km/s | 831 km/s | AGREE. $v\ln(2)$. |

**H return.** At 10¹⁵ g/s lifted, the outward 25% at $0.004c$ produces $3.00 \times 10^{17}$ N. The sunward 75% at $10^{-4}c$ produces $2.25 \times 10^{16}$ N. Matching the primary alone takes 400 km/s and $5.99 \times 10^{22}$ W, or $1.57 \times 10^{-4}L_\odot$, roughly 178 times the kinetic power at the quoted speed. Static hover also depends on engine gravity and incoming feed momentum. At the gross maximum lift rate, the H-return case needs 1.31 L☉ for lifting plus return, so one solar luminosity cannot fund both at that rate.

**Independent checks.** The inputs give $L=3.828 \times 10^{26}$ W, $GM=1.32712440018 \times 10^{20}$ m³/s², $R=6.957 \times 10^8$ m and $M=1.98841 \times 10^{30}$ kg from $GM/G$. Lift energy is $1.908 \times 10^{11}$ J/kg to infinity and $1.885 \times 10^{11}$ J/kg to 0.4 AU. Phase 2 collector data give 3.26% aged aperture-to-bus efficiency. [IAU nominal constants](https://www.iau.org/static/resolutions/IAU2015_English.pdf)

Caplan’s $1/6$ term is a geometric approximation. Integrating the axial momentum of the unobstructed isotropic hemisphere gives $1/4$, so the idealized parabolic model gives $3L/(4cM)=4.82 \times 10^{-13}$ m/s². The script retains Caplan’s coefficient for comparison. Badescu and Cathcart Eq. 34 gives (3.21 × 10^{-13}) m/s² at a 90° rim angle using the configured luminosity. Shkadov’s expression as quoted there gives (1.61 × 10^{-13}) m/s² at the same angle. Their separately quoted (6.5 × 10^{-13}) m/s² cannot be reproduced from that expression with this luminosity at any angle. [Caplan §§2–3](../papers/caplan2019.txt) · [Badescu and Cathcart Eq. 34](../papers/bc.txt)

**Fixes.** Made lift power consistent with the maximum-rate energy convention, derived solar mass and the Eq. 7 coefficient from the inputs, used JSON null for unavailable H-return values, and corrected mass-budget checks to count escaping exhaust. The report now shows gross lifted mass and net stellar loss.
