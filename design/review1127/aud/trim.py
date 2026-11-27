"""Static trim experiment. One axis of the existing 10% vane aperture corrects
meridional photon momentum. Flexible modes, faults and active area changes are open.
"""
import json
from pathlib import Path
import numpy as np
from optics import run
here=Path(__file__).resolve().parent
table=[]
for rim,cant in [(75,0),(75,1),(35.102711953678714,1)]:
    vane=np.zeros(64)
    for attempt in range(8):
        row=run(rim,2,cant,64,18,867,vane=vane)
        err=np.array(row["lateral_over_incident"])
        table.append(dict(rim=rim,cant=cant,iteration=attempt,force_N=row["force_N"],mass_kg=row["mass_kg"],
                          block=row["block"],temp_K=row["max_K"],angle_min_max_deg=np.rad2deg([min(vane),max(vane)]).tolist(),
                          peak_normalized_lateral_force=np.max(abs(err)),saturated=bool(np.any(abs(vane)>=np.deg2rad(5)))))
        if abs(err).max()<1e-5:
            break
        vane=np.clip(vane-err/(.1*2*.9),-np.deg2rad(5),np.deg2rad(5))
    fine=run(rim,2,cant,64,20,868,vane=vane)
    check=abs(np.array(fine["lateral_over_incident"])).max()
    assert check <.0002, check
    table.append(dict(rim=rim,cant=cant,iteration="independent_mesh_seed",initial_angles_deg=np.rad2deg(vane).tolist(),
                      peak_normalized_lateral_force=check,force_N=fine["force_N"],mass_kg=fine["mass_kg"],
                      temp_K=fine["max_K"],block=fine["block"],loading=fine["sigma_g_m2"]))
(here/"trim.json").write_text(json.dumps(table,indent=2)+"\n")
