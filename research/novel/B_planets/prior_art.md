# Prior-art search log

Project session date 2026-11-26. Queries below are verbatim. The results column records relevant returns and material false positives. Search coverage was targeted and the absence of a hit does not establish priority.

| Index | Exact query | What came back |
|---|---|---|
| Web | Namouni 2005 origin eccentricities extrasolar planets acceleration arxiv averaged eccentricity angular momentum uniform force Namouni Guzzo accelerated Kepler | Namouni 2005, Namouni & Guzzo 2007 and related eccentricity papers. |
| Web | Biscani Izzo Stark problem Lantoine Russell Pastor 2021 accelerated Kepler arxiv eccentricity vectors | Exact Stark solution and dust applications, with further bibliographic checks below. |
| Web | solar system stellar engine Caplan planetary orbits secular precession uniform acceleration eccentricity accelerating sun Laplace Lagrange | Caplan engine design and related orbital dynamics. No eight-planet thrust envelope returned. |
| Web | JPL approximate positions planets J2000 table orbital elements planetary GM JPL DE440 IAU au | JPL SSD ephemeris and physical-parameter pages. Exact tables fetched below. |
| Web | Namouni Zhou mutual gravitational perturbations two planet jet acceleration eccentricity 2006 secular resonance DOI | Journal paper PDF and conference precursor. The journal paper is direct prior art for combined eccentricity and inclination forcing. |
| Web | Namouni 2005 origin eccentricities extrasolar planets arxiv acceleration integrated velocity eccentricity | arXiv:astro-ph/0503593. Eq. 8 and Fig. 3 directly anticipate impulse equivalence. |
| Web | stellar engine eccentricity echo accelerate brake noncommuting Stark safe thrust map planetary Namouni velocity impulse | Namouni and related Stark applications. No reversal transfer function or stellar-engine map surfaced. |
| Web | Biscani Izzo Stark problem Lantoine Russell analytical Stark Pastor 2021 acceleration Kepler problem | Exact solutions and applications to dust. No matching 2021 Pástor reference confirmed. |
| Web | Alpha Centauri AB ICRS coordinates RA 14 39 36 declination Kervella alpha centauri 4.37 arxiv | Akeson et al. ALMA astrometry and SIMBAD entries. Used primary ALMA barycenter Table 9. |
| Web | Biscani Izzo Stark problem solution Weierstrass Lantoine Russell complete closed form solutions Stark problem | arXiv:1306.6442, exact Weierstrass solution. |
| Web | Stark secular Milankovitch vectors j e angular momentum eccentricity constant force vector equations secular acceleration | Vectorial secular equations for hierarchical triples and solar radiation pressure. |
| Web | Laskar 2004 long term numerical solution insolation earth Table 3 g3 17.368 La2004 arxiv | IMCCE La2004 archive and references to the 17.368 arcsec/yr value. Verified against the paper. |
| Web | "Complete Closed-Form Solutions" Stark Lantoine Russell DOI | Lantoine & Russell article PDF and DOI confirmation. |
| Web | Pastor 2021 secular Stark problem accelerated Kepler interstellar gas flow acceleration orbit Pastór constant force | Pástor 2011-era dust papers and Pástor 2012 variable drag. Pástor 2021 citation **UNVERIFIED**. |
| Web | "stellar engine" "eccentricity" Caplan planetary precession migration eccentricity control planets | Engine material and unrelated orbital papers. No eight-planet constrained schedule surfaced. |
| Web | noncommuting Stark eccentricity velocity impulse reversal precession orbital control commutator planet stellar jet Magnus | Related Stark material and unrelated uses of reversal/Magnus terminology. No planetary rectangular impulse-loop analysis surfaced. |
| Crossref | Lantoine Russell complete closed-form solutions Stark problem | Exact title and DOI 10.1007/s10569-010-9331-1, plus two unrelated optimization papers. Used `query.bibliographic` with `rows=3`. |
| Web | IAU 2012 Resolution B2 astronomical unit 149597870700 IAU 2006 obliquity 84381.406 SOFA | Resolution B2 and USNO Astronomical Almanac constants. JPL lists the correct AU with a different resolution label. |
| Web | Laskar Robutel Joutel 2004 long term numerical solution insolation Earth 10.1051 20041335 | Original La2004 article PDF. |
| Web | Magnus expansion Blanes Casas Oteo Ros arxiv 0810.5488 second order commutator | arXiv:0810.5488, canonical ordered commutator expansion. |
| Web | REBOUND WHFast Rein Tamayo 2015 arxiv 1506.01084 | WHFast reference search. Confirmed against arXiv and journal in subsequent search. |
| Web | Belyaev Rafikov 2010 Oort cloud constant force Stark orbit eccentricity secular orbit average arxiv | Belyaev & Rafikov 2010, arXiv:1009.1879. Secular Stark motion of outer Solar System dust. |
| Web | solar system planetary secular modes control stellar engine Caplan safe thrust orbital optimization braking Alpha Centauri planetary eccentricity | Engine and orbit material. No map/schedule for this eight-planet problem surfaced. |
| Web | Rein Tamayo 2015 WHFast 1506.01084 Wisdom Holman symplectic integrator | arXiv and MNRAS original WHFast implementation and documentation. |
| Web | solar system planetary orbits external constant acceleration Galactic Stark Iorio secular eccentricity Nordtvedt gravitational Stark planetary | Stark/outer-Solar-System related material. No stronger prior-art match for the proposed map surfaced in reviewed results. |

