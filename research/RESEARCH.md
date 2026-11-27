# Stellar-engine research for Jason King

## 0. Bottom line

- A stellar engine changes the Sun’s trajectory. The planets follow under gravity at these small accelerations.
- Use independently orbiting reflectors for the main swarm. The existing 50 m photovoltaic collector is about 189 times too heavy per square metre for sunlight to hold it stationary against solar gravity.
- A passive mirror is the simpler engine. Caplan’s passive geometry gives about 2.25 light-years of straight-line displacement in 10 million years at ideal efficiency.
- Caplan’s active engine uses concentrated sunlight to lift solar gas and fusion exhaust to push the system. At 0.05% of solar luminosity in ideal lift power, the paper’s all-exhaust model only matches the passive engine’s order of acceleration.
- The active headline is a ceiling of about 64 light-years in a million years. It requires a full solar luminosity for lifting alone, perfect conversion of that power into lift, and every lifted kilogram leaving at `0.004c`.
- The published hydrogen return speed supplies only 7.5% of the primary jet’s momentum. Balancing the jets in the helium-only case takes about 400 km/s of return speed and changes the power budget.
- At maximum all-exhaust flow, losing a tenth of a solar mass takes about 3.1 million years. The Sun’s mass and luminosity must evolve in any sustained-operation model.
- Thin mirrors make gross material inventory secondary to optical coverage, lift efficiency and industrial throughput. The Moon is the early manufacturing candidate, Mercury the bulk candidate, and asteroids a source of selected metals and volatiles.
- Re-baseline around delivered heat and verified thrust. The compute design failed its Mercury power and radiator checks. [Prior design](../design/DESIGN.md)

`L` denotes the Sun’s luminosity, `M` its mass and `c` the speed of light. Myr and Gyr mean million and billion years. Distances are relative to the unforced path under the stated model.

## 1. Dyson swarm, rigid sphere and statite bubble

