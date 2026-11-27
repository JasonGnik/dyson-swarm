"""Dimensioned mature works and immersed cell geometry for the CAD handoff."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]


def draw():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    ink='#183d4a';cold='#a6d5dc';warm='#f3c69c';green='#c5d6aa'
    fig,(a,b)=plt.subplots(1,2,figsize=(13,6.5),width_ratios=(1.5,1),layout='constrained')
    fig.suptitle('One lunar industrial campus',fontsize=22,color=ink)
    def box(ax,x,y,w,h,label,fill,fontsize=9):
        ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc=fill,ec=ink,lw=1.2))
        if label:ax.text(x,y,label,ha='center',va='center',fontsize=fontsize)
    for entry in [(-94,56,34,22,'Ore\nsorting',green),(-48,52,45,28,'224 MRE\ncartridges',warm),
                  (-63,12,30,18,'Carbon\nand FFC',warm),(-14,12,26,18,'Alumina\nand Al',warm),
                  (36,41,38,23,'Si and\ncell fab',cold),(33,2,40,24,'Glass and\nmachine shop',warm),
                  (86,55,32,25,'Battery\ncourt',cold),(78,10,15,14,'O₂',cold),
                  (80,-36,32,18,'Cargo\nyard',green),
                  (-70,-58,78,58,'Warm rejection\n3,000 m²',warm),(18,-74,70,49,'Cold rejection\n2,200 m²',cold)]:
        box(a,*entry)
    a.set(xlim=(-122,112),ylim=(-108,83),xlabel='East of campus datum (m)',ylabel='North (m)',aspect='equal')
    a.grid(color='#c4d0d2',lw=.5);a.set_axisbelow(True);a.set_title('Industrial works · candidate footprint',color=ink,fontsize=14)
    a.text(.0,-.17,'External to this court: 40 solar sectors, mine and separate landing area.',transform=a.transAxes,color=ink,fontsize=9)
    # Section normal to the electrode faces. 180 mm well dimension in this view.
    box(b,0,125,244,320,None,'#c3d0d1');box(b,0,128,204,286,None,'#dccfb9')
    box(b,0,127.5,180,255,None,'#f2b573')
    for x in (-5,5):
        box(b,x,122,2,200,None,ink)
        b.plot([x,x,x+(-35 if x<0 else 35)],[222,270,295],color=ink,lw=1.1)
    for text,xy,xytext in [('8 mm melt gap',(0,98),(35,68)),('255 mm liquid depth',(-75,254),(-126,322)),
                    ('Electrical feedthroughs',(39,295),(3,350)),('Wetted height 200 mm',(-5,30),(-134,-68))]:
        b.annotate(text,xy,xytext=xytext,fontsize=9,arrowprops=dict(arrowstyle='-',lw=1,color=ink))
    b.set(xlim=(-145,153),ylim=(-95,378),aspect='equal');b.axis('off')
    b.set_title('MRE cartridge · section through wetted faces',color=ink,fontsize=14)
    b.text(0,-90,'250 mm face width into section · 33 kg charge',ha='center',fontsize=9,color=ink)
    fig.savefig(ROOT/'out/industrial_works.png',dpi=145);plt.close(fig)


if __name__=='__main__':
    with TemporaryDirectory(dir=ROOT) as tmp:
        os.environ['MPLCONFIGDIR']=tmp
        draw()
