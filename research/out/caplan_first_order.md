# caplan_first_order.py output

Lift energy surface->0.4 AU 1.89e+11 J/kg (to infinity 1.91e+11); max lift rate eps=1: 2.01e+15 kg/s
Passive (Caplan eps=1): a = 4.28e-13 m/s^2; thrust 8.51e+17 N; 225 Myr -> 350 pc
Statite max areal density (perfect mirror): 1.53 g/m^2; our collector is 189x too heavy to hover
Our collector at 0.55 AU: 4.5e+03 W/m^2, aged aperture->DC 3.26%

  passive 1 Myr: dv 0.0135 km/s, d 0.00691 pc (0.0225 ly)
  passive 10 Myr: dv 0.135 km/s, d 0.691 pc (2.25 ly)
  passive 1 Gyr: dv 13.5 km/s, d 6.91e+03 pc (2.25e+04 ly)

## Caplan 'match passive' 1e15 g/s, all exhaust at 0.004c (Eq.7 convention)
mdot 1e+12 kg/s, thrust 1.2e+18 N, a 6.03e-13 m/s^2
lift power 1.91e+23 W = 0.000498 L, total modeled power 0.000498 L
Paper says: needs ~1e23 W (1e-3 L) to lift 1e15 g/s
  1 Myr: dv 0.019 km/s, d 0.00973 pc (0.0317 ly), solar masses lifted 1.59e-05, lost 1.59e-05 [within mass budget]
  10 Myr: dv 0.19 km/s, d 0.973 pc (3.17 ly), solar masses lifted 0.000159, lost 0.000159 [within mass budget]
  1 Gyr: dv 19 km/s, d 9.73e+03 pc (3.17e+04 ly), solar masses lifted 0.0159, lost 0.0159 [within mass budget]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 1.3e+21 m^2 (0.0153 of full 0.55 AU shell), mass 3.77e+20 kg = 0.00114 Mercury, 0.158 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 2.12e+20 m^2 (0.00249 of full 0.55 AU shell), mass 6.15e+19 kg = 0.000186 Mercury, 0.0257 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 5.54e+19 m^2 (0.000651 of full 0.55 AU shell), mass 3.33e+17 kg = 1.01e-06 Mercury, 0.000139 asteroid belts

## 1e15 g/s lifted, only He (25%) in 0.004c jet, H returned
mdot 1e+12 kg/s, thrust 3e+17 N, a 1.51e-13 m/s^2
lift power 1.91e+23 W = 0.000498 L, total modeled power 0.000655 L
H return jet-only balance: 400 km/s, 0.000157 L. At 1e-4 c the jet delivers 0.075 of the primary thrust.
Paper says: secondary H jet at ~1e-4 c needs only ~1e-6 L
  1 Myr: dv 0.00476 km/s, d 0.00243 pc (0.00794 ly), solar masses lifted 1.59e-05, lost 3.97e-06 [within mass budget]
  10 Myr: dv 0.0476 km/s, d 0.243 pc (0.794 ly), solar masses lifted 0.000159, lost 3.97e-05 [within mass budget]
  1 Gyr: dv 4.76 km/s, d 2.43e+03 pc (7.94e+03 ly), solar masses lifted 0.0159, lost 0.00397 [within mass budget]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 1.71e+21 m^2 (0.0201 of full 0.55 AU shell), mass 4.95e+20 kg = 0.0015 Mercury, 0.207 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 2.79e+20 m^2 (0.00327 of full 0.55 AU shell), mass 8.08e+19 kg = 0.000245 Mercury, 0.0338 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 7.28e+19 m^2 (0.000856 of full 0.55 AU shell), mass 4.37e+17 kg = 1.32e-06 Mercury, 0.000183 asteroid belts

