"""Quantity and unmachined cross-section estimate for the compute leaf load paths."""
import math
from collections import Counter

FRAME = "Leaf transverse truss and root bridges"
CLIPS = "Leaf tile mounting assemblies"
DENSITIES = {"CFRP": 1600., "Al": 2700., "Ti": 4430., "steel": 7800., "PI": 1420., "epoxy": 1150.}


def disk(diameter):
    return math.pi * diameter**2 / 4


def annular(outer, inner, length):
    return (disk(outer) - disk(inner)) * length


def screw(diameter, length):
    return disk(diameter) * length + disk(1.67*diameter) * .8*diameter


def support_items():
    # mm and mm³. The purchase estimate includes the stock before small bolt
    # holes, head recesses or surface relief. Fasteners are counted explicitly.
    assemblies = {FRAME: [], CLIPS: []}

    def item(row, name, qty, material, volume, dimensions, process):
        each = volume * 1e-9 * DENSITIES[material]
        assemblies[row].append(dict(name=name, count=qty, material=material,
                                    geometry=dimensions, unit_mass_kg=each, mass_kg=qty*each, make=process))

    rails = 2 * 14
    nodes = rails * 3
    joints = 2 * 13 * 6 * 4
    item(FRAME, "Transverse collector tubes", rails, "CFRP", annular(28, 26.6, 6000),
         "6,000 mm long, 28 mm OD, 0.7 mm wall.",
         "Wrap and cure a carbon-fibre tube. Trim its ends and gauge the tube before fitting collars.")
    for length, qty in [(25, 48), (95, 36)]:
        item(FRAME, f"Backbone band {length} mm", qty, "Al", annular(75,70.1,length),
             f"75 mm OD, 70.1 mm bore, {length} mm axial length.",
             "Turn the bore and machine its clamp lands. Match short bands to crossovers and long bands to segment splices.")
    item(FRAME, "Crossover transverse collar", nodes, "Al", annular(35,28.1,20),
         "35 mm OD, 28.1 mm bore, 20 mm axial length.",
         "Turn a matching collar for the cross-tube. Join it to the bored backbone node and inspect both axes.")
    item(FRAME, "Crossover web and two clamp ears", nodes, "Al", 20*16*8 + 2*15*12*8,
         "One 20 × 16 × 8 mm web and two 15 × 12 × 8 mm ear blanks per node.",
         "Machine the ears and web as part of the crossover. Drill the two retaining holes against the fitted node.")
    item(FRAME, "Crossover clamp screws", nodes*2, "Ti", screw(4,20),
         "4 mm shank × 20 mm, 6.68 mm head diameter × 3.2 mm high.",
         "Machine or procure captive screws. Verify grip and clamp preload on a representative composite tube.")
    # Twenty bracket blanks retain machining allowance for backing straps and fin feet.
    item(FRAME, "Root backing straps and endpoint bracket blanks", 20, "Al", 100*35*4,
         "100 × 35 × 4 mm equivalent raw plate.",
         "Cut and drill the backing straps and fin mount feet to the mating hole pattern. Deburr and proof-load the joint.")
    item(FRAME, "Moving crosshead arms", 8, "Al", annular(26,23.6,149),
         "26 mm OD, 1.2 mm wall, up to 149 mm stock per arm.",
         "Cut the tube arms to the fitted diagonal. Join the ends to the moving adaptor and root-rail cleat.")
    item(FRAME, "Fixed hinge diagonal stock", 8, "Al", 235*26*3,
         "235 × 26 × 3 mm equivalent stock allowance for each diagonal member.",
         "Prepare the fixed diagonal for the hinge shoe and hub flange. Fit and inspect both ends in the deployed datum.")
    item(FRAME, "Fixed bearing shoes and moving hinge adaptors", 8, "Al", 6800*4,
         "Approximate 6,800 mm² blank face area × 4 mm thickness per part.",
         "Machine the shoe or adaptor to match its hinge bearing or rotating flange. Drill matching bolt holes.")
    item(FRAME, "Root joint and endpoint mount fasteners", 96, "Ti", screw(4,16),
         "4 mm shanks, up to 16 mm grip. Head blank 6.68 mm diameter × 3.2 mm.",
         "Machine or procure the specified screws and check access for retention. Proof torque and mark each joint.")
    item(FRAME, "Endpoint fin stays", 16, "Al", annular(17,14,181),
         "17 mm OD × 14 mm bore, 181 mm stock allowance.",
         "Cut the tubular stay to fit from backbone clamp to fin foot. Verify radiator and harness clearance.")
    item(FRAME, "Endpoint stay attachment collars", 16, "Al", annular(75,70.1,15),
         "75 mm OD × 70.1 mm bore × 15 mm long.",
         "Machine the collar for the main backbone and fit the stay. Gauge the bore and verify retention against axial slip.")
    item(FRAME, "Moving hinge root rail cleats", 8, "Al", annular(34,28.1,14),
         "34 mm OD × 28.1 mm bore × 14 mm long.",
         "Machine the cleat to the cross-rail diameter. Join it to the moving root arm and proof-load the attachment.")
    item(CLIPS, "Keyed rail clip and mounting tab", joints, "Al", annular(35,28.1,12)+20*9*12,
         "35 mm OD × 28.1 mm bore × 12 mm collar, 20 × 9 × 12 mm tab.",
         "Machine the collar and keyed tab from a common blank. Drill the transverse bolt hole and inspect the slot.")
    item(CLIPS, "Hollow tile-to-rail spacer", joints, "Al", annular(9,4.3,93.4),
         "9 mm OD × 4.3 mm bore × 93.4 mm nominal cut stock.",
         "Cut and face the tube spacer to the installed stand-off. Gauge the bolt passage and compression length.")
    item(CLIPS, "Captive tile through-bolt", joints, "Ti", screw(4,109.4),
         "4 mm shank × 109.4 mm, with captive head.",
         "Thread and inspect the shaft. Verify grip through rail tab, spacer, isolation seal and faceplate.")
    item(CLIPS, "Tile load-spreading washer", joints, "Ti", annular(11,4.3,.8),
         "11 mm OD × 4.3 mm bore × 0.8 mm.",
         "Stamp the washer and deburr both faces. Place it at the bolt seat against the thin faceplate.")
    item(CLIPS, "All-metal locknut", joints, "steel", (.65*8**2 - disk(4.1))*4,
         "Hexagon 8 mm corner diameter, tapped 4.1 mm equivalent bore, 4 mm length.",
         "Form and tap an all-metal prevailing-torque nut. Inspect locking torque and remaining thread engagement.")
    item(CLIPS, "Electrical isolation washer", joints, "PI", annular(11,4.3,.25),
         "11 mm OD × 4.3 mm bore × 0.25 mm.",
         "Die-cut the polyimide ring. Fit it on the unpainted land and check insulation after bolting.")
    # The 0.1 mm bore/tube diameter difference carries 0.05 mm radial adhesive.
    # Full annular stock includes any small squeeze-out or interrupted clamp slot.
    def bond(row, name, qty, od, length):
        item(row, name, qty, "epoxy", annular(od+.1, od, length),
             f"{od:g} mm tube, {length:g} mm axial bond, 0.05 mm radial film.",
             "Clean the tube and collar and apply metered, low-outgassing structural epoxy. Cure in an alignment fixture and shear-test a representative joint.")
    bond(CLIPS, "Tile collar-to-tube structural film", joints, 28, 12)
    bond(FRAME, "Cross-clamp bond to transverse rail", nodes, 28, 20)
    bond(FRAME, "Short backbone clamp bond", 48, 70, 25)
    bond(FRAME, "Long backbone splice bond", 36, 70, 95)
    bond(FRAME, "Moving rail cleat bond", 8, 28, 14)
    bond(FRAME, "Endpoint support collar bond", 16, 70, 15)
    return assemblies


