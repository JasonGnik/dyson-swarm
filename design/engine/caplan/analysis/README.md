# Reproduce Run D

The active case has independent orbit, cloud and CAD evidence. The controlling results are the conditional engineering verdict and the flight-admission verdict in the gate. The physical equations and open questions are in the design. [Run D design](../DESIGN.md) · [Run D gate](../exports/gate_D.json) · [Assumption register](active_assumptions.json)

Run these commands from the repository root. The first block uses the shipped numerical and STEP evidence. Each generating stage publishes complete files by atomic rename. A process that stops between publication of the design and the playback profile can repeat the publication step. Gate D checks consistency between both branches. It returns a nonzero code for a failed engineering check and records physical unknowns separately in the JSON.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
p=design/.venv-dyson/bin/python
c=design/engine/caplan
"$p" -B "$c/analysis/active_profile.py"
"$p" -B "$c/analysis/gate_D.py"
"$p" -B -m pytest -q -p no:cacheprovider "$c/analysis/test_active.py" "$c/analysis/test_future.py" "$c/analysis/test_ladder.py"
```

To repeat the underlying calculations, run the blocks below and then repeat publication, gating and tests. Each orbit or cloud file is a restart point. The belt replay uses REBOUND 5.2.3's native drift. The planet integrator uses DOP853 with a compiled Newtonian and leading solar 1PN right-hand side. The individual epochs are independent local initializations of the same original-mass reference model.

```bash
for stage in departure refinement brake arrival outage passive
do
  "$p" -B "$c/analysis/active_planets.py" "$stage" || break
done
"$p" -B "$c/analysis/active_secular.py"
"$p" -B "$c/analysis/active_belt.py"
for stage in coarse fine background belt
do
  OMP_NUM_THREADS=4 "$p" -B "$c/analysis/active_cloud.py" "$stage" || break
