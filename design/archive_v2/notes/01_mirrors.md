# Mirror element and statite sizing

The lifting element is a 1 km square screening design. At 6 g/m², one module can be launched as a 6 t package before packaging allowances, while a smaller tile would require more independent controllers per aperture. An aluminised film rejects heat directly from its faces. A small PV patch powers controls and sensors, with operations assumed sunlit.

| Quantity | Value | Unit | Script |
|---|---:|---|---|
| Lifting flux / equilibrium | 8,507 / 427 | W/m² / K | 01_mirrors |
| Lifting film operating limit / margin | 473.15 / 45.84 | K / K | 01_mirrors |
| Radiation force / characteristic acceleration | 53.9 / 0.00899 | N / m/s² | 01_mirrors |
| Beta at 2 / 6 / 10 g/m² | 0.727 / 0.242 / 0.145 | fraction | 01_mirrors |
| SRP-modified circular speed / period | 41.0 / 106 | km/s / days | 01_mirrors |
| Electronics PV | 100 / 0.118 | W / kg | 01_mirrors |
| Ideal / optical hover limit | 1.53 / 1.45 | g/m² | 01_mirrors |
| Statite hover loading / thermal radius | 2.1827 / 0.5592 | g/m² / AU | 01_mirrors |

The lifting mirror uses directly aluminised polyimide as its candidate film. Dunmore lists a 290 °C upper operating temperature for its aluminised Kapton film. The provisional 200 °C limit reserves 90 °C below that rating for local temperature gradients and degradation. The modeled equilibrium at 0.4 AU clears the provisional limit by 45.84 K. Dunmore's listed film starts at 7.6 µm, above the CAD all-film thickness allowance of 4.23 µm. Qualify a thinner flight laminate, its joints and its optics under representative flux, tension and ageing. [Dunmore material properties](https://www.dunmore.com/products/aluminized-polyimide-film.html)

The orbit assumes radial SRP, with effective gravity reduced by beta. Specular incidence for a solar target is near normal under the point-source approximation. The cap is a spherical normal-incidence reflector. The Sun absorbs the specular return and reradiates it isotropically, multiplying the cap irradiance by 1.5004458493153945. The same gross incidence of 2.1285630124214783e+26 W sets radial radiation pressure and film heating. Radial photon force balances solar weight at 2.1827482844902693 g/m² with a radius of 0.5591568837930753 AU at 400.0 K. The 75.0° rim gives 7.423469662197234° of direct sightline clearance after the configured inclination and solar-disk allowances. The recoil calculation includes the momentum transferred back to the Sun by the reflected beam. The model assumes symmetric film emission and omits secondary thermal exchange, detailed finite-disk reflection and dynamics. Fixed inverse-square force balance is radially neutral. Film properties, optical figure, kilometre deployment, degradation and two-sided effective emissivity are UNVERIFIED design assumptions.

[Outputs](../calcs/out/01_mirrors.json) · [Caplan Table 1](https://doi.org/10.1016/j.actaastro.2019.08.027) · [McInnes stability analysis](https://doi.org/10.1093/mnras/stag100)
