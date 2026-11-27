# Eval / review loop log

## Iteration 0 — baseline after integration (2026-11-26 12:39 CST)
- Evals: 222 PASS / 21 FAIL / 4 WARN (evals/results.md).
- Real physics FAILs: Mercury surface sunlight can't power Phase 2/3 production (~1e5x and ~6e7x short); Phase 3 mass at 0.29 kg/m² exceeds Mercury mantle ~92x.
- Other FAILs: 17 rubric (mostly no COST, DESIGN.md sections thin), missing Metzger field. WARNs: make not installed, STL not watertight, one hard-coded literal, one 403 source.
- Next: adversarial reviewer (read-only Codex) + fixer.

## Iteration 1 — review
- Reviewer 1 (evals/review-1.md): VERDICT BLOCKING_ISSUES=2 (ring keep-out inventory contradiction; inconsistent laser aperture assumptions), 15 MAJOR, 1 MINOR.
- Fixer 1 launched (Codex, background); its results are appended below.

## Iteration 1 — fixes and verification

- Evals before: **222 PASS / 21 FAIL / 4 WARN**. After: **255 PASS / 0 FAIL / 2 WARN / 3 KNOWN_LIMIT**. The remaining warnings are the CIGS DOI's HTTP 403 and the unavailable `make` command. The direct Python clean build reproduces all nine JSON outputs and the CAD artifacts.
- Blocking items 1–2: Apply the 250 m keep-out to every pair, including along-ring neighbors. Allow 50 m of displacement per unit. The reference unique-lane inventory drops to 0.0071% nominal aperture. Model laser sites as independent, incoherent filled pupils with a shared receiver footprint. The near case uses 230 pupils per site and stays below 100 kW/m² exitance per pupil.
- Mercury power (items 7–9, 11): A 0.30 MW surface seed budgets orbital power hardware, beam receivers and arrival delay. The first generation supplies 2.46 MW to Mercury. Model plant and collector retirement and separate production energies by phase. Year 151 is an unconstrained inventory screen. The heat rejection and import cases do not reach 1% within 500 years. The legacy surface-only comparisons remain explicitly logged.
- Mercury materials (items 10, 12): Screen 2, 6 and 10 g/m² films, plus supports and concentrator receivers. Carry 6 g/m² for further study. Its initial bulk feed takes about 84% of modeled mantle and still requires about 98% recovery over 50 years. The thick benchmark requires about 92 mantle inventories and remains a known limit.
- Major sizing (items 4, 8, 13–16): Add 330 K panel and heat-transport sizing with pump draw and failed-loop reserve, outbound track/shot and endpoint propellant estimates, independent control mass and twin relays, flight terminal mass, and Phase 1 launch, hardware and turnover cost comparators. The 50,000 launches/yr surge falls short of the revised service-window requirement.
- CAD and checks (items 15, 17): Keep a solid laminate envelope, clear mesh tangencies, align the diagonal tube length budget, use actual vane geometry for authority, and export Metzger's 20-year concept horizon. The STL is watertight with consistent winding.
- Deferred: Firm compute service, flight-qualified packing and commissioning, SEP rendezvous and landing, launch/receiver/return manifests, industrial heat export, local replacement supply chains, coupled optical/thermal transport, autonomous disposal and operational flight qualification. See DESIGN.md's open problems and proposed resolution tests.
- Eval correction: The factory retirement check previously applied Phase 3's specific energy to both phases. It now independently takes each phase's material model value and additionally verifies the exported design input. Added checks for ring geometry, laser exitance and peak, heat transport and Mercury bootstrap bounds. The three explicit known limits preserve the original comparisons. No checks were removed and no tolerances changed.

## Iteration 2 — review
- Reviewer 2 launched on post-fix-1 state (255 PASS / 0 FAIL / 2 WARN / 3 KNOWN_LIMIT), with extra instruction to audit KNOWN_LIMIT honesty and whether evals test the selected design.
- Reviewer 2 result (evals/review-2.md): VERDICT BLOCKING_ISSUES=2 — (1) Mercury power link: the 2,000 km max range is inconsistent with where the transmitters are; (2) power-rack cohorts charged transport energy to the wrong orbit (0.55 AU instead of Mercury orbit). 14 MAJOR, 1 MINOR. Reviewer confirmed iteration-1 blockers (ring keep-out, laser pupils) are resolved and the 3 KNOWN_LIMITs are honest but cover legacy cases; asked for acceptance checks on the selected design.
- Fixer 2 launched (Codex resume of the fixer session, background).

## Iteration 2 — selected-design acceptance