def add_supports(rows, changes):
    info = {
        FRAME: (
            2, "CFRP transverse rails with aluminium collars, frame brackets, root/endpoint stays and titanium captive screws.",
            "The transverse rails distribute tile loads into the longitudinal backbones. The first cross-rail and its cleats join the moving hinge adaptor. The fixed shoe transfers loads to the hub. Endpoint fin struts and feet support the converter radiators.",
            "A slipping splice or a loose endpoint foot changes load distribution. Stop hinge motion, isolate the affected leaf power, and inspect the root and splice before service.",
        ),
        CLIPS: (
            624, "Aluminium split collar and spacer, titanium captive bolt and washer, stainless locknut, polyimide isolation seal.",
            "Four independent bolted mounts per tile connect unpainted faceplate lands to neighbouring transverse rails through 4.4 mm clearance holes. The spacer carries clamp compression and the bolt retains the panel.",
            "Preload loss permits a tile to work against its neighbours. Inhibit leaf deployment or slew, disconnect the affected tile safely and replace the captive joint.",
        ),
    }
    for name, items in support_items().items():
        count, construction, interface, failure = info[name]
        material = Counter()
        for p in items:
            material[p["material"]] += p["mass_kg"]
        total = math.fsum(material.values())
        rows[name] = {
            "id": "host/"+name, "name": name, "assembly": "host", "subsystem": "local compute host",
            "source": "satellite/cad/leaf_support.py, independent dimensional takeoff in satellite/materials/support_budget.py",
            "cad_reference": "satellite/cad/pair.step / "+name, "count": count, "unit_mass_kg": total/count,
            "mass_kg": total, "geometry": "Dimensions, installed multiplicities and masses for each piece are in fabricated_items.",
            "construction": construction, "candidate_stock": construction, "recipe_key": "independent cut stock",
            "composition_mass_fraction": {m: mass/total for m,mass in material.items()},
            "make": "Fabricate the individual members and connections using the operations in the cut list. Assemble against the hinge and tile datums and perform a controlled proof load and retention test.",
            "interface": interface, "failure_response": failure, "energy_path": "frame", "fabricated_items": items,
            "mass_basis": "ASSUMPTION: mechanical design stock counts, production cuts and densities. Small bores and local machining are internal allowances.",
        }
        changes.append({"id": "host/"+name, "old_count": 0, "new_count": count, "old_mass_kg": 0.,
                        "new_mass_kg": total, "reason": interface})


