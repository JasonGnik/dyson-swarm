"""Selected installed contact and fit measurements on independently reopened STEP solids."""
import math
import numpy as np
def check(root,groups,defs,placed):
    def family(parent,end):
        return [(n,m) for n,m in groups[parent] if n.endswith(end)]
    def gap(a,b):
        return float(placed(*a).distance(placed(*b)))
    bus="Flight bus";pod="Magnesium propulsion pod"
    wheel=next(n for n in groups if n.startswith("Wheel") and n.endswith("unit"))
    part=lambda g,end:family(g,end)[0]
    def nearest(a,qs):
        return min(qs,key=lambda item:np.linalg.norm(item[1][:3,3]-a[1][:3,3]))
    bearings=family(bus,"Cant radial plain bearing");outer=family(bus,"Cant bearing outer race")
    crown=part(bus,"Cant annular crown gear")
    check={"cant_radial_pads":len(bearings),"cant_crowns":len(family(bus,"Cant annular crown gear")),
           "wheel_cartridges":len(family(bus,wheel)),
           "cant_stationary_seat_gaps_mm":[gap(b,nearest(b,outer)) for b in bearings],
           "cant_crown_to_nearest_torque_column_mm":gap(crown,nearest(crown,family(bus,"Cant crown torque column"))),
           "wheel_key_to_shaft_mm":gap(part(wheel,"/ keyed shaft"),part(wheel,"/ shaft parallel key")),
           "wheel_key_to_hub_mm":gap(part(wheel,"/ shaft hub"),part(wheel,"/ shaft parallel key"))}
    hoop=part(pod,"Conductive petal root hoop")
    check.update(PPU_strap_to_shoe_mm=gap(part(pod,"Processor heat strap"),part(pod,"PPU strap clamping shoe")),
                 PPU_strap_to_hoop_landing_mm=gap(part(pod,"Processor heat strap"),part(pod,"Hoop strap landing")),
                 landing_to_hoop_mm=gap(part(pod,"Hoop strap landing"),hoop),
                 collector_to_hoop_mm=[gap(nm,hoop) for nm in family(pod,"Pod heat collector leg")])
    check["root_station_moment_Nm"]=125
    check["crown_bending_stress_MPa_at_125_Nm"]=(125/.24)*1.5/(11*3*.30)
    check["pinion_bending_stress_MPa_at_125_Nm"]=(125/.24)*1.5/(11*3*.26)
    wings=[(n,m) for n,m in groups[root] if n.startswith("Roll-out wing ")]
    tips={}
    for typ,station in [(0,"Drilled composite longeron"),(1,"Hollow batten")]:
        clamps=family(root,"Vane canted tip clamp "+str(typ))
        neighbors=[(pn,wm@nm) for wn,wm in wings for pn,nm in family(wn,station)]
        tips[station]=[gap(c,nearest(c,neighbors)) for c in clamps]
    check["canted_tip_slipfit_radial_gap_mm"]=tips
    check["vane_tips"]=len(family(root,"Reflective trim vane"))
    check["limitations"]=["Vane deployment locking and the full articulated interference envelope remain open.",
                          "The native contact measurements do not establish thermal contact conductance, drive life, or strength after cycling.",
                          "The petal hoop cannot redistribute the modeled full burn heat and the equipment decks have no measured heat path to the shield."]
    return check
