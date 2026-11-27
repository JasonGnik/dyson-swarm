import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import numpy as np
from PIL import Image
from data import orbit_points, HERE
from style import *

def topdown(d):
    p=Plate('ORBIT MAP','Where the industrial generators would orbit',
      'The inner trial shares a map with the proposed outer bands. Shading shows where the reference collectors would orbit.',
      'Sources  ·  ARCH architecture.json  /  LOG logistics.json  /  JPL mean orbital elements at J2000  /  v3 statite cap trace. Body markers enlarged.')
    ax=p.axes(81,215,755,506);ax.set_aspect('equal')
    t=np.linspace(0,2*np.pi,420)
    cs,ss=np.cos(t),np.sin(t)
    for band in d.dense['bands']:
        lo,hi=band['band_AU']
        ax.fill(np.r_[lo*cs,hi*cs[::-1]],np.r_[lo*ss,hi*ss[::-1]],color=TEAL,alpha=.15)
        for radius in (lo,hi):ax.plot(radius*cs,radius*ss,color=TEAL,lw=.8,alpha=.7)
    rim=d.cap['radius_AU']*np.sin(np.radians(d.cap['rim_deg']))
    ax.plot(rim*np.cos(t),rim*np.sin(t),lw=1.4,color=PINK,ls=(0,(2,3)))
    ax.plot(d.g['orbit_radius_AU']*cs,d.g['orbit_radius_AU']*ss*np.cos(np.radians(d.incl)),color=AMBER,lw=1.6)
    for name,ix,label,offset in [('Mercury',94,'Mercury',(-40,9)),('Venus',205,'Venus',(10,6)),('Earth',130,'Earth–Moon',(9,7)),('Mars',120,'Mars',(-10,7))]:
        pts=orbit_points(d.planets[name]);x,y=pts[:,:2].T
        ax.plot(x,y,color=BLUE,lw=1.1);ax.scatter(x[ix],y[ix],s=21,color=BLUE)
        ax.annotate(label,(x[ix],y[ix]),xytext=offset,textcoords='offset points',weight='bold',fontsize=13,
                    bbox=dict(facecolor=BG,edgecolor='none',pad=1.2))
    ax.scatter([0],[0],s=58,c=AMBER,zorder=3);ax.annotate('Sun',(0,0),xytext=(8,-5),textcoords='offset points',fontsize=14)
    limit=max(d.planets['Mars'][0]*(1+d.planets['Mars'][1]),max(b['band_AU'][1] for b in d.dense['bands']))*1.09
    ax.set(xlim=(-limit,limit),ylim=(-limit,limit),xlabel='Ecliptic x  (AU)',ylabel='Ecliptic y  (AU)')
    ticks=np.arange(-int(limit),int(limit)+1);ax.set_xticks(ticks);ax.set_yticks(ticks)
    ax.grid(color=GRID,lw=.5,alpha=.6);ax.set_axisbelow(True)
    for s in ax.spines.values():s.set_color(GRID)
    x=858;p.text(x,238,'COLLECTOR TRAFFIC LANES',17,TEAL,mono=True)
    for i,band in enumerate(d.dense['bands']):
        lo,hi=band['band_AU']
        y=294+68*i
        p.text(x,y,span(lo,hi)+' AU',31,TEAL,bold=True)
        p.text(x+221,y,f'{band["occupied_slots"]:.2e} slots',20,DIM)
    if len(d.dense['bands'])==2:
        p.text(x,432,f'{d.dense["pairs"]:.2e} generator–computer pairs in total',21,DIM)
    p.line([(x,477),(1386,477)],GRID)
    p.text(x,513,'Northern mirror cap',24,PINK,bold=True)
    p.text(x,569,f'The dotted rim projects to {rim:.3f} AU.\nThe mirrors sit {d.cap["radius_AU"]:g} AU from the Sun,\nabove the collector lanes.',22,DIM)
    p.text(x,663,'Inner trial orbit',23,AMBER,bold=True);p.text(x,729,f'The amber path sits at {d.g["orbit_radius_AU"]:g} AU with the cap off.\nThe outer bands can host inclined orbits\nup to {d.dense["inclination_limit_deg"]:g}° in the dense reference.',21,DIM)
    p.text(85,794,'1 AU is the reference Earth–Sun distance. The shaded orbits require freight, repairs and safe recovery after failures.',19,DIM)
    p.compare(f'{d.q["live_elements"]} occupied project slots', f'First sunlight intercepted · {100*d.dense["first_photospheric_fraction"]:.2f}% ± {100*d.dense["first_photospheric_se"]:.2f}% (sampling)')
    p.save('swarm_architecture_topdown')

