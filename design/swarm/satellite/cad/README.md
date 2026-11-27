# Industrial silicon collector with attached compute leaves

Open [pair.step](pair.step) in a hierarchical STEP viewer. The origin is the bus centre. The positive Z axis points toward the Sun, X follows the photovoltaic spars, and Y follows the compute leaves. STEP uses millimetres. [The drawing and render package](plates/) uses the same assembly. Every newly selected dimension, material grade, contact property and mechanism load is an **ASSUMPTION** until hardware test or acceptance.

The clear-light configuration operates at 0.65 AU. Four 25 × 6.25 m wings cant by 32°. Opposed outside edges rise sunward. Each cassette has five series strings. Each string snakes through four rows of 80 diced back-contact cells. A cell measures 60 mm across, its glass slip measures 61 mm, and centres are 62.5 mm apart. Via windows in the adhesive, carrier and rear coating expose the positive and negative lands to the copper interconnect. Returns connect alternating rows inside the cassette perimeter. Signed copper collector strips connect the string fuses and return conductors to the rear jumper. The CAD optical faces have their physical gauges. The whole-spacecraft pictures use a reduced mesh at features smaller than a pixel. [Cell and finish model](photonics.py)

The central bus routes power through a protected 1 kV port to eight converter cassettes. Each cassette spreads its heat across a separate white-coated fin with four contact zones. The upper and lower half of each compute leaf have separate 48 V trunks. A deposited film, aluminium skin, copper landing and solid thermal interface connect each of 9,984 packages to its tile. One enclosure contains the power stages for each quadrant. The computer has 156 one-square-metre, independently removable radiating tiles with sixteen open-grid cards each. The 0.254 mm candidate AZ-410 finish covers exposed fin, tile and card surfaces. The model masks contacts, interfaces and test access. The mass register retains the gross finish stock ceiling. The supplier publishes optical properties for dry thickness bands. The model uses an assumed cured density of 2,500 kg/m³. [Fin and cable layout](components.py) · [AZ Technology](https://www.aztechnology.com/product/38/az-410)

The two propulsion pods each carry a 32 kg solid magnesium billet. Four edge-on radiator petals per pod have grooved conducting header saddles, graphite straps, integral wicks and two separately sealed titanium/water pipes each. The cartridge lies diagonally between the fins. Two fork arms bypass the cartridge and connect the mast to the head mount. A puncture removes the affected pipe's water inventory. The host and pod have separate thermal paths. The eight tip vanes use a geared elevation shaft, rotating base ring, encoder and controller. The body carries two star cameras and a pair of fixed optical crosslinks with a fine-steering mirror and motorized shutter. [Assembly components](components.py) · [Mechanisms and electronics](equipment.py)

## Assembly and deployment

1. Seat the central bus, attach both cooled leaves with the drive inhibited, and verify the isolated 1 kV connector. Keep the customer disconnect open and both propulsion heads off.
2. Assemble each pair of segmented longerons from the root. The root ferrule takes one side of the first 130 mm split sleeve. Interior sleeves centre on seams. Through-pins engage both sides. Attach transverse battens, cassette harness clamps and the edge tension cables.
3. Release the drum pawls in opposing pairs, pay out the blankets, and stop on asymmetric tension or encoder disagreement. The spring carriage takes up slack. Verify the root support through the shoulder pin, pierced lug, grooved retainer and bolted anchor. Extending two wings together limits unbalanced torque.
4. Extend and latch the two compute leaves and axial masts. Seat the two magnesium cartridges, check isolated heaters, and verify the outward head axes. Extend the nested vane struts, deploy and tension each foil, and sweep the actuators under current limit.
5. Continuity-test each string and rail, open the optical shutters, measure vane response, command the thermal cant, and enable the load only after both power and temperature telemetry agree. The model represents the nominal deployed geometry. Deployment transients, jam recovery and release shock require hardware tests. [Operating cases](../analysis/) · [NASA ROSA heritage](https://www.nasa.gov/directorates/stmd/impact-story-roll-out-solar-arrays/) · [JAXA photon-pressure experiment](https://www.jaxa.jp/press/2010/07/20100709_ikaros_e.html)

## Mass and readback

[The mass report](mass_properties.json) records every named part, installed quantity, B-rep volume, selected material density, mass source, budget row, assembly bounds and mass centre. For machined material, the readback multiplies the independently reopened B-rep volume by density. For purchased electronics and motors, the allocated unit mass pays for modeled stock first. A named semiconductor, armature or electrochemical stack carries the remaining supplier allowance. Its volume is an engineering envelope. The total mass is therefore a mixed stock-and-equipment estimate. The independent register holds unused procurement allowance and charges each stock overrun. [Independent procurement basis](../materials/procurement_basis.json) · [Installed register](../materials/installed_register.json)

[The native fit report](native_checks.json) records exercised bearing sweeps, selected clearances, the local optical pupil cones, the structural load case and definitions versus occurrences. Repetition in cells, electronics, bolts and thermal hardware drives the installed occurrence count. The previous station reference has 626 leaf labels for 626 occurrences. Each subsystem has its own definition count and the fit report also counts distinct solid/face/volume signatures. The gap and collision checks cover the interfaces identified in that report. An all-pairs deployment interference and tolerance analysis is open.

### Measured assembly

| Quantity | Readback |
|---|---:|
| Installed solid occurrences | 2,059,364 |
| Distinct part and assembly definitions | 653 and 43 |
| Distinct solid-count, face-count and volume signatures | 596 |
| CAD volume × material density | 2,122.248 kg |
| Supplier mass residual across 28 definitions | 341.339 kg |
| Measured assembled mass with magnesium | 2,463.587 kg |
| Independently sized procurement estimate | 2,471.362 kg |
| Conservative installed mass, including line-item overruns | 2,500.836 kg |
| Local X, Y, Z extents | 62.034 × 28.035 × 10.220 m |
| Estimated mass centre relative to the hub | +0.38, +0.56, +239.56 mm |

The largest supplier allowance covers the 2,496 populated cards, 144.77 kg. The 9,984 compute packages carry 47.92 kg, the 32 endpoint power quadrants carry 40.69 kg, and the 40 PV-stage halves carry 29.50 kg in supplier allowances. Their mechanical carriers, cooling surfaces, optics and distribution hardware are accounted separately where represented. Commodity semiconductor packages, fuse bodies, eight local looms and individual purchased ICs retain reduced internal geometry. The reference station has 626 placed solids and 58 distinct solid-count, face-count and volume signatures. These counts use the released station STEP.

The reopened rotor key and flange clear the fixed retainers by at least 4.50 mm across the ten sampled angles. The Mg cartridge clears the radiator and fork by 42.18 mm and 37.66 mm respectively. Two 140 mm entrance-barrel clearance envelopes avoid all encountered spacecraft solids over 33 m at a 0.35° half-angle. Each optical train has a 104 mm internal stop. [Native joint, load and clearance readback](native_checks.json)

Four captured bolts per tile transfer load through insulating seals, aluminium spacers and bonded collars to transverse rails. Crossed bonded nodes connect all three longitudinal backbones, including at the segment splices. Moving flange adaptors and bolted fixed bearing shoes tie both leaf hinges into the bus. The cooler fins have two independent stays each. The checked free-flight acceleration is 0.0004 m/s² including the transient factor. [Mount stock and dimensions](leaf_support.py) · [Native tile and hinge measurements](native_checks.json)

All four canted wings have a fixed radial seat, running bushing, thrust washers, 160-tooth crown and 16-tooth pinion, engaged brake and eight torque columns. Wheel keys connect the motor and spoke plates. The battery, wheels and optical barrels have service decks, carrier feet or brackets. The vapor line uses a fixed heated 44 mm bore, 18 mm gate and separate corrugated bellows. Four graphite conductors and an enlarged processor strap land on the petal hoop. [Drive and feed stock](bus_support.py)

**Engineering status remains open.** The structural subtotal is 241.118 kg against 226.831 kg independently budgeted (+6.30%, above the ±5% threshold). The root gimbal and bearing account for 37.712 kg against 23.159 kg, and the splice sleeves and pins account for 12.279 kg against 7.040 kg. The remaining eight subsystem subtotals pass their independent mass checks. The eight outrigger tip collars have 0.075 mm radial assembly clearance. They still require positive attachment and deployment locks. The petal hoop and offset pipe saddles have insufficient demonstrated spreading for full burn, and the bus equipment lacks demonstrated conductance from its service decks to the thermal skin. The moving bellows and end heater have exposed radiating area. Further work includes sizing the hot feed through steering, installing and testing the necessary conducting routes, verification of vane positive locking and the complete deployment envelope. Static fit, line-item mass and visual detail are available for review. [Coupled operating cases](../analysis/) · [Formal review](../review/ROUND1.md)

Release STEP SHA-256 `ad07304be5ff73b3c3b335f744c6011d19c6dfda12728c7200bf71a46daef0a1`.

## Reproduction

The project interpreter is Python 3.13. The following command loads CadQuery 2.8.0 and its compatible OpenCascade distribution into isolated scratch space. The environment's existing build123d package uses a different OpenCascade version.

```bash
cd /workspace/dyson-swarm
design/.venv-dyson/bin/python -m pip install --no-cache-dir --target /tmp/dyson_satcad/vendor cadquery==2.8.0
export PYTHONPATH=/tmp/dyson_satcad/vendor OPENBLAS_NUM_THREADS=1
design/.venv-dyson/bin/python design/swarm/satellite/cad/build.py --step
design/.venv-dyson/bin/python design/swarm/satellite/cad/inspect_native.py
```

The generator reads aluminium density from the common design parameters, subsystem dimensions from the released industrial and host schedules, and design-specific gauges from the local parameter file. Exceptional feature dimensions and shapes are in their subsystem modules. The release procedure preserves the separately computed register before the STEP gate and regenerates the installed register after it. [Parameter file](params.yaml) · [High- and low-voltage routing](routing.json) · [Split MPPT connections](mppt_wiring.json) · [Conductor thermal saddles](saddles.json)

The procurement-basis generator must run before the CAD mass comparison. Once the STEP and mass report share a checksum, regenerate the conservative installed register and verify it with the project interpreter.

```bash
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py --procurement-basis
design/.venv-dyson/bin/python design/swarm/satellite/cad/build.py --step
design/.venv-dyson/bin/python design/swarm/satellite/cad/inspect_native.py
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py --check
```
