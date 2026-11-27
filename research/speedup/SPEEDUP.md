# Speeding up the Sun

## 0. Executive summary

The fastest plausible upgrade in the modeled Caplan technology class is a **helium pusher using fusion to power both jets**, at **5.13×** the corrected baseline acceleration. Burning hydrogen as well raises this to **68.9×** with sunlight still paying for lift. Recycling fusion energy into lift reaches **about 1,380×** under a chosen cap on extraction power. The upper case depends on an unvalidated outflow and fails the strict Earth eccentricity screen even when pointed along the ecliptic pole.

Grades describe the hardest subsystem. **A** means established measurement or comparable hardware, **B** demonstrated principle with extreme scale-up, **C** conventional processes with unresolved integration, **D** an undemonstrated stellar-rate fusion pusher, and **E** additional unvalidated processes or exotic supply.

| Lever | Mechanism | Gain vs baseline | Feasibility grade | What it breaks or costs |
|---|---|---:|---|---|
| Capture more sunlight | Raise the interception fraction from 10% to 100% at the same lift efficiency. | 10× | B optics / D pusher | Violates the plausible capture condition and threatens direct Earth sunlight. |
| Improve lift efficiency | Turn more of the intercepted sunlight into work that lifts solar gas. | 0.127× at 10% lift efficiency, 1× at ideal lift | C lift / D pusher | Local heating and wasted power remain unquantified. |
| Fusion-powered return | Spend helium fusion energy on the balancing jet and use the saved sunlight to lift more gas. | 1.31× | D | Requires a stronger return accelerator and reliable momentum transfer. |
| Helium nozzle | Use 25% of the helium fusion energy to drive both jets and throw the escaping ash faster. | 5.13× | D | Requires heat recovery, collimation and a high-power return beam. |
| Burn hydrogen too | Fuse hydrogen via hot CNO and expel the ash in a Sun-coupled outflow. | 68.9× | E | Requires catalyst circulation, thermal control and a new thrust coupling. |
| Feed fusion power back into lift | Reinvest fusion energy in extracting the next batch instead of depending solely on sunlight. | 5.33× with He, 1.38e+03× with full burn at cap | E | Local solar response is unvalidated and the upper case fails strict Earth eccentricity. |
| Sunlight-driven polar outflow | Heat and guide solar gas using captured light alone. | 0.135× at 10% useful conversion, 1.35× ideal | C | Wastes most intercepted energy at the example efficiency. |
| Shkadov reflector | Add recoil by redirecting light with a separate reflecting cap. | 1.007× combined, 0.00697× alone | B / D combined | Needs a separate light allocation and clear illumination paths. |
| Photon or antimatter beam | Send the harvested energy away as a directed light beam. | 0.00279× | C photons / E antimatter | Low momentum per watt and additional real losses for antimatter. |
| Use the natural wind | Collect the already escaping gas and accelerate it electromagnetically or burn its helium. | 0.00666× EM at 10% capture, 2.62e-06× He | C EM / D He | Propellant is scarce and acceleration must transfer recoil to the Sun. |
| Multiple tugs | Split the same propellant and power among more stations. | 1× at fixed budgets | C–E by engine | Adds coordination, pointing and coupling requirements. |
| Jupiter | Couple thrust gravitationally through ballast or spend the planet itself as reaction mass. | 1× coupling, 2.71× temporary if ejected | E for ejection | Consumes a planet and exhausts the fuel stock. |
| Departure timing and direction | Use the existing relative motion of the Sun and target to reduce the required maneuver. | 1× thrust | A astrometry | The moving target and orbital constraints require a trajectory solution. |

| Tier | Grade | Initial a (m/s²) | × baseline | ly at 1 / 10 Myr | 4.37 ly, accelerate only | 4.37 ly, accelerate and brake |
|---|---|---:|---:|---:|---|---|
| Baseline | D | 2.302e-11 | 1 | 1.21 / 121 | 1.9 Myr, 1.38 km/s, 0.00115 M☉ | 2.69 Myr, 0.975 km/s, 0.00162 M☉ |
| Fastest plausible | D | 1.181e-10 | 5.13 | 6.21 / 618 | 0.839 Myr, 3.12 km/s, 0.000667 M☉ | 1.19 Myr, 2.21 km/s, 0.000943 M☉ |
| Stretch | E | 1.586e-09 | 68.9 | 83.3 / 8.15e+03 | 0.229 Myr, 11.4 km/s, 0.000728 M☉ | 0.324 Myr, 8.09 km/s, 0.00103 M☉ |
| Fastest physically allowed in the model | E | 3.175e-08 | 1.38e+03 | 1.63e+03 / 9.07e+04 (10 Myr includes coasting) | 0.0512 Myr, 51.2 km/s, 0.00163 M☉ | 0.0724 Myr, 36.2 km/s, 0.0023 M☉ |

