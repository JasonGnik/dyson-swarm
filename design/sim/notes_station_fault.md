# V3 paired-jet shutdown and restart

Use one station with independently isolatable primary/return pairs, a hardwired trip in both directions, and an isolated spare return bank. On a feed or power loss, drop both jets and coast. The screening runs pass all 11 cases for each of R and R0 with a 1 ms full-bank skew allowance and an additional return power allocation of 20%. This qualifies the trajectory under the modeled force history. End-to-end timing, startup matching, sensing, beam disposal, and accelerator hardware still need qualification. Baselines come from [the engine ledger](../calcs/out/02_engine.json), [the case ledger](../calcs/out/03_cases.json), and [project constants](../params.yaml).

## Fault envelope

The station uses inverse-square solar gravity and a fixed dry mass. The thrust transient lasts through the specified effective trip or sensor response time. Once cleared, surviving pairs hold the derated primary thrust and use return trim to track a 600 s gravity-compensated capture trajectory. Failed pairs shed their fractions of both flows and baseline power. The independent spare bank remains powered in the screened partial losses. Full feed recovery includes a 100 s linear matched ramp, then capture. Return power uses the relativistic kinetic power–momentum relation at the available hydrogen flow. Geometric interception uses the beam centerline and the solar photosphere. Peak displacement, capture demand, and intercept are sampled. The calculation assumes exact measured restart state, exact matched thrust during the ramp, and ideal tracking once capture begins.

| Screened transient | R peak displacement | R0 peak displacement |
| --- | ---: | ---: |
| One of ten return modules trips, paired primary follows in 1 ms | 10.65 km | 2.36 km |
| Two of ten return modules trip together, paired primaries follow in 1 ms | 21.29 km | 4.71 km |
| 1% primary surge, cleared in 100 ms | 106.49 km | 23.58 km |
| 1 mrad return pointing bias, cleared in 100 ms | 10.65 km | 2.36 km |
| Both off for 1 s, including ramp and capture | 0.33 km | 0.33 km |
| Both off for 60 s | 0.83 km | 0.83 km |
| Both off for 1 h | 259 km | 259 km |
| All return thrust lost 1 ms ahead of primary, then 1 h off | 3,609 km | 1,001 km |
| All primary thrust lost 1 ms ahead of return, then 1 h off | 3,092 km | 484 km |

The largest ray impact parameter in the screened cases is 59,839 km, or 8.60% of the photospheric radius. A persistent 1 mrad bias fails the one-hour screen. The 100 ms response includes clearing the fault, including any steering or cutoff delay. The slew constraint covers the matched startup and capture commands. Fault steps and clearance are idealized force transitions. The 1% surge is imposed as a transient disturbance even where the nominal bus could not command it.

At 0.4 AU, solar gravity is 0.0371 m/s². The dry station sees nominal jet accelerations of 898,217 m/s² in R and 198,876 m/s² in R0. A one-module dropout gives approximately `P/(N m)` of inward acceleration for the trip interval, adding `P tau/(N m)` of speed and `P tau²/(2 N m)` of displacement. The residual speed during a long coast dominates the full-bank skew case. With both jets off from rest, the photosphere is reached at 16.326 d. The trajectory crosses the 10,000 km displacement limit after 6.45 h, and the latest symmetric feed restoration for the specified ramp and capture is 6.42 h. A 16.3-day wait leaves the station near impact and fails the displacement screen. The unprotected return-loss comparison reaches the photosphere in approximately 363 s (R) and 771 s (R0) in the Newtonian diagnostic. The late impact states have relativistic speeds and those impact times are approximate. The station exits the operational envelope much earlier.

### Sizing limits

- **Module count.** Ten active pairs is the minimum for the assumed service target of retaining at least 90% of nominal primary thrust after any single pair loss. The 10% correlated active-pair fault gives the same count at ten pairs. The two-pair stress test retains 80% thrust. Each isolated spare has the return power rating of one nominal active module. The plant must route flow from healthy pairs through the spare bank as needed.
- **Timing.** The maximum full-bank elapsed trip skew that passes a one-hour coast and restart is 2.91 ms in R and 13.13 ms in R0. Faster is better. The default is 1 ms, including any residual beam or force decay at the station. With full feed and immediate recovery on fault clearance, the surge and pointing sensor-delay limits are about 9.12 s in R and 37.65 s in R0. The modeled correction uses independent sensing and a 100 ms target. Shared faults that disable the isolation path or corrupt all position estimates fall outside the screen.
- **Power.** The modeled minimum additional return power at the chosen timings is 0.0143% in R and 0.0181% in R0, measured against nominal return kinetic power. These are trim-only minima with working interlocks and no hardware derating. Continuing at +1% primary thrust in R would require 8.04% additional return-budget-equivalent power on the shared bus. R0 would first need another 2.40e23 W on its primary bus. The recommended surge response cuts the excess primary thrust. The 20% allocation funds two installed spare return modules and supplies reserve independent of the active pairs.

### Storage and feed bridge

