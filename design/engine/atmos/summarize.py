"""Reduce time-dependent snapshots to per-base-area diagnostics and convergence plots."""
import csv
import json
import os
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import model as m

OUT = Path(__file__).resolve().parent/"out"


def metrics(a):
    q, F, v = a["outer_mass"],a["incident_final"],a["ballistic_vinf"]
    # A quiet steady wind has at most the imposed background plus its slight
    # inlet enthalpy. The speed allowance at the quiet face is the sound speed.
    _,_,base = m.fal_profile()
    th,ei,*_ = m.eos(base,4900.)
    quiet_cap = 1e3/(m.BIND-ei-th-5*th/6)
    l = a["ledger_final"]
    ab = a["ledger_mean"]
    rad = np.array(a["profile"]["height_m"])
    heat = np.array(a["profile"]["deposited_W_m2"])
    temp = np.array(a["profile"]["T_K"])
    rho = np.array(a["profile"]["rho_kg_m3"])
    mach = a["outer_mach"]
    escaping = q>0 and a["outer_v"]>0 and v>0 and mach>1.
    supplied = F>0 and F>=.9999*a["incident"]
    window = a["temporal_samples"]
    steady = bool(supplied and escaping and a["mass_spread"]<.05 and
                  a["recent_mass_change"]<.05 and a["recent_speed_change"]<.05 and len(window)>=4 and
                  a["t"]-a["ramp_s"]>3*a["signal_time"] and
                  abs(a["final_storage"])/max(l["absorbed"],1.)<.01 and a["ledger_error"]<.01)
    v_hi = a["adiabatic_vinf"]
    wind = max(0.,q) if escaping else 0.
    induced = max(0.,wind-quiet_cap)
    result = dict(cells=a["n"], expansion=a["expansion"],GHz=a["GHz"],
                  target_W_m2=a["incident"],actual_W_m2=F,seconds=a["t"],stop=a["stop"],steady=steady,
                  outer_mass_kg_m2_s=q,base_mass_kg_m2_s=a["base_mass"],outer_u_m_s=a["outer_v"],
                  outer_mach=mach,ballistic_vinf_m_s=v if escaping else None,
                  adiabatic_vinf_m_s=v_hi if q>0 and a["outer_v"]>0 and v_hi>0 else None,
                  mass_spread=a["mass_spread"],recent_mass_change=a["recent_mass_change"],
                  recent_speed_change=a["recent_speed_change"],signal_time_s=a["signal_time"],
                  peak_T_K=a["max_T"],energy_error=a["ledger_error"],reservoir_background_W_m2=l["background"],
                  last_storage_W_m2=a["final_storage"],mean_storage_W_m2=a["storage_mean"])
    # Preserve diagnostic gross ratios for full-power transients. Feed and
    # credited incremental work are available only for a settled escaping run.
    result.update(eta_gross_ballistic_snapshot=wind*(m.BIND+v*v/2)/F if supplied else None,
                  eta_gross_adiabatic_snapshot=max(0.,q)*(m.BIND+v_hi*v_hi/2)/F if supplied and q>0 and v_hi>0 and mach>1 else None,
                  eta_binding_snapshot=wind*m.BIND/F if supplied else None,
                  push_gross_N_W_snapshot=wind*v/F if supplied else None,
                  induced_mass_lower_kg_m2_s=induced if steady else None,
                  eta_del_lower=induced*(m.BIND+v*v/2)/F if steady else None,
                  eta_binding_lower=induced*m.BIND/F if steady else None,
                  push_lower_N_W=induced*v/F if steady else None)
    if q>0 and F>0:
        result["rim_speed_100km_m_s"]=q*1e5/(2*base*th/(m.GM/m.R**2))
    else:
        result["rim_speed_100km_m_s"]=None
    if heat.sum()>0:
        result["absorption_median_height_m"]=np.interp(.5*sum(heat),np.cumsum(heat)-.5*heat,rad)
        j=np.argmax(heat)
        result["B_pressure_at_highest_power_cell_T"]=np.sqrt(2*1.256637e-6*rho[j]*m.eos(rho[j],temp[j])[0])
    else:
        result["absorption_median_height_m"]=result["B_pressure_at_highest_power_cell_T"]=None
    hot_idx=np.flatnonzero(temp>=1e6)
    if len(hot_idx):
        i=int(hot_idx[0])
        lower=np.flatnonzero(temp[:i]<2e4)
        result["intermediate_front_cells"]=i-int(lower[-1])-1 if len(lower) else None
    else:
        result["intermediate_front_cells"]=None
    result["front_spacing_m"] = result["cold_side_pressure_Pa"] = result["field_length_at_1e5K_m"] = None
    if len(hot_idx) and int(hot_idx[0])>0 and len(lower):
        cidx=int(lower[-1])
        result["front_spacing_m"]=rad[i]-rad[cidx]
        pressure=rho[cidx]*m.eos(rho[cidx],temp[cidx])[0]
        result["cold_side_pressure_Pa"]=pressure
        trial=1e5
        d=np.exp(brentq(lambda s:np.exp(s)*m.eos(np.exp(s),trial)[0]-pressure,-140.,0.))
        Q=(d/m.m_p)**2*m.eos(d,trial)[2]*m.loss(trial)
        result["field_length_at_1e5K_m"]=(1e-11*trial**3.5/Q)**.5
    residual=a["storage_mean"]-(ab["absorbed"]+ab["elastic_work"]+ab["background"]-
                               ab["radiated"]-ab["cond_down"]+ab["adv_base"]-ab["adv_outer"])
    result["energy_residual_W_m2"]=residual
    result["energy_error_rel_absorbed"]=abs(residual)/ab["absorbed"] if ab["absorbed"]>0 else None
    for key in m.LEDGER:
        result[key+"_final_W_m2"]=l[key]
        result[key+"_mean_W_m2"]=ab[key]
    return result


