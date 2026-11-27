# Next phase: a physics simulation that tests the actual design (scope only, not built)

Goal: stop trusting hand formulas. Fly the real 50 m collector, and a patch of the swarm, in simulation, and see whether the numbers in DESIGN.md hold. Each module has a pass/fail test tied to an eval, and the evals call the simulator instead of formulas.

| # | Module | What it simulates | Pass/fail it checks | Candidate tools |
|---|---|---|---|---|
| 1 | Structure | The membrane plus booms as a finite-element / mass-spring mesh under preload, sunlight pressure (~4.5–9 µPa at 1 AU, absorbing to reflecting) and thermal gradients | Wrinkle and flatness limits, boom buckling margin, first vibration modes vs control bandwidth | Python FEM (scikit-fem) or a Rust mass-spring mesh; geometry from `cad/collector.step` |
| 2 | Attitude and orbit | A 6-DOF rigid body with solar radiation pressure on each facet (absorbed plus specular), vane control law, Sun-pointing slews, SRP orbit perturbation ≈0.44% of solar gravity for the selected 0.29 kg/m² collector (≈0.019 N at 1 AU) | Pointing error < spec, recovery from tumble, vane-only station-keeping holds the 250 m keep-out | Rust (nalgebra) or numpy RK45; reuse the IKAROS-style RCD model |
| 3 | Thermal | Node network across film, cells and booms; eclipse and shading transients; hot spots | Cells stay below the temperature cap, boom differential expansion stays in bounds, radiator loop holds 350 K | Lumped-node solver (numpy/scipy) |
| 4 | Swarm dynamics | N = 10³–10⁵ collectors in rings with Sun gravity, Mercury/Venus/Earth perturbations and SRP; conjunction screening; a fragmentation event | Conjunction rate vs keep-out, no cascade after one breakup, shading loss vs the 08 estimate | Rust N-body/Kepler propagator (the earlier "swarm-score" CLI idea) plus ray-cast shading; Bevy viewer optional |
| 5 | Beaming and data link | Gaussian/Airy beam propagation, pointing jitter, atmosphere, receiver capture; optical data link budget | Delivered fraction matches the 04 efficiency chain; jitter budget; safety flux limit | numpy FFT beam propagation |

Build order: 2 → 4 → 3 → 1 → 5. Attitude under sunlight pressure and swarm collisions are the most decisive and the easiest to start with.

Deliverables: a `sim/` folder, each module a CLI (JSON in, JSON out); `evals/run_evals.py` gains "sim" checks; plots and short videos for the X/site.

Agent angle (optional): once the sims are CLIs, Jason's own agent loop can propose collector or ring changes and the sims verify them. That's the generator-verifier pattern on a real design.

First weekend: the 6-DOF attitude sim of one collector with vane control. Show it holding Sun-pointing within the spec, and recovering from a 10° upset.
