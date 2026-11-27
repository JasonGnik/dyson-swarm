# Draft outline: "The outer Solar System sets the speed limit for stellar engines"

Target: RNAAS (short) or MNRAS Letters; alternative JBIS/Acta Astronautica. About 4 pages, 3 figures.

**Abstract (draft).** Stellar engines (Shkadov, Caplan) are usually judged by the acceleration they impart, with planets assumed to follow. We combine the orbit-averaged accelerated-Kepler (Stark) solution with eight-planet Laplace–Lagrange secular theory and show that Neptune, and in some windows Uranus, sets the binding constraint. For 1 Myr accelerate–brake burns, keeping every planet within |Δe| < 0.01 limits the Sun to about 2.3×10⁻¹² m/s² toward α Cen and about 4.5×10⁻¹¹ m/s² along the ecliptic pole. That is 10× below the slowest momentum-corrected Caplan engine for an α Cen trip, which an Earth-only screen passes. Planetary precession breaks the zero-net-impulse echo at first order. A constrained steering schedule cuts the 4.37 ly transit from 11.2 to 6.5 Myr, though the margin is thin to the uncertainty in g8. In a matched-control Oort cloud experiment, the same engine strips about 61% of the cloud within 5 Myr and produces a first-passage shower, with delivery peaking near 10⁻¹¹ m/s².

1. **Introduction.** Stellar-engine literature (Shkadov 1987; Badescu & Cathcart 2006; Caplan 2019; Svoronos 2020; Vidal 2024) and the "planets follow" assumption. Prior Stark-secular work (Namouni 2005; Namouni & Zhou 2006; Namouni & Guzzo 2007).
2. **Secular model.** j±e rotation, k = 3/(2v). Coupling to the LL matrices for e- and i-vectors. Adiabatic versus impulsive regimes; Neptune crossover near 3.5–3.9×10⁻¹⁰ m/s².
3. **Safe-thrust map.** Fig. 1: maximum acceleration versus direction × duration, colored by limiting planet. Table: project and literature tiers for polar and α Cen trips.
4. **Echo breaking and steering.** Fig. 2: e(t) for fixed-direction versus optimized schedule. Robustness to g8 and the La2004 frequency sets. Relation to multimode command shaping (Singer & Seering; Singh & Heppler).
5. **N-body validation.** REBOUND WHFast. 80 kyr near-threshold agreement (Neptune 0.007991 vs 0.008008). **To do:** multi-Myr runs at physical accelerations and several epochs.
6. **Oort cloud (short section or companion note).** Stripping radius, about 61% loss, shower yield, and the non-monotonic peak (cf. Stone et al. 2015). Fig. 3. State clearly that the control is unreplenished. **To do:** replenished cloud with stellar encounters.
7. **Implications.** Polar-first trajectories; comets bind before planets; a stripped-comet wake as a possible technosignature (UNVERIFIED); the kinematic-detectability ceiling (Gaia-invisible, EPRV about 10 cm/s/decade), with credit to Huang et al. 2026.
8. **Reproducibility.** Code and data from research/novel/.
