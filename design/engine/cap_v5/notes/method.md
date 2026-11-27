# Reproducing the Case S v5 review

Run from `design/engine/cap_v5` with the project interpreter. Each step replaces its own JSON atomically. The model reads the original constants and the final check reads the v3 and FILM ledgers. No step launches the project-wide eval runners.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
../../.venv-dyson/bin/python -B calcs/study.py
../../.venv-dyson/bin/python -B calcs/planet_screen.py
../../.venv-dyson/bin/python -B calcs/distributed_gravity.py
../../.venv-dyson/bin/python -B calcs/glint.py
../../.venv-dyson/bin/python -B calcs/release.py
```

## Optical and thermal calculation

The model divides the cap and the photosphere separately into equal-area latitude bands. At each panel it samples position in the band, position on the projected uniform-radiance solar disk, two orthogonal Gaussian normal errors, and the sign of the azimuthal cant with scrambled Sobol points. The local basis is radial, poleward and east. The slope is 2 mrad **per component**, with independent 0.1 mrad pointing jitter in quadrature. The 2D RMS magnitude of the slope alone is 2.83 mrad. A uniform disk, negligible transit-time feedback, and instantaneous local Lambertian photospheric reradiation are assumptions shared with the comparison case.

For an incident unit ray **k** and outward unit normal **n**, the reflected ray is **k** − 2(**k**·**n**)**n**. The incident weight on *physical* coated area is multiplied by (**k**·**n**)/(**k**·**r**). The nearest photosphere intersection on the backward ray identifies the emitting band. The nearest forward intersection on the reflected ray identifies the heated band. Each intercepted ray contributes **k** − ρ **k′** to the panel. Rays that miss the photosphere are checked for a second encounter with the spherical cap. The source brightness solves a linear return operator. IR falling on the Sun is integrated by reversing the finite-disk rays and reemitting in the receiving solar band. Opaque, specular solar reflection with absorption of the remainder is an assumption. The missing CAD area is assigned zero optical and thermal action.

For IR, both the fixed facets and steering facets have front and rear radiosities. Each class has its own temperature and equal-area ± facets. For patches separated by a chord of length l, the ordinary diffuse view factor is proportional to cosθ₁ cosθ₂/l². On a radial sphere the radial direction cosine at either end is l/(2R), so the exchange per unit spherical area is constant. The code multiplies this radial kernel by both actual projected cosines relative to the radial cosine and integrates over azimuth. At a grazing chord, projected interception by several patch populations is capped at unity, symmetrically at both ends to preserve reciprocity. Unresolved self-view of the 10 m folds, shadowing by finite ribs, hub emission, specular IR and wavelength-dependent emissivity need measured or bay-resolved kernels. Reciprocity and total power closure test the effective model, not its microscopic accuracy.

Writing incoming IR as H, outgoing radiosity as J, and B as blackbody exitance, each class solves

```text
(εfront + εback) B = Qsolar + εfront Hfront + εback Hback
Jface = εface B + (1 − εface) Hface
H = view_matrix × J
T = (B / σSB)^(1/4)
```

The IR force includes incoming momentum on each chord and the two Lambertian recoil vectors. The complete optical and thermal solution is repeated with revised meridional vane angles until the local signed residual closes. Areal equilibrium mass is radial pressure divided by GM/r². A second axial-force calculation sums direct solar recoil and the integrated panel forces, including any tangential residual. Axisymmetry cancels net east force analytically. The JSON also reports the sampled east component. Tilted faces and the CAD area correction are enabled for v5. The AUD reproduction switch uses nominal solar aperture and radial IR faces.

For each ring the primary reserve metric is twice the smaller distance of zero force from the negative and positive command-stop forces, divided by their span. Both stops receive a new optical and IR solve with all meridional vanes at that stop. The output also reports a fixed-light command estimate from sin(v) cos²(v). The collective-stop and fixed-illumination estimates agree within a small fraction of the design margin. A neutral reference can have its entire mechanical travel unused while carrying a nonzero lateral force. The collective-stop and retrim results give its relevant balancing margin.

Earth irradiance integrates projected photospheric radiance and each face's projected radiosity at finite observer distance. Rays from the far cap pass through the near cap's directional transmission and the Sun can occult them. Ratios are relative to bare sunlight **at the same distance**. A detector intercepting a pencil from any direction represents total power on a small spherical Earth. The shade attenuates the solar disk alone. The Earth grid brackets latitude and radius independently, so it provides conservative sampled combinations for the specified axes. It is not an annual ephemeris. Uniform or correlated changes in BRDF, seasonal spectrum and spatial redistribution of heating remain unqualified.

## Planet calculations

The first screen integrates linear Laplace–Lagrange eccentricity and orbital-plane variables with uniform solar acceleration, against an unforced twin. The code integrates Laplace coefficients by adaptive quadrature, then steps the affine system with matrix exponentials. It uses JPL J2000 base elements and planetary system GMs. It covers the native secular frequencies and a substitution of La2004 frequencies with the same eigenvectors. Twenty-five slow-mode perturbations between −2% and +2% and 1 kyr samples refine the nine-node, 2 kyr calculation. Both ecliptic signs are screened. With a fixed vertical component the in-plane response is complex-linear, so the sum of vertical-only and horizontal-response magnitudes bounds all thrust azimuths at the solar tilt. The mission uses its own acceleration and time to reversal.

The second screen adds each planet's **direct** acceleration from the azimuthally distributed ring masses to the uniform relative forcing. The acceleration already assigned to the Sun includes the pull transmitted through statite equilibrium. Subtracting the ring gravity at the Sun a second time would double-count it. Numerically average the eccentricity-vector and orbital-normal derivatives on a Kepler ellipse with eccentric-anomaly time weighting. Linearize in the four eccentricity/plane components about a circular coplanar orbit with centered differences. A uniform test field reproduces the independent acceleration generator with relative matrix error below 10⁻⁷. The integration doubles both mass quadrature and orbital phase sampling. Its comparison keys specify the actual north axes, +thrust or reversed narrow cap, and the time window. Mercury's eccentricity makes linearization and omitted nonlinear secular modes important. No 100 Myr nonlinear N-body validation is claimed.

For reflected-light clearance, find where each nominal beam intersects each orbital radius, including both crossings interior to the cap. Solve for the extrema of axial latitude across each individual panel ring. Enlarge the angular cone by the full solar disk angle plus twice the radial six-sigma normal-error allowance. The finite-distance angular gain is bounded using the smallest observer radius. Across the perihelion–aphelion mesh an analytic radius pad covers the gaps. Compare both signed ray hemispheres to the orbital latitude band determined from its J2000 orbital pole. A positive clearance excludes the specified core on that orbit. Gaussian errors have infinite tails. A negative clearance says the bound is inconclusive. For failed alternatives a secondary test retains the osculating periapse/latitude correlation. Neither method establishes lifetime exclusion on precessing orbits or measures a diffuse optical tail.

## Output interface

`out/cap_v5.json` is the evaluation input. Its top-level performance figures refer to the fresh 75° case, and its top-level shade fraction refers to the equatorial 1 AU comparison. Solar-axis shade envelopes are in the polar and aged records. Tables in ring order run **rim to pole**. Mass covers all supported dry equipment and ballast. The mission records distinguish a continuously pushed polar displacement from a narrower accelerate/brake benchmark. Commissioning occupancy zero is the limit of an isolated test tile. It has finite per-tile support and zero fleet thrust. The other JSONs preserve intermediate candidates, checks at separate resolutions, and planetary sensitivity results. The release records their SHA-256 digests.
