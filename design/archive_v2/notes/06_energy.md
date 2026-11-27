# Mirror energy and factory feedback

An aluminised mirror emits its absorbed sunlight across the membrane, eliminating separate mirror radiators in the equilibrium model. Mining, reduction and film forming are budgeted per kilogram of finished mirror. The refining allowance is an UNVERIFIED screening input for silicate reduction and cleanup. NASA documents regolith-simulant electrolysis as a process precedent. Surface escape consumes electricity and placement uses sunlight through the sail.

| Quantity | Value | Unit | Script |
|---|---:|---|---|
| Mine / refine / form / launch / sail-electric | 5 / 70 / 15 / 11.29 / 0 | MJ/kg | 06_energy |
| Total build | 101.3 | MJ/kg | 06_energy |
| Hotspot optical return / optical EROI | 1.61e8 / 1.59e6 | MJ/kg / ratio | 06_energy |
| Factory return at 1% beam share / electrical EROI | 3.35e5 / 3,305 | MJ/kg / ratio | 06_energy |
| Factory energy payback / separate mirror radiators | 0.553 / 0 | day / kg | 06_energy |
| Case R replacement electricity / equivalent surface beam | 1.73e19 / 408 | W / multiples of Mercury disk insolation | 06_energy |

The old compute rack had a negative modeled energy margin. The mirror's per-kg margin is positive assuming five-year life, 95% availability, and 70% factory intercept and 25% conversion. These are UNVERIFIED. The 1% allocation is a small-fleet energy sensitivity. At Case R scale it would apply roughly 1.35 million times Mercury's natural disk insolation as intercepted factory beam power. Even beaming only enough for replacement electricity exceeds that insolation by hundreds of times. Bulk production needs a heat-disposal architecture, potentially off-world processing, plus proof of optical delivery to small receivers. Seed mirror production alone implies about 160 kW at its assumed mirror output rate, before seed construction and replication.

[Outputs](../calcs/out/06_energy.json) · [NASA ISAM](https://ntrs.nasa.gov/citations/20250008988) · [Archived compute design](../archive_compute_v1/DESIGN.md)
