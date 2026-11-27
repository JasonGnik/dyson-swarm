# Recomputed bounds

Times are ideal straight-line kinematics, accelerate-only / accelerate+brake in Myr,
at fixed acceleration from the beginning. Neither steering feasibility nor source duration is implied.
Fixed reference rows repeat their amplitudes. Last rows give inventory, pulse, energy or cruise figures independent of the column’s available swarm power.

| Engine or reference | Governing acceleration | ε=0.1 (m/s²) | 4.37 ly (Myr) | ε=1 (m/s²) | 4.37 ly (Myr) | Simulation constraint |
|---|---|---:|---:|---:|---:|---|
| One-sided photon beam | εL/(Mc) | 6.42e-14 | 36 / 50.9 | 6.42e-13 | 11.4 / 16.1 | Neptune screen; below 1 Myr limits |
| Selected-cap photon ceiling | (2−ε)εL/(Mc) | 1.22e-13 | 26.1 / 36.9 | 6.42e-13 | 11.4 / 16.1 | Neptune screen; below 1 Myr limits |
| Shkadov, 90° cap, fixed emission | 0.9 min(ε,½)L/(2Mc) | 2.89e-14 | 53.6 / 75.8 | 1.44e-13 | 24 / 33.9 | Neptune screen; statite support |
| Project S hardware (fixed reference) | a_S at reference geometry | 2.25e-13 | 19.2 / 27.2 | 2.25e-13 | 19.2 / 27.2 | Neptune screen; statite support and comet history |
| Cold solar ejecta | εL/(M w) | 3.12e-11 | 1.63 / 2.31 | 3.12e-10 | 0.516 / 0.73 | Lift implementation; Neptune |
| He→C ideal fusion feed | εL p_eff/(M b) | 1.09e-09 | 0.276 / 0.39 | 1.09e-08 | 0.0872 / 0.123 | Lift; Neptune |
| H→He ideal fusion feed | εL p_eff/(M b) | 3.6e-09 | 0.152 / 0.215 | 3.6e-08 | 0.048 / 0.0679 | Lift; Neptune; reactor unverified |
| Retired R He-pusher | (ε/0.1) a_R | 4.52e-11 | 1.36 / 1.92 | 4.52e-10 | 0.429 / 0.606 | Optical lift; hover; Neptune |
| Caplan Eq. 7 all-stream | εL (0.004c)/(M b) | 1.21e-10 | 0.828 / 1.17 | 1.21e-09 | 0.262 / 0.37 | Optical lift; Neptune; coupling unclosed |
| ISM ideal passive reflection | 2 ρ A V²/M | 2.82e-16 | 542 / 767 | 2.82e-16 | 542 / 767 | Neptune screen; flow direction and speed vary |
| ISM ideal powered collector | q(V+p_out/kg)/M | 4.59e-13 | 13.4 / 19 | 1.57e-12 | 7.26 / 10.3 | Neptune; capture and coupling unclosed |
| Neptune, 1 Myr Alpha Cen screen | project trajectory limit | 2.32e-12 | 5.98 / 8.46 | 2.32e-12 | 5.98 / 8.46 | At criterion for specified history |
| Neptune, 1 Myr polar screen | project trajectory limit | 4.45e-11 | 1.37 / 1.93 | 4.45e-11 | 1.37 / 1.93 | At criterion for specified history |
| Oort gentle screening reference | project trajectory reference | 2e-14 | 64.4 / 91.1 | 2e-14 | 64.4 / 91.1 | Comet-history screen |
| Finite body ejection | Δv ≤ m u/M retained | Inventory limited | See coast estimates in JSON | Inventory limited | See coast estimates in JSON | Planetary scattering; comet loss |
| Starshot sail | Photon reflection; modeled pulse | 200 GW peak | 21.85 yr flyby / — | 200 GW peak | 21.85 yr flyby / — | None of the stellar-engine constraints |
| Generation ship illustration | E ≥ (γ−1)mc² for acceleration | 4.49e+21 J | 437 yr cruise / — | 4.49e+21 J | 437 yr cruise / — | None of the stellar-engine constraints |
| Raise Earth’s orbit | GM☉m⊕(1/r₀−1/r₁)/2 | 8.63e+32 J | — | 8.63e+32 J | — | Planetary flyby and resonance risks |

## Inventory and budgets

The figures below use the units printed with each entry.

- mirror β = 0.242. Masses in kg for ε = 0.01, 0.1, 1.
  - 0.1 AU — 1.69e+17, 1.69e+18, 1.69e+19
  - 0.4 AU — 2.7e+18, 2.7e+19, 2.7e+20
  - 1 AU — 1.69e+19, 1.69e+20, 1.69e+21

- PV β = 0.00264. Masses in kg for ε = 0.01, 0.1, 1.
  - 0.1 AU — 8.16e+18, 8.16e+19, 8.16e+20
  - 0.4 AU — 1.3e+20, 1.3e+21, 1.3e+22
  - 1 AU — 8.16e+20, 8.16e+21, 8.16e+22

- He_to_C Δv in km/s for 0.1%, 1%, 10% feed — 10.82, 108.7, 1139.
  - Ideal lift time at ε=0.1 in Myr — 0.314, 3.14, 31.4
  - Ideal lift time at ε=1 in Myr — 0.0314, 0.314, 3.14

- H_to_He Δv in km/s for 0.1%, 1%, 10% feed — 35.73, 358.9, 3762.
  - Ideal lift time at ε=0.1 in Myr — 0.314, 3.14, 31.4
  - Ideal lift time at ε=1 in Myr — 0.0314, 0.314, 3.14
- Kuiper belt — recoil 0.000394 m/s at 6.66 km/s terminal speed.
- Inner Oort subset — recoil 0.012 m/s at 0.596 km/s terminal speed.
- Jupiter — recoil 17.6 m/s at 18.5 km/s terminal speed.

See BOUNDS.md for assumptions and sources. Full numerical details are in bounds.json.
