# Dyson swarm evaluation

259 PASS / 0 FAIL / 2 WARN / 7 KNOWN_LIMIT

| Status | Check | Message |
| --- | --- | --- |
| PASS | Load 01_mission.json | JSON parsed |
| PASS | Load 02_collector.json | JSON parsed |
| PASS | Load 03_thermal.json | JSON parsed |
| PASS | Load 04_power_beaming.json | JSON parsed |
| PASS | Load 05_mercury_materials.json | JSON parsed |
| PASS | Load 06_manufacturing.json | JSON parsed |
| PASS | Load 07_logistics.json | JSON parsed |
| PASS | Load 08_swarm_ops.json | JSON parsed |
| PASS | Load 09_integration.json | JSON parsed |
| KNOWN_LIMIT | Selected / Phase 1 launch window | 4.68062 &lt;= 4 a; rtol=1e-06, atol=1e-09. 4.68 years at the assumed surge cadence versus a four-year accumulation window. See DESIGN.md §09. |
| PASS | Selected / Phase 1 average power closure | 1.03587933e+12 &lt;= 1.08520696e+12 W; rtol=1e-06, atol=1e-09 |
| PASS | Selected / Mercury bootstrap power and transport closure | 1.893456e+13 &lt;= 1.893456e+13 J; rtol=1e-06, atol=1e-09 |
| PASS | Selected / Mercury bootstrap seed generator retirement | All bootstrap cases stop crediting the landed generator at year 20 |
| KNOWN_LIMIT | Selected / Phase 2 coverage under separation | 0.01 &lt;= 7.10714468e-05 ; rtol=1e-06, atol=1e-09. 1% net interception exceeds even the 0.00711% unique-lane aperture upper bound. See DESIGN.md §08. |
| KNOWN_LIMIT | Selected / Phase 2 replacement launcher power | 7.38970381e+19 &lt;= 1.10973252e+09 W; rtol=1e-06, atol=1e-09. At the 1% inventory, replacement launch alone requires about 7.39e19 W. The selected single-ring orbital link ceiling is 1.11e9 W. See DESIGN.md §07. |
| KNOWN_LIMIT | Selected / Phase 3 reflector feedstock | 1.96220582e+25 &lt;= 8.31768723e+22 kg; rtol=1e-06, atol=1e-09. The 400 K clear-view radiator case and 98% replacement recovery require 1.96e25 kg of modeled mantle feed against 8.32e22 kg. See DESIGN.md §05. |
| PASS | Selected / audit | Completed the checks in this group |
| PASS | Physics / local delivery | 1e+12 &lt;= 1e+12 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / intercepted and electrical power phase2 | 1.24964131e+23 &lt;= 1.24964131e+23 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / intercepted and electrical power phase3 | 1.2371449e+25 &lt;= 1.2371449e+25 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / later phase power | Recomputed Poisson capture ceiling and aged electrical conversion |
| PASS | Physics / collector phase1 hybrid_bol | 211239.287 &lt;= 211239.287 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector phase1 hybrid_eol_scenario | 176177.611 &lt;= 176177.611 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector phase2 hybrid_bol | 441492.564 &lt;= 441492.564 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector phase2 hybrid_eol_scenario | 367230.984 &lt;= 367230.984 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector phase3 hybrid_bol | 441492.564 &lt;= 441492.564 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector phase3 hybrid_eol_scenario | 367230.984 &lt;= 367230.984 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / collector electrical power | 211239.287 &lt;= 219949.279 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / statite reflector limit | 1.53129803 ~= 1.53129803 g / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / orbit phases.phase1.orbit | 365.740025 ~= 365.740025 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / orbit phases.phase2.orbit | 149.182034 ~= 149.182034 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / orbit phases.phase3.orbit | 149.182034 ~= 149.182034 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / swarm orbit | 149.182034 ~= 149.182034 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / ring pair clearance and capacity | Enforces center clearance under the paired position-error allowance |
| PASS | Physics / thermal flux 0.39_AU | 8949.15493 ~= 8949.15493 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.39_AU absorbing_film | 537.639254 ~= 537.639254 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.39_AU mirror_high_emittance_back | 345.117966 ~= 345.117966 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.39_AU mirror_low_emittance_back | 630.293129 ~= 630.293129 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / PV equilibrium 0.39_AU | 524.156202 ~= 524.156202 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / thermal flux 0.55_AU | 4499.72385 ~= 4499.72385 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.55_AU absorbing_film | 452.732767 ~= 452.732767 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.55_AU mirror_high_emittance_back | 290.615335 ~= 290.615335 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 0.55_AU mirror_low_emittance_back | 530.754312 ~= 530.754312 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / PV equilibrium 0.55_AU | 435.725045 ~= 435.725045 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / thermal flux 1_AU | 1361.16647 ~= 1361.16647 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 1_AU absorbing_film | 335.755606 ~= 335.755606 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 1_AU mirror_high_emittance_back | 215.5261 ~= 215.5261 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / film 1_AU mirror_low_emittance_back | 393.617933 ~= 393.617933 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / PV equilibrium 1_AU | 317.255741 ~= 317.255741 K; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 300_K one_face | 2.41913851e+09 ~= 2.41913851e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 300_K two_faces | 2.41913851e+09 ~= 2.41913851e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 350_K one_face | 1.30579072e+09 ~= 1.30579072e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 350_K two_faces | 1.30579072e+09 ~= 1.30579072e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 400_K one_face | 765430544 ~= 765430544 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 400_K two_faces | 765430544 ~= 765430544 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 500_K one_face | 313520351 ~= 313520351 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 500_K two_faces | 313520351 ~= 313520351 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 600_K one_face | 151196157 ~= 151196157 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / radiator 600_K two_faces | 151196157 ~= 151196157 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / compute_radiator | 1.70343731e+09 ~= 1.70343731e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / converter_radiator_at_500_K | 484834097 ~= 484834097 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / cluster cooling transport and installed radiator | 2.13948465e+09 ~= 2.13948465e+09 m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / thermal | Checked gray-body thermal balance at 3 sites |
| PASS | Physics / beam energy ground_networks.geo_zenith.2.45_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.geo_zenith.2.45_GHz.per_site | 10681692.6 ~= 10684583.6 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.geo_zenith.5.8_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.geo_zenith.5.8_GHz.per_site | 4512094.28 ~= 4513315.5 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.geo_zenith.1064_nm.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.geo_zenith.1064_nm.per_site | 92.8810431 ~= 92.9061818 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak ground_networks.geo_zenith.1064_nm.per_site | 1000 ~= 1000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_near.2.45_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_near.2.45_GHz.per_site | 2.72384358e+10 ~= 2.7245808e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_near.5.8_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_near.5.8_GHz.per_site | 1.1505891e+10 ~= 1.15090051e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_near.1064_nm.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_near.1064_nm.per_site | 236847.701 ~= 236911.805 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak ground_networks.swarm_near.1064_nm.per_site | 1000 ~= 1000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_far_geometric.2.45_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_far_geometric.2.45_GHz.per_site | 6.20679111e+10 ~= 6.208471e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_far_geometric.5.8_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_far_geometric.5.8_GHz.per_site | 2.62183418e+10 ~= 2.62254379e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.swarm_far_geometric.1064_nm.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.swarm_far_geometric.1064_nm.per_site | 539702.138 ~= 539848.211 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak ground_networks.swarm_far_geometric.1064_nm.per_site | 1000 ~= 1000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.l1_to_earth.2.45_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.l1_to_earth.2.45_GHz.per_site | 447732042 ~= 447853223 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.l1_to_earth.5.8_GHz.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.l1_to_earth.5.8_GHz.per_site | 189128190 ~= 189179379 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy ground_networks.l1_to_earth.1064_nm.per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction ground_networks.l1_to_earth.1064_nm.per_site | 3893.18629 ~= 3894.24 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak ground_networks.l1_to_earth.1064_nm.per_site | 1000 ~= 1000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.near | 9.52430379e+09 &lt;= 9.52430379e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.near | 232954.515 ~= 233017.565 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.near | 10000 ~= 10000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.far_geometric | 9.52430379e+09 &lt;= 9.52430379e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.far_geometric | 535808.952 ~= 535953.971 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak two_hop_ground.sun_earth_L1.upstream_vacuum_optical_per_site.far_geometric | 10000 ~= 10000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.sun_earth_L1.downstream_microwave_per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.sun_earth_L1.downstream_microwave_per_site | 447732042 ~= 447853223 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.GEO.upstream_vacuum_optical_per_site.near | 9.52430379e+09 &lt;= 9.52430379e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.GEO.upstream_vacuum_optical_per_site.near | 236847.701 ~= 236911.805 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak two_hop_ground.GEO.upstream_vacuum_optical_per_site.near | 10000 ~= 10000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.GEO.upstream_vacuum_optical_per_site.far_geometric | 9.52430379e+09 &lt;= 9.52430379e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.GEO.upstream_vacuum_optical_per_site.far_geometric | 539702.138 ~= 539848.211 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / optical pupil exitance and peak two_hop_ground.GEO.upstream_vacuum_optical_per_site.far_geometric | 10000 ~= 10000 W / m ** 2; rtol=1e-06, atol=1e-09 |
| PASS | Physics / beam energy two_hop_ground.GEO.downstream_microwave_per_site | 5e+09 &lt;= 5e+09 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / diffraction two_hop_ground.GEO.downstream_microwave_per_site | 10681692.6 ~= 10684583.6 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture geo_zenith/2.45_GHz | 10681692.6 ~= 10684583.6 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture geo_zenith/5.8_GHz | 4512094.28 ~= 4513315.5 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture geo_zenith/1064_nm | 92.8810431 ~= 92.9061818 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_near/2.45_GHz | 2.72384358e+10 ~= 2.7245808e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_near/5.8_GHz | 1.1505891e+10 ~= 1.15090051e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_near/1064_nm | 236847.701 ~= 236911.805 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_far_geometric/2.45_GHz | 6.20679111e+10 ~= 6.208471e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_far_geometric/5.8_GHz | 2.62183418e+10 ~= 2.62254379e+10 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture swarm_far_geometric/1064_nm | 539702.138 ~= 539848.211 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture l1_to_earth/2.45_GHz | 447732042 ~= 447853223 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture l1_to_earth/5.8_GHz | 189128190 ~= 189179379 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / fixed aperture l1_to_earth/1064_nm | 3893.18629 ~= 3894.24 m ** 2; rtol=0.0005, atol=1e-09 |
| PASS | Physics / beam links | Evaluated beam links and fixed-aperture spots across 4 ground geometries |
| PASS | Physics / Mercury escape speed | 4.24985141 ~= 4.24985141 km / s; rtol=1e-06, atol=1e-09 |
| PASS | Physics / Mercury escape kinetic energy | 9.03061852 ~= 9.03061852 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / bare Mercury launcher escape | 4.24985141 ~= 4.24985141 km / s; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher bare_escape | 11.2882731 ~= 11.2882731 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher coorbital_matching_A_M | 11.2882731 ~= 11.2882731 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher baseline_circular | 21.259927 ~= 21.259927 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher one_AU_circular | 69.0263138 ~= 69.0263138 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher eccentric_mercury_coplanar_apsidal_examples.phase2.perihelion | 13.4470391 ~= 13.4470391 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher eccentric_mercury_coplanar_apsidal_examples.phase2.aphelion | 37.6206548 ~= 37.6206548 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher eccentric_mercury_coplanar_apsidal_examples.phase3.perihelion | 13.4470391 ~= 13.4470391 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / launcher eccentric_mercury_coplanar_apsidal_examples.phase3.aphelion | 37.6206548 ~= 37.6206548 MJ / kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva baseline_circular | 58.5734701 ~= 58.5734701 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva one_AU_circular | 105.483409 ~= 105.483409 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva coorbital_matching_A_M | 0 ~= 0 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva phase2 perihelion | 51.2722909 ~= 51.2722909 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva phase2 aphelion | 66.1916619 ~= 66.1916619 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva phase3 perihelion | 51.2722909 ~= 51.2722909 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / vis-viva phase3 aphelion | 66.1916619 ~= 66.1916619 d; rtol=1e-06, atol=1e-09 |
| PASS | Physics / Earth–Mercury Hohmann transfer | 105.483409 ~= 105.483409 d; rtol=1e-06, atol=1e-09 |
| PASS | Mass / swarm count x unit mass phase1 | 4.70084852e+09 ~= 4.70084852e+09 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / swarm count x unit mass phase2 | 2.47950301e+20 ~= 2.47950301e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / swarm count x unit mass phase3 | 1.1361345e+23 ~= 1.1361345e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / recovered materials reference_pilot | Crust and mantle feed supply each elemental demand at the stated grade and recovery |
| PASS | Mass / recovered materials phase2 | Crust and mantle feed supply each elemental demand at the stated grade and recovery |
| PASS | Mass / recovered materials phase3 | Crust and mantle feed supply each elemental demand at the stated grade and recovery |
| PASS | Mass / 05 vs 07 pilot payload | 725000 ~= 725000 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 07 pilot gross flow x delivery window | 906250 ~= 906250 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 01 vs 09 Earth collectors | 4.70084852e+09 ~= 4.70084852e+09 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 01 vs 05 active collectors phase2 | 2.47950301e+20 ~= 2.47950301e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 05 vs 06 active collectors phase2 | 2.47950301e+20 ~= 2.47950301e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 05/06/07 vs 09 gross launched mass phase2 | 4.34393777e+20 ~= 4.34393777e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 01 vs 05 active collectors phase3 | 1.1361345e+23 ~= 1.1361345e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 05 vs 06 active collectors phase3 | 1.1361345e+23 ~= 1.1361345e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / 05/06/07 vs 09 gross launched mass phase3 | 1.99043823e+23 ~= 1.99043823e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / closure | Compared net collectors and gross launch payload on matching campaign boundaries |
| PASS | Mass / factory output vs timeline phase2 conditional_unlimited_factory_imports | 2.47950301e+20 ~= 2.47950301e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / factory output vs timeline phase2 landed_factory_import_cap_case | 2.47950301e+20 ~= 2.47950301e+20 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / factory output vs timeline phase3 conditional_unlimited_factory_imports | 1.1361345e+23 ~= 1.1361345e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / factory output vs timeline phase3 landed_factory_import_cap_case | 1.1361345e+23 ~= 1.1361345e+23 kg; rtol=1e-06, atol=1e-09 |
| PASS | Mass / factory rate | Recomputed factory growth and production inside the collector service window |
| PASS | Physics / Mercury surface solar ceiling phase2 | 2.33730629e+16 ~= 2.33730629e+16 W; rtol=1e-06, atol=1e-09 |
| KNOWN_LIMIT | Physics / Mercury surface-only peak power phase2 | 1.69666772e+21 &lt;= 2.33730629e+16 W; rtol=1e-06, atol=1e-09. Legacy surface-sunlight-only case demands 1.70e21 W against 2.34e16 W. The orbital-power redesign is assessed separately. See DESIGN.md §06 Manufacturing and replication. |
| PASS | Mass / Mercury mantle inventory phase2 | 6.14331137e+21 &lt;= 8.31768723e+22 kg; rtol=1e-06, atol=1e-09 |
| PASS | Physics / Mercury surface solar ceiling phase3 | 2.33730629e+16 ~= 2.33730629e+16 W; rtol=1e-06, atol=1e-09 |
| KNOWN_LIMIT | Physics / Mercury surface-only peak power phase3 | 1.48316786e+24 &lt;= 2.33730629e+16 W; rtol=1e-06, atol=1e-09. Legacy surface-sunlight-only case demands 1.48e24 W against 2.34e16 W. See DESIGN.md §06 Manufacturing and replication. |
| KNOWN_LIMIT | Mass / Mercury mantle inventory phase3 | 7.62553885e+24 &lt;= 8.31768723e+22 kg; rtol=1e-06, atol=1e-09. Legacy thick-collector campaign needs 7.63e24 kg against 8.32e22 kg. The thin-reflector option is a resource sensitivity. See DESIGN.md §05 Mercury materials. |
| PASS | Physics / Mercury orbital bootstrap heat-limited draw | 2064461.93 &lt;= 4.88592653e+17 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / Mercury orbital bootstrap seed delivery | 283735.391 ~= 283735.391 W; rtol=1e-06, atol=1e-09 |
| PASS | Physics / Mercury campaign constraints | Checked conditional Mercury campaigns against the surface-only supply and modeled mantle inventory |
| PASS | Units / 01_mission.json | Parsed 74 unit-bearing quantities |
| PASS | Units / 02_collector.json | Parsed 344 unit-bearing quantities |
| PASS | Units / 03_thermal.json | Parsed 180 unit-bearing quantities |
| PASS | Units / 04_power_beaming.json | Parsed 480 unit-bearing quantities |
| PASS | Units / 05_mercury_materials.json | Parsed 159 unit-bearing quantities |
| PASS | Units / 06_manufacturing.json | Parsed 60 unit-bearing quantities |
| PASS | Units / 07_logistics.json | Parsed 234 unit-bearing quantities |
| PASS | Units / 08_swarm_ops.json | Parsed 419 unit-bearing quantities |
| PASS | Units / 09_integration.json | Parsed 374 unit-bearing quantities |
| PASS | Units / audit | Completed the checks in this group |
| PASS | Interfaces / mission orbit_radius_AU | 0.55 ~= 0.55 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / collector orbit_radius_AU | 0.55 ~= 0.55 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / thermal orbit_radius_AU | 0.55 ~= 0.55 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / swarm orbit_radius_AU | 0.55 ~= 0.55 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission phase1.orbit_radius_AU | 1 ~= 1 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / collector phase1.orbit_radius_AU | 1 ~= 1 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / beam comparisons.hot_orbit_AU | 0.39 ~= 0.39 au; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission collector_side_m | 50 ~= 50 m; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / collector collector_side_m | 50 ~= 50 m; rtol=1e-09, atol=1e-09; 50 ~= 50 m; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / swarm collector_side_m | 50 ~= 50 m; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission collector_areal_density_kg_m2 | 0.29 ~= 0.29 kg / m ** 2; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / collector collector_areal_density_kg_m2 | 0.29 ~= 0.29 kg / m ** 2; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / swarm collector_areal_density_kg_m2 | 0.29 ~= 0.29 kg / m ** 2; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / collector collector_conversion_eff | 0.2 ~= 0.2 ; rtol=1e-09, atol=1e-09; 0.2 ~= 0.2 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / thermal collector_conversion_eff | 0.2 ~= 0.2 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / factory seed_mass_kg | 100000 ~= 100000 kg; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / logistics seed_mass_kg | 100000 ~= 100000 kg; rtol=1e-09, atol=1e-09; 100000 ~= 100000 kg; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / integration seed_mass_kg | 100000 ~= 100000 kg; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission phase1_delivered_W | 1e+12 ~= 1e+12 W; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / beam phase1_delivered_W | 1e+12 ~= 1e+12 W; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / integration phase1_delivered_W | 1e+12 ~= 1e+12 W; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission phase2_fraction_Lsun | 0.01 ~= 0.01 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / thermal phase2_fraction_Lsun | 0.01 ~= 0.01 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / integration phase2_fraction_Lsun | 0.01 ~= 0.01 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission phase3_fraction_Lsun | 1 ~= 1 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / integration phase3_fraction_Lsun | 1 ~= 1 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / mission mercury.near_full_fraction | 0.99 ~= 0.99 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / thermal mercury.near_full_fraction | 0.99 ~= 0.99 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / integration mercury.near_full_fraction | 0.99 ~= 0.99 ; rtol=1e-09, atol=1e-09 |
| PASS | Interfaces / literals 01_mission.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 02_collector.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 03_thermal.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 04_power_beaming.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 05_mercury_materials.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 06_manufacturing.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 07_logistics.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 08_swarm_ops.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals 09_integration.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals common.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals mercury_bootstrap.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / literals run_all.py | No baseline-valued numeric assignments in matching names |
| PASS | Interfaces / audit | Completed the checks in this group |
| PASS | Literature / world_energy | 21.14 TW vs [19, 22]. IEA global energy demand, average primary-energy-equivalent power; broad screening band. |
| PASS | Literature / solar_luminosity | 3.828e+26 W vs [3.82799e+26, 3.82801e+26]. IAU 2015 nominal conversion constant 3.828e26 W, with rounding allowance. |
| PASS | Literature / mercury_escape | 4.2498514 km/s vs [4.24, 4.26]. NASA Mercury surface escape speed, about 4.25 km/s. |
| PASS | Literature / mercury_Al | 0.078878207 dimensionless vs [0.04, 0.12]. Broad bulk-regolith screen centered on MESSENGER XRS/GRS averages and regional variability; not ore-grade bounds. |
| PASS | Literature / mercury_Si | 0.29432167 dimensionless vs [0.23, 0.36]. Broad bulk-regolith screen around MESSENGER Si abundance; not an extraction yield. |
| PASS | Literature / mercury_Fe | 0.015599048 dimensionless vs [0.005, 0.04]. Broad low-Fe bulk-regolith screen based on MESSENGER measurements. |
| PASS | Literature / thin_film_pv | 0.2 dimensionless vs [0.15, 0.25]. Ambient terrestrial CIGS/CdTe comparator with screening margin; excludes hot near-Sun aperture efficiencies. |
| PASS | Literature / mass_driver | 0.8 dimensionless vs [0.5, 0.9]. Evaluator sensitivity band for electric-to-payload kinetic efficiency informed by concept work. Full-scale Mercury efficiency is unverified. |
| PASS | Literature / microwave_dc_to_dc | 0.52497275 dimensionless vs [0.45, 0.72]. Concept and test comparator around 54% DC-to-DC, with margin for different links; excludes PV. |
| PASS | Literature / starship_leo | 100 metric_ton vs [100, 250]. Advertised LEO performance across vehicle and recoverability assumptions, not demonstrated Mercury payload. |
| PASS | Literature / replication_doubling | 1.3862944 year vs [0.5, 5]. Evaluator order-of-magnitude screen for concept growth. Armstrong and Sandberg's power feedback and deployment delay do not measure factory mass doubling. |
| PASS | Literature / metzger_bootstrap | 20 year vs [15, 25]. Staged lunar industrial bootstrap over about two decades; no empirical factory doubling time is inferred. |
| PASS | Source / https://arxiv.org/abs/1605.09788 | curl GET HTTP 200 |
| PASS | Source / https://arxiv.org/abs/1612.03238 | curl GET HTTP 200 |
| PASS | Source / https://arxiv.org/abs/1712.02187 | curl GET HTTP 200 |
| WARN | Source / https://doi.org/10.1002/PIP.2573 | curl HTTP 403; curl: (22) The requested URL returned error: 403 |
| PASS | Source / https://nssdc.gsfc.nasa.gov/planetary/factsheet/mercuryfact.html | curl GET HTTP 200 |
| PASS | Source / https://ntrs.nasa.gov/api/citations/19900012479/downloads/19900012479.pdf | curl GET HTTP 200 |
| PASS | Source / https://ntrs.nasa.gov/citations/19790024059 | curl GET HTTP 200 |
| PASS | Source / https://pdf.stafforini.com/armstrong-2013-eternity-six-hours.pdf | curl GET HTTP 200 |
| PASS | Source / https://www.iea.org/files/1027b259-ce5a-4f0d-8d03-3ba0338eaa18/WorldEnergyOutlook2026.pdf | curl GET HTTP 200 |
| PASS | Source / https://www.spacex.com/vehicles/starship/ | curl GET HTTP 200 |
| PASS | Literature / audit | Completed the checks in this group |
| WARN | Reproducibility / make availability | make is unavailable; exercising calcs/run_all.py directly |
| PASS | Reproducibility / clean build | Clean /workspace/dyson-swarm/design/.venv-dyson/bin/python rebuilt 9 matching JSON outputs and all CAD artifact types |
| PASS | CAD / collector.step | 181988 bytes |
| PASS | CAD / collector.stl | 5448 triangles, watertight=True, winding_consistent=True |
| PASS | CAD / collector_render.png | 199909 bytes |
| PASS | CAD / audit | Completed the checks in this group |
| PASS | Rubric / 01_mission.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 01 | 9/9 evidence signals present |
| PASS | Rubric / 02_collector.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 02 | 9/9 evidence signals present |
| PASS | Rubric / 03_thermal.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 03 | 9/9 evidence signals present |
| PASS | Rubric / 04_power_beaming.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 04 | 9/9 evidence signals present |
| PASS | Rubric / 05_mercury_materials.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 05 | 9/9 evidence signals present |
| PASS | Rubric / 06_manufacturing.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 06 | 9/9 evidence signals present |
| PASS | Rubric / 07_logistics.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 07 | 9/9 evidence signals present |
| PASS | Rubric / 08_swarm_ops.md | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 08 | 9/9 evidence signals present |
| PASS | Rubric / DESIGN.md 09 | 9/9 evidence signals present |
| PASS | Rubric / audit | Completed the checks in this group |
