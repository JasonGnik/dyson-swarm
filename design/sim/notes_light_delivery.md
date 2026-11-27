# S1 · Lifting-mirror light delivery

**Review fixes.** Added radial return, separated whole-Sun and patch power, reported exact binomial sampling intervals, and applied the passive radiance ceiling to the full-power footprint.

**Model.** The run traces 800,000 rays per case from a finite solar disk with linear limb darkening (u=0.6). The 1 km flat facets orbit at 0.4 AU in a ±30° band. Patch-aimed facets steer the central ray toward one equatorial point. Radial normals steer it toward the facet’s own sub-mirror point, spreading the return. Both baselines use 0.1 mrad slope error and 100 µrad pointing jitter per axis. They share ray draws. Shadow legs are independent conditional on mirror depth in the thin Poisson screen, giving 0.9063 inbound and 0.8242 combined transmission. A spatially resolved swarm could correlate those legs, particularly on retraced paths.

| Return or projected patch radius | Delivered W | Sim / design watts | Geometric hits and 95% hit-rate interval |
|---|---:|---:|---:|
| Radial, anywhere on Sun | 2.805e25 | 0.958 | |
| Patch-aimed, anywhere on Sun | 1.688e25 | 0.577 | |
| Patch-aimed, 0.01 R☉ | 1.286e21 | 0.0000439 | 29, 0.00243–0.00521% |
| Patch-aimed, 0.03 R☉ | 8.958e21 | 0.000306 | 202, 0.0219–0.0290% |
| Patch-aimed, 0.10 R☉ | 1.064e23 | 0.00363 | 2,403, 0.289–0.311% |
| Patch-aimed, 1.00 R☉ | 1.108e25 | 0.378 | |

Intervals describe geometric hits before brightness, projected aperture, reflectivity and shadow weighting. Design delivered power is $2.9284\times10^{25}$ W. Passive optics give $F_{\mathrm{add}}\le\pi I_{\max}=F_\odot/(1-u/3)=7.867\times10^7$ W/m². Full design power needs at least $3.722\times10^{17}$ m² of absorbing surface. Inverting $A=2\pi R^2(1-\cos\theta)$ gives a single-cap projected radius $R\sin\theta=0.479R_\odot$, correcting the review’s $0.34R_\odot$ estimate. The $0.10R_\odot$ cap requires 24.4× the ceiling to receive full power.

**Verdict.** **WEAKENS** broad optical delivery against the design watts under the module’s threshold of 1× for CONFIRMS. **BREAKS** compact-patch concentration for the modeled flat facets. The radiance ceiling also excludes full power in the compact cap for passive figured optics with the modeled source.

**Validation and limits.** Tests recover full finite-disk return for ideal radial facets, point-source and jitter limits, opaque power balance and Poisson screening. Every cap mean in the baseline production grid stays below the radiance ceiling. Swarm dynamics, deposition depth, lifting region and collectible flow remain unresolved. [Results](out/light_delivery.json) · [Plot](out/light_flux_map.png)
