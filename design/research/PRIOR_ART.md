# Prior art and optimality check: v2 laser-driven solar outflow engine

Checked 28 November 2026. Sources: arXiv API searches ("stellar engine", "star-lifting", "Shkadov"), publisher pages, ADS, the Bădescu–Cathcart 2006 chapter and Caplan 2019 manuscript in `research/papers/`, Wikipedia (secondary, only for pointers), and the Isaac Arthur *Starlifting* transcript. Numbers marked **[calc]** come from `design/research/calcs/breakthroughs.py` (functions `clock`, `lifted_stock_trip`) or the arithmetic shown. A missing search hit does not prove nobody has published something. This is a desk check, not a patent search.

## Plain-language verdict

**Novelty.** The core of the engine is not new. Using the Sun's own gas as rocket exhaust by heating one pole goes back to **Criswell (1985)** for star lifting and **Fogg (1988/89)** for firing it from one pole to move the star. That is the Bădescu–Cathcart Class D "stellar rocket". **Matloff (2017)** already described a partial collector shell feeding lasers aimed at the photosphere to boost the solar wind. Wikipedia and Isaac Arthur list lasers among the heating options for "thermal-driven outflow". Planet moving by sunlight (McInnes 2002), by asteroid flybys (Korycansky et al. 2001) and by gravity tractor (Lu & Love 2005; Matloff 2017) are also published.

What we did **not** find anywhere:
1. A single design that moves the Sun and also actively carries all eight planets with checked orbit tolerances.
2. Treating the inward flux of comets from the Oort cloud as the limit on acceleration, and then raising that limit with comet-shepherd stations.
3. An exhaust speed picked to maximise thrust per watt, with the numbers shown.
4. All of this shipped as an open, live physics simulation.

Honest claim: **"a new integrated, quantified system built from published pieces"**, not "a new way to move a star".

**Optimality.** Assume sunlight is the only power source and no fusion. Then v2 is close to the best that physics allows **for the power it uses**:
- v2 uses 0.407 L of jet power (lift plus kinetic energy). The proven minimum time at that power and that mass budget (0.49% M☉) is **1.165 Myr**. Our constant-thrust profile gives **1.184 Myr** [calc]. The design reports 1.190 Myr. That puts v2 within **about 2%** of the optimum.
- With 100% of sunlight turned into jet power, the floor is **0.73 Myr** (at a 1% solar-mass budget). So the big remaining lever is **power** (more coverage and better conversion), not a cleverer engine.
- Going much faster requires fusion: burn the lifted hydrogen or helium, Caplan-style. The ideal floor for that is about **73,000 yr**. Planet and comet safety, and the heat it would dump, then set the limit, not physics.

**Big caveat we found.** Alpha Centauri moves at about **32 km/s** relative to us. v2 has only **4.4 km/s** of total Δv. The 1.19 Myr clock is a 4.37 ly displacement in our own rest frame (DESIGN.md says so), **not a rendezvous**. Over 1.19 Myr Alpha Centauri would drift roughly 120+ ly away (straight-line estimate). Actually *joining* Alpha Centauri needs ≳32 km/s of Δv. That means ≳8.5 Myr at v2 thrust (≳3.2 Myr even at the full-sunlight optimum) and about 3.5–5% of the Sun's mass [calc]. Also, Gliese 710 passes about 10⁴ AU from the Sun in about 1.3 Myr, inside our flight window, and will stir up comets by itself.

## 1. Prior art, piece by piece

