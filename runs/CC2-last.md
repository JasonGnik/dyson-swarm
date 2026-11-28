**The fastest screened trip is still 91.60 million years to move 4.37 light-years and brake.** A directed solar outflow can follow the same schedule as the fusion station using **9.9 times less sunlight**, with zero reactors and zero Jovian fuel deliveries. The 1.19-million-year ideal still exceeds the project’s Neptune limit. [Updated design](</workspace/dyson-swarm/design/engine/caplan/DESIGN.md>)

| Assumption overturned | Quantified effect |
|---|---|
| Fusion must follow solar lifting | Expelling **6.49 × 10¹⁰ kg/s at 620 km/s** uses **0.0654% of sunlight**, including planetary trim, at the assumed 10% lift efficiency. |
| Every planetary tug needs the same optical allowance | Paired reflected beams and planet-specific sizing cut the fusion mission’s delivered trim light by **82%**, while retaining at least 50% force reserve over modeled demand. |
| Moving the mirror closer can support the existing tile | Light pressure and gravity increase together. The v5 tile must shed **747.5 kg per km²** to meet its aged hover limit. |
| Every swarm beamer needs a complete compute satellite | Removing compute and its cooling leaves **1,114 kg** of the **2,592 kg** collector before adding beam optics and cooling. |

**Gate C passed all 32 checks. All 24 tests passed.** The outflow’s modeled Neptune eccentricity change peaks at **0.0000253** against the **0.007** operating limit. The decisive open measurement is how much additional momentum actually escapes the solar pole per delivered watt. Sustained plume control, safe beam paths, biological dose and the real Oort-cloud response still govern flight qualification. [Gate C](</workspace/dyson-swarm/design/engine/caplan/exports/gate_C.json>) · [Four-structure assumption audit](</workspace/dyson-swarm/design/engine/caplan/ASSUMPTIONS.md>)

For the next run, render the fusion bank and expose both profiles in the viewer and live sim. `future` uses the station geometry. `outflow_working` uses a polar solar source and its own mass-flow and braking history. [Integration parameters](</workspace/dyson-swarm/design/engine/caplan/exports/sim_params.json>)