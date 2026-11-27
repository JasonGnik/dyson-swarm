"""Render the engine explainers from project ledgers. All paths are relative to design/."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import textwrap

# Keep Matplotlib's cache out of the project's other work areas.
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "d1-mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MIR = "calcs/out/01_mirrors.json"
CASE = "calcs/out/03_cases.json"
HOT = "sim/out/hotspot_lift.json"
LAS = "engine/lift_laser/out/summary.json"
RF = "engine/lift_em/out/results.json"
RF_IF = "engine/lift_em/out/engine_interface.json"
ATM = "engine/atmos/out/continue_step/n144_a1_f3_p3e+07.json"
HOT_BRANCH = "engine/atmos/out/relaxed/n*_a1_f3_p3e+07.json"
WAVE = "engine/alfven/out/results.json"
DS = "swarm/architecture/out/engine_interface.json"
R1 = "swarm/architecture/round1/engine_interface.json"
ST = "engine/station/out/station_mass_budget.json"
TUG = "engine/tug/out/ledger.json"
FAULT = "sim/notes_station_fault.md"
ANT = "engine/alfven_antenna/out/results.json"
LIFT_COMPARE = "v3/out/lift_compare.json"
NAN = float("nan")

# Color roles are stable across the set. Layout coordinates are drawing units.
PAPER, INK, MUTED, RULE = "#faf9f5", "#172d35", "#445e65", "#c9d3d0"
TEAL, GOLD, BLUE, RUST, GREY = "#13766e", "#c98a23", "#3778a1", "#ae5036", "#87999d"
PALE, SKY, SAND = "#e7f1ed", "#e6eff3", "#f6ebd6"


def get(data, *path, default=NAN):
    for key in path:
        try:
            data = data[key]
        except (KeyError, IndexError, TypeError):
            return default
    return default if data is None else data


def num(value, spec=".3g"):
    if not math.isfinite(value):
        return "pending"
    s = format(value, spec)
    if "e" in s:
        base, exp = s.split("e")
        return base + " × 10" + str(int(exp)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return s


def unit(x, suffix, spec=".3g"):
    return num(x, spec) + (" " + suffix if math.isfinite(x) else "")


def pct(x, spec=".3g"):
    if 0 < x < 1 and float(format(x*100, spec)) == 100:
        spec = ".6g"
    return num(x * 100, spec) + ("%" if math.isfinite(x) else "")


def ratio(a, b):
    return a / b if b > 0 else NAN


def all_in_rate(force, *inputs):
    """Magnitude per collected solar watt for separately routed incident loads."""
    return ratio(abs(force), sum(ratio(power, chain) for power, chain in inputs))


class Data:
    def __init__(self, root):
        self.root = root
        self.docs = {}
        for path in (MIR, CASE, HOT, LAS, RF, RF_IF, ATM, DS, ST, TUG, ANT, LIFT_COMPARE):
            self.docs[path] = self.read(path)
        self.swarm = self.docs[DS]
        self.station = get(self.docs[ST], "reference", "balanced_electric", default={})
        self.laser = {}
        scenarios = get(self.docs[LAS], "scenarios", default=[])
        trials = get(self.docs[LAS], "ds10_revision2", "hypothetical_nominal_power_solutions", default=[])
        for scenario, trial in zip(scenarios, trials):
            self.laser[scenario["name"]] = trial
        freq = get(self.docs[RF_IF], "illustrative_frequency_Hz")
        self.rf = next((row for row in get(self.docs[RF], "cold_boundary_roots", default=[])
                        if math.isclose(row["freq_Hz"], freq)), {})
        # Identify the design row from the target's power and flow, independent of table order.
        target = get(self.docs[TUG], "design_target", default={})
        design_energy = ratio(get(target, "combined_W"), get(target, "q_kg_s"))
        self.ring = next((row for row in get(self.docs[TUG], "ring", default=[])
                          if math.isclose(row["lift_J_per_kg"] + row["beam_J_per_kg"], design_energy)), {})
        self.relay = self.read(R1)
        self.opt = get(self.relay, "routes", "requested_optical_target_per_collected_W")
        self.radio = get(self.relay, "routes", "optical_gateway_RF_at_column_per_collected_W")
        self.waves = self.read(WAVE)
        incident_flux = ratio(get(self.waves, "relay_RF_W"), get(self.waves, "relay_area_m2"))
        self.hydro, self.hydro_source = {}, HOT_BRANCH
        for file in root.glob(HOT_BRANCH):
            rel = str(file.relative_to(root))
            run = self.read(rel)
            if "ballistic_vinf" in run and run["n"] > self.hydro.get("n", 0):
                self.hydro, self.hydro_source = run, rel
        self.wave = next((r for r in get(self.waves, "sweep", default=[])
                          if math.isclose(r["extra_flux"], incident_flux)), {})
        # R2d publishes its illustrative hardware coupling in the third relay entry.
        self.launch = get(self.waves, "relay", 2, default={})

    def read(self, path):
        try:
            content = (self.root / path).read_text()
            return json.loads(content)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def v(self, path, *keys, default=NAN):
        return get(self.docs[path], *keys, default=default)


def label(ax, x, y, s, size=15, color=INK, weight="normal", **kwargs):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight,
                   va="center", linespacing=1.22, **kwargs)


def line(ax, x1, y1, x2, y2, color=RULE, lw=1.2, style="-"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=style, solid_capstyle="round")


def box(ax, x, y, w, h, color, edge="none", lw=1):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=edge, lw=lw))


def arrow(ax, x1, y1, x2, y2, color=TEAL, lw=2.3, scale=16):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=scale, color=color, lw=lw,
                                 shrinkA=0, shrinkB=0))


def circle(ax, x, y, radius, color, edge="none"):
    ax.add_patch(Circle((x, y), radius, facecolor=color, edgecolor=edge))


def sheet(name, title, subtitle, sources):
    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=PAPER)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 16), ylim=(9, 0), aspect="equal")
    ax.axis("off")
    label(ax, .55, .36, "STELLAR ENGINE   /   " + name.upper(), 10, TEAL, "bold")
    label(ax, .52, .91, title, 29, INK, "bold")
    label(ax, .55, 1.47, subtitle, 15, MUTED)
    line(ax, .55, 1.84, 15.45, 1.84)
    line(ax, .55, 8.32, 15.45, 8.32)
    src = "Project sources   " + "   ·   ".join(sources)
    label(ax, .55, 8.66, "\n".join(textwrap.wrap(src, 168, break_long_words=False,
                                                break_on_hyphens=False)), 9.3, MUTED)
    return fig, ax


def statite(d):
    fig, a = sheet("Photon propulsion", "How the photon cap moves the Sun",
                   "The mirrors send light back to the surface. More light escapes to the south, carrying momentum with it.",
                   [MIR, CASE, ST])
    sx, sy, r = 4.36, 5.58, 2.72
    rim = d.v(MIR, "statite", "rim", "value")
    hole = d.v(ST, "ds10", "clear_cap_half_angle_deg")
    def point(deg, radius):
        return sx + radius*math.sin(math.radians(deg)), sy - radius*math.cos(math.radians(deg))
    # Wedges represent groups of panels, not their number or exact gap spacing.
    if math.isfinite(rim) and math.isfinite(hole):
        for side in (-1, 1):
            pitch = (rim - hole) / 8
            for i in range(8):
                left, right = hole+i*pitch, hole+(i+.86)*pitch
                pts = [point(side*t, radius) for t, radius in
                       [(left,r), (right,r), (right,r+.10), (left,r+.10)]]
                a.add_patch(Polygon(pts, facecolor=TEAL))
    line(a, sx, 2.19, sx, 6.6, RULE, 1, "--")
    arrow(a, sx, 4.76, sx, 2.24, TEAL, 3.7, 21)
    label(a, sx+.16, 2.23, "Net push · ecliptic north", 15, TEAL, "bold")
    label(a, .64, 2.42, "Slotted mirror cap", 17, weight="bold")
    label(a, .64, 2.80, f"Rim {unit(rim, '°', '.0f').replace(' °','°')} from north", 13, MUTED)
    if math.isfinite(rim):
        line(a, 2.29, 2.97, *point(-rim*.58,r+.1), TEAL)
    for ang in (-44, 44):
        arrow(a, *point(ang,.69), *point(ang,r-.08), GOLD)
        arrow(a, *point(ang+4,r-.10), *point(ang+4,.69), BLUE)
    label(a, 1.96, 5.07, "Sunlight out", 14, "#8e600e", "bold")
    label(a, 7.16, 4.67, "Reflected back", 14, BLUE, "bold")
    circle(a, sx, sy, .63, "#f2be59", GOLD)
    label(a, sx, sy, "Sun", 18, weight="bold", ha="center")
    for ang in (146,180,214):
        arrow(a, *point(ang,.70), *point(ang,2.03), GOLD, 2.7)
    label(a, sx, 7.96, "Re-emitted light escapes south", 15, "#8e600e", "bold", ha="center")
    line(a, sx+.68, sy, 8.82, sy, MUTED, 1, "--")
    label(a, 6.67, sy-.23, "Clear of cap", 12, MUTED, ha="center")
    a.add_patch(Ellipse((8.10,sy), .08,.46, facecolor=INK))
    circle(a, 8.89, sy, .19, BLUE)
    label(a, 8.90, sy+.41, "Earth", 14, ha="center", weight="bold")
    label(a, 7.65, sy+.82, "L1 sunshade", 13, ha="center")
    line(a, 7.89, sy+.60, 8.10, sy+.25, MUTED)
    label(a, .65, 6.21, "Jet option", 14, TEAL, "bold")
    label(a, .65, 6.85, f"Polar hole   {unit(hole, '°').replace(' °','°')}\nPush with hole\n{unit(d.v(MIR,'statite','engine_hole_trade','thrust','value'),'N')}", 12)
    line(a, 9.60, 2.15, 9.60, 7.99)
    vals = [
        ("Push with closed polar axis", unit(d.v(CASE,"cases","S","thrust","value"),"N")),
        ("Solar acceleration", unit(d.v(CASE,"cases","S","acceleration","value"),"m/s²")),
        ("Sun to mirror film", unit(d.v(MIR,"statite","radius","value"),"AU")),
        ("Average film mass per area", unit(d.v(MIR,"statite","areal_density","value"),"g/m²")),
        ("Extra sunlight reaching Earth", pct(d.v(MIR,"earth_sunshade","earth_gain_local_design")-1)),
        ("Light the L1 shade must block", pct(d.v(MIR,"earth_sunshade","blocking_fraction")))]
    for i,(key,val) in enumerate(vals):
        y = 2.38+i*.85
        label(a, 10.05, y, key, 13, MUTED)
        label(a, 10.05, y+.36, val, 19, INK, "bold")
    label(a, 10.05, 7.92, "Case S · slotted film. Drawing enlarged for clarity.", 10.8, MUTED)
    return fig


def partition(ax, y, parts):
    """Draw exclusively assigned shares. An unavailable ledger has no colored bar."""
    x,w=3.58,6.7
    if any(not math.isfinite(v) for _,v in parts):
        box(ax,x,y-.12,w,.24,"#eee")
        label(ax,x,y+.23,"Partition pending",11,MUTED)
        return
    total = sum(v for _,v in parts)
    if abs(total-1) > 1e-5 or any(v < -1e-8 for _,v in parts):
        label(ax,x,y,"Partition unresolved",13,MUTED)
        return
    for color, frac in parts:
        box(ax,x,y-.14,w*max(0,frac),.28,color)
        x += w*max(0,frac)


def lift(d):
    fig,a = sheet("Atmospheric energy", "Why lifting gas off the Sun is hard",
                  "Each bar follows the extra power arriving at the target. The thin wind share can disappear at this scale.",
                  [HOT,LAS,RF,RF_IF,ATM,d.hydro_source,WAVE])
    binding=d.v(HOT,"binding_energy_J_kg")
    box(a,.56,2.08,14.87,.84,SAND)
    work=d.v(RF,"specific_work_J_kg")
    fraction=ratio(binding,work)
    if 0 <= fraction <= 1:
        box(a,.56,2.80,14.87*fraction,.12,GOLD)
        box(a,.56+14.87*fraction,2.80,14.87*(1-fraction),.12,GREY)
    label(a,.81,2.42,"Lift one kilogram clear of the Sun",17,weight="bold")
    label(a,6.05,2.42,"Gravity (GM/R)   "+unit(binding,"J/kg"),14,weight="bold")
    speed=math.sqrt(2*(work-binding)) if work>=binding else NAN
    label(a,15.21,2.42,"At "+unit(speed/1000,"km/s")+"   +"+unit(work-binding,"J/kg"),12,ha="right")
    for x,c,title in [(.58,GOLD,"Radiated"),(3.14,BLUE,"Conducted down¹"),(6.85,TEAL,"Escaping wind"),(10.32,GREY,"Reflected / other")]:
        box(a,x,3.15,.21,.21,c)
        label(a,x+.31,3.255,title,13)
    quiet=[t for row in d.v(HOT,"sweep",default=[]) for t in row.get("photospheric_thermal",[])]
    p=max(quiet,key=lambda x:x["lift_efficiency"],default={})
    eta,dep=get(p,"lift_efficiency"),get(p,"deposited_fraction")
    l=d.laser.get("high",{})
    rr=d.rf
    incident=get(rr,"required_W_m2")
    radiation=ratio(get(rr,"rad_hot_W_m2")+get(rr,"rad_tr_W_m2"),incident)
    radio_eta=get(rr,"eta_on")
    lower_sink=ratio(get(rr,"other_TR_sink_W_m2"),incident)
    we=get(d.wave,"eta_wave")
    off=get(d.waves,"control",default={})
    rad=ratio(sum(get(d.wave,k)-get(off,k) for k in ("rad_tr","rad_corona")),get(d.wave,"extra_flux"))
    rows=[
        ("Passive mirrors","Best quiet-Sun case",[(GOLD,1-dep),(BLUE,dep-eta),(TEAL,eta)],eta,
         "Wind pays binding energy only."),
        ("Laser spots","Favorable optical trial",[(GOLD,get(l,"reradiated_fraction")),(GREY,get(l,"reflected_fraction")),(TEAL,get(l,"eta"))],get(l,"eta"),
         f"Central trial  {pct(get(d.laser.get('central',{}),'eta'))} wind"),
        ("Radio heating","Conditional layer model",[(GOLD,radiation),(BLUE,lower_sink),(GREY,1-radiation-lower_sink-radio_eta),(TEAL,radio_eta)],radio_eta,
         f"Needs {num(get(rr,'min_TR_depth_over_trial'),'.0f')}× the trial layer depth."),
        ("Alfvén waves","Per injected wave watt",[(GOLD,rad),(TEAL,1-rad)],1-rad,f"{pct(we)} using surface binding energy.")]
    for i,(title,sub,parts,eff,note) in enumerate(rows):
        y=3.99+i*.86
        label(a,.57,y-.03,title,17,weight="bold")
        label(a,.57,y+.24,sub,11.5,MUTED)
        partition(a,y,parts)
        names={GOLD:"light", BLUE:"deep heat", GREY:"other"}
        if all(math.isfinite(v) for _,v in parts):
            losses="   ·   ".join(pct(v,".3g")+" "+names[c] for c,v in parts if c in names)
            label(a,3.58,y+.29,losses,10.7,MUTED)
        label(a,10.63,y-.05,pct(eff)+" wind" if math.isfinite(eff) else "Wind share pending",16,TEAL,"bold")
        label(a,10.63,y+.23,note,11.5,MUTED)
    box(a,.56,7.00,14.87,1.13,SKY)
    q=d.docs[ATM]
    absorption=ratio(get(q,"ledger_mean","absorbed"),get(q,"incident"))
    label(a,.79,7.23,f"Quiet-start RF atmosphere   ·   {pct(absorption)} mean absorption at {unit(get(q,'GHz'),'GHz')}.",13.3,weight="bold")
    h=d.hydro
    gross=ratio(get(h,"outer_mass")*(binding+get(h,"ballistic_vinf")**2/2),get(h,"incident"))
    label(a,.79,7.57,f"Hot-start trial at {unit(get(h,'GHz'),'GHz')}   ·   {pct(gross)} gross wind work. Grid sensitivity and the natural wind limit the inference.",12.4)
    label(a,.79,7.92,"¹ For RF, blue counts only the deep heat sink. Heat conducted into a layer that later radiates is counted at its destination.",12,MUTED)
    return fig


def branch_rates(d):
    s,r=d.station,d.ring
    lift=get(s,"minimum_lift_work_W")
    beam=get(s,"nominal","beam_W")
    # E3 quotes a minimum mechanical lift work. Unit conversion efficiency makes
    # these upper bounds, whereas E4 charges a conditional RF lift efficiency.
    return [
        ("Direct escape",ratio(get(s,"bypass_escaping_N"),lift),
         all_in_rate(get(s,"bypass_escaping_N"),(lift,d.radio))),
        ("Hover station",ratio(get(s,"escaping_N"),lift+beam),
         all_in_rate(get(s,"escaping_N"),(lift,d.radio),(beam,d.opt))),
        ("Orbiting tug ring",get(r,"combined_N_W"),
         all_in_rate(get(r,"escape_north_N_per_kg_s"),(get(r,"lift_J_per_kg"),d.radio),
                     (get(r,"beam_J_per_kg"),d.opt)))]


def flow(d):
    firm = unit(d.v(DS, "antenna_article", "consumer_port", "firm_requested_W"), "W")
    fig,a=sheet("Active lift", "Power and mass flow of an active lift engine",
                f"DS-10 firm propulsion power  {firm}   ·   Active path is research only — no propulsion credit",
                [DS,R1,WAVE,ST,TUG,LAS])
    cap=get(d.relay,"installed_relay_field_capacity",default={})
    wave=d.launch
    block_data=[
        ("Collected sunlight",unit(get(d.relay,"full_belt_collected_W"),"W"),"Full collector belt"),
        ("Archived DS-10 relay",unit(get(cap,"coronal_RF_W"),"W RF"),pct(d.radio)+" of collected light"),
        ("Coronal-hole tube",pct(get(wave,"coupling"))+" coupling","RF drives waves in solar gas"),
        ("Escaping wind",unit(get(wave,"delta_mass_kg_s"),"kg/s"),pct(get(wave,"eta_del"))+" RF to wind work"),
        ("Push on the Sun",unit(get(wave,"axial_force_magnitude_N"),"N"),"South for northern exhaust")]
    for i,(title,val,sub) in enumerate(block_data):
        x=.56+3.03*i
        box(a,x,2.37,2.76,1.80,PALE if i!=1 else SKY)
        label(a,x+.12,2.75,title,14.6,weight="bold")
        label(a,x+.12,3.25,val,16.2,TEAL,"bold")
        label(a,x+.12,3.78,sub,10.6,MUTED)
        if i<4:arrow(a,x+2.79,3.24,x+2.99,3.24,TEAL,1.7,11)
    optics=unit(get(cap,"optical_incident_W"),"W")
    wl=unit(d.v(LAS,"ds10_revision2","wavelength_m")*1e6,"µm",".4g")
    label(a,.59,4.48,f"Alternative laser route   ·   {wl}, {optics} at target ({pct(d.opt)} of sunlight). Both routes draw on the same relay.",13.5)
    label(a,.59,4.82,"RF-to-wave coupling is hypothetical. A northward push requires net southbound exhaust.",13.5,RUST,"bold")
    line(a,.56,5.14,15.43,5.14)
    label(a,.56,5.49,"What happens to the lifted gas?",18,weight="bold")
    label(a,15.42,5.49,"Push magnitude per delivered watt, including lift",12,MUTED,ha="right")
    desc=[
        "Let the stream escape.\nNo station power is required.",
        "Catch the stream. Return most gas\nto the Sun to balance the station.",
        "Feed low-latitude orbiters. They turn\nthe exhaust toward the south."]
    costs=["Ideal lift bound · south recoil","Ideal lift bound · south recoil","Assumed RF lift · north recoil"]
    for i,(name,val,_) in enumerate(branch_rates(d)):
        x=.59+5.05*i
        if i:line(a,x-.22,5.87,x-.22,7.99)
        label(a,x,6.08,name,17,weight="bold")
        label(a,x,6.68,desc[i],13)
        label(a,x,7.35,unit(val,"N/W"),18,TEAL,"bold")
        label(a,x,7.78,costs[i],12,MUTED)
    return fig


def hardware(d):
    fig,a=sheet("Hardware concepts", "Station and tug architectures",
                "One design balances incoming gas and two jets. The other keeps moving, turning a captured stream south as it orbits.",
                [ST,TUG,FAULT])
    s=d.station
    t=d.v(TUG,"design_target",default={})
    line(a,8.05,2.09,8.05,8.02)
    label(a,.60,2.28,"Hovering catch-station",21,weight="bold")
    label(a,8.40,2.28,"Orbiting tug ring",21,weight="bold")
    label(a,.61,2.66,"Mixed-ion electric design · "+d.v(ST,"ds10","receiver_location",default="location pending"),12.8,MUTED)
    label(a,8.40,2.66,"Low-latitude feed · centered on the north axis",12.8,MUTED)
    # Side view of a distributed station, streams offset for legibility.
    box(a,2.99,4.16,1.39,1.00,SKY,TEAL,1.6)
    label(a,3.68,4.43,"Electric",13,weight="bold",ha="center")
    label(a,3.68,4.77,"drives",13,weight="bold",ha="center")
    arrow(a,3.68,4.14,3.68,3.08,TEAL)
    label(a,3.90,3.28,"Primary jet escapes north",12.5,TEAL)
    a.add_patch(Polygon([(2.64,5.27),(4.71,5.27),(4.24,5.01),(3.15,5.01)],facecolor=TEAL))
    arrow(a,3.38,6.02,3.38,5.32,BLUE)
    arrow(a,4.04,5.30,4.04,6.02,RUST)
    label(a,3.15,5.85,"Lifted gas in",12.2,BLUE,ha="right")
    label(a,4.25,5.85,"Return jet to Sun",12.2,RUST)
    label(a,.65,5.12,"Magnetic intake",12.5,weight="bold")
    line(a,2.29,5.12,2.70,5.24)
    # Separate platforms shown with coolant service, not structural struts.
    for x in (5.98,6.37,6.76):
        box(a,x,4.34,.28,.58,BLUE)
    line(a,4.40,4.62,5.86,4.62,BLUE,1.3,"--")
    label(a,6.38,4.06,"Radiator platforms",12,ha="center")
    box(a,.75,4.04,1.58,.58,SAND)
    label(a,1.54,4.32,"Separator¹",13,ha="center")
    line(a,2.36,4.34,2.98,4.45,GREY,1.2,"--")
    label(a,.67,3.51,"¹ Bypassed for\n   mixed-ion feed.",11.5,MUTED)
    # Perspective sketch: tugs orbit above the equatorial plane; nozzles are
    # angled against motion, not simply tilted radially toward the star.
    cx,cy=11.69,4.48
    circle(a,cx,cy,.48,"#f2be59",GOLD)
    label(a,cx,cy,"Sun",13,ha="center",weight="bold")
    a.add_patch(Ellipse((cx,cy-.10),4.43,1.32,fill=False,edgecolor=TEAL,lw=2))
    for deg in (20,67,115,160,204,240,304,340):
        theta=math.radians(deg)
        x,y=cx+2.215*math.cos(theta),cy-.10+.66*math.sin(theta)
        box(a,x-.09,y-.065,.18,.13,TEAL)
    tx,ty=cx+2.215*math.cos(math.radians(20)),cy-.10+.66*math.sin(math.radians(20))
    arrow(a,tx,ty+.07,tx+.23,ty+1.02,RUST,2.4)
    label(a,14.88,5.84,"Southbound\nexhaust",11.8,RUST,ha="right")
    label(a,8.48,3.16,"Nozzles cant back "+num(get(d.ring,"nozzle_cant_deg"),".1f")+"° to cancel orbital motion.",13)
    a.add_patch(Arc((cx-.13,4.76),3.75,1.83,theta1=10,theta2=160,ls="--",ec=GREY,lw=1.4))
    label(a,8.48,5.97,"After shutdown, nearest approach is "+num(d.v(TUG,"fed_fault","integrated_rp_R"),".2f")+" solar radii.",12.4)
    for x in (.6,8.4):line(a,x,6.25,x+7.0,6.25)
    f=get(s,"fault",default={})
    left=[f"{num(get(f,'active_pairs'))} active drive pairs + {num(get(f,'spare_returns'))} spare return drives",
          f"{unit(get(s,'sized_mass_kg'),'kg')} sized hardware   ·   {unit(get(s,'nominal','beam_W'),'W')} station beam",
          f"Paired trip in {unit(get(f,'trip_skew_s')*1000,'ms')}. Restart after a long coast is unresolved."]
    right=[f"{unit(get(t,'retained_kg'),'kg')} retained mass   ·   {unit(get(t,'combined_W'),'W')} lift + drive",
           f"Target northward acceleration  {unit(get(t,'target_a_m_s2'),'m/s²')}",
           f"Drive hardware alone weighs {num(get(t,'head_mass_over_available'),'.0f')}× the available mass."]
    for x,rows in ((.6,left),(8.4,right)):
        for i,text in enumerate(rows):
            label(a,x,6.67+i*.52,text,13.1 if i!=2 else 12.2,INK if i!=2 else RUST,
                  "bold" if i==0 else "normal")
    return fig


class PushRow(NamedTuple):
    name: str
    value: float
    note: str
    upper: float = NAN


def cap_rate(d):
    # Case C intercepts the full solar luminosity. Case S intercepts the active film share.
    sunlight = d.v(CASE, "cases", "C", "captured_power", "value")
    cap = d.v(CASE, "cases", "S")
    return ratio(get(cap, "thrust", "value"), sunlight * get(cap, "active_sky_fraction"))


def wave_rows(d):
    ideal = next((row for row in get(d.waves, "relay", default=[]) if row["coupling"] == 1), {})
    delivered = get(ideal, "push_axial_per_RF_W")
    sunlight_range = d.v(ANT, "cases", "single_pass_step_no_cascade", "N_per_sunlight_W")
    return [
        PushRow("Alfvén driving, ideal coupling (R2d)",
                delivered * get(d.waves, "sun_to_incident_RF"), "Archived radio relay"),
        PushRow("Alfvén driving, engineered actuator (R3a)", get(sunlight_range, 0),
                "UNVERIFIED · optical supply", get(sunlight_range, 1)),
    ]


def push_rows(d):
    laser = d.laser.get("high", {})
    laser_push = ratio(get(laser, "mdot_kg_s") * get(laser, "v_inf_m_s"), get(laser, "power_W"))
    work = d.v(RF, "specific_work_J_kg")
    binding = d.v(HOT, "binding_energy_J_kg")
    terminal = math.sqrt(2 * (work - binding)) if work >= binding else NAN
    radio_push = ratio(get(d.rf, "eta_on") * terminal, work)
    direct, hover, ring = branch_rates(d)
    return [
        PushRow("Photon cap S", cap_rate(d), "Chosen baseline · north"),
        PushRow("Laser spots", laser_push * d.opt, "Favorable laser trial"),
        PushRow("Radio heating (RF)", radio_push * d.radio, "Layer fails heat transport"),
        PushRow("Alfvén driving, trial launcher", get(d.launch, "push_axial_per_RF_W") * d.radio,
                "Archived radio relay · partial coupling"),
        *wave_rows(d),
        PushRow(ring[0], ring[2], "Ideal capture · north"),
        PushRow(hover[0], hover[2], "Ideal lift bound · south"),
        PushRow(direct[0], direct[2], "Ideal lift bound · south"),
    ]


def rate_chart(fig, a, rows, cap):
    """Give zeros their own label outside the positive log axis."""
    left, right = 4.50, 10.48
    top, bottom = 2.57, 6.94
    chart = fig.add_axes((left/16, 1-bottom/9, (right-left)/16, (bottom-top)/9),
                         facecolor="none", xscale="log")
    chart.set_ylim(len(rows)-.5, -.5)
    chart.set_yticks([])
    chart.spines[:].set_visible(False)
    chart.tick_params(axis="x", which="both", length=0, labelcolor=MUTED)
    positive = [v for row in rows for v in (row.value, row.upper) if v > 0]
    if positive:
        low = math.floor(math.log10(min(positive))) - .2
        high = math.ceil(math.log10(max(positive))) + .1
        chart.set_xlim(10**low, 10**high)
        # Grid lines show decades. Only label actual model values.
        for decade in range(math.ceil(low), math.ceil(high)):
            chart.axvline(10**decade, color=RULE, lw=.8, zorder=0)
        ticks = sorted({min(positive), max(positive)})
        chart.set_xticks(ticks, [num(v) for v in ticks])
        chart.minorticks_off()
    else:
        chart.set_xticks([])
    if cap > 0:
        chart.axvline(cap, ls="--", lw=1.6, color=TEAL, label="Photon cap S")
    label(a, .59, 2.26, "Method", 12, MUTED)
    label(a, left, 2.26, "Push per intercepted sunlight watt · log scale", 12, MUTED)
    label(a, 10.87, 2.26, "Model result (N/W)", 12, MUTED)
    for i, row in enumerate(rows):
        y = top + (bottom-top)*(i+.5)/len(rows)
        baseline = row.name == "Photon cap S"
        color = TEAL if baseline else RUST if row.upper > 0 else BLUE
        label(a, .59, y, row.name.replace(", ", ",\n"), 12.7,
              TEAL if baseline else INK, "bold" if baseline else "normal")
        if row.upper > 0 and row.value > 0:
            chart.plot([row.value, row.upper], [i, i], lw=7, marker="|", ms=13, color=color, label=row.name)
            result = num(row.value) + " – " + num(row.upper)
        elif row.value > 0:
            chart.barh(i, row.value-chart.get_xlim()[0], left=chart.get_xlim()[0],
                       height=.27, color=color)
            result = num(row.value)
        elif row.value == 0:
            result = "○   " + num(row.value) + " credited"
        else:
            result = "pending"
        label(a, 10.87, y-.095, result, 13.3, color, "bold")
        label(a, 10.87, y+.125, row.note, 10.7, MUTED)


def comparison(d):
    fig, a = sheet("Momentum ledger", "Push per joule of intercepted sunlight",
                   "The dashed line marks the photon cap. The active designs use hypothetical power delivery.",
                   [CASE, R1, LAS, RF, RF_IF, HOT, WAVE, ANT, ST, TUG])
    rate_chart(fig, a, push_rows(d), cap_rate(d))
    radius = unit(d.v(ANT, "article", "radius_Rsun"), "solar radii")
    coupling = num(d.v(ANT, "cases", "single_pass_step_no_cascade", "eta_c_basal_bus"))
    thresholds = sorted(d.v(ANT, "break_even_optical_to_basal", default=[NAN, NAN]))
    label(a, .59, 7.54, f"R3a plasma-contacted dipole at {radius} · {coupling} of its electrical power reaches the wind base in the model.",
          13, RUST, "bold")
    label(a, .59, 7.92, f"Matching the cap with ideal alignment requires {pct(thresholds[0], '.2f')}–{pct(thresholds[1], '.2f')} of the received light to reach the wind base.",
          13)
    return fig


def verdict_rows(d):
    ring = branch_rates(d)[2]
    rows = [
        PushRow("Photon cap S", cap_rate(d), "Chosen baseline · reflected sunlight"),
        *wave_rows(d),
        PushRow(ring[0], ring[2], "Assumes perfect capture and a working relay"),
    ]
    rows.sort(key=lambda row: max((v for v in (row.value, row.upper) if math.isfinite(v)), default=-math.inf),
              reverse=True)
    # These fields can establish zero credited recoil. A positive speed or feed
    # alone would not supply a sunlight-normalized rate.
    for name, evidence, note in [
        ("Photospheric thermal lift", d.v(LIFT_COMPARE, "cases", "photospheric_mirror", "v_inf_m_s"),
         "Surface heating · no sustained wind"),
        ("Laser heating", get(d.laser.get("central", {}), "mdot_kg_s"),
         "Central laser trial · no sustained wind"),
        ("Radio heating (RF)", d.v(RF_IF, "credited_station_feed_kg_s"),
         "Simulated wind · unresolved heating layer"),
    ]:
        rows.append(PushRow(name, evidence if evidence == 0 else NAN, note))
    return rows


def verdict(d):
    fig, a = sheet("Loop verdict", "The photon cap remains the chosen engine",
                   "The cap pushes with reflected light. Active methods still need a demonstrated way to deliver power and direct the escaping gas.",
                   [CASE, WAVE, ANT, R1, TUG, LIFT_COMPARE, LAS, RF_IF, DS])
    rate_chart(fig, a, verdict_rows(d), cap_rate(d))
    label(a, .59, 7.56, "Ranked by modeled push, using the upper end of the actuator range. The two wave estimates use different delivery routes.",
          12.7)
    label(a, .59, 7.93, "Open circles mark zero propulsion credit where the studies give no sustained sunlight-normalized push.",
          12.7, MUTED)
    return fig


FIGURES = {
    "01_photon_cap.png": statite,
    "02_lifting_gas.png": lift,
    "03_active_lift_flow.png": flow,
    "04_station_and_tugs.png": hardware,
    "05_push_per_joule.png": comparison,
    "06_loop_verdict.png": verdict,
}


def render(root=ROOT, out=HERE/"out"):
    d=Data(root)
    out.mkdir(parents=True,exist_ok=True)
    for filename,draw in FIGURES.items():
        fig=draw(d)
        try:
            fig.savefig(out/filename,dpi=120,facecolor=PAPER)
        finally:
            plt.close(fig)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data-root",type=Path,default=ROOT)
    cli.add_argument("--out",type=Path,default=HERE/"out")
    args=cli.parse_args()
    render(args.data_root,args.out)