| Piece of our design | Earliest/primary source found | Same as ours? |
|---|---|---|
| Moving the Sun at all (fusion pellets fired at the Sun) | Zwicky (1957), as summarised by Bădescu & Cathcart 2006 and Knill 2003 | Concept only |
| Mirror (photon) stellar engine, our v1 | Shkadov 1987, IAA-87-613 ([ADS](https://ui.adsabs.harvard.edu/abs/1987brig.iafcR...S/abstract)) | v1 is a Shkadov variant |
| Class A/B/C classification; C = collector + mirror | Bădescu & Cathcart 2000 JBIS 53:297 ([ADS](https://ui.adsabs.harvard.edu/abs/2000JBIS...53..297B/abstract)); 2006 chapter ([DOI](https://doi.org/10.1007/1-4020-4604-9_12)); 2006 Acta Astronautica ([DOI](https://doi.org/10.1016/j.actaastro.2005.09.005)) | Our swarm + engine is "class C-like" for power, Class D for thrust |
| Star lifting (heating the surface / magnetic pumping to pull gas off) | Criswell 1985, in *Interstellar Migration and the Human Experience*, pp. 50–87 (cited in the B&C chapter; full text not verified) | Precursor |
| **Lifting from one pole only to make a stellar rocket** (Class D) | Fogg, "Solar exchange as a means of ensuring the long term habitability of the Earth", *Spec. Sci. Technol.* 12:153–157 (1988/89) ([academia.edu](https://www.academia.edu/4201114/Solar_Exchange_as_a_Means_of_Ensuring_the_Long_Term_Habitability_of_the_Earth)). The attribution comes from the B&C 2006 chapter: "It was Fogg (1989) who adapted star lifting to moving stars by accelerating mass from just one stellar pole". We could not read Fogg's full text. | **Yes. This is the core idea of v2.** |
| **Collector shell feeding lasers into the photosphere to boost the wind** | Matloff 2017, JBIS 70:458–460 ([BIS](https://bis-space.com/shop/product/star-lifting-an-application-for-alien-megastructures/), [issue PDF](https://www.bis-space.com/membership/jbis/2017/JBIS-v70-no12-December-2017_fh83da.pdf)). Aimed at extending stellar life, not propulsion. | **Yes. This is v2's heating method.** |
| Laser, microwave or particle-beam heating + ring current + magnetic nozzles ("thermal-driven outflow", "huff-n-puff") | Popular syntheses: [Wikipedia: Star lifting](https://en.wikipedia.org/wiki/Star_lifting); Isaac Arthur, *Starlifting* ([transcript](https://raw.githubusercontent.com/CuteLifeBot/IsaacArthur/master/vids/Starlifting.md), [video](https://www.youtube.com/watch?v=pzuHxL5FD5U)), which mentions pumping matter out of the poles into magnetic nozzles | Yes, qualitatively |
| Heat surface → collect wind → fusion → two jets | Caplan 2019, Acta Astronautica 165:96 ([DOI](https://doi.org/10.1016/j.actaastro.2019.08.027)); correction by Svoronos & Caplan 2021 ([DOI](https://doi.org/10.1016/j.actaastro.2020.11.030)) | v2 drops the fusion stage |
| Engine ahead of the Sun that pulls it by gravity | Svoronos 2020, "Star Tug", Acta Astronautica 176:306 ([DOI](https://doi.org/10.1016/j.actaastro.2020.07.005)) | Not used |
| Speed ceilings for stellar engines | Lingam & Loeb 2020, ApJ 905:175 ([arXiv:2009.08874](https://arxiv.org/abs/2009.08874)) | Context |
| Mass loss extends the Sun's life; stellar models of lifting | Scoggins & Kipping 2023, MNRAS 523:3251 ([arXiv:2210.02338](https://arxiv.org/abs/2210.02338)) | Relevant to v2's 0.49% M☉ loss |
| Passive stability of levitated reflectors / Dyson bubbles | McInnes 2026, MNRAS ([arXiv:2603.00203](https://arxiv.org/abs/2603.00203)) | Relevant to v1 and the swarm |
| Binary-star engine with steering | Vidal 2024, JBIS 77:156 ([arXiv:2411.05038](https://arxiv.org/abs/2411.05038)) | Different system |
| Planet orbits moved by asteroid/KBO flybys | Korycansky, Laughlin & Adams 2001, Ap&SS 275:349 ([arXiv:astro-ph/0102126](https://arxiv.org/abs/astro-ph/0102126)) | Alternative to our light/gravity-tractor control |
| Planet orbits moved by solar radiation pressure | McInnes 2002, Ap&SS 282(4) ([Springer](https://link.springer.com/article/10.1023/A:1021178603836)) | **Close precursor of our light-trim planet control** |
| Gravity tractor | Lu & Love 2005, Nature 438:177 ([DOI](https://doi.org/10.1038/438177a)) | Used for the rocky planets |
| Sail used as a planet "gravity tractor" | Matloff 2017, JBIS 70:210 ([BIS](https://bis-space.com/shop/product/a-rationale-for-alien-megastructures/)) | Precursor |
| Gas-giant atmosphere used as propellant | Stock-fed jets are discussed generically (see BREAKTHROUGHS.md §1). No paper found that uses gas giants to keep themselves on station during a stellar-engine burn. | Possibly new detail |
| Comet flux limiting acceleration + shepherd stations | None found. Searched: arXiv "stellar engine", "star-lifting", "Shkadov"; web "stellar engine Oort cloud comets". The only nearby literature is natural perturbers, e.g. Gliese 710 ([A&A 2026](https://www.aanda.org/articles/aa/full_html/2026/06/aa59497-26/aa59497-26.html); [Bailer-Jones et al. 2018](https://www.aanda.org/10.1051/0004-6361/201833456)) | **Probably new** |
| Detecting stellar engines (technosignatures) | Forgan 2013 ([arXiv:1306.1672](https://arxiv.org/abs/1306.1672)); Huang et al. 2026, Gaia DR3 ([arXiv:2608.16060](https://arxiv.org/abs/2608.16060)) | Context |

**Verdict on novelty.**
- Not new:
  - Laser- or light-driven polar star lifting used as a rocket (Criswell, Fogg, Matloff).
  - Mirror engines (Shkadov).
  - Fusion upgrades (Caplan).
  - Tugs (Svoronos).
  - Moving planets with light or flybys (McInnes, Korycansky).
- Plausibly new (no match found):
  - (a) The full system: one engine pushes the Sun while all eight planets are actively kept in place with quantitative orbit and irradiance tolerances.
  - (b) Treating comet infall as the speed limit and buying a higher limit with shepherd stations plus a survey budget.
  - (c) Openly showing that the exhaust speed sits near the thrust-per-watt optimum.
  - (d) An open, reproducible, live N-body simulation of the whole thing.
- Recommended public wording: *"Builds on Shkadov, Criswell, Fogg, Matloff, Caplan and Svoronos; our contribution is the integrated, quantified, planet- and comet-safe system and an open simulation."* The Fogg and Matloff papers should be cited prominently in the README.

## 2. Is it the best possible? Limits and comparison

### Theoretical limits (first principles)

- **Photons only:** thrust ≤ L/c = 1.28 × 10¹⁸ N. That gives a 4.37 ly braked trip of **16.1 Myr** even with every photon aimed perfectly [calc].
- **Lifting solar gas with sunlight:**
  - Each kg costs GM/R = 1.91 × 10¹¹ J to escape, plus v∞²/2 of jet energy, and yields v∞ of momentum.
  - Thrust per watt = v∞ / (GM/R + v∞²/2). This peaks at v∞ = v_esc = **618 km/s**, giving **1.62 × 10⁻⁶ N/W**.
  - At 900 km/s it is **1.51 × 10⁻⁶ N/W**, 93% of the peak, and uses 31% less mass per newton-second than 618 km/s [calc].
  - That is **about 450–490× more thrust per watt than light** (1/c = 3.34 × 10⁻⁹ N/W), which is why mass exhaust beats mirrors.
- **Full sunlight, ideal conversion:** F_max = L/v_esc = **6.2 × 10²⁰ N**. The optimal time-varying burn gives **0.730 Myr** using about 1.16% M☉ (or 0.792 Myr when capped at v2's 0.49% M☉) [calc; BREAKTHROUGHS.md §1].
- **Adding hydrogen fusion of the lifted gas** (ideal, no neutrino losses, all energy into one jet): about **73,400 yr** while spending about 0.23% M☉ (BREAKTHROUGHS.md §1). This is the only known physics that beats the sunlight ceiling by more than about 1.6×.

### How close is v2?

| Case (all braked, 4.37 ly, comoving frame) | Jet power | Mass budget | Best possible | v2 |
|---|---:|---:|---:|---:|
| Same power and mass as v2 | 0.407 L | 0.49% M☉ | **1.165 Myr** | 1.184 (calc) / 1.190 (design) → **98% of optimum** |
| Same power, more mass allowed | 0.407 L | 0.74% M☉ | 1.144 Myr | — |
| v2's whole direct-propulsion share used as jet power (63.8% L) | 0.638 L | 0.49% / 0.93% | 0.956 / 0.914 Myr | — |
| All sunlight | 1.0 L | 1% M☉ | 0.732 Myr | — |
| Sunlight lift + ideal H fusion | — | 0.23% M☉ | ~0.073 Myr | — |

### Alternatives

Thrusts are for the Sun (M☉ ≈ 1.99 × 10³⁰ kg). Clocks are braked 4.37 ly trips.

| Concept | Source | Thrust (N) | Clock | Mass used | Main risk | Buildability (informal) |
|---|---|---:|---:|---|---|---|
| Shkadov mirror (ideal parabola, 3/4·L/c) | Shkadov 1987; Svoronos & Caplan 2021 | 9.6 × 10¹⁷ | 18.6 Myr (ideal) | none | mirror stability, shading Earth | simplest; our v1 = 47 Myr as engineered |
| B&C Class C (collector + mirror) | B&C 2000/2006 | ≈ Class A ("almost the same thrust", B&C) | ~20–30 Myr | none | as above | power and thrust from one structure |
| **v2 laser polar outflow** | ours; idea from Fogg 1989 / Matloff 2017 | **2.35 × 10²⁰** | **1.19 Myr** | 0.49% M☉ | stellar response, plume hitting planets, comets | no fusion stage: much simpler than Caplan |
| Caplan two-jet fusion | Caplan 2019 | ~10²⁰–10²¹ claimed (a ≈ 10⁻⁹ m/s²); our consistent re-derivation 2.35 × 10²⁰ at 0.1 L lift + 7.7 L nuclear | 1.19 Myr (BREAKTHROUGHS rank 3) | ~0.1% M☉ net | huge fusion plant, station weight (Svoronos), heat | hardest |
| Svoronos Star Tug | Svoronos 2020 | bounded by the same feed and power; tug weight 3.7 × 10²¹ N for 10²³ kg at 0.4 AU | 7.3 Myr in our worked case | feed + 10²⁰–10²³ kg tug | must hold a planet-mass object over the Sun | no free thrust; adds a mass problem |
| Redirecting the natural wind (sails) | — | ≤ 5 × 10¹⁴ | ≥ 790 Myr | none | — | useless for speed |
| Gas giants / asteroids as propellant | BREAKTHROUGHS.md §1 | varies | ≥ 2.6 Myr even using all of Jupiter | destroys planets | violates the "keep all planets" goal | no |
| Gravity assist from a passing star | e.g. Gliese 710 | — | Δv ≈ 2GM₂/(b v) ≈ **8 m/s** for Gl 710 (0.6 M☉, b ≈ 10⁴ AU, v ≈ 14 km/s) [calc] | none | comet shower | negligible next to v2's 2.2 km/s peak |
| Electric re-acceleration of the outflow to higher v | — | lower thrust per watt above 618 km/s | slower at fixed power | less mass | — | only worth it if mass becomes the limit |

**Verdict on optimality.** If the only power is sunlight, the v2 engine is essentially optimal, within about 2% for its power and mass. There is no cleverer non-fusion engine left to find:
- A Shkadov mirror is about 250× weaker even in its ideal form.
- A tug or gravity trick just moves the same momentum around.
- Passing stars give metres per second.

The real ways to go faster are: (1) **more power** delivered into the jet (now 0.407 L), with a floor of 0.73 Myr; (2) **fusion** of the lifted gas, with a floor of about 0.07 Myr, limited in practice by planets and comets.

## 3. Improvements worth adopting

1. **Fix the target.** This is the most important point. Re-specify the mission as a **rendezvous**. Alpha Cen relative velocity: v_r = −21.4 km/s, proper motion 3.709″/yr at 1.332 pc, so v_t ≈ 23.4 km/s and |Δv| ≈ **31.7 km/s** ([Alpha Cen astrometry via Wikipedia](https://en.wikipedia.org/wiki/Alpha_Centauri)). Its closest approach is about 0.9–1.0 pc around 28–29 kyr from now, after which it recedes. At v2 thrust, matching that speed alone takes about **8.5 Myr** and 3.5% M☉ at 900 km/s. At the full-sunlight optimum it takes about 3.2 Myr and about 5% M☉ at 618 km/s [calc]. Losing 3.5–5% M☉ also dims the Sun by about 12–16% (L ∝ M^3.5). Options:
   - Pick a destination by **Δv**, not by distance.
   - Present the clock honestly as "4.37 ly of displacement".
   - Plan a fusion-assisted rendezvous.
2. **Plan for Gliese 710** (passes about 0.06 pc / 10⁴ AU from the Sun in about 1.3 Myr). The comet-shepherd budget and survey should include its shower. The trajectory can be chosen to make that encounter more distant.
3. **Optimal throttle.** Ramp the outflow so thrust is highest at the start and end of the trip, as in the `lifted_stock_trip` solution. This saves about 2% of time at the same mass, or about 3.5% with 0.74% M☉.
4. **More power into the jet.** The remaining sunlight lever is up to 1.6×: today 0.407 L of jet power against 0.787 L drawn. Better conversion than 78% and fewer losses in beam delivery and planet control count most. The floor is 0.73 Myr.
5. **Keep 900 km/s.** 618 km/s gives only 7% more thrust per watt but costs 46% more mass. 900 km/s is a good compromise unless power, not mass, is what limits us.
6. **Credit prior art in the README.** Cite Fogg 1989 and Matloff 2017 for the core propulsion idea, McInnes 2002 for planet light-trim, and Korycansky et al. 2001 for flyby orbit control.
7. **Long-term upgrade path:** add Caplan-style helium/hydrogen burning on the lifted gas only once planet and comet control can handle about 10× the acceleration.

## Method notes and limits

- Fogg 1988/89 and Criswell 1985 are attributed through Bădescu & Cathcart 2006 (local PDF). We did not read their full texts.
- Matloff 2017 was read from the abstract and the first page of the JBIS issue PDF.
- The Alpha Cen and Gliese 710 drift numbers use straight-line motion. Galactic orbits change the details over Myr but not the conclusion.
- No Google Scholar scrape was done; we used arXiv's API and web search only. A professional search (ADS full text, patents, JBIS archive) could still turn up related work, especially on comet risk.
