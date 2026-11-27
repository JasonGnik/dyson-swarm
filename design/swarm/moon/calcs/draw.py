"""Scaled Moon pilot site plan, service court and twin-electrode section."""
import os
import json
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parents[1]


def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    from matplotlib.collections import LineCollection
    import numpy as np

    out=BASE/'out'
    pos=np.array(json.loads((out/'field.json').read_text())['tower_centers_m'])
    ink='#203e4c'; teal='#006d77'; ochre='#ac6325'
    def panel(ax,xy,w,h,face,edge=ink,lw=1):
        ax.add_patch(Rectangle(xy,w,h,fc=face,ec=edge,lw=lw))
    def axes(ax,title):
        ax.set_aspect('equal');ax.set_title(title,loc='left',color=ink,fontsize=13,pad=12)
        ax.set_xlabel('Local east (m)');ax.set_ylabel('Local north (m)')
        ax.grid(color='#d5dee0',lw=.55);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
    fig,(site,court)=plt.subplots(1,2,figsize=(10.3,6.1),width_ratios=(.8,1.5),layout='constrained')
    for i,group in enumerate((pos[:10],pos[10:])):
        lines=[[(x-2.5,y),(x+2.5,y)] for x,y in group]
        site.add_collection(LineCollection(lines,colors=teal,linewidths=2.8))
        site.annotate('Ten PV masts',group[0],(-70,50 if i==0 else -307),fontsize=8,arrowprops=dict(arrowstyle='-',color=teal))
    site.plot([8,-10,-28],[-52,-175,-352],ls='--',lw=1,color=ochre)
    site.add_patch(Rectangle((-30,-114),85,70,fc='#faf0df',ec=ochre))
    site.text(0,-132,'Workshop',ha='center',fontsize=9)
    axes(site,'Ridge fields');site.set_xlim(-95,65);site.set_ylim(-405,78)
    axes(court,'Workshop and heat rejection');court.set_xlim(-23,57);court.set_ylim(-114,-42)
    for x,y,w,h,label,color in [(1,-55,14,7,'Battery court','#a8c9cf'),(7.5,-78.5,17,11,'Glass / MRE','#f6cb9c'),
                              (27,-75,6,4,'Receipt','#d6dfd4'),(-10,-76,4,4,'O₂','#cde3e6')]:
        panel(court,(x,y),w,h,color)
        court.text(x+w/2,y+h+1.5,label,ha='center',fontsize=9)
    for xc,yc,n,label in ((28,-100,5,'Cold · 100 m²'),(-8,-96,2,'Warm · 40 m²')):
        for row in range(2):
            for col in range(n):
                panel(court,(xc+3.5*(col-(n-1)/2)-1.25,yc+(row-.5)*5-2),2.5,4,'#6a9394')
        court.text(xc,yc-8,label,ha='center',fontsize=9)
    fig.suptitle('Connecting Ridge  |  28 t robotic workshop',fontsize=18,color=ink)
    fig.savefig(out/'layout.png',dpi=160);plt.close(fig)

    fig,(ax,detail)=plt.subplots(1,2,figsize=(10.3,5.4),layout='constrained')
    for a in (ax,detail):
        a.set_aspect('equal');a.axis('off')
    ax.set_title('Twin-cell furnace assembly',fontsize=13,color=ink)
    panel(ax,(-.6,-.15),1.2,.78,'#9bb1b7')
    for center in (-.27,.27):
        panel(ax,(center-.18,.09),.36,.39,'#d8c5a4')
        panel(ax,(center-.08,.19),.16,.10,'#f2a64c')
        for x in (center-.005,center+.005):
            ax.plot((x,x),(0.20,.56),lw=1,color=ink)
    panel(ax,(-.49,.52),.98,.055,'#78979b')
    ax.annotate('Tap and hood',(.4,.54),(.18,.81),arrowprops=dict(arrowstyle='-'))
    ax.annotate('Cooled frame',(-.51,-.06),(-.62,-.36),arrowprops=dict(arrowstyle='-'))
    ax.text(0,-.53,'1.2 × 0.8 × 1.1 m skid · 325 kg',ha='center')
    ax.set_xlim(-.75,.75);ax.set_ylim(-.6,.95)
    detail.set_title('One pot · opposing immersed faces',fontsize=13,color=ink)
    panel(detail,(-95,-10),190,130,'#dfcbb2')
    panel(detail,(-80,0),160,120,'#f6f5ef')
    panel(detail,(-80,0),160,100,'#f4b969')
    for x in (-6,4):
        panel(detail,(x,10),2,80,'#546878')
        detail.plot((x+1,x+1,x+1+(-28 if x<0 else 28)),(90,133,145),color=ink,lw=1)
    for txt,point,at in [('8 mm melt gap',(0,44),(30,48)),('100 mm bath depth',(-50,99),(-118,166)),
                        ('Independent leads',(33,145),(20,165)),('80 mm wetted height',(-5,15),(-116,-39))]:
        detail.annotate(txt,point,at,fontsize=9,arrowprops=dict(arrowstyle='-',lw=.9))
    detail.text(0,-58,'100 mm face width into section · 25 A per cell',ha='center',fontsize=9)
    detail.set_xlim(-120,125);detail.set_ylim(-65,182)
    fig.suptitle('Molten regolith electrolysis  |  short-gap experiment',fontsize=17,color=ink)
    fig.savefig(out/'plant_section.png',dpi=160);plt.close(fig)


if __name__=='__main__':
    with TemporaryDirectory(dir=BASE) as config:
        os.environ['MPLCONFIGDIR']=config
        render()
