# Dyson swarm + stellar thruster

An open engineering design study by Jason King: a Dyson swarm around the Sun, and a stellar thruster that slowly
moves the whole solar system. Every number is meant to come from physics calculations, simulations, CAD and
primary sources, checked by automated evals and an adversarial reviewer. The design work is done by OpenAI
Codex agents, coordinated by a lead Codex agent (see `harness/`).

## The two machines
- **Swarm satellite**: a thin-film solar collector about 52 m across, about 961 kg, orbiting at 0.65 AU, that powers
  an attached computer. Billions to trillions of them make the swarm.
- **Stellar thruster (Case S photon statite cap)**: a huge cap of 1 km mirror panels floating on sunlight over the
  Sun's north pole at 0.688 AU. Sunlight leaves the Sun lopsided, which pushes the Sun (and the planets with it)
  by about 2e-13 m/s^2, enough to cover roughly a light-year every 10 million years.

## Layout
- `design/` calcs, sims, CAD (`design/cad`), evals (`design/evals`, `design/swarm/evals`), engine (`design/engine`)
- `research/` literature notes, alternatives, the Caplan-thruster error analysis
- `harness/` lead-agent prompt, worker roles, living spec, pass/fail requirements, progress log
- `.codex/agents/` the Codex worker roles

Large CAD meshes and exports over 10 MB are not committed; they regenerate from the CAD scripts.
Factory and base files (Moon, Mercury) are an earlier archive and are no longer being extended.

Status: research design, not flight hardware. Open problems are listed in `harness/state/requirements.json`.