## Primary sources inspected

- [Namouni 2005, arXiv abstract](https://arxiv.org/abs/astro-ph/0503593), [preprint PDF](https://arxiv.org/pdf/astro-ph/0503593). §3, Eqs. 4 and 7–9, Fig. 3 and appendix. §4 also studies rotating thrust and resonance.
- [Namouni & Guzzo 2007, arXiv abstract](https://arxiv.org/abs/0705.3219), [preprint PDF](https://arxiv.org/pdf/0705.3219). §5.2, Eqs. 21–27 give the averaged dipole, peak and eccentricity frequency. Related DOI 10.1007/s10569-007-9087-4.
- [Namouni & Zhou 2006, original article PDF](https://d-nb.info/1238673295/34), [DOI](https://doi.org/10.1007/s10569-006-9011-3). §2, Eqs. 3–8 couple LL inclinations and eccentricities in a two-planet system. §3 uses Jupiter and Saturn orbital scales. Includes numerical checks.
- [Biscani & Izzo, arXiv abstract](https://arxiv.org/abs/1306.6442), [Lantoine & Russell 2011, article](https://doi.org/10.1007/s10569-010-9331-1). Both establish closed-form unaveraged constant-force dynamics. These are distinct from time-variable orbit-averaged dynamics.
- [Wijnen et al. 2017, article](https://doi.org/10.1051/0004-6361/201730793). Reuses the time-dependent fixed-axis scalar Stark equation in the ram-pressure context.
- [Belyaev & Rafikov 2010, abstract](https://arxiv.org/abs/1009.1879) and [Pástor, Klačka & Kómar, abstract](https://arxiv.org/abs/1012.1246). Outer Solar System dust applications. A putative standalone Pástor 2021 source remains **UNVERIFIED**.
- [Caplan 2019, DOI](https://doi.org/10.1016/j.actaastro.2019.08.027), manuscript supplied at `../../papers/caplan2019.txt`, §3.2 Eq. 7. The project’s earlier `../../speedup/SPEEDUP.md` §5 is direct local prior art for the Earth Stark check, qualitative braking reversal, polar geometry and illustrative one-mode precession.
- [JPL Approximate Positions](https://ssd.jpl.nasa.gov/planets/approx_pos.html), Table 1 constant rows, and [JPL Astrodynamic Parameters](https://ssd.jpl.nasa.gov/astro_par.html), the heliocentric gravitational constant and DE440 Planetary Masses tables. The guessed URLs ending in `planets/approx.html` and `planets/astro_par.html` did not supply the required tables. Used the canonical pages.
- [Akeson et al. 2021, PDF](https://arxiv.org/pdf/2104.10086), Table 9 for barycenter position at J2019.5. [IAU 2012 B2](https://syrte.obspm.fr/iau/IAU_resolutions/Res_IAU2012_B2.pdf) and [USNO Astronomical Almanac K6](https://aa.usno.navy.mil/downloads/publications/Constants_2021.pdf) for units/obliquity.
- [Laskar et al. 2004, original article PDF](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2), Eqs. 16–17 and Table 3. [Rein & Tamayo 2015, arXiv](https://arxiv.org/abs/1506.01084), §§2–3 for WHFast. [Blanes et al. 2009, arXiv](https://arxiv.org/abs/0810.5488), §2 for the commutator term.

The searched literature strongly supports **KNOWN** for the impulse invariant, **PARTLY KNOWN** for the reversal and coupled secular theory, and **LIKELY NEW** for the particular eight-planet map and constrained benchmark. The latter are scoped numerical results. No claim of exhaustive priority is made.
