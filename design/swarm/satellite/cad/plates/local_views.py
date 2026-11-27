"""Select released installed hardware at its native coordinates for the detail exposures."""
import numpy as np
from geometry import Group, Definition, box, move, cq
from build import location

def sub(root, name):
    return next(d for d,m in root.items if isinstance(d,Group) and d.name==name)

def pod_view(p):
    view=Group('Installed cartridge section and vapour duct')
    cutter=move(box(4000,1800,2200),(0,-900,0)).rotate((0,0,0),(0,0,1),45)
    def visit(gr,xf):
        for d,t in gr.items:
            loc=xf@t
            if isinstance(d,Group):
                if d.name=='Edge-on radiator petal':continue
                visit(d,loc);continue
            if d.row in ('Pod solid spreader straps','Pod balancing gimbal') and 'bellows' not in d.name.lower() and 'strap' not in d.name.lower():continue
            if d.name in ('Slotted cartridge can','Solid magnesium billet') or ('Mg propulsion head' in d.name and 'channel' in d.name):
                shape=cq.Shape.cast(d.body.wrapped.Moved(location(loc)))
                sh=shape.cut(cutter)
                if sh.Volume()>1e-4:view.part('Sectioned '+d.name,d.row,d.mat,sh,finish=d.finish)
            else:view.add(d,matrix=loc)
    visit(p,np.eye(4));return view

def board_stack(card):
    view=Group('Separated compute package stack')
    for part,mat in card.items:
        if part.row=='Emitter finish and dielectric':continue
        tr=mat.copy();tr[2,3]+={'Card SRAM local POL and board':65,'Compute package':26,'Solid TIM and copper spreader':0}.get(part.row,0)
        view.add(part,matrix=tr)
    return view

def rack_detail(leaf):
    view=Group('Installed transverse frame and tile mounting')
    for d,t in leaf.items:
        if isinstance(d,Group) and d.name=='Radiating compute tile':
            if (t[1,3],t[2,3]) in ((500,-500),(1500,-500),(1500,500)):
                shell=Group('Installed square faceplate');shell.items=[(p,x) for p,x in d.items if isinstance(p,Definition)]
                view.add(shell,matrix=t)
        elif d.name.startswith('Panel mounting joint') or d.name.startswith('Crossed tube clamp'):
            if -.1<=t[1,3]<=2001 and abs(t[2,3])<1500:view.add(d,matrix=t)
        elif isinstance(d,Definition) and d.name in ('Leaf transverse rail','Leaf composite backbone','Trimmed inboard backbone','Leaf 48 V bus','Leaf insulation') and abs(t[1,3])<=3100 and abs(t[2,3])<=1600:
            view.add(d,matrix=t)
    return view
