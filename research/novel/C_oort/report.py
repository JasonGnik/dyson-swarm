"""Create the numerical tables, summaries, and figures from the integrations."""
import json

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import t

from experiment import BINS, BIN, BURN, DIR, END, MYR, OUT, REPS, TIERS

BACKGROUND = 0.05  # km-class, per Myr, Cao et al. Fig. 3 and accompanying text
POP = 8e11*.05      # D>=1 km initial disk times midrange Oort implantation, Vokrouhlicky et al.
P_HIT = 2.4e-9     # per q<1 AU perihelion, Weissman 2007 section 3.1
CRIT = t.ppf(.975, REPS-1)


def load(name):
    return json.loads((OUT/name).read_text())


def ratio(x,y,paired=False):
    x,y = np.asarray(x),np.asarray(y)
    if y.mean()==0:
        return [None,None,None]
    center=x.mean()/y.mean()
    if paired:
        se=np.std(x-center*y,ddof=1)/np.sqrt(REPS)/y.mean()
    else:
        se=np.sqrt(np.var(x,ddof=1)+center**2*np.var(y,ddof=1))/np.sqrt(REPS)/y.mean()
    return [float(center),float(max(0,center-CRIT*se)),float(center+CRIT*se)]


def flux(row,q,edge=32,mode="direct"):
    return row["stats"][str(edge)][str(q)][mode]


def event_interval(binned):
    cumulative=np.r_[0,np.cumsum(binned)]
    if cumulative[-1]==0:
        return [None,None]
    return np.interp([.05,.95],cumulative/cumulative[-1],BINS/MYR).tolist()