This comparison sizes an ideal hold at nominal thrust through each dropout. Pure power dropout assumes feed is available. A true inlet dropout also needs the gross feed buffer below and a usable source of both species. Energy storage alone supplies no mass. The zero-motion bridge result is conditional on uninterrupted nominal jet forces. Every bridge fails the fixed dry mass budget on energy storage alone. Estimates use 3 kJ/kg for SMES, 100 kJ/kg for flywheel, and 10 kJ/kg for capacitor as **UNVERIFIED** sensitivity assumptions, with perfect discharge efficiency and no conversion hardware. The table shows the lightest of those assumptions.

| Case and duration | Usable energy | Flywheel mass | Gross feed buffer |
| --- | ---: | ---: | ---: |
| R, 1 s | 2.80e26 J | 2.80e21 kg | 7.68e13 kg |
| R, 60 s | 1.68e28 J | 1.68e23 kg | 4.61e15 kg |
| R, 1 h | 1.01e30 J | 1.01e25 kg | 2.76e17 kg |
| R0, 1 s | 1.59e25 J | 1.59e20 kg | 6.63e13 kg |
| R0, 60 s | 9.54e26 J | 9.54e21 kg | 3.98e15 kg |
| R0, 1 h | 5.72e28 J | 5.72e23 kg | 2.39e17 kg |

Required discharge power equals the nominal total kinetic power, 2.80e26 W in R and 1.59e25 W in R0. Even a 1 s return-only buffer would weigh 7.01e20 kg in R and 3.97e19 kg in R0 under the flywheel assumption, and would still need hydrogen. Adopt zero propulsion storage and provide separately sized safety-control power. Its load and hold-up time require hardware inputs.

## Hover alternatives

- **Statite assist.** A normal, perfectly reflecting sail carrying half the dry weight needs 3.27e16 m² at the 0.4 AU design flux. The supported force is 1.85e12 N, just 2.06e-8 of the R jet thrust and 9.32e-8 of R0. This halves initial coast acceleration in the ideal sail case while barely changing any asymmetric jet transient.
- **Displaced orbit and gravity tractor.** At a cone angle of 30° from the polar axis at fixed 0.4 AU solar distance, the horizontal component of gravity supplies centripetal acceleration. Vertical support consumes 3.21e12 N continuously and the period is 92.4 d. The gravity pull on the Sun averages to 3.21e12 N along the axis. For a tug powered by an external momentum exhaust, account separately for its reaction and where the exhaust lands. A sunward return jet carrying the primary momentum yields an axial solar push of approximately `P cos(30°)`, 7.78e19 N in R or 1.72e19 N in R0. Transverse contributions average over a turn. If the orbiting jet system loses only one bank, the axial support remains tiny relative to the imbalance.
- **Station ring.** Four equally loaded stations around that cone give the same net axial push as the orbit-average at the same total throughput. One station shutting down removes 25% of the axial push and produces transverse thrust of `P sin(30°)/4` until the ring is rebalanced or the other stations are derated. Every station needs its own paired trip. Four separately qualified copies of the ten-pair topology would require 40 active pairs plus local spares, with loads scaled to the station throughputs. Redundancy protects aggregate service and each local trip protects its own station.
- **Magnetic or beam coupling.** Local self-sensing coupling could help clear a pair without central communications. Validate the sign of feedback, propagation time, saturation, and the path that safely dissipates residual beam momentum after feed or power failure. Treat coupling as a candidate interlock implementation.

## Calcs handoff

```yaml
n_modules: 10
spare_return_modules: 2
return_power_margin: 0.20
trip_latency_s: 0.001
sensor_latency_s: 0.10
throttle_slew_per_s: 0.01
storage_energy_J: 0
storage_mass_kg: 0
station_count: 1
added_return_power_W:
  R: 1.40147371e25
  R0: 7.94955345e23
added_mass_kg:
  propulsion_storage: 0
  spare_accelerators_switchgear_and_safety_controls: null
safe_mode:
  - Trip the paired beam on loss of either module and derate to healthy pairs.
  - Inhibit both banks locally on loss of feed, bus, or trustworthy sensing.
  - Coast with both jets off while tracking station position and velocity.
  - Verify feed, reserve power, pointing, and local matched-thrust interlocks before enabling either jet.
  - For the one-hour qualification, start the matched ramp within one hour, observe the measured state, then capture.
  - For longer outages recompute the restart envelope from the measured state.
```

The added power is usable kinetic power at the accelerators. Added hardware mass, primary/control routing, electrical losses, and waste heat require a new design budget. The model treats local forces as shutting down at the effective trip time, so any continuing impingement from material already in flight must be included in the interlock design. Solar acceleration feedback is negligible on these station trajectories. The momentum check explicitly includes the Sun and the material in flight or escaping. Modeling of finite beam width, module dispersion, sensor estimation, beam abort hardware, and loss of the reserve bank remains open. [Simulation data](out/station_fault.json) · [Fault and storage plot](out/station_fault.png)

Run with `.venv-dyson/bin/python -B sim/station_fault.py`. The optional `--inputs` JSON accepts `cases.R`, `cases.R0`, and `architecture` field overrides. Use `--bridge-s` to add a storage sizing point.
