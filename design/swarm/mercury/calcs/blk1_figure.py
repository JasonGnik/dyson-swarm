"""Plot productive equipment accepted in the staged case; show the effect of supply caps."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from blk1_bootstrap import simulate

fig, ax=plt.subplots(figsize=(8.4,4.5),layout="constrained")
for label,limits,color in [("Staged 10 / 100 / 1,000 t per year",[10,100,1000],"#005d73"),
                           ("Fixed 100 t per year",[100]*3,"#925133"),
                           ("Fixed 10 t per year",[10]*3,"#65548e")]:
    run=simulate(label,limits)
    history=run["years"]
    t=[2093]+[r["year"] for r in history]
    mass=[100]+[r["closing_plant_kg"]/1000 for r in history]
    ax.step(t,mass,where="post",label=label,color=color,lw=2)
    ax.scatter(t[-1],mass[-1],color=color,s=25,zorder=3)
ax.set(yscale="log",xlabel="Conditional calendar year",ylabel="Accepted factory mass (metric tonnes)",
       title="Mercury factory growth under three Earth delivery contracts")
ax.set_yticks([100,1000,10000,100000],["100","1,000","10,000","100,000"])
ax.grid(axis="y",color=".85")
ax.spines[["right","top"]].set_visible(False)
ax.legend(frameon=False,loc="lower right")
fig.savefig(Path(__file__).resolve().parents[1]/"out/blk1_growth.png",dpi=160)