done
```

For the CAD exchange, the three STEP products are in millimetres. Each is reopened as an assembly. The contact audit traverses the actual mating pairs and compares solid volume against the stock recipes. The mesh stage tessellates reopened solids into true metres. The packer decodes the compressed views and runs Khronos validation. The historical GLBs supply the original scene indices when appending the new scenes. The final three scene names are `polar_relay`, `planet_trim` and `comet_shepherd`. The CAD file contains representative articles for a distributed installation. The cloud receiver films and the planet rings are dimensioned separately in the engineering case.

```bash
"$p" -B "$c/cad/active_hardware.py"
node "$c/cad/active_exchange.cjs"
```

**Handoff to the live simulator.** Read `profiles.active` from the shared simulation export. Integrate its signed acceleration linearly in time and separately evolve the source masses. Use the supplied first-leg axis once. The convention for `signed_force_N` includes the solar counterimpulse of the rocky planets' optical drives. Applying both that force and the rocky forces as external material recoil would overcount momentum. The reference evaluator accepts SI positions and velocities in translating axes, and inertial-axis gravity from the driven and unforced models. It returns one net external acceleration vector per body. It supports the eight-system representation and the separate Earth and Moon. The coast requires continued trim and cloud power. Show the stated geological and biosphere uncertainties beside the flight clock. [SI evaluator and export builder](active_profile.py) · [Simulation contract](../exports/sim_params.json)

**Historical replays.** Four original C exports referenced by the Run C evidence manifest are preserved under the Run C snapshot, along with the two original Python sources that subsequently needed a profile-aware reader or writer. Existing station scenes keep their former indices. After regenerating the older station CAD, run the D exchange stage again to append the D scenes. [Run C snapshot](../exports/run_C/) · [Historical gate](../exports/gate_C.json)

# Reproduce Run C

Start with [the design](../DESIGN.md). The current geometry and the `future` branches in the engineering, swarm and simulator exports describe the same bank. The top-level Run A fields retain their original values. Its CAD, original exports and byte-exact source evidence are under [run_A](../exports/run_A/). The simulator’s existing six profiles retain their own geometry selection. The [conditional gate](../exports/gate_C.json) evaluates the future case. Flight admission and a demonstrated globally fastest safe time are separate fields.

The standalone `outflow_working` branch has its own escaping-flow, solar-mass, trim-light and Earth budget. It has a polar source and no station mesh. The shared schedule integrates natural and engine mass loss independently for each branch. The two eight-planet replays use their own mass histories, actuator ratings and Jovian extraction. They share an acceleration history in the fixed-GM cloud study. The mission-specific trim powers rate the normal force at P/c from paired 45° beams. `previous_optical_rating_W` traces the former 2Fc rating. The swarm exports also compare required projected aperture with the retained collector-v2 stock before adding any beamer. [Architecture audit](../ASSUMPTIONS.md) · [Orbit and optical sizing](future.py) · [Standalone outflow](outflow.py)

## Replay

Run from the repository root using the existing design environment. The first block uses shipped CAD and comet evidence. The engine calculation and planet propagator use one BLAS thread each. The two tests cover Run A, Run C, the signed trajectory, fuel and coolant ledgers, and published evidence.

```bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=design/.venv-dyson/bin/python
c=design/engine/caplan
"$p" -B "$c/analysis/future.py"
"$p" -B "$c/analysis/future_planets.py"
"$p" -B -m pytest -q -p no:cacheprovider "$c/analysis/test_ladder.py" "$c/analysis/test_future.py"
"$p" -B "$c/analysis/gate_C.py"
```

For a native rebuild, run these stages in order, then repeat the replay. Each STEP is written to a partial filename and reopened. The complete bank is authoritative for mass, connectivity and GLB generation. The field scene reads the working population from the engineering export. Pass `--future` at each CAD entry point.

```bash
"$p" -B "$c/cad/exchange_caplan.py" --future
"$p" -B "$c/analysis/future.py"
"$p" -B "$c/cad/modules_step.py" --future
"$p" -B "$c/analysis/clearance.py" --future
"$p" -B "$c/cad/meshes.py" --future
```

The cloud study runs independently of CAD. These commands reproduce the evidence used for admission. Each job writes its JSON only on completion. Run sequentially on a memory-limited machine. The backward estimator compiles the project’s Kepler kernel against the installed REBOUND 5.2.3 library in a temporary directory inside this analysis directory. The forward and backward methods use separate Sobol scrambles. The two refinements change both sample size and step size.

```bash
export OMP_NUM_THREADS=4
"$p" -B "$c/analysis/cloud_flux.py" --accel 1.8e-14 1.85e-14 1.9e-14 2e-14 --power 14 --step 2000 --first-years 5000000
"$p" -B "$c/analysis/cloud_flux.py" --accel 1.8e-14 1.85e-14 1.9e-14 2e-14 --power 15 --step 1000 --first-years 5000000
"$p" -B "$c/analysis/cloud_flux.py" --working --power 12 --step 4000
"$p" -B "$c/analysis/cloud_flux.py" --working --power 14 --step 2000
"$p" -B "$c/analysis/cloud_history.py" --working --power 14 --step 4000 --name working_cloud_forward.json
export OMP_NUM_THREADS=1
"$p" -B "$c/analysis/gate_C.py"
```

## Equations and independent checks

- **Fusion and conversion.** Use measured 100 keV thermal reactivities. For equal D and ³He densities, the principal reaction rate is n²⟨σv⟩V. The identical-particle D–D rate includes a factor ½ and splits between its branches. The D–T rate consumes the tritium side product in steady state. Subtract neutron energy, bremsstrahlung, unrecovered synchrotron emission and net plasma end losses before applying direct conversion. The adopted 2 T density-weighted core field and 85% radiation recycling are consequential. At 100 keV the model multiplies the leading bremsstrahlung formula by 1.6. A kinetic/radiative equilibrium calculation must establish both assumptions. Direct conversion acts on organized charged energy. The refrigerator separately pays work to move heat from 300 K to the 500 K secondary sink at half Carnot COP. [Plant calculation](future.py) · [Technology evidence](future_assumptions.json)
- **Mass and recoil.** Add reopened dry mass, operating lithium, hot plasma, bulk buffers, one day of D and two plant reserve accounts. The inward primary recoil and weight balance the outward return reaction, intake momentum and reserved light pressure. Solve this linear momentum relation together with both quadratic jet powers. At the upper support mass, the primary just reaches solar escape speed and its thrust at infinity vanishes. With the plant off, the paired pole turns incoming bound feed through nearly 180° with 98% speed retention. Trimming the common acceleration term in the standby fountain requires under a micronewton per train. Finite heliocentric travel of material makes a real handover less sharp. [Station balances](../exports/caplan_design.json)
- **Heat.** U-tube volume from STEP and the independently dimensioned annular cross section give wetted length, installed lithium and actual emitting circumference. Count the curved emitting surface once. Charge solar absorption on its projected silhouette. Bound capacity at the minimum wall temperature using εσT⁴ times the sky factor. The two hydraulic pressure drops, pump efficiency, membrane and Euler stress, 0.30 mm tungsten face, assumed 1.2 mm support pitch and forced-convection film are separate checks. The 0.35 MPa plant-branch allowance gives 1.85 MPa maximum in the hot barrel. Fine branch porting, cassette supports, refrigeration internals and radiation shields use mass reserves. Native mates check registered B-rep contacts and bores. Full interference, deformed state, local joints, radiation damage and creep need physical qualification. [Native module index](../exports/module_exchange.json)
- **Feed.** Launch each kg for GM/R − GM/r + vᵢ²/2 plus ionization. Radial arrival at 60 km/s lies below the local escape speed. Budget useful work for both supported poles and all fallback. Enriched acceptance area divided by allocated area, multiplied by throughput, determines system capture. The pressure test uses B²/(2μ₀) and the magnetic mirroring test uses sin²α ≤ B_outer/B_throat. Neither establishes collimation, charge closure or the absence of off-axis escape. Incident guided momentum and the returned H impact are internal transfers. Credit only escaping momentum, and reserve thrust authority for a measured radiation dipole. [Swarm power ledger](../exports/swarm_requirements.json)
- **Fastest time for the selected limits.** Let t₀ = 5 Myr and a₀ = 1.8 × 10⁻¹⁴ m/s². After commissioning, x₀ = a₀t₀²/2 and v₀ = a₀t₀. At full acceleration a, the remaining distances to peak speed V and then to rest sum to (2V² − v₀²)/(2a). Thus V² = a(D − x₀) + v₀²/2. Add the commissioning interval, (V − v₀)/a and V/a. Saturating the respective ceilings maximizes attainable velocity before the unique switch to braking. Immediate reversal and uninterrupted duty are design assumptions. The 91.12 Myr constant-ceiling clock is a lower bound within this envelope. The 91.59538 Myr history passes the separate commissioning screen. Sampling and exposure policy limit any broader optimum claim. [Schedule](schedule.py)
- **Time-dependent dispatch.** For each event use its signed acceleration and the **first-leg** direction. With level u = |a|/a_cap, k = cruise exported mass rate / initial system mass, b = natural loss rate / cruise exported mass rate, propagate the mass fraction as R_next = R + (R + b/u) expm1(−ku Δt). Active train count is uR times the cruise count at reference mass. Remaining installed trains use support-only fountains. `signed_force_N` describes the event instant. Use evolving F = Ma between events and apply the sign once. At each epoch, reduce the local primary speed as solar gravity weakens, holding the speed at infinity fixed. Re-solve the hydrogen return impulse and send the modest kinetic surplus to the hot loop. The last event carries positive support power at zero translational thrust. [Seven profile selections](../exports/sim_params.json)
- **Planetary trim.** With slow solar mass loss, untreated semimajor axes scale as 1/M and leading mutual precession frequencies as M. Thousands of secular cycles accumulate a phase error. Hold a/a_free = (M/M_free)^(−⅓) to preserve the Newtonian frequency scale 1/√(Ma³). The circular tangential acceleration magnitude is v|d ln(M/M_free)/dt|/3. Superpose first harmonics in radial and normal acceleration to correct eccentricity and plane rates. For a desired linear rate use a peak amplitude 2v times its magnitude, reflecting the orbital average of a squared sinusoid. Budget the sum of amplitudes by planet, including differential relativistic perihelion precession and the leading Jovian-mass perturbation. Propagate 2% uncompensated residual through the full mission and post-cutoff hold. These are averaged actuator requirements. A distributed gravity-tractor controller, orbital phasing and link duty remain engineering assumptions. [Secular solver](future_planets.py) · [Planet results](../exports/planetary_screen.json)
- **Oort eligibility.** Require an approximate paired one-sided 95% upper t bound on drive incidence minus twice control to be negative, independently for two targets and two cuts. Apply the requirement both through initial commissioning and over the mission plus two Myr. Use the backward first-perihelion estimator for rare flux and the independent forward ensemble for operational stripping. Higher-amplitude trials and refinement disagreements are retained. Absence of a sampled stripped object establishes a finite-ensemble result. The assumed distribution, restricted tide, common escape radius, mean-flux contract and absence of encounters delimit the claim. [Original method](../../../../research/novel/C_oort/RESULT.md) · [Working exposure](../exports/working_cloud_flux_2e-14_14_2000.json)

## Archived Run A engineering notes

Run A delivers a geometric exchange package, analytic operating envelopes, and a physical admission decision. The admitted thrust of the active hardware is **zero**. The six comparison profiles remain available as explicit assumptions. Start with the [plain-language design](../DESIGN.md) and the [gate results](../exports/run_A/gate_A.json).

## Rebuild from the repository root

Use the design virtual environment and the existing v2 meshoptimizer and Khronos validator. The native exporter writes XCAF STEP in millimetres. Its reader validates each unique solid and every instance transform. The mesh exporter uses the reopened masters. Each command below can run independently after its inputs exist. For an interrupted native audit, add `--reuse` to the first command to validate the previously written station STEP against the current hardware source.

```bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=design/.venv-dyson/bin/python
c=design/engine/caplan
"$p" -B "$c/cad/exchange_caplan.py"
"$p" -B "$c/analysis/ladder.py"
"$p" -B "$c/cad/modules_step.py"
"$p" -B "$c/analysis/clearance.py"
"$p" -B "$c/cad/meshes.py"
"$p" -B -m pytest -q -p no:cacheprovider "$c/analysis/test_ladder.py"
"$p" -B "$c/analysis/gate.py"
```

The numerical calculation and gate together take seconds with the shipped artifacts. Geometry generation and fit checks take longer. The CAD modules import the existing v2 millimetre stock recipes, XCAF writer/reader, exhibit tessellator, quantizer and meshopt packer. Temporary mesh files live under the new CAD directory. STEP, BOM, fits, standalone parts, GLBs and exploded poses share a source STEP digest. [Native exporter](../cad/exchange_caplan.py) · [Mesh exporter](../cad/meshes.py) · [Source and unit ledger](../exports/run_A/caplan_design.json)

## Equations and accounting boundaries

1. **Trip.** For fixed initial inertia M, distance D and force F, the full-thrust clock is T = 2√(MD/F). Peak speed is FT/(2M). The position is at D/2 at reversal. The live inertia adds the JPL mass parameters of the eight planetary systems to solar GM before dividing by G. For fixed mass loss q and F = qU, the rocket integration gives Tᵥ = T − D/U and reversal mass √(Mᵢ M_f), where the second mass is the final system mass. Reversal occurs at Tᵥ/(1 + √(M_f/Mᵢ)). The tests independently integrate velocity on both legs. Natural solar radiation and wind losses appear as a separate sensitivity. Gravitating system mass treats the apparatus as redistributed system stock. The common, tiny acceleration of the controlled station is included in its local force balance.
2. **Cold source.** Write b = GM/R and terminal speed u at infinity. A flow q costs q(b + u²/2) watts and exports qu times its axial cosine in newtons. Maximizing their ratio gives u = √(2b). The launch speed before gravitational slowdown is √(u² + 2b). Credit net axial export only after subtracting natural wind, symmetric outflow and fallback. Both reference cases assume symmetric net radiation at the boundary of the Sun plus apparatus. The photon term must be restored from measured angular radiation if that symmetry fails.
3. **Helium reference.** q = 0.1L/b, qₐ = q/4, qₕ = 3q/4. Set qₐv = qₕw and (qₐv² + qₕw²)/2 = 0.25 qₐQ. Here Q = 5.85 × 10¹³ J/kg. This recovers v² = 2 × 0.25 × Q × 0.75. The original clock treats all ash-mass velocities as terminal, neglects station mass and credits complete burning. In the loaded branch qₐ = qHe(1 − Q/c²). Removing one kg of helium from the star exports ash and radiated mass-energy. The trajectory uses qHe for inventory and qₐ for material jet thrust.
4. **Loaded station.** Choose +z away from the Sun, with arrival speed vᵢ = √(2GM/r). The thermalized intake contributes +qvᵢ to the station. Solve m aₛ = qₕw cₕ − qₐv cₐ − GMm/r² + qvᵢ + F_light and (qₐv² + qₕw²)/2 = 0.25 P_nuclear. The c factors are measured or assumed axial cosines. The external material thrust magnitude is qₐcₐ√(v² − 2GM/r). With identical radially oriented trains in a cap of half-angle θ the axial mean is (1 + cos θ)/2. Multiplication by the number of active trains gives the system force. For the very small common acceleration term, the single representative local solution uses the axial system acceleration. The maximum change in its projection across 5° is below 0.4% of that already tiny term. Feed binding, intake kinetic heat and return kinetic plus infall heating have separate entries. Internal gravity and return impact cannot supply additional exported momentum.
5. **Fields and composition.** Each ring must support at least the ram scale B²/(2μ₀) = qv/(πr²). The vacuum sum over eight-turn rings is B(z) = Σ μ₀NIa² / [2(a² + Δz²)³ᐟ²]. The operating current meets the highest required-to-unit-current ratio in the four chosen planes. Conductor current density uses its actual 60 × 18 mm cross section. This screen omits plasma back-reaction, radial field variation, detachment, peak tape field and cryogenic heat load. Ionization costs use 13.5984 eV per H atom, and 24.5874 + 54.4178 eV per He atom. [NIST hydrogen](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable1.htm) · [NIST helium](https://physics.nist.gov/PhysRefData/Handbook/Tables/heliumtable1.htm)
6. **Reactor.** Convert the published stellar rate fit to W/kg by multiplying its cgs coefficient by 10⁻⁴. With density ρ in g/cm³ and pure helium, ε = 5.1 × 10⁸ ρ² T₉⁻³ exp(−4.4027/T₉) erg g⁻¹ s⁻¹. Solve P = (1000ρ)Vε in SI for a uniform 1 GK thermal fill. Gas pressure p = 3nHe kT counts two electrons and one ion per nucleus. Even this screen omits photon pressure, radiation losses, ash dilution and containment mass. The 570 m³ chamber gives an 8.04 million kg fuel inventory with about 15 years of residence. The rate calculation and the assumed mass-budget jet case are selectable hypotheses with incompatible fuel inventories. [Published stellar rate application](https://doi.org/10.1051/0004-6361/201321949) · [Data and rejection threshold](../exports/run_A/caplan_design.json)
7. **Heat.** Planform area A comes from reopened fin volume divided by its physical gauge. Two faces at T reject A[2εσT⁴V_sky − αL/(4πr²)] watts. Include intake heat on the hot side and the whole 40 MW optical service input on the cold side as an upper heat load. The cold balance also charges solar absorption on the PV area. These are independent emitting-area screens. The solid-fin temperature drop for uniform areal heating Q″ over half-span ℓ is Q″ℓ²/(2kt). This optimistic constant-k screen already fails by orders of magnitude. Contact conductance, structural ribs and shields, two-phase limits, hot/cold mutual view, other nearby banks and spectrum must enter a qualified thermal model. Helium gamma escape would shift heat and dose to a new destination.
8. **Sun and small bodies.** Under slow isotropic mass loss x = M_f/Mᵢ, orbital radius scales as x⁻¹. Relaxed luminosity and Earth flux scale here as x³·⁵ and x⁵·⁵. The anisotropic component drives additional eccentricity and plane change. The external-acceleration saddle rₛ = √(GM/a) is a scale for escape. The project’s closed-lobe and secular screens use different initial conditions and time histories. The 250-year peak sampling in the additional two-leg [polar-history screen](../exports/run_A/planetary_screen.json) uses the existing v5 linear solver with both nominal and tuned frequencies. Changes are measured against an unforced twin. [Planetary study](../../../../research/novel/B_planets/RESULT.md) · [Cloud population](../../../../research/novel/C_oort/RESULT.md)

For the directional infrared calculation an equal-heat two-sided Lambertian plate contributes P|n·ŝ|/(2πd²) at Earth, where d is its actual distance and ŝ points toward Earth. Average over a 24 × 48 equal-solid-angle station grid and sample the Earth latitude range as the planet orbits. Doubling spatial resolution reproduces both seasonal extremes in the regression suite. Only the incremental fusion residual is included.

## CAD and gate coverage

The native graph has ten assembly definitions. The master recipes include machined annuli, rounded plates, pockets and bores, tapered field frames, three-point-arc condenser saddles, swept ducts, captive nuts and socket heads. The stock bill evaluates cut area, annular section, developed length or swept section times length, then applies assumed material density. The CAD mass uses actual reopened volume at the same density. The 20% carried allowance is separate from the drawing-to-stock closure. It reserves mass for controls, cryoplant, drivers, fluid, shielding and service items whose installed performance is unproved.

The fit graph measures every registered mating pair with OpenCascade. It reconstructs connectivity in each invariant subassembly and at the twelve station splices. The independent bore screen checks the central 75% of each tapered plasma bore against every candidate STEP solid. The remaining aperture, the full assembly interference matrix, welded port penetration, thread engagement, stress, thermal conductance and dynamic tolerance require further engineering. An undeformed contact with zero gap can include an interference. [Contact evidence](../exports/run_A/contacts.json) · [Bore screen](../exports/run_A/bore_clearance.json) · [Stock and CAD mass](../exports/run_A/mass_budget.json)

The automated anti-Lego checks cover shape diversity, materials, measured interfaces, hydraulic and structural paths, dimensional integrity and exploded part identity. The five-row visual rubric, 9/10 threshold and Jason’s appearance review belong to Run B. Khronos validates decoded accessors. A separate decoder checks the shipped GPU placements, quaternion norms, real 6,000 m span and per-master quantities. [Gate](../exports/run_A/gate_A.json) · [Project rubric](../../../sim/PLAN.md)

## Run B contract

| File | Consumer |
|---|---|
| [sim_params.json](../exports/run_A/sim_params.json) | Select one of six cases. Read `profiles[id].mission`, source, force, two direction vectors, speeds, rates and signed events. `active_flight_admitted` is false. The packed case and parallel ceiling inherit the unsupported thermal and fuel assumptions. |
| [swarm_requirements.json](../exports/run_A/swarm_requirements.json) | Dispatch separate lift and service customers. Gross intercepted sunlight, DC, emitted light, receiver power, losses, aperture, counts, geometry and duty are individually named. A 100 kW equivalent is an electrical feed. Sixty-four feeds serve a lift beam head. A coherent service hub serves up to 384 decks. |
| [caplan_design.json](../exports/run_A/caplan_design.json) | Inspect field, fuel, mass, heat, control and planetary calculations. Values use the units in each key. Source hashes and section provenance accompany the data. |
| [caplan_overall.glb](../exports/run_A/caplan_overall.glb) | Scene 0 contains all installed station parts using mesh GPU instancing. Scene 1 contains 384 equal-solid-angle occupation samples about the active pole’s tangent origin, each weighted with `banks_per_sample`. Treat these cells as an area-density map. Draw the actual 6 km article on selection. |
| [caplan_modules.glb](../exports/run_A/caplan_modules.glb) | Eight local-origin scenes provide reactor, outward nozzle, return nozzle, intake, separator, receiver, heat wing and frame inspection. One glTF unit is one metre. Use `extras.id` for picks and moves. |
| [Reactor](../exports/run_A/exploded_reactor.json) · [primary nozzle](../exports/run_A/exploded_primary.json) · [return nozzle](../exports/run_A/exploded_return.json) | Add `t × delta_m` to each installed node translation in scene-parent axes, before the root conversion from CAD Z-up to glTF Y-up. At t = 0 restore the installed transform. The reactor list includes a bore-inspection visibility mask. The poses are inspection offsets. |
| [Station STEP](../exports/run_A/caplan_station.step) · [module index](../exports/run_A/module_exchange.json) | Physical downloads in mm. Named leaves, material densities, stock quantities and placement matrices are in [assembly.json](../exports/run_A/assembly.json). |

Apply the signed thrust **once** to the Sun, using the live worker's existing separation of relative orbits and barycentre translation. A simple convention is signed force times the **first-leg** direction for every event. Alternatively use the two direction vectors and the positive force magnitude. Applying both sign changes at reversal would continue accelerating. Use two pole origins for braking graphics. Keep the high-warp Kepler mode's orbital phases illustrative. Show reference and physical-admission states explicitly and require measured duty, capture, spectrum, plume geometry and fault recovery for a future flight mode. [Live worker and data conventions](../../../sim/live/README.md)
