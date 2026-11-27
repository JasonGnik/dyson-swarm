"""Export precise visible-edge projections of the released fork parts, in native millimetres."""
from pathlib import Path
import re,json,sys
from xml.etree import ElementTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from cadquery.occ_impl.exporters.svg import getSVG
from components import clevis,compound,cq
from build import location
g=clevis(); out={}
for label,direction in [('plan',(0,0,1)),('elevation',(0,-1,0)),('end',(1,0,0))]:
    solid=compound([cq.Shape.cast(d.body.wrapped.Moved(location(xf))) for d,xf in g.items])
    xml=ElementTree.fromstring(getSVG(solid,dict(projectionDir=direction,showAxes=False,showHidden=False)))
    curves=[]
    for p in xml.iter('{http://www.w3.org/2000/svg}path'):
        vals=list(map(float,re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?',p.attrib['d'])))
        curves.append(list(zip(vals[::2],vals[1::2])))
    out[label]=curves
Path('/tmp/dyson_satart/joint-lines.json').write_text(json.dumps(out))
