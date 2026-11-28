"""Native clearance along the trunnion trajectory, including a continuous between-sample bound."""
from native import *
import itertools
def corners(sh):
    b=sh.bounding_box()
    return np.array(list(itertools.product(*zip(b.min,b.max))))
def sweep(root):
    pod=root.children['pod1'].obj;pivot=np.array([0,0,-590]);pm=root.children['pod1'].xf
    fixed=[]
    for id,i in root.children.items():
        if id.startswith(('fork1','mast1','cross1','mast-cap1')) or id.startswith('fork-seat1'):
            m=np.linalg.inv(pm)@i.xf;world=i.obj.solid.moved(loc(m));v=corners(world)
            fixed.append((id,world,v.min(0),v.max(0)))
    worst=1e6; pair=None; tests=0
    for id,i in pod.children.items():
        if id.startswith('bush'):continue # outer trunnion bearing ring belongs to the fork
        body=i.obj.solid.moved(loc(i.xf));v=corners(body)
        radius=np.linalg.norm((v-pivot)[:,1:],axis=1).max()
        # Body positions between 2-degree samples deviate by <= R*1 degree.
        movement=2*radius*math.sin(math.radians(.5))
        for angle in np.linspace(-49,49,50):
            xf=pose(z=-590)@pose(rx=angle)@pose(z=590)
            t=v@xf[:3,:3].T+xf[:3,3];lo=t.min(0);hi=t.max(0)
            sh=None
            for sid,ob,flo,fhi in fixed:
                if id.startswith('journal') and sid.startswith('fork-seat'):continue # same journal axis, radial fit measured separately
                bound=np.linalg.norm(np.maximum(0,np.maximum(flo-hi,lo-fhi)))
                if bound-movement>=min(worst,30):continue
                if sh is None:sh=body.moved(loc(xf))
                true=sh.distance_to(ob);tests+=1
                clearance=true-movement
                if clearance<worst:worst=clearance;pair=[id,sid,float(angle),true,float(movement)]
    return dict(tilt_deg=[-49,49],step_deg=2,minimum_clearance_lower_bound_mm=min(30,worst),limiting_pair=pair,
                exact_pair_distances=tests,applies_to_both_pods=True,
                convention='Rigidly co-rotating cartridge and radiator; fork and payload rotate together in azimuth. Journal-to-seat running fits covered separately.')
def optics(g):
    checks=[]
    for sid in ('laser1','laser-1','tracker1','tracker-1'):
        component=g.children['bus'].obj.children[sid]
        near=195 if sid.startswith('laser') else 105
        radius=52 if sid.startswith('laser') else 27.6
        frame=component.xf@pose(z=near+.01);inv=np.linalg.inv(frame)
        length=33000;tan=math.tan(math.radians(.35))
        envelope=Solid.make_cone(radius,radius+length*tan,length).moved(loc(frame))
        @lru_cache(None)
        def bbox(o):
            if isinstance(o,Part):return corners(o.solid)
            allpoints=np.vstack([bbox(i.obj)@i.xf[:3,:3].T+i.xf[:3,3] for i in o.children.values()])
            return np.array(list(itertools.product(*zip(allpoints.min(0),allpoints.max(0)))))
        hits=[]
        def visit(o,m,path):
            if path==['bus',sid]:return
            tf=inv@m;points=bbox(o)@tf[:3,:3].T+tf[:3,3];lo=points.min(0);hi=points.max(0)
            if hi[2]<0 or lo[2]>length:return
            lateral=np.linalg.norm(np.maximum(0,np.maximum(lo[:2],-hi[:2])))
            if lateral>radius+tan*min(length,hi[2]):return
            if isinstance(o,Part):
                if envelope.distance_to(o.solid.moved(loc(m)))<.001:hits.append('/'.join(path))
            else:
                for key,i in o.children.items():visit(i.obj,m@i.xf,path+[key])
        visit(g,pose(),[])
        checks.append(dict(id=sid,radius_mm=radius,length_m=33,half_angle_deg=.35,interceptions=hits))
    return checks
if __name__=='__main__':
    g=collector();reopen(g);d=sweep(g);d['optical_cones']=optics(g);d['step_sha256']=sha(STEP);write('pod_sweep.json',d);print(d)
