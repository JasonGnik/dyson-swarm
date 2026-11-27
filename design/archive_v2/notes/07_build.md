# Factory growth and replacement

A seed grows exponentially while dedicated capacity produces mirrors at 0.50 kg per kg factory per year. The doubling time of 1.386 years comes from the archived scenario and is a speculative assumption. Growth and output have independent capacity allowances. New factory mass is 99% locally sourced by mass. A five-year deterministic mirror life limits active stock to production within the latest service window.

| Target | First pass | With replacement | Seed-only first pass | Script |
|---|---:|---:|---:|---|
| S mirrors | 68.4 yr | 68.6 yr | 1.42e+15 yr | 07_build |
| R and R0 mirrors | 66.5 yr | 66.6 yr | 5.40e14 yr | 07_build |
| C mirrors | 71.1 yr | 71.2 yr | 5.40e15 yr | 07_build |
| R station and radiator mass equivalent | 77.9 yr | — | 1.63e17 yr | 07_build |
| R0 station and radiator mass equivalent | 71.6 yr | — | 6.92e15 yr | 07_build |
| Corrected C station mass equivalent | 77.8 yr | — | 1.59e17 yr | 07_build |

At doubling times of 1, 2 and 5 years, Case R reaches its active stock in 48.5, 95.4 and 235 years. At baseline it imports 2.94e17 kg for factory growth and consumes 0.0979% of Mercury as modeled ore plus local factory mass. Mirror recovery is assumed to be 10% by mass. Station rows use a mass-equivalent throughput and count local feedstock at finished mass. Station fabrication, commissioning, startup transit and access to power and imports are unresolved. The non-replicating seed sustains at most 250 t of active mirrors.

The supply and commissioning sensitivity stages station mass equivalents first, then builds an availability-adjusted mirror stock of 2.8418968841411883e+19 kg and replenishes it through checkout. With 99999999999.99998 kg/s finished output from the tight ore scenario, maximum active stock is 1.57788e+19 kg and commissioning is unreachable. The relaxed ore scenario allows 300000000000.0 kg/s and reaches station-equivalent completion at 924.0750710025955 yr, mirror readiness at 927.0768802700314 yr and checkout completion at 932.0768802700314 yr. Both retain the factory import cap from params. The staged sensitivity uses mirror-rate station mass equivalents and excludes actual fabrication, receiver and heat constraints.

All industrial growth and maturity assumptions are UNVERIFIED. The exponential results show how strongly the timeline depends on closely spaced replications and timely imports. The surface-power comparison in Note 06 precludes interpreting these dates as a closed build schedule.

[Outputs](../calcs/out/07_build.json) · [Archived doubling assumption](../archive_compute_v1/params.yaml) · [Armstrong and Sandberg §4](https://doi.org/10.1016/j.actaastro.2013.04.002)
