"""Axis-aligned equipment packing and mass-centre estimates on the cargo deck."""
import numpy as np
from verification import pack_boxes
from hardware import work
def deck():
    dims=[(2.5,1.45,1.65),(1.7,1.5,1.8),(.9,.60,.45),(1.2,.8,.85),(1.45,.8,.9),(1.8,1.2,1.35),(.95,.7,1.35),(1.4,1.1,.95),(2.2,1.3,1.4)]
    weights={};boxes=[]
    for article,size in zip(work,dims):
        for j in range(article['count']):
            name=article['name']+f' {j+1}';weights[name]=article['each_kg'];boxes.append((name,size))
    # Two-tier top unloading. Tool heads lock for launch; orientations permitted in shipping.
    hold=[5.2,4.6,3.5];placed=pack_boxes(boxes,hold);cg=np.zeros(3);rows=[]
    for name,origin,size in placed:
        xyz=np.array(origin)+np.array(size)/2
        cg+=xyz*weights[name]/10000
        rows.append(dict(name=name,corner_m=origin,size_m=size,kg=weights[name]))
    center=cg-np.array([2.6,2.3,0])
    return dict(useful_equipment_layout=rows,hold_m=hold,net_cg_m_above_deck=center.tolist(),
        removal_order=[r['name'] for r in sorted(rows,key=lambda e:e['corner_m'][2]+e['size_m'][2],reverse=True)],
        crane_far_corner_m=(5.2**2+4.6**2)**.5,one_crane_reach_m=8,
        high_stack_gear_load_kN_each=35.64*3*3.70/5,leg_requirement_kN=130,
        two_hydro_pods_side_by_side_diameter_m=7.40,four_pod_tandem_length_m=13.80,
        buyer_bay_diameter_length_m=[8,16],falcon_extended_assumed_useful_cylinder_m=[4.10,14.6],
        paired_flight_pack_m=[3.40,1.70,13.60],max_pair_bundle_cross_diagonal_m=(3.4**2+1.7**2)**.5)