- Start from **255 PASS / 0 FAIL / 2 WARN / 3 KNOWN_LIMIT**. The clean rerun finished at **258 PASS / 0 FAIL / 2 WARN / 7 KNOWN_LIMIT**. The final statuses and numeric bounds are in results.md.
- Review items 1–3: Select 500 km circular Mercury orbit and one equatorial receiver. Derive slant range, eclipse and contact duty, spot and DC efficiency. Enforce both a projected-sunlight ceiling and a lower 1.11 GW ceiling based on the selected 100 m, one-tonne rack slots. Account for receiver losses as heat. The selected case combines landed-import and heat limits. Its first racks offer about 0.28 MW of DC and its 500-year conditional inventory is about 0.91 million kg.
- Review items 2 and 8: Separate bound-orbit rack launch, package yield, insertion propellant, fabrication energy and deployment queues from outbound heliocentric cargo. The selected rack rail launch is 3.14 km/s with 130 m/s circularization. Outbound capture is accounted as an unprovisioned load for separately powered endpoint tugs. Operational dates depend on launch and insertion qualification.
- Review items 5–7 and 17: Restrict selected ray sampling to available radial lanes and label unconstrained optical sensitivities. Add explicit selection and scenario IDs. Calculate reflector bus and converter heat with fleet-average first-hit illumination. Even the clear-view 400 K cooling case raises 50-year mantle demand to 236 inventories at 98% recovery.
- Review item 16: Add independent checks for selected Phase 1 cadence and power, Mercury link/transport and combined closure, Phase 2 coverage and replacement launcher power, and Phase 3 reflector feedstock. Bind all known limits to scenario IDs and narrow violation ranges. No checks removed or tolerances loosened.
- Deferred in DESIGN.md: receiver siting/storage and rack checkout, industrial materials and maintenance ledger, packet recovery and endpoint tugs, seed SEP rendezvous, cluster service and cooling layouts, integrated launch and lifecycle costs, deployment/retirement reliability, simultaneous optical ground capacity, and higher-temperature reflector cooling and dense-swarm optical geometry.
- (Orchestrator note) Fixer 2 first resumed in a read-only sandbox and made no changes; it was re-resumed with workspace-write. Results above/below are from that run.

## Iteration 3 — final review (loop cap = 3)
- Reviewer 3 launched on post-fix-2 state (258 PASS / 0 FAIL / 2 WARN / 7 KNOWN_LIMIT).
- Reviewer 3 result (evals/review-3.md): VERDICT BLOCKING_ISSUES=2. #1: the Mercury bootstrap keeps crediting the retired seed's 0.30 MW through year 500 (the rack loop is actually subcritical: about 379 MJ/kg returned vs 401 MJ/kg to build). #2: EXPLAINED.md/NEXT_PHASE.md used β≈0.08 (legacy 10 g/m² value); the selected 0.29 kg/m² collector has ~0.0188 N, about 0.44% of solar gravity. Review-2 blockers #1 and #2 confirmed resolved. Plus 14 MAJOR (documented open problems) and number/label fixes for EXPLAINED.md.
- Fix 3: the orchestrator fixed #2 and the EXPLAINED.md labels directly; a narrow Codex fixer handles #1. Loop capped here (3 iterations): no further review.

## Iteration 3 — fix

- Evals finished at **250 PASS / 0 FAIL / 11 WARN / 7 KNOWN_LIMIT**. Ten source probes could not resolve their hosts, and the remaining warning records unavailable `make`. The direct Python clean build reproduced all nine JSON outputs and all CAD artifact types.
- The 0.30 MW landed generator retires with the original plant 20 years after first beamed power. The regression checks the seed and total supply around retirement and at the reported endpoint in all four cases. Existing checks and tolerances are retained.
- The subcritical rack loop returns 379 MJ/kg to rack construction and insertion, which costs 401 MJ/kg. The first 47.2 t of racks deliver 0.284 MW mean DC. Beam power peaks at 1.80 MW and falls to 182 W at year 500, with 32.9 kg of conditional outbound inventory.

## Final state (loop closed at 3 iterations)
- Evals rerun by the orchestrator with network: 259 PASS / 0 FAIL / 2 WARN / 7 KNOWN_LIMIT. Fixer 3's 11-WARN count came from running without network, so source probes couldn't resolve. Remaining WARNs: one DOI returns HTTP 403 to curl, and `make` isn't installed (run_all.py used instead).
- Reviewer blockers: iteration-3 #1 fixed by Codex, #2 fixed by the orchestrator. No 4th review was run (cap), so the fixes are eval-verified but not reviewer-verified.
- KNOWN_LIMITs (7) are documented infeasibilities, not hidden failures: Phase 1 launch window (4.68 vs 4 yr), Phase 2 coverage under separation (~141× short), Phase 2 replacement launcher power, Phase 3 reflector feedstock (~236 mantles), plus 3 legacy surface-power/mantle cases.
- Unresolved by design (MAJOR, see DESIGN.md Open problems): compute service model, heat transport layout, SEP arrival/landing, Mercury pilot manifest, outbound capture, data-link ground capacity, collector qualification, lifecycle cost.
