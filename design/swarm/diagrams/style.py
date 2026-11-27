"""Common figure frame. Design coordinates run left-to-right and top-to-bottom."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from matplotlib.path import Path as MPath
from matplotlib import font_manager
from data import RENDERS
BG='#101c27'; PANEL='#182936'; INK='#f4f1e8'; DIM='#b8c9d1'; MUT='#8da4b1'
TEAL='#75dec7'; BLUE='#81b4e6'; AMBER='#ffba70'; PINK='#d4a3d4'; GRID='#37505e'; DARK='#223845'
W,H=1440,984
fontdir=Path('/usr/share/fonts/truetype/sand-box/google')
for f in ('Barlow/Barlow-Regular.ttf','Barlow/Barlow-SemiBold.ttf','Barlow/Barlow-Bold.ttf','IBM Plex Mono/IBMPlexMono-Regular.ttf'):
    if (fontdir/f).exists(): font_manager.fontManager.addfont(fontdir/f)
plt.rcParams.update({'font.family':'Barlow','axes.unicode_minus':False,'text.color':INK,'axes.labelcolor':DIM,
                     'xtick.color':DIM,'ytick.color':DIM,'savefig.facecolor':BG,'figure.facecolor':BG,
                     'mathtext.fontset':'dejavusans','axes.facecolor':BG})

def fmt(value):
    if value == 0: return '0'
    if abs(value)>=1000: return f'{value:,.0f}'
    if abs(value)>=100: return f'{value:.0f}'
    return f'{value:.3g}'

def power(w):
    for mult,unit in [(1e15,'PW'),(1e12,'TW'),(1e9,'GW'),(1e6,'MW'),(1e3,'kW')]:
        if abs(w) >= mult: return f'{fmt(w/mult)} {unit}'
    return f'{fmt(w)} W'

def span(lo,hi):return f'{lo:g}–{hi:g}'

class Plate:
    def __init__(self,section,title,caption,foot):
        self.width,self.height=W,H
        self.fig=plt.figure(figsize=(W/100,H/100),dpi=100)
        self.ax=self.fig.add_axes([0,0,1,1],xlim=(0,W),ylim=(H,0))
        self.ax.set_axis_off()
        self.text(54,36,'STELLAR ENGINE    /    POWER-COLLECTING SWARM',15,TEAL,mono=True)
        self.text(1386,36,section.upper(),15,MUT,mono=True,ha='right')
        self.line([(54,57),(1386,57)],GRID,1)
        self.text(51,98,title,52,INK,bold=True)
        self.text(54,154,caption,24,DIM)
        self.line([(54,911),(1386,911)],GRID,1)
        self.text(54,944,foot,17,MUT)
    def compare(self,qualified,reference):
        self.line([(54,823),(1386,823)],GRID)
        self.text(54,849,'QUALIFIED TODAY',16,MUT,mono=True)
        self.text(54,883,qualified,22,INK,bold=True)
        self.text(634,849,'REFERENCE DESIGN',16,TEAL,mono=True)
        self.text(634,883,reference,22,TEAL,bold=True)
    def text(self,x,y,s,size=22,color=INK,*,bold=False,mono=False,ha='left',va='center',**kw):
        return self.ax.text(x,y,s,fontsize=size*.72,color=color,weight='bold' if bold else 'normal',
            family='IBM Plex Mono' if mono else 'Barlow',ha=ha,va=va,linespacing=1.23,**kw)
    def line(self,points,color=GRID,lw=1.2,style='-',**kw):
        x,y=zip(*points);self.ax.plot(x,y,color=color,lw=lw,ls=style,solid_capstyle='round',**kw)
    def rect(self,x,y,w,h,c,edge='none',lw=1):
        self.ax.add_patch(mp.Rectangle((x,y),w,h,facecolor=c,edgecolor=edge,lw=lw))
    def dot(self,x,y,r,c,edge='none'):
        self.ax.add_patch(mp.Circle((x,y),r,facecolor=c,edgecolor=edge,lw=1.3))
    def ribbon(self,x0,y0,x1,y1,h,c,alpha=1):
        middle=(x0+x1)/2
        pts=[(x0,y0),(middle,y0),(middle,y1),(x1,y1),(x1,y1+h),(middle,y1+h),(middle,y0+h),(x0,y0+h),(x0,y0)]
        path=MPath(pts,[1,4,4,4,2,4,4,4,79])
        self.ax.add_patch(mp.PathPatch(path,facecolor=c,edgecolor='none',alpha=alpha))
    def save(self,name):
        self.fig.canvas.draw()
        renderer=self.fig.canvas.get_renderer()
        for label in self.ax.texts:
            box=label.get_window_extent(renderer)
            if box.x0 < 12 or box.x1 > self.width-12 or box.y0 < 12 or box.y1 > self.height-12:
                raise ValueError(f'{name}: text outside safe area: {label.get_text()}')
        # Staging keeps a viewer from reading a half-written PNG.
        path=RENDERS/(name+'.png'); stage=RENDERS/(name+'.part.png')
        self.fig.savefig(stage,dpi=150,metadata={'Title':name})
        stage.replace(path);plt.close(self.fig)
    def axes(self,x,y,w,h):
        return self.fig.add_axes([x/self.width,(self.height-y-h)/self.height,w/self.width,h/self.height])

class WidePlate(Plate):
    """A larger sheet for the six-stage story and side-by-side mechanism comparisons."""
    def __init__(self,width,height,section,title,caption):
        self.width,self.height=width,height
        self.fig=plt.figure(figsize=(width/100,height/100),dpi=100)
        self.ax=self.fig.add_axes([0,0,1,1],xlim=(0,width),ylim=(height,0))
        self.ax.set_axis_off()
        self.text(54,42,'JASON KING    /    STELLAR ENGINE PROJECT',19,TEAL,mono=True)
        self.text(width-54,42,section.upper(),19,MUT,mono=True,ha='right')
        self.line([(54,69),(width-54,69)],GRID)
        self.text(52,128,title,68,INK,bold=True)
        self.text(56,201,caption,28,DIM)
