"""Local boom-root and optical-section meshes for the revisioned design."""
from stage import *
from geometry import box,move,cq
from build import location
def optical_section():
    g=make('Crosslink transceiver with shutter','Crosslink transceiver with shutter',140.,140.,240.,1,'equipment')
    view=Group('Optical train cutaway')
    # A longitudinal half section through the barrel and lens retainers leaves the
    # pivot drive and aperture flap intact. The cut is on the negative y side.
    tool=move(box(600,400,800),(0,-200,0))
    for d,xf in g.items:
        if any(tag in d.name for tag in ('barrel','baffle diaphragm','lock ring')):
            shape=cq.Shape.cast(d.body.wrapped.Moved(location(xf))).cut(tool)
            if shape.Volume()>1e-4:view.part('optical longitudinal section '+str(len(view.items)),d.row,d.mat,shape,finish=d.finish)
        else:view.add(d,matrix=xf)
    return view
import leaf_support
leaf_support.bill()
root=Stager('root_detail');root.chunk(hub(),I);root.save()
op=Stager('optical_section');op.chunk(optical_section(),I);op.save()
