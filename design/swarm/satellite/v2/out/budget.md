# Collector v2 operating budget

Four wings collect sunlight for a computer that uses 100 kW. With full magnesium cartridges the pair weighs 2,591.9 kg. In clear sunlight the model leaves 20.4 kW of spare electrical capacity. The smallest temperature reserve across hot standby and firing is 12.0 K. These figures describe a proposed spacecraft at 0.65 AU.

## Mass

| Installed system | CAD wet kg | Drawing stock kg | Dry kg | Difference |
|---|---:|---:|---:|---:|
| Primary structure | 238.863 | 238.863 | 238.863 | -0.000% |
| Bus thermal control | 33.535 | 33.848 | 33.535 | -0.925% |
| Attitude and navigation | 70.690 | 70.690 | 70.690 | +0.000% |
| Optical communications | 2.109 | 2.109 | 2.109 | +0.000% |
| Flight avionics | 20.042 | 20.042 | 20.042 | +0.000% |
| Compute and heat rejection | 1478.315 | 1478.315 | 1478.315 | +0.000% |
| Host power distribution | 127.564 | 128.507 | 127.564 | -0.734% |
| Magnesium propulsion | 183.055 | 183.840 | 103.055 | -0.427% |
| Deployment mechanisms | 29.520 | 29.520 | 29.520 | -0.000% |
| Photovoltaic blanket | 182.927 | 182.927 | 182.927 | +0.000% |
| Power conversion and harness | 225.285 | 227.182 | 225.285 | -0.835% |

Total dry mass is 2511.905 kg. Reopened solid volume times material density differs from the independent nominal-gauge drawing calculation by -0.1518%. The drawing estimate uses areas, drilled sections, developed lengths and stock densities, plus 3.94 kg of 30 µm exterior fin/skin finish represented by surface materials in CAD. The two rack coatings are explicit solids. The flight calculation charges the larger wet figure. At the same Mg fill the independent Round 1 procurement comparison is 2516.836 kg. The v2 B-rep total differs by +2.983%. The v2 masses are geometry-based concept estimates. The proposed 96 V host has 192 tiles.

## Electrical dispatch

| Meter | Hot standby kW | Firing kW |
|---|---:|---:|
| cell DC | 117.671 | 118.879 |
| PV string loss | 3.462 | 3.525 |
| collector cabling | 0.756 | 0.771 |
| MPPT loss | 2.723 | 2.750 |
| wing HV loss | 0.135 | 0.137 |
| bus | 110.596 | 111.696 |
| hotel | 0.453 | 0.453 |
| pods | 1.300 | 2.400 |
| protected feeder | 0.031 | 0.031 |
| endpoint loss | 2.176 | 2.176 |
| leaf distribution | 1.924 | 1.924 |
| POL loss | 4.712 | 4.712 |
| rail | 100.000 | 100.000 |

The deployed wings intercept 1.520 MW. Their temperature-dependent maximum is 155.21 kW before wiring. Dispatch uses 117.67 kW at the cells and 110.60 kW at the bus. The rail-capacity screen includes an 8% production allowance.

## Heat

| Location | Hot standby margin K | Full-burn margin K |
|---|---:|---:|
| package | 27.54 | 27.54 |
| PV contact | 11.97 | 12.03 |
| MPPT case | 33.23 | 32.92 |
| endpoint case | 31.49 | 31.02 |
| PPU | 30.34 | 14.25 |
| head | 206.74 | 106.41 |
| deck | 60.49 | 60.52 |

Each compute package has a 1.601 K/W path through its lid, interface, copper landing and cold plate. A model of both radiating faces allocates work to cooler tiles. Round 1 recorded 0.67 K under its limiting PV case. The v2 model also includes infrared exchange with the wings, hotter contact tabs, converter spreading and the equipment decks.

| Radiating family at full burn | Surfaces | Locally generated kW | Net emitted kW incl. absorbed sunlight | Surface range K |
|---|---:|---:|---:|---:|
| tile | 192 | 106.636 | 109.238 | 314.8–328.5 |
| MPPT | 20 | 2.750 | 5.998 | 281.6–310.8 |
| endpoint | 2 | 2.207 | 2.293 | 299.0–299.1 |
| petal | 8 | 1.968 | 4.036 | 335.5–364.1 |
| bus | 2 | 0.453 | 0.489 | 333.4–333.5 |

The rigid hot duct turns with its cartridge. The heater needs 565.0 W against 650 W installed per pod. The gas-flow screen gives 2.02 mg/s against 1.39 mg/s required. The processor's four graphite paths supply 7.92 W/K to the pipe saddles. Hot-vacuum flow, spreading, emissivity and contact conductance remain hardware tests.

## Propellant

Two 40 kg billets provide 72.0 kg usable magnesium. At 3063.1 kg including growth, the rocket equation gives 272.92 m/s. The worst sampled clear-lane plan uses 226.43 m/s and leaves 46.49 m/s. A retained aged slot at the SWX reference demand of 380.39 m/s falls outside this budget.

## Evidence and assumptions

- PLAN, Two walk-in exhibits and SWX standard industrial case supply 625 m², 52.10 m span, the 0.65 AU solar field, 320-cell strings, 100 kW rails and the 1 kV link. SWX collector.py supplies silicon efficiency, temperature coefficient, storage retention, conversion efficiencies and hot aluminium resistivity.
- ROUND1 and satellite/cad supply the contact geometries, physical cell gauges, densities, 125 N m joint case, Moser Mg pressure, heat balance, wheel speed limit, specific impulse and 18% flight mass growth. The 96 V alternative is discussed in SWX. The nominal 48 V reference has a separate historical ledger.
- ASSUMPTION — v2 dimensions, 41° cant, allowed trim ±4°, 192 tiles, conductor areas, applied finishes, electronics composition and battery homogenization, 8% electrical contingency, 80 kg of Mg and all quoted stock strengths are design inputs. Material volume is charged once per named STEP part. Film and board faces have physical gauge.
- ASSUMPTION — hot electrical metal properties, 0.42 V series protection, conductor allocation, diode/contact loss, 650 W standby heater per head, 1.2 kW inclusive hot firing power, 18% wall-to-jet conversion, flow de-rating, ceramic k=2.5 and axial graphite k=650 W/(m K) require tests.
- ASSUMPTION — coating absorptance/emittance, blocked sky, 2.42° grazing solar error, conservative 50° pod incidence, isothermal two-phase chambers, die-lid resistance, finite copper contact, aged/fault coefficients and pressure-centre calibration require hardware qualification. Room-temperature board-level performance and useful operations per joule are open.
- Solar and power reference: design/review1127/swx/collector.json. Radiation sampling: design/swarm/satellite/analysis/radiation.py. Prescribed-orbit daily forcing and 20-year window: design/swarm/collector/calcs/r3_orbit.py. Geometry and reference thermal failures: design/swarm/satellite/review/ROUND1.md.

Individual radiator records, signed energy-balance residuals, thermal fault cases and the five orbit cases are in [budget.json](budget.json). Native parts and their densities are in [assembly.json](assembly.json).
