# 03 Thermal

## Iteration 1 baseline

- Use shaded two-faced 330 K panels for a 350 K compute hot side. The assumed 10 K coolant rise and 100 kPa pressure drop give approximately 30 million kg/s of distributed coolant flow and 4.9 GW of pump draw against the bus reserve. About 1,070 km² and 5.35 × 10⁹ kg of installed panels include 25% spare capacity, plus 0.65 × 10⁹ kg of transport hardware.
- Thermal hardware costs roughly $60 billion–6 trillion at $10–1,000/kg before delivery. Verify shading, leaks and failed-loop isolation across the 5-year collector window. Isolated membranes sit near 280 K and 384 K at 1 and 0.55 AU. Dense coverage risks re-interception and thermal coupling. [Thermal outputs](../calcs/out/03_thermal.json), [Wright et al. waste-heat framework](https://arxiv.org/abs/1408.1133)

## Archived subsystem study

> The following baseline proposals, numerical tables and interface assumptions are superseded. The original trade rationale and citations are retained for reference.

**Design choice.** Use unconcentrated PV with both faces exposed for the first direct-PV demonstration. For inner-orbit concentrators, use a low-solar-absorptance mirror with a high-emittance back and a separately cooled receiver. Concentration below is the *delivered* receiver irradiance divided by local sunlight. Mirror reflectance, spill and incidence angle further reduce delivery from a given aperture.

| Quantity | Value | Unit | Script |
|---|---:|---|---|
| PV at 0.39 / 1 AU | 251 / 44.1 | °C | `03_thermal.py` |
| Operating PV efficiency at 0.39 / 1 AU | 9.69 / 19.26 | % of incident power | same |
| PV efficiency penalty at 0.39 / 1 AU | 10.31 / 0.74 | percentage points | same |
| Required summed face emissivity at 0.39 AU, 100 / 150 °C | 6.05 / 3.77 | dimensionless | same |
| Max solar absorptance at 0.39 AU, 100 / 150 °C | 0.376 / 0.489 | fraction | same |
| Max concentration at 0.39 AU, 100 / 150 °C | 0.281 / 0.451 | suns | same |
| Max concentration at 1 AU, 100 / 150 °C | 1.85 / 2.96 | suns | same |
| Mirror at 0.39 AU, high / low back emissivity | 345 / 630 | K | same |
| Radiator footprint at 300 / 350 / 400 / 500 / 600 K | 1,210 / 653 / 383 / 157 / 75.6 | km²/TW waste | same |
| Radiator mass at those temperatures | 6.05 / 3.26 / 1.91 / 0.784 / 0.378 | billion kg/TW waste | same |

**Model and near-term engineering.** For Sun-normal films, `(α − η) S = (ε_front + ε_back) σ T⁴`. PV uses α = 0.91, ε = 0.85 per face (assumed), and shared reference efficiency at 28 °C derated by 0.231% relative per K from the AZUR beginning-of-life slopes. The 251 °C result extrapolates past the 140 °C data limit and indicates overheating. At 0.39 AU, even black faces fall short. The absorptance limits assume unchanged spectral conversion at the chosen temperature and require a filter that preferentially rejects nonproductive wavelengths. At 150 °C, a perfectly coupled shaded two-sided radiator would need an additional 1.15 m² per m² of PV. Radiator values assume two faces with ε = 0.90, 5 kg/m² of footprint, and clear views to cold space. One usable face doubles footprint and mass. An illustrative 40%-efficient central converter producing 1 TW rejects 1.50 TW and needs 235 km² at 500 K. Heat pumps, heat transport temperature drops and solar loading are outside these ideal balances.

**Waste heat and far-future scaling.** Supplying 1 TW of local compute at 0.39 AU gives an illustrative 8.39 TW of PV heat plus 1 TW of compute heat, with wavelength-spectrum peaks at 5.53 and 8.28 µm. If the later targets thermalize 1% and 100% of solar luminosity, the isotropic 350 K scenarios give 22 µm flux densities of 8.04 and 804 Jy at 10 pc. Full thermalization within a spherical 0.39 AU black outer surface requires an effective 630 K and peaks at 4.60 µm. Dense swarms require mutual-irradiation and escape calculations before assigning a temperature or predicting survey detectability. PV and radiative cooling have flight heritage. The assumed lightweight assembly, TW heat transport and dense-swarm geometry remain speculative.

**PROPOSED BASELINE CHANGE:** Put the direct-PV demonstrator at 1 AU for 44 °C and 19.26% under these assumptions. The ideal Sun-normal orbit floors are 0.736 AU for 100 °C and 0.581 AU for 150 °C. Retain 0.39 AU for analysis of mirror-fed receivers pending thermal qualification.

**Interfaces and open work.** 01/09 get orbit and efficiency constraints. 02/05/06 supply spectral coating properties, degradation, laminate temperature limits and radiator mass. 04 supplies receiver flux, waste load and coolant temperatures. 07 gets installed radiator mass once sized. 08 supplies pointing, eclipse and mutual view factors. Validate cell and coating response under the actual spectrum, solve hot spots and transient survival, and verify radiator heat transport.

**Sources opened via curl.** [AZUR 3G30A datasheet](https://www.azurspace.com/media/uploads/file_links/file/bdb_00010893-01-00_3g30-advanced_6x12_LrDRZvU.pdf), [Wright et al., Ĝ I](https://arxiv.org/abs/1408.1133), [Wright et al., Ĝ II](https://arxiv.org/abs/1408.1134).
