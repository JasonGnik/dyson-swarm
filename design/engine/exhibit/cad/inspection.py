"""Registration of the separately streamed detail scenes to their actual STEP placements."""
from exchange import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_SurfaceType
def inspect():
    root,bodies,g=decode(EXPORT/'bay.step');record=read(EXPORT/'native.json');rows=record['parts']
    ring=read(EXPORT/'rings.json');opt=read(EXPORT/'optical_cases.json')
    def find(target,current):
        if target==current:return [],pose()
        for tag,child,m in g.get(current,[]):
            if includes(child,target):
                path,x=find(target,child);return [child]+path,m@x
        raise KeyError(target)
    @lru_cache(None)
    def includes(ch,target):
        return ch==target or any(includes(n,target) for _,n,_ in g.get(ch,[]))
    targets=['Tear-stop bay 9960 by 9960 phase 1','Compliant capture head','Tapered perimeter service truss','Captive repair carriage','60 to one geared and braked vane drive','Flight control hub and four magazine tracks']
    anchors=[]
    for i,namekey in enumerate(targets):
        path,xf=find(namekey,root);xf[:3,3]*=.001
        anchors.append(dict(detail_scene=i,definition=namekey,first_installed_path=[root]+path,bay_from_detail_column_major_m=xf.T.flatten().tolist()))
    anchors_mid=[]
    radius=ring['radius_m'];rscale=ring['model_m_per_physical_m']
    for i in range(len(ring['rings'])):
        mu=opt['fresh']['rings']['cos_colatitude'][i];h=math.sqrt(1-mu*mu)
        native=pose()
        native[:3,:3]=np.column_stack(([0,-1,0],[-mu,0,h],[-h,0,-mu]))
        native[:3,3]=np.array([h,0,mu])*radius
        anchors_mid.append(dict(ring=i+1,solar_from_local_basis=native[:3,:3].tolist(),solar_origin_m=native[:3,3].tolist()))
    meta=dict(convention='glTF is Y-up. Detail, bay and local patch use physical metres. All local native frames have +Z sunward. Each glTF scene root rotates the native frame -90 degrees around X. Anchor matrices are before this rotation; apply its conjugation if moving glTF roots.',
        far=dict(file='engine_cap.glb',scene=0,radius_AU=.688,physical_m_per_model_m=1/rscale,ring_order='rim to pole'),
        mid=dict(file='engine_ring.glb',scene=0,service_scene=1,physical_tile_centres_x_y_m=[-1650,-550,550,1650],placement='Orient a local patch about the selected sector azimuth by rotating the ring frame around solar +Z.',ring_frames=anchors_mid),
        near=dict(file='engine_bay.glb',scene=0,native_file='bay.step',design_bias_deg=.020,
            tile_placement='The tile carries the rim 0.020 degree native bias. For another ring replace that bias by 0.020 sin(theta)/sin(75 deg) before applying local tangent basis. Neutral bank poses; telemetry supplies commanded angles.'),
        detail=dict(file='engine_detail.glb',presentation='Zoom the camera in the local frame. All four inspection assets retain their declared units.',anchors=anchors))
    meta['mid']['neighbour_joint_scene']=2
    layout=read(LEGACY/'interface.json')
    meta['near']['rotating_banks']={k:dict(axis_native=v['axis'],pivot_m=[*v['centroid_xy_m'],-.55],node=k+' independently pitched bank',
        command=('rings.vane_deg, positive about native X' if v['axis']=='X' else 'neutral in axisymmetric reference')) for k,v in layout['groups'].items() if k!='fixed'}
    publish(EXPORT/'lod.json',meta)
    fits=[]
    for k in targets[:1]+['Captive sliding ballast magazine','Journal housing and retained split bush','Captive optical tension cartridge']:
        leaves=[(n,bodies[n].moved(loc(m))) for _,n,m in g[k] if n in bodies]
        pairs={'Captive sliding ballast magazine':[('Captive latch finger','Latch axle')],
            'Journal housing and retained split bush':[('Journal running bush','Fixed journal ring')],
            'Captive optical tension cartridge':[('Preloaded helical tension spring','Tension spring pivot end'),('Preloaded helical tension spring','Moving spring end seat'),('Moving captured pull rod','Service captive cross pin')],
            targets[0]:[('Facet edge ripstop','Edge bond'),('Edge bond','Back selective emitter'),('Release pad adhesive','Structural aluminium'),('Fold relief post','Fold eyelet')]}[k]
        for aa,bb in pairs:
            for n,body in leaves:
                if n.startswith(aa):
                    dist=min(body.distance_to(s) for ch,s in leaves if ch.startswith(bb))
                    fits.append(dict(assembly=k,a=n,b=bb,gap_mm=float(dist)))
    cell=g[targets[0]];facets=[]
    for _,n,m in cell:
        if n.startswith('Structural aluminium'):
            facets.append(dict(definition=n,normal_x_angle_deg=math.degrees(math.atan2(m[0,2],m[2,2]))))
    banks=[n for _,n,_ in g['Ring-local mechanical assembly'] if n.endswith('pitched bank')]
    # Measure quarter-cylindrical corner fillets on the reopened machined stock.
    fillets={}
    for k in ['Capture flange with four relieved corners','Pocketed carriage bed','Twin-lip recovery shoe','Roller support cheek','Rewind bearing pedestal']:
        radii=[]
        for face in bodies[k].faces():
            a=BRepAdaptor_Surface(face.wrapped)
            if a.GetType()==GeomAbs_SurfaceType.GeomAbs_Cylinder and abs(a.LastUParameter()-a.FirstUParameter()-math.pi/2)<1e-5:radii.append(a.Cylinder().Radius())
        fillets[k]=radii
    # Check every ring/sector of the scaled STEP tree, including intermediate rotations.
    cap,sol,graph=decode(EXPORT/'cap.step')
    errors=[];worst=0.
    for j,(_,band,_) in enumerate(graph[cap]):
        desc=ring['rings'][j];n=desc['sectors'];instances=graph[band]
        if len(instances)!=n:errors.append(band)
        for i,(_,master,m) in enumerate(instances):
            wanted=pose(rz=i*360/n+desc['stagger_deg'])
            worst=max(worst,float(abs(m-wanted).max()))
            if len(graph[master])!=4:errors.append(master)
    valid_cap=all(len(s.solids())==1 and s.solids()[0].is_valid for s in sol.values())
    publish(EXPORT/'inspection.json',dict(bay_sha256=digest(EXPORT/'bay.step'),cap_sha256=digest(EXPORT/'cap.step'),
        functional_fits=fits,fillet_radii_mm=fillets,facets=facets,neutral_banks=banks,
        cap_master_count=len(sol),valid_cap_solids=valid_cap,cap_ring_count=len(graph[cap]),sector_errors=errors,max_rotation_error=worst))
if __name__=='__main__':inspect()