def main():
    rows=[]
    for folder in ("cases","step","relaxed","transport","continue_step","continue_relaxed","focused","optical_mesh"):
        for p in sorted((OUT/folder).glob("*.json")):
            a=json.loads(p.read_text())
            if "incident_final" not in a:
                raise ValueError(f"Missing current power boundary in {p}")
            rows.append(dict(history=folder,path=str(p.relative_to(OUT)),**metrics(a)))
    with (OUT/"sweep.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    os.environ.setdefault("MPLCONFIGDIR",str(OUT/".mpl"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10.8,4.4),layout="constrained")
    for folder,name,color in [("step","Quiet start","#186f8d"),("relaxed","Hot start","#ae4b18"),("transport","Hot start, hot-side heat flux","#688236")]:
        sel=sorted([r for r in rows if r['history']==folder and r['expansion']==1 and r['GHz']==3
                    and r['target_W_m2']==3e7 and r['steady']],key=lambda r:r['cells'])
        more=[r for r in rows if r['history']=='continue_'+folder and r['GHz']==3. and r['target_W_m2']==3e7 and r['steady']]
        by_n={r['cells']:r for r in sel+more}
        sel=[by_n[n] for n in sorted(by_n)]
        axes[0].plot([r['cells'] for r in sel],[100*r['eta_del_lower'] for r in sel],
                     'o-',label=name,color=color)
    axes[0].axhline(2,color="grey",lw=.8,ls=":")
    axes[0].axhline(10,color="grey",lw=.8,ls="--")
    axes[0].set(xlabel="Radial cells",ylabel="Delivered → binding + ballistic kinetic (%)",title="3 GHz at 30 MW/m²")
    axes[0].legend(frameon=False,fontsize=8)
    for folder,color,name in [('step','#186f8d','Quiet start'),('relaxed','#ae4b18','Hot start')]:
        a=json.loads((OUT/folder/'n96_a1_f3_p3e+07.json').read_text())
        h=np.array(a['profile']['height_m'])/1e3
        axes[1].plot(h,a['profile']['T_K'],'o-',ms=3,color=color,label=name)
    axes[1].set(xlim=(0,1200),yscale='log',xlabel="Height above 4,900 K reservoir (km)",ylabel="Gas temperature (K)",title="Mass-loading front on the 96-cell grid")
    axes[1].legend(frameon=False,fontsize=8)
    fig.savefig(OUT/'wind_convergence.png',dpi=170)
    plt.close(fig)


if __name__=='__main__':
    main()