## Caplan maximum: eps=1, mdot = L/(GM/R), all exhaust at 0.004c
mdot 2.01e+15 kg/s, thrust 2.41e+21 N, a 1.21e-09 m/s^2
lift power 3.83e+26 W = 1 L, total modeled power 1 L
Paper says: ~1e18 g/s, a ~1e-9 m/s^2, ~10 pc in 1 Myr, dv ~200 km/s in 5 Myr, 1e-8 Msun/yr
  1 Myr: dv 38.2 km/s, d 19.5 pc (63.7 ly), solar masses lifted 0.0318, lost 0.0318 [within mass budget]
  10 Myr: dv 382 km/s, d 1.95e+03 pc (6.37e+03 ly), solar masses lifted 0.318, lost 0.318 [exceeds Caplan's 0.1 Msun budget]
  1 Gyr: dv 3.82e+04 km/s, d 1.95e+07 pc (6.37e+07 ly), solar masses lifted 31.8, lost 31.8 [IMPOSSIBLE at this rate (exceeds available exhaust mass)]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 2.61e+24 m^2 (30.6 of full 0.55 AU shell), mass 7.56e+23 kg = 2.29 Mercury, 316 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 4.25e+23 m^2 (5 of full 0.55 AU shell), mass 1.23e+23 kg = 0.374 Mercury, 51.6 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 1.11e+23 m^2 (1.31 of full 0.55 AU shell), mass 6.67e+20 kg = 0.00202 Mercury, 0.279 asteroid belts

## eps=1 lift, He-only jet at 0.004c, H counter-jet balanced
mdot 2.01e+15 kg/s, thrust 6.02e+20 N, a 3.03e-10 m/s^2
lift power 3.83e+26 W = 1 L, total modeled power 1.31 L
H return jet-only balance: 400 km/s, 0.314 L. At 1e-4 c the jet delivers 0.075 of the primary thrust.
  1 Myr: dv 9.55 km/s, d 4.88 pc (15.9 ly), solar masses lifted 0.0318, lost 0.00796 [within mass budget]
  10 Myr: dv 95.5 km/s, d 488 pc (1.59e+03 ly), solar masses lifted 0.318, lost 0.0796 [within mass budget]
  1 Gyr: dv 9.55e+03 km/s, d 4.88e+06 pc (1.59e+07 ly), solar masses lifted 31.8, lost 7.96 [IMPOSSIBLE at this rate (exceeds available exhaust mass)]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 3.42e+24 m^2 (40.3 of full 0.55 AU shell), mass 9.93e+23 kg = 3.01 Mercury, 416 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 5.59e+23 m^2 (6.57 of full 0.55 AU shell), mass 1.62e+23 kg = 0.491 Mercury, 67.9 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 1.46e+23 m^2 (1.72 of full 0.55 AU shell), mass 8.77e+20 kg = 0.00266 Mercury, 0.367 asteroid belts

## Badescu limit eps=0.1 (Caplan Sec 3.2): a ~1e-10
mdot 2.01e+14 kg/s, thrust 2.41e+20 N, a 1.21e-10 m/s^2
lift power 3.83e+25 W = 0.1 L, total modeled power 0.1 L
Paper says: ~1e-10 m/s^2
  1 Myr: dv 3.82 km/s, d 1.95 pc (6.37 ly), solar masses lifted 0.00318, lost 0.00318 [within mass budget]
  10 Myr: dv 38.2 km/s, d 195 pc (637 ly), solar masses lifted 0.0318, lost 0.0318 [within mass budget]
  1 Gyr: dv 3.82e+03 km/s, d 1.95e+06 pc (6.37e+06 ly), solar masses lifted 3.18, lost 3.18 [IMPOSSIBLE at this rate (exceeds available exhaust mass)]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 2.61e+23 m^2 (3.06 of full 0.55 AU shell), mass 7.56e+22 kg = 0.229 Mercury, 31.6 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 4.25e+22 m^2 (0.5 of full 0.55 AU shell), mass 1.23e+22 kg = 0.0374 Mercury, 5.16 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 1.11e+22 m^2 (0.131 of full 0.55 AU shell), mass 6.67e+19 kg = 0.000202 Mercury, 0.0279 asteroid belts

## eps=1, cooler burn 0.1 GK (0.001c, 12C)
mdot 2.01e+15 kg/s, thrust 6.02e+20 N, a 3.03e-10 m/s^2
lift power 3.83e+26 W = 1 L, total modeled power 1 L
  1 Myr: dv 9.55 km/s, d 4.88 pc (15.9 ly), solar masses lifted 0.0318, lost 0.0318 [within mass budget]
  10 Myr: dv 95.5 km/s, d 488 pc (1.59e+03 ly), solar masses lifted 0.318, lost 0.318 [exceeds Caplan's 0.1 Msun budget]
  1 Gyr: dv 9.55e+03 km/s, d 4.88e+06 pc (1.59e+07 ly), solar masses lifted 31.8, lost 31.8 [IMPOSSIBLE at this rate (exceeds available exhaust mass)]
  swarm [design PV collector (0.29 kg/m2, aged 3.3% aperture-to-DC)]: area 2.61e+24 m^2 (30.6 of full 0.55 AU shell), mass 7.56e+23 kg = 2.29 Mercury, 316 asteroid belts
  swarm [design PV collector at 20% reference cell efficiency]: area 4.25e+23 m^2 (5 of full 0.55 AU shell), mass 1.23e+23 kg = 0.374 Mercury, 51.6 asteroid belts
  swarm [thin mirror beaming sunlight onto the Sun (6 g/m2, 76% delivered)]: area 1.11e+23 m^2 (1.31 of full 0.55 AU shell), mass 6.67e+20 kg = 0.00202 Mercury, 0.279 asteroid belts

Eq.7 check a(eps=1, 0.004c) = 1.21e-09 m/s^2
Rocket eq: eject 25% at 0.004c -> 345 km/s; 50% -> 831 km/s
Time to 200 km/s at eps=1 max: 5.24 Myr
