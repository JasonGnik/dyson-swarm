# Stellar-engine acceleration calculations

Nominal-Sun photon bound 6.42163e-13 m/s²; surface escape speed 617.675 km/s. See ../sources.md for source access and ../SURVEY.md for the design review.

| Architecture | Source location | Stated | Calculated (m/s²) and status | Interpretation |
|---|---|---|---|---|
| Shkadov spherical screen (30° example) | Shkadov 1987 Eq. 2 and Fig. 3 setup | 6.5e-13 quoted by Bădescu–Cathcart chapter §3.4.1; match to this angle unverified | 4.01352e-14 (recomputed) | IAU solar values. Original uses a spherical screen with specular reflection. |
| Shkadov spherical screen (hemisphere comparison) | Shkadov Eq. 2; Bădescu–Cathcart JBIS §5.1 | Hemisphere used in the authors’ comparison | 1.60541e-13 (recomputed) |  |
| Shkadov parabolic suggestion (30°) | Shkadov 1987 text following Eq. 2 | Paper states twice the spherical thrust | 8.02704e-14 (recomputed) | Literal scaling of the paper’s claim for its 30° example. |
| Bădescu–Cathcart A (hemisphere) | JBIS 2000 Eq. 34; 2006 chapter Eq. 41 | Chapter quotes 1.3e-12 | 3.20551e-13 (recomputed) | IAU luminosity and chapter Sun + planet masses. |
| Bădescu–Cathcart C (hemisphere) | JBIS 2000 Eq. 40; 2006 chapter Eq. 42 | Chapter finds virtually same thrust as A | 3.20549e-13 (recomputed) | Chapter's quoted temperature ratio and unit inner emissivity. |
| Bădescu B and 2026 heat/PV update | 2006 chapter §2; Bădescu 2026 §§2–3 | Power generation | 0 (derived from symmetry) | Zero directed thrust by spherical symmetry. |
| Bădescu–Cathcart Acta Galactic A/C | Acta Astronautica 58:119–129 (2006), abstract | Acceleration inputs UNVERIFIED for journal version | as stated, not recomputed | See same authors’ independently recomputed chapter equations. |
| Caplan parabolic | Caplan §2 Eq. 1 | ~4e-13 | 4.28109e-13 (recomputed) | Ideal reflectivity, published coefficient. |
| Svoronos–Caplan parabolic correction | 2021 Comments, abstract | Prefactor 3/4 times reflectivity | 4.81622e-13 (recomputed) | Ideal reflectivity. |
| McInnes ring-supported disc | McInnes 2026 §§6.2, 7.1 and Appendix A | Loose source bound L/(3Mc) | 2.14054e-13 (recomputed) | Plane-mirror integral gives (1−3^(-3/2))L/(3Mc) at the stability boundary. The disc intercepts (1−1/√3)/2 of sunlight. Planet illumination remains open. |
| Laser photon recoil / Shkadov hybrid | Huang Eq. 3 as momentum scale; survey variant | No verified design figure | 6.42163e-13 (derived ideal bound) | Per full Sun of perfectly directed light; shared photon budget. |
| Caplan natural He wind | Caplan §3.2 | Order 1e-16 | 6.0308e-17 (recomputed) |  |
| Caplan electromagnetic wind acceleration | Caplan §3.2 pp. 18–19 (manuscript) | ~7e-13 | 7.78467e-13 (recomputed) | Full luminosity into kinetic energy of the stated nascent wind throughput. |
| Caplan Eq. 7 all-exhaust | Caplan §3.2 Eq. 7 and n. 9 | Order 1e-9 | 1.2102e-09 (recomputed) | One Sun pays ideal lift only; separate fusion energy drives exhaust. |
| Caplan Fig. 3 with balanced H return (ideal) | Caplan Fig. 3 §§3.2–3.3; survey closure | Paper gives ~1e-4 c return | 2.30235e-10 (recomputed) | One Sun pays ideal lift and return kinetic power; gravity and intake neglected in jet balance. |
| Caplan Fig. 3 with simulated lift efficiency 3e-08 | Simulation §2; survey closure | Quiet-Sun brackets and extreme all-corona ceiling | 9.0765e-18 (recomputed) | Full luminosity available before lift losses, so gross upper screen. |
| Caplan Fig. 3 with simulated lift efficiency 6e-06 | Simulation §2; survey closure | Quiet-Sun brackets and extreme all-corona ceiling | 1.8153e-15 (recomputed) | Full luminosity available before lift losses, so gross upper screen. |
| Caplan Fig. 3 with simulated lift efficiency 0.0024 | Simulation §2; survey closure | Quiet-Sun brackets and extreme all-corona ceiling | 7.25573e-13 (recomputed) | Full luminosity available before lift losses, so gross upper screen. |
| Project Shkadov S / R / R0 | HANDOFF and design case outputs | 2.2475e-13 / 4.5173e-11 / 1.0002e-11 | as stated, not recomputed | Project benchmarks entered as given. |
| Star Tug (published range) | Svoronos 2020 abstract/preview; Vidal Table 1 | 7.2e-9–2.3e-6 (secondary, UNVERIFIED against full primary) | as stated, not recomputed | Missing case inputs; no verified mapping from preview to endpoints. |
| Star Tug orbital pulsing | Svoronos 2020 introduction preview | No checked mean thrust | as stated, not recomputed | Requires phase duty, radial impulse and orbit reset. |
| Svoronos introduction gravity check | Svoronos 2020 introduction preview | Nearly twice the pull for 1e-9 m/s² | 1.86395e-09 (recomputed static pull) | Illustrative static pull, not a powered Star Tug operating point. |
| Zwicky / Knill externally triggered stellar recoil | Bădescu–Cathcart chapter §2; Knill original essay | Primary working point UNVERIFIED | as stated, not recomputed | Zwicky historical concept and Knill fictional scenario. |
| Criswell and ring-current star lifting | Criswell 1985 bibliography; Bădescu–Cathcart §2 | Primary thrust inputs UNVERIFIED | as stated, not recomputed | Extraction alone leaves axial momentum unspecified. |
| Matloff and Lazarus Stars | Matloff §§2–3; Scoggins & Kipping §§2–3 | Stellar mass removal / lifetime | as stated, not recomputed | Axial momentum unspecified. |
| Fogg (Vidal’s reconstruction) | Vidal Table 1; Fogg primary UNVERIFIED | 6e-11 and 20 km/s in Vidal | 5.96819e-11 (recomputed) | Assumes solar escape speed as terminal directed speed, matching Vidal’s convention. |
| Vidal spider (continuous) | Vidal §3.1 Eqs. 1–2 and Table 1 | 3.4e-11 | 3.37333e-11 (recomputed) | Paper velocity convention; low-speed row needs finite terminal speed. Upper row uses paper’s mass convention. |
| Vidal spider (10% duty) | Vidal §3.1 Eqs. 1–2 and Table 1 | 3.3e-12 | 3.35048e-12 (recomputed) | Paper velocity convention; low-speed row needs finite terminal speed. Upper row uses paper’s mass convention. |
| Vidal spider (10% duty, relativistic exhaust) | Vidal §3.1 Eqs. 1–2 and Table 1 | 1e-9 | 9.99566e-10 (recomputed) | Paper velocity convention; low-speed row needs finite terminal speed. Upper row uses paper’s mass convention. |
| External stellar assist / solar exchange | Vidal §4; Hills 1984; Hansen–Zuckerman; Fogg attribution | Geometry-dependent impulse | as stated, not recomputed | No common encounter geometry or sustained acceleration. |
| Korycansky Earth–Jupiter via KBO | Korycansky et al. §2 and abstract | One Earth encounter per ~6000 yr for 1e22 g carrier | 0 (derived from conservation) | Isolated-system COM effect only. Individual bodies exchange orbital energy and momentum. |
| Korycansky Earth impulse equivalent | Korycansky 2004 §2, p. 117; 2001 §2 | Order 1e34 erg every 6000 years | 2.96906e-14 (recomputed) | Equivalent tangential acceleration for circular Earth, averaged across discrete flybys. |
| McInnes Earth sail | McInnes 2002 abstract | Earth-sail COM acceleration, value UNVERIFIED | as stated, not recomputed | Solar-system COM recoil and Earth orbit modification are different observables. |
| Lu–Love gravity tractor | Lu & Love 2005, preprint p. 2 | About 4.2e-3 m/s/yr scaled by (100 m/d)^2 | 5.93271e-11 (recomputed) | Asteroid acceleration only. Stellar application is the Star Tug. |
| Kuiper belt as expendable reaction mass | Pitjeva & Pitjev abstract; survey variant | No published whole-Sun acceleration located | 1.15811e-15 (derived scenario) | Illustrative 1 Myr spending the measured inventory at solar escape speed at infinity. |
| Dyson-powered cold surface propellant | Project A_speedlimit §1; survey use | 3.117e-10 times useful luminosity fraction | 3.11678e-10 (derived ideal bound) | Ideal one-luminosity lift plus neutral cold terminal kinetic energy budget. |
| Hooper star harvesting (solar example) | Hooper Eq. 2.3 | ~0.012c in 1 Gyr at perfect efficiency | 1.10458e-10 (recomputed kinematic equivalent) | Energy-only mean acceleration over paper interval, conditional on a momentum-export mechanism. |
| Lingam–Loeb mass-energy to thrust | Lingam & Loeb Eqs. 8–10 | Speed envelope, depends on mass extraction duration and conversion | as stated, not recomputed | No single physical acceleration; useful relation for pure photons is a = µ q c / M. |
| Huang Gaia search | Huang et al. Eqs. 2–3, §§IV–V | 2.60e-4 threshold, not a propulsion claim | as stated, not recomputed | No acceleration calculated for a physical design. |
| Zuckerman / Hansen migration | Zuckerman 1985, 2022; Hansen & Zuckerman 2021 | Population or flight opportunity | as stated, not recomputed | No moving-star acceleration model. |
