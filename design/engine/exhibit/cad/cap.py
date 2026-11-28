"""64 equal-solid-angle bands. Each manufactured-scale overview sector represents many independent tiles."""
from exchange import *
from build123d import Axis
import yaml
P=yaml.safe_load((V5/'params.yaml').read_text())
AU=float(yaml.safe_load((DESIGN/'params.yaml').read_text())['constants']['AU_m'])
R=P['radius_AU']*AU
SCALE=1e-9
r=R*SCALE*1000 # mm in the scaled STEP
def section(theta,phi,rad):
    t,p=np.radians([theta,phi])
    return np.array([rad*np.sin(t)*np.cos(p),rad*np.sin(t)*np.sin(p),rad*np.cos(t)])
def sector_face(a,b,angle,offset,thick):
    points=[section(a,0,r+offset),section(b,0,r+offset),section(b,0,r+offset-thick),section(a,0,r+offset-thick)]
    return Solid.revolve(Face(Wire.make_polygon(points,close=True)),angle,Axis.Z)
def rings():
    mu=np.linspace(math.cos(math.radians(P['rim_deg'])),1.,P['rings']+1)
    for i,(lo,hi) in enumerate(zip(mu,mu[1:])):
        outer,inner=np.degrees(np.arccos([lo,hi]))
        n=max(12,round(96*math.sqrt(1-((lo+hi)/2)**2)))
        yield i+1,inner,outer,n
def make_cap():
    root=Group('Solar north statite cap at 0.688 AU','cap');data=[]
    for ring,inner,outer,n in rings():
        tag=f'Ring {ring:02d}'
        group=Group(tag+' equal-area band','optical ring')
        tile=Group(tag+' representative sector','aggregate sector')
        delta=outer-inner; a=inner+.016*delta if inner else 0.;b=outer-.016*delta
        step=360/n
        for k,title,ang,start in [(0,'west foil field',.475,.018),(1,'east foil field',.475,.507)]:
            sh=sector_face(a,b,step*ang,0,8)
            tile.put(title,tag+' '+title,'Al',(sh,sh.volume),pose(rz=start*step))
        # Narrow proud flanges trace the local structural directions. Depth and width are enlarged at this LOD.
        for title,aa,bb,ang,start in [('circumferential chord',b-.055*delta,b,.964,.018),('radial seam spar',a,b,.018,.491)]:
            sh=sector_face(aa,bb,step*ang,8,8)
            tile.put(title,tag+' '+title,'CFRP',(sh,sh.volume),pose(rz=start*step))
        for k in range(n):group.add(f'Sector {k+1:03d}',tile,pose(rz=step*(k+.5*(ring%2))))
        root.add(tag,group)
        data.append(dict(ring=ring,inner_deg=inner,outer_deg=outer,sectors=n,stagger_deg=step*.5*(ring%2)))
    d=doc();t=XCAFDoc_DocumentTool.ShapeTool_s(d.Main());product(t,root,{});save(d,EXPORT/'cap.step')
    publish(EXPORT/'rings.json',dict(radius_m=R,axis='Solar rotation north (+Z native, +Y web)',model_m_per_physical_m=SCALE,
        cap_step_units='mm',slot_pitch_m=P['pitch_m'],panel_m=P['panel_m'],rings=data,
        representation='Equal-area latitude bands. Azimuth sectors aggregate many 1.1 km slots. Gaps and raised chords are diagrammatic. No cross-cap rigid structure is assigned to the statites.'))
if __name__=='__main__':make_cap()
