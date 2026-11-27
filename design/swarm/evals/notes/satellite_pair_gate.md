# Satellite verification record

Review is in progress. Startup counts were 87 PASS, 0 FAIL, 8 WARN and 18 KNOWN_LIMIT for the engine. The swarm started at 139 PASS, 0 FAIL, 101 WARN and 17 KNOWN_LIMIT. The final suites have not yet run on the updated coating and harness design.

The swarm checks replay the numerical and materials producers, independently calculate the electrical loads for 156 tiles, and compare the fitted routing and reopened STEP assembly with the installed bill of materials. The mass readback separates solid volume times material density from purchased-equipment allowances. Exact quantities and input fingerprints appear in the [swarm results](../results.json).

The native station reference contains 626 leaf placements and 626 solid bodies. The [matching station release](../../../cad/v4/exports/station4_v4.bom.json) reports 626. The [older manifest](../../../cad/v4/exports/station4_v4_bom.json) reports 570. For the mechanical comparison the suite counts placements, actual solids, named leaf definitions and distinct solid-count/face-count/volume signatures in both STEP assemblies. The independent critic assesses the details and images.

A temporary in-memory perturbation of three observables produced the expected independent audit failures. The voltage-network check caught a doubled branch loss. The installed-mass rocket equation caught a 1 m/s capacity increase. The sum of tile loads caught a 100 W reduction in the reported customer rail.

## November 27 checkpoint at 11:56 CST

The engine suite returned 87 PASS, 0 FAIL, 8 WARN and 18 KNOWN_LIMIT. The swarm suite returned 166 PASS, 1 FAIL, 101 WARN and 19 KNOWN_LIMIT with zero execution errors. Physics replay changed two upstream fingerprints for endpoint routing and the installed register. All recomputed numerical fields agreed. The engineering team is synchronizing those inputs before the final gate.

OpenCascade read 480 named satellite leaf definitions, 934,131 placed parts and 936,820 placed solid bodies. The corresponding station totals were 626, 626 and 626. The two assemblies had 428 and 58 distinct combinations of solid count, face count and volume at seven significant digits. Reopened geometry represented 2,019.309 kg of material. Purchased-equipment allowances added 346.156 kg. The conservative carried mass was 2,407.841 kg with 64 kg of magnesium. The structure allocation differed from CAD by 7.15%, above the 5% subsystem criterion. The complete plate set was pending.