def build():
    forward,back=load("runs.json"),load("rare.json")
    control=back["0/polar/2000"]
    cases={}
    for k,v in forward.items():
        if k.startswith("grid") or k.endswith("/fine"):
            continue
        name,d,p=k.split("/")
        bkey=f"{v['acc']:.3g}/{d}/2000"
        use_back=(p=="step" and bkey in back)
        best=back[bkey] if use_back else v
        row={"escape":v["stats"]["32"]["escape"]}
        for q in (1,5):
            row[str(q)]={}
            for mode in ("all","direct"):
                z=flux(best,q,mode=mode)
                ref=flux(control,q,mode=mode)
                bins=np.mean(z["bins"],axis=1)
                row[str(q)][mode]={
                    "integrated_comets_per_million":float(np.mean(z["reps"])*1e6),
                    "ratio":ratio(z["reps"],ref["reps"],use_back),
                    "relative_to_qmin15_control":ratio(flux(best,q,15,mode)["reps"],
                                                        flux(control,q,15,mode)["reps"],use_back),
                    "per_million_per_myr":(bins*1e6/(BIN/MYR)).tolist(),
                    "central90_window_myr":event_interval(bins),
                    "raw_events":z["count"]}
        row["incremental_first_pass_impact_per_myr_at_fiducial_population"]=(
            (row["1"]["direct"]["integrated_comets_per_million"]/1e6
             -np.mean(flux(control,1)["reps"]))*POP*P_HIT/(END/MYR))
        if not row["1"]["direct"]["raw_events"]:
            row["incremental_first_pass_impact_per_myr_at_fiducial_population"]=None
        cases[k]=row
    scan={}
    for k,v in sorted(back.items(),key=lambda item:item[1]["acc"]):
        if (v["acc"]>1.1e-13 and v["acc"] not in (1.61e-13,4.28e-13)) or v["step"]!=2000:
            continue
        scan[k]={str(edge):{str(q):ratio(flux(v,q,edge)["reps"],flux(control,q,edge)["reps"],True)
                          for q in (1,5)} for edge in (15,32)}
    payload={"cases":cases,"threshold_scan":scan,"impact_inputs":{
        "background_Dge1km_per_myr":BACKGROUND,"illustrative_population_Dge1km":POP,
        "probability_per_q_lt1_passage":P_HIT}}
    (OUT/"summary.json").write_text(json.dumps(payload,indent=2,allow_nan=False)+"\n")
    md=["# Comet arrivals and escape", "",
        "Rates below are weighted 5 Myr totals per million initial comets. "
        "Direct counts first arrivals within 15 AU that reach the indicated target on the same orbit.", "",
        "| Case | Escape | q<5 all / direct | q<1 all / direct | Direct 5 AU × tide | Direct 1 AU × tide | Incremental D≥1 km first-pass impacts/Myr |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    def fmt(mode):
        mid,lo,hi=mode["ratio"]
        if not mode["raw_events"]:
            return "0 sampled"
        return f"{mid:.3g} [{lo:.3g}, {hi:.3g}]"
    for k,r in cases.items():
        vals=[" / ".join(f"{r[q][m]['integrated_comets_per_million']:.3g}" for m in ("all","direct"))
              for q in ("5","1")]
        impact=r['incremental_first_pass_impact_per_myr_at_fiducial_population']
        impact_text="unresolved" if impact is None else f"{impact:.3g}"
        md.append(f"| {k} | {r['escape']:.3%} | {vals[0]} | {vals[1]} | {fmt(r['5']['direct'])} | {fmt(r['1']['direct'])} | {impact_text} |")
    md += ["","Intervals are approximate 95% Student-t intervals across eight scrambles, "
            "linearized for the ratios. Zero samples leave the detection uncertainty unresolved.",
           "", "## Weak acceleration scan", "",
           "| Acceleration and direction | q₀≥32 AU, q<5 | q₀≥32 AU, q<1 | q₀≥15 AU, q<5 | q₀≥15 AU, q<1 |",
           "|---|---:|---:|---:|---:|"]
    for k,z in scan.items():
        vals=[f"{z[e][q][0]:.2f} [{z[e][q][1]:.2f}, {z[e][q][2]:.2f}]"
              for e in ("32","15") for q in ("5","1")]
        md.append(f"| {k} | "+" | ".join(vals)+" |")
    md += ["","## Inner-system isolated-Sun screen", "",
           "Cells are median minimum perihelion in AU for polar / Alpha Cen directions. "
           "See validation.json for quantiles, crossing fractions, and the weak-field parameter at initial aphelion.",
           "", "| Orbit | "+" | ".join(TIERS)+" |", "|---|"+"---:|"*len(TIERS)]
    for k,z in load("validation.json")["inner_screen"].items():
        vals=[" / ".join(f"{z[k2+'/'+d]['q_min_p05_p50_p95'][1]:.2f}" for d in DIR) for k2 in TIERS]
        md.append(f"| {k} | "+" | ".join(vals)+" |")
    (OUT/"tables.md").write_text("\n".join(md)+"\n")

    colors=dict(zip(("tide",*TIERS),["#333333","#0072B2","#009E73","#E69F00","#D55E00","#CC79A7"]))
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False})
    f,axs=plt.subplots(2,2,sharex=True,sharey="row",figsize=(10,6.8),layout="constrained")
    for i,q in enumerate((5,1)):
        top = max(max(r[str(q)]["direct"]["per_million_per_myr"])
                  for key,r in cases.items() if key.endswith("/step"))
        for j,d in enumerate(DIR):
            ax=axs[i,j]
            for tier,color in colors.items():
                key=f"{tier}/{d}/step" if tier!="tide" else "tide/polar/step"
                s=cases[key][str(q)]["direct"]["per_million_per_myr"]
                ax.stairs(s,BINS/MYR,label=tier,color=color,lw=1.7)
            ax.axvline(BURN/MYR,ls=":",color=".45")
            ax.set(yscale="symlog",ylim=(0,1.45*top), title=f"{'Ecliptic pole' if d=='polar' else 'Alpha Cen'} · q < {q} AU")
            if j==0:
                ax.set_ylabel("First arrivals / million / Myr")
            if i==1:
                ax.set_xlabel("Time since turn-on (Myr)")
    axs[0,1].legend(ncol=2,frameon=False,fontsize=8,loc="upper right")
    f.savefig(OUT/"flux.png",dpi=180)
    plt.close(f)

    f,ax=plt.subplots(figsize=(8.4,4.6),layout="constrained")
    for d,color in zip(DIR,("#0072B2","#D55E00")):
        for p,ls,symbol in (("step","-","o"),("brake","--","s")):
            rr=[v for k,v in forward.items() if v["acc"] and v["direction"]==d
                and v["profile"]==p]
            rr.sort(key=lambda r:r["acc"])
            ax.plot([r["acc"] for r in rr],[100*r["stats"]["32"]["escape"] for r in rr],
                    ls=ls,marker=symbol,color=color,label=f"{d}, {p}",ms=4)
    ax.set(xscale="log",xlabel="Sun acceleration (m/s²)",
           ylabel="Outbound, positive-energy fraction (%)",ylim=(-3,105))
    ax.legend(frameon=False)
    f.savefig(OUT/"stripped.png",dpi=180)
    plt.close(f)

    f,ax=plt.subplots(figsize=(8.4,4.4),layout="constrained")
    for p,ls in (("step","-"),("brake","--"),("smooth","-."),("impulse",":")):
        for q,color in ((5,"#0072B2"),(1,"#D55E00")):
            s=cases[f"baseline/alpha/{p}"][str(q)]["direct"]["per_million_per_myr"]
            ax.stairs(s,BINS/MYR,ls=ls,color=color,label=f"{p}, q<{q}")
    ax.set(yscale="symlog",xlabel="Time since turn-on (Myr)",
           ylabel="First arrivals / million / Myr")
    ax.legend(frameon=False,ncol=2,fontsize=8)
    f.savefig(OUT/"profiles.png",dpi=180)
    plt.close(f)

    f,ax=plt.subplots(figsize=(8.4,4.6),layout="constrained")
    for d,ls in (("polar","-"),("alpha","--")):
        by_acc={v["acc"]:v for v in forward.values() if v["acc"] and
                v["direction"]==d and v["profile"]=="step"}
        by_acc.update({v["acc"]:v for v in back.values() if v["acc"] and
                       v["direction"]==d and v["step"]==2000})
        a=sorted(by_acc)
        for q,color in ((5,"#0072B2"),(1,"#D55E00")):
            y=np.array([np.mean(flux(by_acc[x],q)["reps"])*1e6 for x in a])
            ax.plot(a,np.where(y>0,y,np.nan),ls=ls,marker="o",ms=3,
                    color=color,label=f"{d}, q<{q}")
            if d=="polar":
                ax.axhline(np.mean(flux(control,q)["reps"])*1e6,color=color,alpha=.35)
    ax.set(xscale="log",yscale="log",xlabel="Sun acceleration (m/s²)",
           ylabel="First arrivals / million over 5 Myr")
    ax.legend(frameon=False,ncol=2)
    f.savefig(OUT/"response.png",dpi=180)
    plt.close(f)


if __name__=="__main__":
    build()
