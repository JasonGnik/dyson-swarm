"""Build123d inspection entry point. Preserve native references below the selected product level."""
from exchange import Compound, EXPORT, load, name, loc, children, pose
def assembly(file='bay.step',definition=None):
    document,tree,top=load(EXPORT/file)
    visited=set()
    def search(label):
        key=name(label)
        if key==definition:return label
        if key in visited:return None
        visited.add(key)
        for _,child,_ in children(tree,label):
            result=search(child)
            if result is not None:return result
        return None
    if definition:
        top=search(top)
        if top is None:raise KeyError(definition)
    elif file=='bay.step':
        # Expose all fourteen installed subsystems without expanding the 1.17 million leaves.
        _,mechanical,tilt=next(children(tree,top))
        return group(mechanical,tree,tilt)
    return group(top,tree,pose())
def group(top,tree,xf):
    branches=[]
    for occurrence,ref,matrix in children(tree,top):
        branch=Compound(tree.GetShape_s(ref).Moved(loc(xf@matrix).wrapped))
        branch.label=name(ref) if not occurrence or occurrence.isdigit() else occurrence+' / '+name(ref)
        branches.append(branch)
    return Compound(children=branches,label=name(top)) if branches else Compound(tree.GetShape_s(top),label=name(top))
