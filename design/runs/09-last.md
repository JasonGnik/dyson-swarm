1. Reconciled all eight subsystems in [params.yaml](/workspace/dyson-swarm/design/params.yaml) and documented the design and decisions for Jason in [DESIGN.md](/workspace/dyson-swarm/design/DESIGN.md).
2. Phase 1 uses Earth-launched compute clusters at **1 AU**, delivering **1 TW useful** from **1.031 TW collector DC** over short wired links.
3. The fleet uses **6.48 million 50 m collectors** at **0.29 kg/m²**, with **16,210 km²** of projected aperture.
4. Collectors, compute and radiators total **9.07 billion kg** of modeled payload, or **181,327 Earth launches**.
5. The five-year collector service window requires about **45,300 launches per year** to commission Phase 1. The **50,000/year** surge case reaches 1 TW in **14.6 years**.
6. Phase 1 startup energy is **9.97 EJ**, equivalent to **115 days** of output at 1 TW.
7. The **100 t Mercury seed** uses **42 Earth launches**, arrives around **year 12**, and reaches the deployed pilot around **year 33.5**.
8. At **0.55 AU**, the **1% capture** case needs **2.48 × 10²⁰ kg** of active collectors. Its **184-year** growth estimate omits a surface-power shortfall of roughly **100,000×**.
9. The **99%** case exceeds modeled Mercury mantle inventory by about **92×**. Full capture remains undated. [Integrated budgets](/workspace/dyson-swarm/design/calcs/out/09_integration.json) · [Timeline](/workspace/dyson-swarm/design/calcs/out/09_timeline.png)
10. **`make all` passed** and every regenerated artifact matched its checksum. CAD re-import validated **14 solids**. The `make evals` target was added and left unrun.