Trip cells give elapsed time, peak speed and solar mass spent. Braked trips finish at rest. The physical tier reaches the 0.1 M☉ cap at 3.74 Myr and coasts for the remainder of the 10 Myr projection. The Earth verdicts for each direction and horizon appear in §5. At 10% capture, Caplan's Eq. 7 headline is **1.21 × 10⁻¹⁰ m/s²**, using all the lifted gas as escaping exhaust.

¹ **If no fusion reactor ever works**, the modeled grade-C polar outflow gives 3.12 × 10⁻¹² m/s², moves 0.164 ly in the first Myr and takes 7.30 Myr to cover 4.37 ly and brake.

[Full outputs](out/speedup.md) · [Numerical data](out/speedup.json) · [Review](runs/review.md) · [Sources](sources.md)

## 1. Reproduce the two Caplan baselines

Use $L_0=3.828\times10^{26}$ W, $M_0=GM_0/G=1.9884\times10^{30}$ kg and $R_0=6.957\times10^8$ m. The photosphere-to-infinity convention gives $e_L=GM_0/R_0=1.908\times10^{11}$ J/kg and $v_{\rm esc}=\sqrt{2e_L}=617.7$ km/s. At the 0.4 AU station, the binding-energy difference from the surface is $1-R_0/(0.4\,\mathrm{AU})=0.988$ of $e_L$. Caplan's $0.004c$ exhaust is 1,199 km/s. For the helium-return sizing reproduce the first-order model's helium fraction $f=0.25$. The modern photospheric estimate is $Y=0.2423$ and the ideal full-burn cases use the modern mixture. [Caplan §§3.1–3.3](https://doi.org/10.1016/j.actaastro.2019.08.027) · [IAU](https://arxiv.org/abs/1605.09788) · [Asplund et al.](https://doi.org/10.1051/0004-6361/202140445)

| Initial configuration | Gross lift (kg/s) | Mass expelled | Acceleration at 0.1 L | Acceleration at 1 L |
|---|---:|---|---:|---:|
| Caplan Eq. 7, energy charged to lift | $2.007\times10^{14}$ at 0.1 L | All lifted gas | $1.210\times10^{-10}$ | $1.210\times10^{-9}$ |
| Corrected He pusher, energy charged to lift and return | $1.527\times10^{14}$ at 0.1 L | The He quarter | $2.302\times10^{-11}$ | $2.302\times10^{-10}$ |
| Corrected He pusher, fusion supplies return power | $2.007\times10^{14}$ at 0.1 L | The He quarter | $3.025\times10^{-11}$ | $3.025\times10^{-10}$, scaled |

Accelerations are in m/s². Eq. 7 uses $a=\epsilon L_0 v/(M_0 e_L)$. The pusher uses $a=f\epsilon L_0 v/[M_0(e_L+e_R)]$, where $e_R$ is return kinetic energy per gross lifted kilogram. Unless noted, gain factors below divide by the **corrected 0.1 L pusher**. The Eq. 7 headline is 5.26 times this reference. The original result file is used as a read-only check. [Prior first-order calculation](../out/caplan_first_order.md) · [Prior calculation review](../runs/calc_review.md)

## 2. Momentum transfer and the return jet

For the Sun, engine and retained matter together, thrust comes from net momentum exported in exhaust or radiation, with external Galactic gravity omitted in this accounting. A hydrogen stream that falls back stays inside that system. In the jet-only hover calculation at the station, the radial force balance requires $F_R=F_{\rm jet}+GMm_{\rm station}/r^2-F_{\rm rad}-F_{\rm feed}+m_{\rm station}a$. Here positive forces and $F_{\rm feed}$ are outward along the Sun–station line, and $F_{\rm jet}$ denotes the magnitude of inward recoil. The ideal $F_R=F_{\rm jet}$ comparison sets gravity, radiative support, incoming radial momentum and station inertia aside. At $F_{\rm jet}=4.58\times10^{19}$ N, $L_0/c=1.277\times10^{18}$ N and even an unrealistically favorable intercepted-and-reflected $2L_0/c$ covers only **5.6%** of the baseline recoil. An absorbing statite uses photons just to hold up its own weight. A free orbital station can fire at selected phases and transfer momentum through the orbit's gravitational reaction. A single steady, freely orbiting thruster under unilateral recoil changes its orbit and requires a sized momentum-transfer and pointing scheme. A leading gravity tug can replace the hydrogen stream if gravity supplies the coupling and the exhaust clears the star. As an order-of-magnitude sizing, $m_{\rm station}=F r^2/(GM)$ at 0.4 AU gives $1.24\times10^{21}$ kg for baseline thrust and $1.70\times10^{24}$ kg for the maximum fusion case, before geometry, feed and orbit losses. A coupled photospheric outflow transfers force where gas is accelerated. [Caplan §3.3](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Svoronos, primary preview](https://doi.org/10.1016/j.actaastro.2020.07.005)

For fresh return mass, kilograms per second for a given reaction force $F_R$ are $F_R/u$. The power per force is

$$
P_R/F_R=e_L/u+u/2.
$$

Its derivative vanishes at $u=\sqrt{2e_L}$, and the second derivative there is positive. The minimum is $v_{\rm esc}$ joules per newton-second, or $F_Rv_{\rm esc}$ watts. If the gas is already lifted and available, the incremental cost per kilogram is $u^2/2$ and per unit momentum is $u/2$. Lower $u$ spends less energy per impulse but needs more gas. With fixed available return flow the smallest matching speed is $u=fv/(1-f)=399.7$ km/s. Gravity along the subsequent inward trajectory also acts on the Sun. Its effects must be accounted for along with the impinging momentum in a full control volume.

### Implication for the Caplan balancing-jet error

At Caplan’s illustrative $10^{12}$ kg/s gross lift, the primary momentum flux is $3.00\times10^{17}$ N. The quoted $10^{-4}c$ return supplies 7.5% of that. Equal thrust requires **13.33 times** the return speed and **178 times** its modeled kinetic power, from $8.80\times10^{-7}L_0$ to $1.57\times10^{-4}L_0$ at this flow. The corrected power is **31.4% of ideal lift power**, so spending a fixed sunlight budget on both cuts the lift rate by **23.9%**. For full triple-alpha burn it is only **0.410% of gross helium fusion power**. Dividing that percentage by the end-to-end efficiency gives the gross fusion share spent on return. The efficiency $\eta_R$ includes every step from recoverable fusion output to directed return kinetic energy. At 25% end-to-end efficiency that is 1.64%. The original primary jet’s directed kinetic energy accounts for another **1.23%** of gross helium fusion energy. If this power can be recovered and the jet coupled, switching power supplies raises thrust by **1.314×** at the same sunlight budget. The sizing error then largely shifts to power recovery and accelerator engineering. The original momentum deficit still requires a hardware correction, and the helium-only mass accounting still gives one-quarter of Eq. 7's thrust at equal gross lift. A station with substantial gravity, a poor collector or a faster primary beam raises the return cost. Caplan’s primary exhaust is thermal oxygen ash. The upgrade budgets only the triple-alpha energy credited to the helium feed. [Caplan §§3.1–3.4](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Prior review](../runs/calc_review.md)

## 3. Fusion energy and throughput

Neutral-atom masses give 7.275 MeV per triple-alpha reaction and $q_{\rm He}=5.85e+13$ J/kg of helium. Four hydrogen atoms give 26.731 MeV gross. The modeled hot-CNO beta spectra take 2.05 MeV in neutrinos, leaving $q_{\rm H}=5.91e+14$ J/kg of hydrogen. The allowed-spectrum calculation omits Coulomb, plasma and minor-branch corrections. [AME2020](https://www-nds.iaea.org/amdc/ame2020/mass_1.mas20.txt) · [NUBASE2020](https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt) · [Valverde et al.](https://doi.org/10.1103/PhysRevLett.114.232502)

The classical speed $v\simeq\sqrt{2\eta q}$ assumes one outgoing kilogram per kilogram of fuel and no separate return jet. It gives 0.0361c for He and 0.11465c for H at full conversion. With outgoing rest-mass fraction $f_{\rm ash}$, use $\gamma=1+\eta q/(f_{\rm ash}c^2)$ and $v=c\sqrt{1-\gamma^{-2}}$. The pure-H estimate becomes 0.11449c with both corrections. At fixed ash mass the relativistic kinematic correction to the classical speed is about 0.5% at 0.115c. The code computes thrust from momentum, including the ash mass defect and, for the helium pusher, energy conservation across both jets.

For the D design, the classical equal-momentum budget gives $P_{\rm jets}/\dot m=fv^2/[2(1-f)]$ for He fraction $f$. At 25% useful conversion, the primary and return speeds are 4,683 and 1,560 km/s. About a quarter of the directed kinetic budget goes into the return. Recovering fusion heat and radiation and getting the return beam to hit the Sun are central to the design. The selected efficiency is a scenario value and the nozzle is the fastest D case at that value. Higher efficiency would move it faster.

| He fusion energy directed into both jets | Initial a (m/s²) | × baseline |
|---|---:|---:|
| 5% | 5.28e-11 | 2.29 |
| 10% | 7.47e-11 | 3.24 |
| 25% | 1.18e-10 | 5.13 |
| 50% | 1.67e-10 | 7.25 |

**Hot CNO.** The cycle consumes four hydrogen nuclei and recovers its catalyst. When proton captures are fast and breakout is negligible, two radioactive decays set a mean cycle time of 278.28 s. Weighting catalyst masses by time spent as oxygen-14 and oxygen-15 gives a maximum burn rate of 0.000982 kg H per kg of catalyst per second. Solar feed contains 0.911% CNO by mass. The sunlight-lift and thermal-cap cases need 1.52e+17 and 1.52e+18 kg of active catalyst, respectively. At native abundance that represents roughly 1.67e+19 and 1.67e+20 kg of plasma and 23.1 hours of feed residence. A cycle time alone burns 0.335% of the hydrogen at native abundance. These are ideal throughput and inventory figures. The temperature-density window, losses to side reactions, ash separation and the later helium burn remain unvalidated. [Asplund et al.](https://doi.org/10.1051/0004-6361/202140445) · [NUBASE2020](https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt) · [Wiescher et al.](https://doi.org/10.1146/annurev.nucl.012809.104505)

**Other lever assumptions.** At fixed intercept, mirror area scales as the square of distance. Bădescu’s exact 1995 efficiency curve remains **UNVERIFIED**. The 10% capture restriction is a design input, and the share of the intercepted energy that does useful lift work is a separate parameter. The Shkadov hybrid allocates separate light to each engine. The wind EM comparison at full capture gains 0.0338× at 0.982c using ideal relativistic momentum. Jupiter ejection would supply about 0.59 km/s of solar recoil, spending 3.62e+38 J on heliocentric escape and exhaust speed alone. Jupiter’s own binding energy, mining and coupling would increase the cost. An internal slingshot only redistributes momentum. [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Bădescu and Cathcart](https://doi.org/10.1007/1-4020-4604-9_12) · [Korycansky et al.](https://arxiv.org/abs/astro-ph/0102126)

## 4. What sets the limits

**Power.** If solar power buys lift alone, the thrust per useful watt is $v/e_L$ for a fully escaping flow with independently powered jets. If solar power buys lift and exhaust kinetics, the corresponding ratio is $v/(e_L+v^2/2)$. It peaks at the surface escape speed, with equal lift and kinetic costs. A supplied jet at fixed classical kinetic power gives $F=2P/v$. A directed photon beam gives $P/c$. The $2P/c$ force on a perfectly reflecting station counts the incident and reflected beams at that station. The whole Sun and engine count only net momentum exported.

**Thermal throughput.** The model caps lift work at $L$, equivalent to $M/\dot M\ge t_{\rm KH}=GM^2/(RL)$. Initially this is 31.4 Myr, with an upper flow of $2.01\times10^{15}$ kg/s or $3.18\times10^{-8}$ M☉/yr. The dynamical time is 0.442 h. A Kelvin–Helmholtz time is a global estimate of thermal adjustment, so this is a useful comparison scale and a generous model cap. It provides neither a physical ceiling on externally powered lift nor a guarantee of stable local extraction. A ten-KH margin costs a factor of ten in acceleration and gives a 229,000-year braking trip. Rates inferred for evolved OH/IR stars involve different envelopes and driving mechanisms. [Ge et al.](https://doi.org/10.1088/0004-637X/812/1/40) · [Decin et al.](https://doi.org/10.1038/s41550-019-0703-5)

**Mass and light.** With $x=M/M_0$, the adopted equilibrium approximation uses $L\propto x^{3.5}$ and $R\propto x^{0.8}$. Lift-only flow scales as $x^{3.3}$. When sunlight also pays for return kinetic energy, the flow denominator includes a constant return cost and a binding cost proportional to $x^{0.2}$. The upper case also recalculates its small fusion lift charge as $M$ changes. For slow mass loss an adiabatically expanding Earth orbit has $a_{\rm orb}\propto x^{-1}$, so the assumed luminosity exponent range 3.5–4 gives 53–56% of initial irradiation after 10% loss, before any compensation. The corresponding $M/L$ timescale multiplier is 1.30–1.37. The present Sun’s remaining life and thermal readjustment require stellar evolution with its current composition profile. A cross-star mass–luminosity fit is only a sensitivity estimate. For constant specific momentum $p$, the classical rocket equation is $\Delta v=p\ln(M_0/M)$ and gives the mass-budget velocity scale. [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Eker et al.](https://doi.org/10.1093/mnras/sty1834) · [Minton and Malhotra](https://arxiv.org/abs/astro-ph/0612321)

## 5. Earth and the other planets

The Sun accelerates and each planet sees a uniform $-\mathbf{a}$ term in the Sun frame. Neptune's initial solar gravity is $6.56\times10^{-6}$ m/s². For polar thrust the model demands acceleration below 1% of local gravity at screened aphelia and disjoint radial ranges for adjacent planets. The averaged Stark model conserves the axial component of orbital angular momentum and bounds polar eccentricity by $[e_0^2+(1-e_0^2)\sin^2 i_0]^{1/2}$. The upper case clears this retention proxy. Mutual perturbations, small bodies and plume effects remain outside the screen. [JPL elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [Namouni and Guzzo, §§5–6](https://arxiv.org/abs/0705.3219)

For a circular orbit, the averaged eccentricity is $|\sin\phi|\cos\beta$ with $\phi=3at/(2n a_{\rm orb})$ and thrust latitude $\beta$. The early slope is $3a\cos\beta/(2n a_{\rm orb})$. DOP853 integrates the unaveraged two-body equations for 500 years with constant forcing. At $10^{-6}$ m/s², the fitted slopes are 0.001588/yr in-plane and 0.001169/yr at the Alpha Cen tilt, versus 0.001589 and 0.001170 analytically. Linear scaling gives 0.159 and 0.117 per Myr at $10^{-10}$ m/s², respectively. Pure polar forcing has zero averaged circular slope. Its nonzero numerical values are orbital-period terms. The larger tilted run tests the turnover, and a separate eccentric polar run tests the finite-eccentricity response. For the in-plane case the smaller test acceleration avoids a near-radial orbit during the run. Real drives use the integrated Stark phase, with orbital speed changing as the Sun loses mass. Braking reverses the phase, so the maximum excursion usually occurs around the switch. [Namouni and Guzzo, eq. 26](https://arxiv.org/abs/0705.3219)

Polar scalar eccentricity evolves as $e_0|\cos\phi|$ when Earth's angular momentum starts parallel to the thrust. The polar screen adds a small allowance for orbital-period effects. Tilted bounds use the maximum change of the **eccentricity vector** over unknown initial apsidal phase. This also bounds the change in its magnitude. Precession rotates that vector, which can limit accumulated forcing. The illustrative model uses one fixed apsidal mode at Laskar’s $g_3=17.368$ arcsec/yr. For a constant step with forcing strength $S=3a\cos\beta/(2n a_{\rm orb})$, maximum excursion by time $t$ is $2S\sin[\min(g_3 t,\pi)/2]/g_3$. The mission screen uses the saturated step envelope for one monotone burn and twice that envelope for a reversal. Pure polar forcing contributes zero direct drive in this linear model, so the finite-eccentricity polar result is carried over from the undamped calculation. Actual Earth motion includes several apsidal and nodal modes. The two-body integrations validate Stark dynamics and leave the precession sensitivity untested. A large envelope means the model cannot certify the threshold and is not a prediction of actual eccentricity. [Laskar et al., Table 3](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2)

| Tier and burn | Myr | Polar Δe | Alpha Cen Δe, no precession | Alpha Cen Δe, g₃ envelope |
|---|---:|---:|---:|---:|
| Baseline, 1 Myr | 1 | 1.12e-05 (pass) | 0.0269 (0.05 only) | 0.00064 (pass) |
| Baseline, 10 Myr | 10 | 0.0011 (pass) | 0.263 (fail) | 0.000644 (pass) |
| Baseline, accelerate only | 1.9 | 4.03e-05 (pass) | 0.0511 (fail) | 0.000641 (pass) |
| Baseline, accelerate and brake | 2.69 | 2.01e-05 (pass) | 0.0362 (0.05 only) | 0.00128 (pass) |
| Fastest plausible, 1 Myr | 1 | 0.000293 (pass) | 0.138 (fail) | 0.00328 (pass) |
| Fastest plausible, 10 Myr | 10 | 0.0167 (0.05 only) | 0.753 (fail) | 0.00331 (pass) |
| Fastest plausible, accelerate only | 0.839 | 0.000206 (pass) | 0.116 (fail) | 0.00328 (pass) |
| Fastest plausible, accelerate and brake | 1.19 | 0.000103 (pass) | 0.0818 (fail) | 0.00657 (pass) |
| Stretch, 1 Myr | 1 | 0.0167 (0.05 only) | 0.753 (fail) | 0.0442 (0.05 only) |
| Stretch, 10 Myr | 10 | 0.0167 (0.05 only) | 0.753 (fail) | 0.0455 (0.05 only) |
| Stretch, accelerate only | 0.229 | 0.0027 (pass) | 0.404 (fail) | 0.0441 (0.05 only) |
| Stretch, accelerate and brake | 0.324 | 0.00137 (pass) | 0.293 (fail) | 0.0882 (fail) |
| Fastest physically allowed in the model, 1 Myr | 1 | 0.0167 (0.05 only) | 0.753 (fail) | 0.91 (fail) |
| Fastest physically allowed in the model, 10 Myr | 3.74 | 0.0167 (0.05 only) | 0.753 (fail) | 0.98 (fail) |
| Fastest physically allowed in the model, accelerate only | 0.0512 | 0.0167 (0.05 only) | 0.753 (fail) | 0.884 (fail) |
| Fastest physically allowed in the model, accelerate and brake | 0.0724 | 0.0167 (0.05 only) | 0.753 (fail) | 1.77 (fail) |

Pass means Δe below 0.01. “0.05 only” means the loose threshold passes. “Fail” means the screen cannot establish either threshold. Directions are fixed, as is the precession frequency in the sensitivity case.

Constant, unreversed acceleration boundaries below are in m/s² for Δe = 0.01 / 0.05 and use present solar mass. A dash means that the aligned polar secular response never crosses the 0.05 threshold within this averaged model. The linear precession model alone likewise supplies no finite polar limit.

| Constant step | Myr on | Plane, no precession | Polar, no precession | Alpha Cen, no precession | Plane, g₃ | Alpha Cen, g₃ |
|---|---:|---:|---:|---:|---:|---:|
| 1 Myr | 1 | 6.29e-12 / 3.15e-11 | 7.29e-10 / — | 8.55e-12 / 4.27e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, accelerate only | 1.9 | 3.31e-12 / 1.66e-11 | 3.84e-10 / — | 4.5e-12 / 2.25e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, accelerate and brake | 2.69 | 2.34e-12 / 1.17e-11 | 2.71e-10 / — | 3.18e-12 / 1.59e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, accelerate only | 0.839 | 7.5e-12 / 3.75e-11 | 8.69e-10 / — | 1.02e-11 / 5.1e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, accelerate and brake | 1.19 | 5.3e-12 / 2.65e-11 | 6.14e-10 / — | 7.2e-12 / 3.6e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, accelerate only | 0.229 | 2.75e-11 / 1.37e-10 | 3.18e-09 / — | 3.73e-11 / 1.87e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, accelerate and brake | 0.324 | 1.94e-11 / 9.72e-11 | 2.25e-09 / — | 2.64e-11 / 1.32e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, 10 Myr | 3.74 | 1.68e-12 / 8.41e-12 | 1.95e-10 / — | 2.28e-12 / 1.14e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, accelerate only | 0.0512 | 1.23e-10 / 6.15e-10 | 1.42e-08 / — | 1.67e-10 / 8.35e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, accelerate and brake | 0.0724 | 8.69e-11 / 4.35e-10 | 1.01e-08 / — | 1.18e-10 / 5.9e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |

## 6. Selected designs and what binds

**Fastest plausible.** Fusion pays for the return jet and frees sunlight for lift, giving 1.314×. Higher primary momentum per kilogram adds 3.903×. The 25% end-to-end assumption applies to both jets, with 10% sunlight capture and ideal lift efficiency. The fixed-distance braking case clears the strict polar Earth screen. Aiming along Alpha Cen requires the one-mode precession assumption to clear the same screen.

**Stretch.** Burning the hydrogen and helium raises usable energy to 4.97e+14 J per kg of feed. At 25% directed conversion, the escaping ash gives 68.9× versus baseline with full feed ejection. It needs direct coupling of the jet reaction to the Sun by pressure, fields or another sized mechanism. Sunlight pays for lift while the reactor handles the larger energy throughput. The polar braking case passes the strict eccentricity screen, and the tilted braking case fails both screens even in the one-mode sensitivity.

**Fastest physically allowed in the model.** The cap sets initial throughput. Usable fusion power at the cap is 2,604 times solar luminosity, with 0.0346% of that power going to lift after crediting the intercepted sunlight. The model directs the balance into axial ash momentum. At fixed mass flow and directed energy, a common exhaust velocity maximizes total directed momentum. The gain stack is 1.314× free the solar return budget, 4× expel the rest of the feed, 10× raise throughput to the cap, and 26.24× raise the momentum per kg. At sustained operation the mass budget binds at 3.74 Myr. The braking case passes the loose polar Δe threshold, while the strict 0.01 condition lowers the modeled polar thrust ceiling for this trip to **1.28e-08 m/s²** at fixed specific exhaust and proportional lift funding. The upper case also fails the 95% direct-flux proxy by 1 Myr and leaves local heating and waste radiation unresolved. Even a small fractional power loss at this throughput is a large heat load. A He-only feedback example at 1% net recycling gives 5.33× but adds a coupling and control system outside the D pusher. The idealized linear loop becomes singular at 1.327% net recycling, where finite throughput and feedback stability must replace the linear estimate.

**Kinematics and the target.** For constant acceleration from rest, $d=at^2/2$, $t_{\rm accel}=\sqrt{2d/a}$, and $t_{\rm brake}=2\sqrt{d/a}$ for equal-magnitude acceleration and braking. The model integrates changing acceleration, switches at equal speed impulse and coasts if the mass cap would otherwise prevent covering the distance. All displacements use a straight line relative to an unforced Sun. Kervella Table 2 gives Alpha Cen AB’s ICRS astrometry at epoch 1991.25, yielding ecliptic latitude -42.59°, speed components 23.38 km/s transverse and -22.332 km/s radial, and a rectilinear closest approach of 3.157 ly about 27,951 years after the epoch. This uses $t_*=-\mathbf r\cdot\mathbf v/|\mathbf v|^2$ and excludes Galactic curvature. The Sun's 18.0 km/s peculiar speed is relative to the local standard of rest. The benchmark assumes a fixed 4.37 ly and zero final relative speed against that reference. Rendezvous needs a moving-target trajectory. [Kervella et al., Table 2](https://arxiv.org/pdf/1611.03495) · [Schönrich et al.](https://arxiv.org/abs/0912.3693)

```bash
../../design/.venv-dyson/bin/python -B speedup.py
```
