# Phase 1 collector

## Iteration 1 baseline

- Use a tensioned 50 m polyimide/aluminum laminate with 30% CIGS coverage, booms and solar-pressure vanes. Carry 725 kg per unit, including 10 kg reserved for redundant sensing and safing. The aged scenario gives 176 kW at 1 AU and 367 kW at 0.55 AU over a 5-year service window.
- Collector hardware uses a $1.1–110/W electricity-capacity sensitivity anchored to terrestrial PV. The STEP and watertight STL model the deployed envelope. Deployment joints, vane construction, localized heating and patterned-film yield remain unverified. [Collector outputs](../calcs/out/02_collector.json), [CIGS temperature measurements](https://epubl.ktu.edu/object/elaba:124952130/), [JAXA IKAROS experiment](https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html), [DOE PV benchmark](https://www.energy.gov/cmei/systems/quarterly-solar-industry-update)

## Archived subsystem study

> The following baseline proposals, numerical tables and interface assumptions are superseded. The original trade rationale and citations are retained for reference.

Use a square, tensioned polyimide membrane with CIGS strips over an aluminum heat spreader. CIGS covers 30% of the aperture. Al mirror strips reflect the remaining sunlight to space, and an emissive rear face radiates heat. At the provisional orbit, full-coverage CIGS is hotter (537 K) and yields 392 kW in the same extrapolated model. A pure mirror stays near 376 K and could enable 5.02 MW at a separate receiver assuming 85% optical interception and 30% receiver conversion. That option needs optical figure, receiver tracking, a safe beam path and receiver heat rejection. The hybrid generates DC on each unit and avoids that dependency. [NASA MESSENGER thermal design precedent](https://ntrs.nasa.gov/api/citations/20000012856/downloads/20000012856.pdf)

| Quantity | Value | Unit | Calculation |
|---|---:|---|---|
| Orbit / insolation | 0.39 / 8.949 | AU / kW/m² | `02_collector.py` |
| Side / aperture | 50 / 2,500 | m / m² | Same |
| Film / PV + coatings / wiring | 35.5 / 41.0 / 11.1 | g/m² | Same |
| Frame / attitude / comms and avionics | 184.8 / 6.4 / 6.0 | g/m² | Same |
| Total mass / areal density | 712 / 0.285 | kg / kg/m² | Same |
| Mean temperature, loaded / open circuit | 460 / 468 | K | Same |
| Beginning-of-life / aged-scenario bus output | 496 / 412 | kW DC | Same |
| Direct solar pressure force / net radial acceleration including estimated thermal recoil | 0.124 / 1.63 × 10⁻⁴ | N / m/s² | Same |

**Materials and thermal.** Assume opaque surfaces, two-sided radiation to space and good thermal contact. The calculated strip-to-strip temperature difference is 1.8 K for a 5 mm pitch and 10 µm Al spreader. A 20% cold active-cell efficiency and relative slope of −0.38%/K give 7.70% at operating temperature. The slope comes from a measured CIGS cell and is extrapolated to near-Sun temperature and irradiance. Al foil, booms and conductor are candidate Mercury products after reduction and refining. Si could supply oxide coatings or future Si cells. Fe has potential for joints, subject to recovery from low-Fe surface feedstock. Supply polyimide, CIGS feedstock (especially In/Ga/Se), barriers and electronics externally for the first builds. [Jošt et al. CIGS measurements](https://epubl.ktu.edu/object/elaba%3A124952130/) · [MESSENGER surface chemistry](https://ntrs.nasa.gov/api/citations/20140005995/downloads/20140005995.pdf)

**Pointing and structure.** Sun sensors and slow closed-loop control command four radially hinged 2 m square mirror vanes. A 45° differential command gives 3.64 mN·m in pitch or roll; symmetric local cant gives 7.73 mN·m in yaw. A 10 mm pressure-center offset contributes 1.24 mN·m, leaving a modeled pitch acceleration of 1.14 × 10⁻⁸ rad/s² and roughly 92 min for an ideal 5° rest-to-rest slew. The 5° offset costs 0.38% in geometric projection. Reaction wheels could aid acquisition, with vane unloading needed because a 10 N·m·s wheel bank saturates in about 2.24 h at that bias. IKAROS flew liquid-crystal reflectivity control. Near-Sun optical contrast and lifetime would need qualification before substituting it for vanes. The boom-frame model estimates 15 mm out-of-plane membrane sag and 154 mm in-plane edge deflection. Deployment, joints, thermal strain and flexible-mode stability remain open. [JAXA IKAROS flight results](https://www.jstage.jst.go.jp/article/jsts/27/1/27_1_69/_pdf/-char/en)

**Readiness and lifetime.** Flight precedents cover sail control and small CIGS cells. The full-scale hot laminate, deployable frame and DC combine system are concept-stage. Use segmented strings and tear stops to localize micrometeoroid damage. Qualify proton and electron displacement damage, UV darkening and outgassing, puncture and tear growth, and adhesion and conductor fatigue through thermal cycles. The aged case compounds an assumed 3% annual PV loss over 5 yr and reserves 2% for punctures. It is a sizing scenario with no qualified service life. Mercury-produced PV and self-replicating factories remain far-future assumptions. [Delfi-C3 CIGS flight experiment](https://ris.utwente.nl/ws/portalfiles/portal/426480822/Performance_of_the_first_flight_experiment_with_dedicated_space_CIGS_cells_onboard_the_Delfi-C3_nanosatellite.pdf)

**PROPOSED BASELINE CHANGE: 50 m side, 0.285 kg/m² and 2.22% beginning-of-life aperture-to-bus efficiency.** For 01, the 1 TW bus-only floor is 2.02 million beginning-of-life units or 2.43 million in the aged scenario. For 03/04, pass 7.40 MW of membrane heat, 20.5 kW of electrical loss and a nominal 1 kV trunk design. Request hot-stack optical properties and combiner/transmission constraints. For 05/06, pass the material budget and request refinery yields, laminate throughput and deployable boom details. For 07/08, pass mass, deployed geometry, radial acceleration and vane authority. Request transfer loads, attitude modes and pointing availability. The STEP and STL use deployed millimetres and represent the laminate as an envelope. The render depicts PV strips schematically.