def hero(d):
    markers={'Mercury':168,'Earth':284}
    cfg=dict(cap=d.cap['radius_AU'],rim=d.cap['rim_deg'],active=d.g['orbit_radius_AU'],inc=d.incl,
             bands=d.bands,station=d.engine_radius,marks=markers, station_scale=300000,station_span=d.station_size,
             SUN=12*d.solar_radius,moon_spacing=28*d.moon_distance,
             display_radius={name:600*r for name,r in d.body_radii.items()},
             orbits={k:orbit_points(d.planets[k]).tolist() for k in ('Mercury','Venus','Earth')})
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        work=Path(td);(work/'config.json').write_text(json.dumps(cfg))
        exe=os.environ.get('BLENDER','/opt/blender-dl/blender-4.2.3-linux-x64/blender')
        run=subprocess.run(['flock','/tmp/swarm-blender.lock',exe,'-b','--factory-startup','-t','4','--python-exit-code','1','-P',str(HERE/'scene.py'),'--',td],
            cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if run.returncode:raise RuntimeError(run.stdout[-3500:])
        img=np.asarray(Image.open(work/'geometry.png').convert('RGBA'))
        anchors=json.loads((work/'anchors.json').read_text())['anchors']
    d.hero_geometry=img
    p=Plate('SYSTEM ARCHITECTURE','Local power for the industrial swarm',
      'The industrial swarm collects sunlight for local loads. A separate northern mirror cap would push the Sun by reflecting light.',
      'Sources  ·  COL industrial_generator.json  /  ARCH architecture.json and engine_interface.json  /  BEAM beaming.json  /  v3 statite cap trace.')
    x,y,w,h=40,177,880,622
    p.ax.imshow(img,extent=(x,x+w,y+h,y),aspect='auto',zorder=.1)
    def at(k):return (x+w*anchors[k][0]/img.shape[1],y+h*anchors[k][1]/img.shape[0])
    def label(k,title,tx,ty,color=INK,align='left'):
        a,b=at(k)
        end=tx + len(title)*4.5*(1 if align=='left' else -1)
        p.line([(a,b),(end,ty)],MUT,1,zorder=2)
        if k in ('Cap','Lanes'): p.dot(a,b,2.6,color)
        p.text(tx,ty,title,23,color,bold=True,ha=align,bbox=dict(facecolor=BG,edgecolor='none',pad=1.1),zorder=4)
    label('Cap','Shkadov mirror cap',159,248,BLUE)
    label('Station','Conditional engine station',544,324,INK)
    label('Sun','Sun',493,588,AMBER)
    label('Earth','Earth',796,523,BLUE,align='right')
    label('Moon','Moon',879,404,INK,align='right')
    label('Mercury','Mercury',246,625,INK)
    label('Lanes','Candidate lanes',202,712,TEAL)
    ax,ay=at('Generator')
    p.ax.plot(ax,ay,marker='D',ms=6,mec=TEAL,mfc=BG,zorder=3)
    label('Generator','Generator & compute trial',582,692,TEAL)
    p.line([(920,213),(920,756)],GRID)
    x=956
    p.text(x,226,'SERVICE LINKS',17,TEAL,mono=True)
    p.text(x,270,'Industrial generator',30,bold=True)
    p.text(x,311,f'{d.g["orbit_radius_AU"]:g} AU    /    cap-off trial',21,DIM)
    p.line([(x+11,342),(x+11,410),(x+43,410)],TEAL,2.8)
    p.dot(x+11,342,5,TEAL);p.dot(x+43,410,4,TEAL)
    p.text(x+58,392,'Attached compute rack',24,bold=True)
    p.text(x+58,425,f'{power(d.meter)} by wire  ·  design point',20,TEAL)
    p.text(x,490,'Firm remote delivery today',22,bold=True)
    for i,name in enumerate(['Engine station','Mercury factory','Moon factory','Earth grid']):
        yy=540+i*45
        p.line([(x+12,510),(x+12,yy),(x+44,yy)],MUT,1,'--')
        p.text(x+57,yy,name,21,DIM);p.text(1382,yy,power(d.beam['firm_engine_W'] if i==0 else d.beam['firm_external_W']),21,MUT,ha='right')
    p.text(x,744,'Dashed links have no installed transmitter.',19,DIM)
    p.text(54,791,'Orbits & cap ×1  ·  Sun ×12  ·  Planets & Moon ×600  ·  Earth–Moon gap ×28  ·  Station ×300,000  ·  Cap cut away; tiles schematic.',19,DIM)
    p.compare(f'{d.q["live_elements"]} commissioned generators · no operating cap',f'Cap alone · {d.dense["cap_only_baseline_N"]:.2e} N from reflected sunlight')
    p.save('swarm_architecture')
