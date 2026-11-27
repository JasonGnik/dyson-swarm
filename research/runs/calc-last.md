Verified and ran `caplan_first_order.py`. Independent numerical checks and strict JSON parsing passed. The script now uses consistent lift energy, derives the Eq. 7 coefficient from the solar inputs, and distinguishes gross lifting from net stellar mass loss.

**The H-return power estimate checks out at the quoted speed, but the thrust balance fails.** At \(10^{-4}c\), the sunward jet uses \(8.80\times10^{-7}L_\odot\) and supplies only 7.5% of the primary thrust. Matching that thrust alone requires about 400 km/s and \(1.57\times10^{-4}L_\odot\), before accounting for engine gravity and incoming feed momentum.

The ideal all-exhaust case gives **63.7 light-years in 1 Myr**, consistent with Caplan’s later estimate. At the initial maximum rate, it spends the stated \(0.1M_\odot\) budget in **3.14 Myr**.

[Review table](/workspace/dyson-swarm/research/runs/calc_review.md) · [JSON output](/workspace/dyson-swarm/research/out/caplan_first_order.json) · [Markdown output](/workspace/dyson-swarm/research/out/caplan_first_order.md)