def add_generator_fittings(rows, changes):
    """External fittings added to dated design-to assemblies, estimated before STEP readback."""
    densities = dict(DENSITIES, ceramic=3000., graphite=2000.)
    parts = {}

    def stock(row, name, quantity, material, volume_mm3, dims, method):
        kg = quantity * volume_mm3 * densities[material] * 1e-9
        parts.setdefault(row, []).append(dict(name=name, count=quantity, material=material,
                                              geometry=dims, unit_mass_kg=kg/quantity, mass_kg=kg, make=method))

    yoke = "Hub yoke and panel frames"
    # The old 34 kg row describes six hub faces and exterior load-transfer struts.
    stock(yoke, "Lightened equipment mounting deck", 3, "Al", (1560*1350-740*750)*1.4,
          "1,560 × 1,350 × 1.4 mm sheet with 740 × 750 mm central opening.",
          "Cut the window and machine the equipment datums. Form and gauge the deck before fitting seats.")
    stock(yoke, "Equipment deck seat", 12, "Al", 42*74*3, "42 × 74 × 3 mm before drilling.",
          "Machine the plate and fastener hole. Attach the seat to its brace beneath the deck.")
    stock(yoke, "Deck brace", 12, "Al", annular(15,12.4,math.sqrt(73**2+35**2+50**2)),
          "15 mm OD × 1.3 mm wall, fitted from 73, 35 and 50 mm orthogonal offsets.",
          "Cut and fit the tube to the surveyed bracket. Proof-load the seat before mounting avionics.")
    stock(yoke, "Deck tie bolt", 12, "Ti", screw(5,12), "M5 shank × 12 mm and captive head.",
          "Machine or procure the screw. Verify clamp load in the installed joint.")
    bearing = "Wing root gimbal and bearing"
    stock(bearing, "Radial plain-bearing liners", 8, "PI", annular(489,486.12,12),
          "489 mm OD × 486.12 mm bore × 12 mm wide.",
          "Machine bearing-grade polyimide rings. Measure running clearance against both bearing seats after thermal cycling.")
    stock(bearing, "Axial thrust washers",8,"PI",annular(486,479.8,6.85),"486 mm OD × 479.8 mm ID × 6.85 mm.",
          "Machine and lap the washer faces. Set end play with the outer retaining shoulders.")
    stock(bearing, "Crown torque columns",32,"Al",annular(10,7,131.5),"10 mm OD × 1.5 mm wall × 131.5 mm.",
          "Cut and face the columns. Fit the bolted crown assembly against its rotating flange.")
    stock(bearing,"Crown anchor screws",32,"Ti",screw(4,12),"M4 × 12 mm with captive head.",
          "Machine or procure the screws. Torque the flange anchors and verify joint retention.")
    motor = "Cant motor encoder and fail-feather spring"
    stock(motor,"Annular crown gear blank",4,"Al",annular(486,395,11),
          "160 teeth, module 3 mm, 11 mm axial width, Ø395 mm bore. Blank includes stock removed between teeth.",
          "Machine the precision ring and cut involute teeth. Gauge mesh and concentricity on the installed torque flange.")
    stock(motor,"Servo pinion blank",4,"steel",annular(54,11.9,11),
          "16 teeth, module 3 mm, 11 mm wide, 11.9 mm bore.",
          "Hob the pinion teeth and fit it to the output shaft. Verify mesh at both ends of commanded travel.")
    stock(motor,"Servo output extension",4,"steel",disk(12)*83,"12 mm shaft × 83 mm cut length.",
          "Turn the shaft and machine its drive features. Check pinion and pilot bearing alignment.")
    stock(motor,"Outboard pilot bearing",4,"steel",annular(24,12.1,9),"24 mm OD × 12.1 mm bore × 9 mm.",
          "Finish the bearing seat and align the support. Measure breakaway torque after installation.")
    stock(motor,"Servo mounting flange",4,"Al",annular(128,56,4),"128 mm OD × 56 mm bore × 4 mm.",
          "Machine the flange and match drill the bolt pattern. Inspect the fixed torque reaction joint.")
    stock(motor,"Servo mounting screws",16,"Ti",screw(4,10),"M4 × 10 mm with captive head.",
          "Procure or machine the screws. Set preload in the fixed mount.")
    feed="Heater shutter and feed drive"
    stock(feed,"Evaporator face rim",2,"Ti",annular(200,189,4),"200 mm OD × 189 mm bore × 4 mm.",
          "Machine the concentric rim. Fit to the billet face and test thermal contact over the feed stroke.")
    # 950 mm cut length bounds the bent fixed pipe; the flexible crossing is separate.
    stock(feed,"Heated titanium transfer line",2,"Ti",annular(44.9,44,950),
          "44 mm bore × 0.45 mm wall. Each fixed run gets a 950 mm stock blank, including bend and trim allowance. Installed fixed centreline plus the 120 mm bellows must fit the 950 mm overall length.",
          "Bend and weld the tube to the hot-face fitting and pivot crossing. Leak-test and check circumferential heating in vacuum.")
    stock(feed,"Ceramic electrical insulation",2,"ceramic",annular(45.14,44.9,950),
          "0.12 mm radial ceramic on the 44.9 mm OD tube over the heated run.",
          "Apply the electrical break between the metal tube and its heater. Proof its insulation resistance at operating temperature.")
    stock(feed,"Resistive film heater",2,"steel",annular(45.3,45.14,950),
          "0.08 mm thick steel-alloy heater stock over the ceramic.",
          "Apply and pattern the resistance film. Test continuity and temperature uniformity through feed and thermal cycles.")
    for layer in range(6):
        bore=47+1.2*layer
        stock(feed,f"Vapour tube radiation screen {layer+1}",2,"Ti",annular(bore+.05,bore,950),
              f"{bore:g} mm nominal bore, 0.025 mm titanium foil, 950 mm stock length.",
              "Form the low-emittance foil over spaced supports. Verify clearance and reradiated heat in vacuum after bakeout.")
    bellows_stock=math.pi*48.18*.18*48*math.hypot(4,2.5)
    stock(feed,"Flexible feed bellows",2,"Ti",bellows_stock,
          "44 mm minimum ID, 24 convolutions to 52 mm ID over 120 mm free length. 0.18 mm blank stock allowed over developed profile.",
          "Form and weld the convoluted titanium membrane. Leak-test and qualify the full articulated stroke under hot feed.")
    stock(feed,"Bellows weld necks",4,"Ti",annular(53,44,4),"53 mm OD × 44 mm ID × 4 mm axial.",
          "Turn and weld each neck at the pivot joint. Check concentricity and helium leak rate.")
    dry = "Pod solid spreader straps"
    stock(dry,"Hot-head bridge to pipe saddle",8,"graphite",disk(16)*math.hypot(142,158),
          "16 mm graphite section diameter spanning 142 mm radial and 158 mm axial.",
          "Cut the conductor and encapsulate it at the clamping lands. Measure conductance to the petal roots in the installed layup.")
    stock(dry,"Processor heat collector",2,"graphite",76*32*math.sqrt(23**2+95**2+121**2),
          "76 × 32 mm section across 23, 95 and 121 mm orthogonal offsets.",
          "Form and clamp the thick pyrolytic graphite strap in its heat-conducting orientation. Verify installed heat rejection by calorimetry.")
    stock(dry,"Processor clamping shoe",2,"Al",65*45*6,"65 × 45 × 6 mm solid shoe.",
          "Machine the flat shoe. Inspect its mounting land and preload at the processor.")
    stock(dry,"Annular collector landing",2,"Al",76*12.5*10,"12.5 mm radial annular band × 10 mm thick, up to 76 mm arc stock.",
          "Machine the landing to fit the collector hoop. Gauge contact and pressure with the strap clamped in place.")

    vane = "Vane root azimuth and elevation set"
    stock(vane, "Moving spider arms", 32, "Al", annular(11, 9, math.sqrt(99**2+110**2+19**2)),
          "11 mm OD × 1 mm wall, four diagonal tubes per vane hub.",
          "Machine and fit the tubular spider between the moving yoke and crossed batten nodes. Gauge its alignment before deploying foil.")
    stock(vane, "Spider end collars", 32, "Al", annular(20,16.1,15),
          "20 mm OD × 16.1 mm bore × 15 mm.",
          "Turn the batten clamp and seat it on the spider arm. Verify retention without crushing the batten.")
    outrigger = "Vane outrigger and telescoping sleeve"
    for diameter in (35.,100.):
        stock(outrigger, f"Canted wing tip collar {diameter:g} mm",4,"Al",annular(diameter+5,diameter+.15,32),
              f"{diameter+5:g} mm OD × {diameter+.15:g} mm bore × 32 mm.",
              "Machine the collar to match the batten or longeron. Bond the fixed torque reaction interface and proof-test it in its installed orientation.")
    for name, pieces in parts.items():
        target = rows[name]
        old = target["mass_kg"]
        stock_mass = Counter({n: old * fraction for n, fraction in target["composition_mass_fraction"].items()})
        for piece in pieces:
            stock_mass[piece["material"]] += piece["mass_kg"]
        target["mass_kg"] = math.fsum(stock_mass.values())
        target["unit_mass_kg"] = target["mass_kg"] / target["count"]
        target["composition_mass_fraction"] = {n: kg / target["mass_kg"] for n, kg in stock_mass.items()}
        target["new_external_fittings"] = pieces
        changes.append({"id":target["id"], "old_count":target["count"], "new_count":target["count"],
                        "old_mass_kg":old, "new_mass_kg":target["mass_kg"],
                        "reason":"Add the separately sized installed fittings detailed in new_external_fittings."})

    rows[bearing].update({
        "construction": "An aluminium inner ring runs on two polyimide radial liners in the stationary carrier. Polyimide axial washers bear against the shoulders. Titanium clevises and steel pins join the carrier and hub yoke.",
        "interface": "Radial force crosses the plain-bearing liners. Axial force passes to retaining shoulders through thrust washers. The bolted crown columns couple motor torque to the rotating wing flange.",
        "failure_response": "A seized liner or creeping thrust washer can prevent spring feathering. Detect failure from angle and motor current, shed power and command vehicle-level thermal safing.",
    })
    rows[motor]["interface"] = "A pilot bearing locates the motor shaft. Its steel 16-tooth pinion meshes with the rotating 160-tooth aluminium crown. The fixed motor flange reacts torque to the hub."
    rows["Wheel motor and rotor"].update({
        "construction": "A steel shaft with a fitted parallel key drives an aluminium hub, four-bolt flange, spoked rotor and balanced steel rim. The motor winding, bearing races and enclosure share the bought wheel line.",
        "geometry": "180 mm wheel envelope. The 10 mm steel shaft carries a 14 mm OD hub, a 2 mm wide key, a 35 × 35 × 4 mm four-bolt rotor flange and a 46 mm armature carrier web.",
        "make": "Machine the shaft keyway, hub, flange, rotor and rim and assemble the keyed and bolted drive. Dynamically balance and overspeed-test the fitted assembly under containment.",
        "interface": "The keyed and flanged shaft transmits electromagnetic motor torque to the inertia rim. A fixed stator and three-point mount react torque into the avionics deck.",
        "failure_response": "Hub fretting, loss of a flange bolt or a bearing seizure compromises commanded momentum. Isolate the wheel on speed/current inconsistency and reallocate attitude control.",
    })
    rows[yoke]["interface"] = "Six outer frame faces carry the wing and pod loads. Three braced equipment decks take the optical clamp tripods, wheel reaction mounts, cold-wall carriers and electronics feet into the hub."
    rows[vane]["interface"] = "The outrigger supports the stationary yoke. The moving yoke drives a four-arm spider whose tube collars grip the diagonal battens and transmit torque into the vane."
    rows[outrigger]["interface"] = "Bonded tip collars fit the canted longeron or tip batten. Nested sleeved struts run to the fixed vane drive frame and its end fitting."
    rows[feed].update({
        "construction": "Titanium evaporator rim and metered vapour tube, copper heater sleeve, ceramic break and insulation, steel scraper gears, titanium gate and geared actuator.",
        "geometry": "Two feed systems. Each carries a 200 mm OD billet-face rim, 65 mm OD evaporator body, geared scraper shaft, 43 × 33 × 3 mm titanium sliding gate with 18 mm clear aperture, and a 44 mm bore heated titanium line with a convoluted gimbal crossing. The original bought feed assembly includes this shutter.",
        "make": "Machine the titanium evaporator, scrape/feed assembly, gate and conduction breaks. Weld and leak-test the heated transfer line, then verify regulated feed, motion and deposition in a vacuum discharge.",
        "interface": "The cartridge presents its billet to the hot face. The actuator meters material and the heated tube carries magnesium vapour across the gimbal pivot to the head. The processor regulates drive and heater power.",
        "failure_response": "A jammed gate, cold plug or cracked flex passage prevents controlled feed. Inhibit discharge and isolate heater/drive power, then update available delivered impulse.",
    })
    rows[dry]["interface"] = "Four graphite legs per pod conduct head heat to the pipe saddle, with a separate processor strap. Independent sealed titanium-water pipes transfer the load to the radiator petals."