Dyson proposed searching for starlight absorbed and reradiated in the infrared by a circumstellar civilization. His mass-budget example spread one Jupiter mass at twice Earth’s orbital radius, about 200 g/cm² or 2–3 m of equivalent thickness. In his follow-up reply he explicitly described a loose swarm of objects on independent orbits and called a solid shell mechanically impossible. “Sphere” can describe the envelope or distribution of the system. [Dyson’s paper](https://doi.org/10.1126/science.131.3414.1667) · [Dyson’s reply](https://doi.org/10.1126/science.132.3421.252)

An ideal rigid spherical shell has no gravitational restoring force to recenter it on the star. Wright describes this as neutral translation under gravity, with asymmetry and radiation requiring further dynamical analysis. Self-support has its own failure mode. Wright’s buckling example for a 10 m shell at 1 g/cm³ requires an elastic modulus of order 10¹³ GPa. [Wright 2020, §§2.2–2.4](https://doi.org/10.2298/SAJ2000001W)

A statite uses light pressure to hover. For an isolated flat sail facing the Sun, equating photon pressure and gravitational force per unit area gives a supported total areal density of `QL/(4πcGM)`, where `Q = 1` for absorption and `Q = 2` for ideal reflection. Both forces fall as inverse distance squared. The Sun supports about **0.77 g/m²** for absorption and **1.53 g/m²** for perfect reflection. Film, supports and controls all count. Caplan’s curved reflector has a still smaller allowance toward its rim. McInnes finds radial neutrality for the isolated uniform reflector, passive stability for a ring-supported design, and a restoring force for a bubble under model assumptions involving light attenuation and self-gravity. At **0.29 kg/m²**, our collector must orbit under these assumptions. The 6 g/m² mirrors also orbit. [Forward’s statite patent](https://patents.google.com/patent/US5183225A/en) · [McInnes 2026](https://doi.org/10.1093/mnras/stag100) · [Sizing output](out/caplan_first_order.md)

Armstrong and Sandberg modeled a feedback loop in which Mercury supplies material and newly launched reflectors power further disassembly. They allocate half of Mercury’s mass to reflective surface, giving an allowance of 3.92 kg/m² at Mercury’s orbital radius, and suggest an order-1 µm film on struts. Their bootstrap starts with a 1 km² seed, assumes 50% usable feedstock, one-third collection-to-beamed-power efficiency, one-tenth of available energy for launch and a five-year mining-to-orbit delay. Their model gives **31 years and 85 days**, with most removal in the final four years. Our compute design’s modeled rack loop returned 379 MJ/kg against 401 MJ/kg to build and insert replacements. A new bootstrap needs a measured positive energy margin. [Armstrong and Sandberg, §4](https://doi.org/10.1016/j.actaastro.2013.04.002) · [Prior design](../design/DESIGN.md)

## 2. Shkadov and other passive thrusters

A concentric spherical cap intercepts sunlight on one side of the Sun. Its rim half-angle `θ` is measured from the symmetry axis, with 90° enclosing a hemisphere. Photon pressure supports the reflector and the asymmetric escaping light carries net axial momentum. A parabolic reflector can direct captured light outward along the axis. Bădescu and Cathcart call photon thrust Class A, useful power collection Class B, and the combination Class C. [Shkadov original excerpts](https://www.collegesidekick.com/study-docs/7296640) · [Bădescu and Cathcart, §§2–3](https://doi.org/10.1007/1-4020-4604-9_12) · [Caplan, §2](https://doi.org/10.1016/j.actaastro.2019.08.027)

| Passive model | Thrust or acceleration |
|---|---|
| Shkadov spherical cap | `F = L sin²θ / (4c)`. At 90°, 3.19 × 10¹⁷ N and **1.61 × 10⁻¹³ m/s²**. |
| Bădescu–Cathcart Eq. 34, including radiation returned to the Sun | `F = L(1 − cos θ) / (2c)`. At 90°, 6.38 × 10¹⁷ N and **3.21 × 10⁻¹³ m/s²**. |
| Shkadov acceleration quoted by Bădescu–Cathcart | **6.5 × 10⁻¹³ m/s²**. The chapter quotes twice that for its own case. Both are roughly four times their corresponding hemispheric formula evaluations. |
| Caplan parabolic, §2 | **~4 × 10⁻¹³ m/s²** in the paper, **4.28 × 10⁻¹³ m/s²** from its coefficient with nominal constants, and **4.82 × 10⁻¹³ m/s²** if the open hemisphere’s axial momentum is integrated. |

For the Caplan passive row, the script gives **0.0225 ly** at 1 Myr, **2.25 ly** at 10 Myr and **22,500 ly** at 1 Gyr using constant acceleration in free space. The billion-year figure is a kinematic extrapolation. Galactic gravity and thrust direction determine the actual trajectory. Bădescu and Cathcart describe a Shkadov tangent-thrust case with about **12 pc** radial departure over one Galactic orbit and obtain **35–40 pc** maximum departure in their own integrations in two Galactic potentials. Caplan quotes **325 pc** over a 225 Myr Galactic orbit. The quoted number is reproduced by straight-line kinematics using his rounded acceleration (327 pc, or 350 pc with the script coefficient). A corresponding Galactic integration is **UNVERIFIED**. [Bădescu and Cathcart, §§4–5](https://doi.org/10.1007/1-4020-4604-9_12) · [Caplan, §2](https://archive.org/details/42308) · [Calculation review](runs/calc_review.md)

Caplan’s ideal photon-driven lifetime speed increment is about **200 km/s**, independent of stellar mass under his main-sequence scalings. The rise in luminosity per unit mass cancels the shorter lifetime. Reflector losses and a shorter operating period reduce that bound. At normal incidence his material examples allow up to 0.19 µm of iron, 0.55 µm of aluminum or 0.14 µm of silver under the tabulated assumptions. Caplan estimates roughly 0.2 µm as desirable, before adding support mass. A polar mirror near 0.4 AU can preserve sunlight to the planets in his geometry while pushing perpendicular to the orbital plane. Inclined thrust brings seasonal shadowing and concentrated reflected light into the planetary illumination budget. [Caplan, §§2.1–2.5](https://archive.org/details/42308)

## 3. Caplan active thruster

1. Orbiting mirrors concentrate sunlight onto a region of the Sun to heat it and drive outflow. The natural wind alone gives order 10⁻¹⁶ m/s² in Caplan’s helium case.
2. An electromagnetic collector intercepts the charged outflow. It separates hydrogen and helium by mass-to-charge ratio.
3. The engine fuses a helium-rich feed to oxygen-14 in the proposed hot case. At about 1 GK, the paper estimates an exhaust thermal speed of **0.004c**. Directed exhaust away from the Sun gives the engine recoil toward it.
4. An electromagnetic accelerator sends separated hydrogen sunward. Its recoil helps hold the engine up and the stream transfers momentum to the Sun. The reference station is near **0.4 AU**. For pulsed firing, Caplan estimates roughly **16 days** to fall from rest at that radius and proposes a shorter interval between pulses. This is a gravitational timescale. Stationkeeping also depends on engine gravity, incoming flow and pulse dynamics. [Caplan, §§3–3.3 and Fig. 3](https://archive.org/details/42308)

| Check | Paper value | Where | Recomputed | Verdict |
|---|---|---|---|---|
| Lift to match passive | ~10¹⁵ g/s for ~10⁻³ L | §3.2, n. 9 | 10¹² kg/s for 1.91 × 10²³ W, **4.98 × 10⁻⁴ L**. All-exhaust acceleration 6.03 × 10⁻¹³ m/s². | Minor rounding difference. |
| Maximum lift | ~10¹⁸ g/s | §3.2 | 2.01 × 10¹⁵ kg/s at 1 L | Minor. |
| Active acceleration | ~10⁻⁹ m/s² | §3.2, Eq. 7 | **1.21 × 10⁻⁹ m/s²** | Agrees under all-exhaust assumptions. |
| Reduced efficiency | ~10⁻¹⁰ m/s² | §3.2, Bădescu limit | 1.21 × 10⁻¹⁰ m/s² at effective ε = 0.1 | Agrees under all-exhaust assumptions. |
| Distance at 1 Myr | ~10 pc | §3.2 | **19.5 pc, 63.7 ly** | Minor by review thresholds. |
| Speed gain at 5 Myr | ~200 km/s | §3.2 | **191 km/s**, or 200 km/s at 5.24 Myr | Agrees kinematically. |
| Maximum stellar loss | 10⁻⁸ M☉/yr | §3.2 | **3.18 × 10⁻⁸ M☉/yr** | Just beyond factor three. |
| Duration and mass for redirection | ~100 Myr operating ceiling, 0.1 M☉ for redirection in ~10 Myr | §3.2 | **3.14 Myr** to lose 0.1 M☉ at initial maximum. Rocket equation needs 0.154 M☉ for 200 km/s. | Duration disagrees. Redirection mass differs by less than a factor of two. |
| Return speed and power at 10¹² kg/s | ~10⁻⁴ c and ~10⁻⁶ L | §3.3 | 8.80 × 10⁻⁷ L at quoted speed. Jet balance needs 1.33 × 10⁻³ c and 1.57 × 10⁻⁴ L. | Quoted kinetic power agrees. Balance fails. |
| Speed gain from ejecting 25% of the Sun | 340 km/s | §3.4, Eq. 8 | **345 km/s** | Agrees. |

The preprint’s extracted “10 g/s” has lost its exponent. The text refers to 10¹⁵ g/s. The author’s note for Kurzgesagt gives about 60 ly after 1 Myr at perfect lift efficiency and 0.004c, close to the recomputation. The video says about 50 ly, uses “nearly 1 percent” of light speed and describes “millions of tons per second” of fuel. Use the paper’s 0.004c and the mass flows above for sizing. [Caplan manuscript](https://archive.org/details/42308) · [Kurzgesagt sources and author note](https://sites.google.com/view/sources-stellar-engines) · [Calculation review](runs/calc_review.md)

The calculation takes initial solar properties, ideal lifting at the photosphere-to-infinity energy floor and a perfectly directed jet of stated speed. Effective lift power is intercepted luminosity times delivery and lifting efficiency. The 0.05%, 10% and 100% figures are ideal capture requirements if every intercepted watt does lift work. Distances assume fixed acceleration. Fusion ignition, nozzle efficiency, collection, cooling, solar response and planetary orbits remain to be modeled. [First-order output](out/caplan_first_order.md)

### Disagreements and their design consequences

- **Hydrogen jet balance.** At 10¹² kg/s gross lift and 25% escaping, the primary thrust is 3.00 × 10¹⁷ N. The remaining 75% at 10⁻⁴ c supplies 2.25 × 10¹⁶ N, or **7.5%**. Equal jet thrust requires 400 km/s and **1.57 × 10⁻⁴ L**. At maximum gross lift the return jet alone costs **0.314 L**, for **1.31 L** combined. One Sun cannot supply that case even with perfect lift. Under a one-luminosity combined budget the helium-only ceiling scales as `(3.03 × 10⁻¹⁰ / 1.31) × f m/s²`, where `f` is the fraction of luminosity available for the two modeled loads. Practical losses lower it further.
- **Mass in Eq. 7.** The headline multiplies the entire lifted mass flow by 0.004c. The Fig. 3 hydrogen-return architecture fuses roughly a quarter of the feed and returns the rest. At equal gross lift this quarters the thrust. Return power reduces attainable flow further. An all-exhaust architecture requires its own propulsion and momentum-transfer closure.
- **Mass-loss rate.** Full ejection at the calculated maximum yields about 3.2 times the quoted 10⁻⁸ M☉/yr. Gross lift and net loss coincide only for full ejection.
- **Operating time.** The paper’s order-100 Myr estimate is a whole-Sun ceiling at its rounded rate. At the calculated initial rate even that inventory lasts only 31.4 Myr, and 10 Myr would eject 0.318 M☉. Ejecting 0.1 M☉ buys about 126 km/s under the rocket equation. Evolving luminosity changes the available lift power before a large fraction of the Sun is lost.
- **Passive axial factor.** Caplan assigns \(L/(6c)\) to the open hemisphere. Integrating the axial momentum of isotropic emission over the open hemisphere's solid angle gives \((L/4\pi c)\int\cos\theta\,d\Omega=(L/4\pi c)\,2\pi\int_0^{\pi/2}\cos\theta\sin\theta\,d\theta=L/(4c)\). Combined with the collimated half, it gives \(3L/(4cM)\). The script retains Caplan’s coefficient for comparison. [Calculation review](runs/calc_review.md) · [Caplan, §§2–3](https://doi.org/10.1016/j.actaastro.2019.08.027)

Svoronos’s **Star Tug** expels stellar material with one jet and pulls the star gravitationally from ahead. The paywalled paper’s abstract and section previews describe a Dyson energy supply and report the possibility of relativistic speeds under design assumptions. Its introduction estimates that solar attraction on a hypothetical 10²³ kg engine at 0.4 AU is nearly twice the thrust needed for 10⁻⁹ m/s² on the Sun. Vidal’s secondary table reports **7.2 × 10⁻⁹ to 2.3 × 10⁻⁶ m/s²**. Exact efficiencies, per-case times and mass requirements, and the often repeated 0.27c endpoint are **UNVERIFIED** against the full primary text. [Svoronos](https://doi.org/10.1016/j.actaastro.2020.07.005) · [Vidal, Table 1](https://arxiv.org/abs/2411.05038)

## 4. Star lifting

Caplan and Matloff attribute star lifting to Criswell. His chapter was unavailable for full-text reading. Its specific method descriptions and quantitative rates are **UNVERIFIED** in the primary text. Thermal lifting focuses sunlight or beams on a photospheric hotspot to enhance outflow. A secondary description of magnetic “huff-n-puff” uses ring currents to cycle the star’s magnetic field and channel material out. [Criswell catalog](https://openlibrary.org/books/OL2853863M/Interstellar_migration_and_the_human_experience) · [Caplan, §3.2](https://archive.org/details/42308) · [Magnetic method, secondary](https://www.instituteforexoticscience.ca/content/frontier/fr-stellar-engineering.html)

The ideal energy to escape from the photosphere is **GM/R = 1.91 × 10¹¹ J/kg**, about **53 MWh/kg**, corresponding to **617.7 km/s** escape speed. Lifting 10¹² kg/s therefore costs at least 1.9 × 10²³ W on that convention. Matloff models removing 10% in 100 Myr, 5% in 200 Myr, 5% in 600 Myr and 3% in 600 Myr. The corresponding rates are 6.3 × 10¹³, 1.6 × 10¹³, 5.3 × 10¹² and 3.2 × 10¹² kg/s. His printed 1.9 × 10¹³ J/kg is about 100 times the energy implied by his own escape speed. His listed beam powers inherit the discrepancy. Vidal attributes a 3 × 10⁻⁹ M☉/yr removal scenario for 10.7 Myr to Fogg. Primary details are **UNVERIFIED**. [IAU constants](https://arxiv.org/abs/1510.07674) · [Matloff, §§2–3](https://www.bis-space.com/membership/jbis/2017/JBIS-v70-no12-December-2017_fh83da.pdf) · [Vidal, Table 1](https://arxiv.org/abs/2411.05038)

## 5. Materials and launch sites

Mass is gross body or population inventory. The launch columns give local surface values, with transport, capture and processing charged separately. Flux is incident sunlight before shading and incidence losses. [Source data and assumptions](runs/materials_notes.md)

| Body | Mass (kg) | Composition | Surface g (m/s²) | Escape (km/s) | Escape (MJ/kg) | Flux (W/m²) | Trade-off |
|---|---:|---|---:|---:|---:|---:|---|
| Mercury | 3.3010 × 10²³ | Iron-rich interior, surface silicates with Mg, Si and Al, sulfur, polar ice | 3.70 | 4.25 (fact sheet rounds to 4.3) | 9.03 (from GM/R; 9.25 if 4.3 km/s is used) | ~9,083 | Strong sunlight and close to the swarm. Deep core iron and surface heat complicate extraction. [NASA](https://nssdc.gsfc.nasa.gov/planetary/factsheet/mercuryfact.html) · [MESSENGER chemistry](https://arxiv.org/abs/1712.02187) |
| Moon | 7.346 × 10²² | Oxygen-bearing silicates, Al, Fe, Mg, Ti, polar ice | 1.62 | 2.38 | 2.83 | ~1,361 | Vacuum and low escape speed favor a mass driver. Dust and intermittent sunlight complicate production. [NASA](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html) · [Apollo soil data](https://lunar-consortium.astrogeology.usgs.gov/) |
| Mars | 6.4169 × 10²³ | Basaltic silicates, iron oxides, water ice, atmospheric CO₂ | 3.73 | 5.03 | 12.65 | ~586 | Useful local feedstock, with a deep gravity well and atmospheric ascent costs. [NASA](https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html) · [Rocknest](https://mars.nasa.gov/files/msl/Science-2013-Blake-.pdf) |
| Phobos | ~1.06 × 10¹⁶ | Dark spectra, uncertain silicate or carbonaceous inventory | ~0.00577 | ~0.0113 | 6.40 × 10⁻⁵ | ~586 | Easy local ejection, small inventory, additional Mars departure. [JPL](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) · [National Academies](https://www.nationalacademies.org/read/25357/chapter/3) |
| Deimos | ~1.44 × 10¹⁵ | Dark spectra, poorly constrained grades | ~0.00250 | ~0.00557 | 1.55 × 10⁻⁵ | ~586 | Easier Mars departure than Phobos, much smaller inventory. [JPL](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) · [National Academies](https://www.nationalacademies.org/read/25357/chapter/3) |
| Near-Earth asteroids | ~4.4 × 10¹⁶, model | Silicates, Fe/Ni, some hydrated material | Target-specific | Target-specific | Target-specific | Orbit-dependent, ~1,361 at 1 AU | Prospects for pilot extraction. Dispersed and small in aggregate. [Sánchez and McInnes](https://strathprints.strath.ac.uk/29192/1/McInnes_CR_Pure_An_Asteroid_Resource_Map_for_Near_Earth_space_12_Jan_2011.pdf) |
| Main belt | ~2.39 × 10²¹ | Hydrated carbonaceous material, silicates, Fe/Ni targets | Target-specific | Target-specific | Target-specific | ~125–309 | Larger inventory already in solar orbit. Target selection and inward transport matter. [Pitjeva and Pitjev](https://arxiv.org/pdf/1811.05191) · [DeMeo and Carry](https://arxiv.org/pdf/1307.2424) |
| Kuiper belt | ~1.18 × 10²³ | Rock, water ice and other frozen volatiles | Target-specific | Target-specific | Target-specific | ~0.60–0.88 | Cold, weak process sunlight and long inward transport. [Pitjeva and Pitjev](https://arxiv.org/pdf/1811.05191) · [NASA](https://science.nasa.gov/solar-system/kuiper-belt/facts/) |
| Sun | 1.9884 × 10³⁰ | Hydrogen and helium, trace heavy elements | — | 617.7 at photosphere | 1.91 × 10⁵ | — | Lifted gas supplies fuel and reaction mass. Structural metals are trace constituents. [NASA](https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html) · [Calculation review](runs/calc_review.md) |

NASA’s Artemis Human Landing System work gives the lunar seed factory a candidate transport architecture. SpaceX lists 100+ metric tonnes to low Earth orbit and to Mars as Starship design capacities, with refilling for deep-space missions. SpaceX's Moon page ([new.spacex.com/humanspaceflight/moon](https://new.spacex.com/humanspaceflight/moon)) advertises up to 100 t landed on the Moon with orbital refilling; this is a company target, and delivered performance is unverified (the design's v2 evals cite it the same way). MOXIE made 122 g of oxygen from Martian CO₂. Blue Alchemist produced silicon solar cells and aluminum wire on Earth from lunar soil simulant. Its company-announced 2025 review milestone is **UNVERIFIED** in the supplied notes. [NASA HLS](https://www.nasa.gov/humans-in-space/nextstep-h-human-landing-system/) · [SpaceX prospectus](https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX%20-%20EU%20Prospectus%20%28Approved%20by%20Bafin%29%20-%20June%205%2C%202026.pdf) · [NASA MOXIE tally](https://www.nasa.gov/missions/mars-2020-perseverance/nasas-oxygen-generating-experiment-moxie-completes-mars-mission/) · [NASA Blue Alchemist overview](https://ntrs.nasa.gov/citations/20250008988)

O’Neill and Kolm built a laboratory electromagnetic launcher, and the Space Studies Institute pursued follow-on prototypes for lunar bulk launch. In the 2026 SpaceX investor presentation Elon Musk said, “I’m fired up to see a mass driver on the Moon.” OSIRIS-REx returned 121.6 g from Bennu, and Hayabusa2 returned 5.4 g from Ryugu. [SSI archive](https://ssi.org/reading/ssi-newsletter-archive/ssi-newsletters-1986-0102-2/) · [SpaceX filed transcript](https://d18rn0p25nwr6d.cloudfront.net/CIK-0001181412/706184d7-61f1-4070-9b20-9a8548f21343.html) · [NASA/JAXA accounting](https://www.nasa.gov/centers-and-facilities/johnson/nasa-shares-asteroid-bennu-sample-in-exchange-with-jaxa/)

**Getting hardware to the swarm orbit (our calculation, not from a source).** Ideal two-burn Hohmann transfers between circular, coplanar heliocentric orbits (GM☉ from params.yaml, planetary escape and capture not included): 1 AU → 0.55 AU ≈ **10.2 km/s**; 1 AU → 0.4 AU ≈ **16.5 km/s**; Mercury's orbit (0.387 AU) → 0.55 AU ≈ **7.7 km/s**; Mercury's orbit → 0.4 AU ≈ **0.8 km/s**; main belt (2.7 AU) → 0.55 AU ≈ **19.2 km/s**. So Moon-made hardware pays a large sunward transfer cost unless it sails there on light pressure (thin mirrors are themselves sails; not yet modeled), and a swarm parked near Mercury's own orbit (~0.4 AU, also Caplan's engine radius) is far cheaper to supply from Mercury than one at 0.55 AU.

### How much material do we actually need?

These are aperture-equivalent mass estimates at 0.55 AU for the stated **delivered** powers. The script assumes 76% light delivery for the 6 g/m² mirrors and 3.26% aged aperture-to-DC efficiency for the 0.29 kg/m² photovoltaic hardware. Nominal area over one sphere is a sizing flag. Extra layers intercept light already intercepted by inner hardware.

| Delivered power | Thin mirrors | Existing photovoltaic collector |
|---|---:|---:|
| 0.1 L | 6.67 × 10¹⁹ kg, **0.02% of Mercury**, ~3% of main belt, 0.131 sphere areas | 7.56 × 10²² kg, **0.23 Mercury**, 3.06 sphere areas |
| 1 L | 6.67 × 10²⁰ kg, 0.202% of Mercury, 1.31 sphere areas | 7.56 × 10²³ kg, **2.3 Mercury**, 30.6 sphere areas |

Gross mass is secondary if most of the aperture is thin mirrors heating the Sun directly. The optical budget can bind first. At 76% delivery, one solar luminosity of usable first-pass heat is already beyond the available light. Supports, steering, fabrication yield, retirement and replacement add to the industrial budget. Mercury is the strongest bulk option given proximity to the proposed swarm, about **6.7 times Earth’s sunlight** and **3.3 × 10²³ kg** of gross mass. Its metal-rich interior and accessible surface silicates are distinct feedstocks. Start on the Moon for accessible transport, Al/Si/Ti feedstock and low escape speed, then budget delivery from 1 AU to roughly 0.4–0.55 AU separately. Prospect near-Earth and main-belt asteroids for selected metals and volatiles. Mars ranks lower for export, its moons are too small for bulk supply, and the Kuiper belt is remote and cold. [Swarm sizing](out/caplan_first_order.md) · [Materials notes](runs/materials_notes.md)

## 6. Our first-order numbers

The reproduction command runs from the research directory.

```bash
../design/.venv-dyson/bin/python caplan_first_order.py
```

The script writes [Markdown](out/caplan_first_order.md) and [JSON](out/caplan_first_order.json) summaries. It calculates the solar escape energy, passive photon thrust, lift and exhaust mass flows, and H-return kinetic power at jet balance. It uses constant acceleration for displacement and the rocket equation for finite mass fractions. It also sizes idealized aperture equivalents. The budget uses 1.91 × 10¹¹ J/kg to infinity versus 1.89 × 10¹¹ J/kg to 0.4 AU.

| Case | Gross lift (kg/s) | Modeled power | Initial acceleration (m/s²) | Free-space distance at 1 Myr (ly) |
|---|---:|---:|---:|---:|
| Caplan passive, ideal | — | Reflected sunlight | 4.28 × 10⁻¹³ | 0.0225 |
| Match passive, all exhaust | 1.00 × 10¹² | 0.000498 L | 6.03 × 10⁻¹³ | 0.0317 |
| Same gross lift, He only plus return | 1.00 × 10¹² | 0.000655 L | 1.51 × 10⁻¹³ | 0.00794 |
| ε = 0.1, all exhaust | 2.01 × 10¹⁴ | 0.1 L | 1.21 × 10⁻¹⁰ | 6.37 |
| ε = 1, all exhaust | 2.01 × 10¹⁵ | 1 L | 1.21 × 10⁻⁹ | 63.7 |
| Same maximum gross lift, He only plus return | 2.01 × 10¹⁵ | 1.31 L | 3.03 × 10⁻¹⁰ | 15.9, infeasible power |
| Maximum lift, cooler 0.001c carbon exhaust | 2.01 × 10¹⁵ | 1 L | 3.03 × 10⁻¹⁰ | 15.9, all-exhaust assumption |

## 7. Implications for re-baselining

- Set the mission in terms of trajectory change and time available. Carry the passive reflector, the all-exhaust ceiling and the helium-return case as separate performance bounds. Use Galactic dynamics for mission deflection and evolving solar mass and luminosity for long burns.
- Replace the compute aperture with orbiting thermal mirrors as the main power path. Simulate pointing, shading, planet lighting, hotspot absorption and safe loss of control. Account for the compute design’s roughly 236 Mercury mantles of modeled feed in the radiator-heavy reflector case when choosing where power conversion is justified.
- Close a coupled lift, collection, burn and momentum budget. Include hydrogen return, fusion ignition and heat rejection, then advance only cases with adequate thrust transfer and power at operating duty.
- Make the Moon seed factory demonstrate feedstock-to-mirror fabrication and launch before scaling Mercury bulk output. Charge surface escape, insertion, inward delivery, aging and recycling. Require positive energy margin for replacing the factory’s power and launch hardware.
- Re-run the design evaluations on the revised architecture. Use the physics simulation to test reflector control and delivered flux first, then plasma flow and thrust transfer, followed by planetary and Galactic trajectories. [Handoff](../HANDOFF.md) · [Prior design](../design/DESIGN.md)

See [sources.md](sources.md) for access status. The Shkadov original was available through OCR excerpts. Exact original trajectory details are **UNVERIFIED** where the chapter supplies the attribution. Full primary text was unavailable for Svoronos and Criswell.
