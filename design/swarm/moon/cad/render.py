"""Blender 4.2. Adapted from v3 orthographic camera, Cycles and anchor projection."""
import sys,json,math,random
from pathlib import Path
from math import sin,cos,exp,sqrt,pi
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector, Matrix, noise

work,key,*options=sys.argv[sys.argv.index('--')+1:]
work=Path(work).resolve()
preview='--preview' in options
M=json.loads((work/'placement.json').read_text())
C=M['centers']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Studio bounce')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes['Background']
bg.inputs['Color'].default_value=(.43,.53,.67,1)
bg.inputs['Strength'].default_value=.37
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=64
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.085
scene.cycles.adaptive_min_samples=3
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.film_transparent=True
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=40 if preview else 100
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'

bpy.ops.import_scene.gltf(filepath=str(work/'modules.glb'))
library={}
for ob in list(scene.objects):
    if ob.type=='MESH':
        name=ob.name
        n,layer,mat=name.split('~')
        library.setdefault(n,[]).append((layer,ob.data,ob.matrix_world.copy()))
    bpy.data.objects.remove(ob,do_unlink=True)
# The library groups many components by finish. Smooth curved surfaces, retain edges.
for mesh in bpy.data.meshes:
    for poly in mesh.polygons: poly.use_smooth=True
    mesh.set_sharp_from_angle(angle=math.radians(32))
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if bs is None:continue
    if mat.name in ('ceramic','oxide','cloth','foil','basalt'):
        nt=mat.node_tree
        tex=nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=110 if mat.name!='foil' else 44
        tex.inputs['Detail'].default_value=2
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.17
        bump.inputs['Distance'].default_value=.004
        nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if mat.name=='bath':
        bs.inputs['Emission Color'].default_value=(.95,.14,.012,1)
        bs.inputs['Emission Strength'].default_value=.34
def instance(name,pos=(0,0,0),hide=(),offset=None,turn=None):
    for layer,data,m in library[name]:
        if layer in hide:continue
        tr=Matrix.Translation(Vector(pos))
        if offset:tr=tr@Matrix.Translation(Vector(offset.get(layer,(0,0,0))))
        if turn and layer in turn:tr=tr@turn[layer]
        obj=bpy.data.objects.new(name+' / '+layer,data)
        scene.collection.objects.link(obj)
        obj.matrix_world=tr@m
def mat(name,col,metal,rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m
def mesh_object(name,vs,faces,m):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vs,[],faces)
    data.update()
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    data.materials.append(m)
    return ob
def rod(points,r,m):
    curve=bpy.data.curves.new('Routed tube','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=r
    curve.bevel_resolution=1
    spline=curve.splines.new('POLY')
    spline.points.add(len(points)-1)
    for v,p in zip(spline.points,points):v.co=(*p,1)
    obj=bpy.data.objects.new('Feeder route',curve)
    scene.collection.objects.link(obj)
    curve.materials.append(m)
def slab(p,d,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    ob=bpy.context.object
    ob.scale=d
    ob.data.materials.append(m)
def light(name,typ,pos,aim,color,power,size):
    data=bpy.data.lights.new(name,typ)
    data.energy=power
    data.color=color
    if typ=='SUN':data.angle=size
    else:
        data.shape='DISK'
        data.size=size
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.location=pos
    ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
def terrain(wide):
    rng=random.Random(747)
    def surface(x,y):
        edge=min(1,(max(0,abs(x)-200, y-76,-160-y))/100) if wide else 0
        ridges=edge*(11+23*noise.fractal(Vector((x*.010,y*.014,.80)),1.1,2.0,3))
        if wide:
            ridges+=edge*(44*exp(-((x-160)/115)**2-((y-195)/120)**2)
                         +34*exp(-((x+210)/94)**2-((y-155)/165)**2))
        if key=='pilot':
            # Interpolate footing heights only in the sampled ridge field. The
            # assumed workshop terrace returns smoothly to its local zero datum.
            pts=M['field']
            weights=[1/max(1.,(px-x)**2+(py-y)**2)**2 for px,py,pz in pts]
            zz=sum(v*p[2] for v,p in zip(weights,pts))/sum(weights)
            yy=min(1.,abs(y+74.)/39)
            return -.13+yy*zz+ridges
        return -.13+ridges
    span=740 if wide else 42
    N=200 if wide else 100
    V=[];F=[]
    for j in range(N+1):
        for i in range(N+1):
            x=span*2*(i/N-.5);y=span*2*(j/N-.5)
            z=surface(x,y)
            if not wide:z-=.013
            V.append((x,y,z))
    for j in range(N):
        for i in range(N):
            k=j*(N+1)+i
            F.append((k,k+1,k+N+2,k+N+1))
    m=mat('Highlands regolith',(.15,.145,.15),.0,.94)
    nt=m.node_tree
    coord=nt.nodes.new('ShaderNodeTexCoord')
    noise1=nt.nodes.new('ShaderNodeTexNoise')
    noise1.inputs['Scale'].default_value=.15 if wide else .95
    noise1.inputs['Detail'].default_value=6
    nt.links.new(coord.outputs['Object'],noise1.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.22
    ramp.color_ramp.elements[0].color=(.033,.039,.048,1)
    ramp.color_ramp.elements[1].position=.77
    ramp.color_ramp.elements[1].color=(.23,.217,.208,1)
    nt.links.new(noise1.outputs['Fac'],ramp.inputs[0])
    p=nt.nodes.get('Principled BSDF')
    nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
    micro=nt.nodes.new('ShaderNodeTexNoise')
    micro.inputs['Scale'].default_value=4.5 if wide else 35
    nt.links.new(coord.outputs['Object'],micro.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.14 if wide else .018
    bump.inputs['Strength'].default_value=.38
    nt.links.new(micro.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],p.inputs['Normal'])
    ground=mesh_object('Illustrative lunar relief',V,F,m)
    for poly in ground.data.polygons:poly.use_smooth=True
    rockmat=mat('Breccia',(.101,.102,.107),.04,.83)
    templates=[]
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
        ob=bpy.context.object
        for v in ob.data.vertices:v.co*=rng.uniform(.7,1.19)
        ob.data.materials.append(rockmat)
        templates.append(ob.data)
        bpy.data.objects.remove(ob,do_unlink=True)
    for i in range(680 if wide else 230):
        x=rng.uniform(-205,205) if wide else rng.uniform(-18,18)
        y=rng.uniform(-205,120) if wide else rng.uniform(-18,18)
        if wide and (-55<x<55 and -145<y<-82):continue
        if not wide and abs(x)<7 and abs(y)<4:continue
        s=(.055+1.18*rng.random()**5) if wide else .035+.36*rng.random()**4
        ob=bpy.data.objects.new('Rock fragment',templates[i%5])
        scene.collection.objects.link(ob)
        ob.location=(x,y,surface(x,y)-.02)
        ob.scale=(s,rng.uniform(.49,1.4)*s,s*rng.uniform(.32,.78))
        ob.rotation_euler.z=rng.random()*pi
def camera(center,eye,span,persp=False):
    data=bpy.data.cameras.new('Plate camera')
    ob=bpy.data.objects.new('Plate camera',data)
    scene.collection.objects.link(ob)
    scene.camera=ob
    ob.location=Vector(eye) if persp else Vector(center)+Vector(eye).normalized()*(span*2)
    ob.rotation_euler=(Vector(center)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.type='PERSP' if persp else 'ORTHO'
    data.ortho_scale=span
    data.lens=34
    data.clip_start=.02
    data.clip_end=2800
    return ob
def stencil(value,point,size,finish,face='front'):
    data=bpy.data.curves.new('Equipment marking','FONT')
    data.body=value
    data.size=size
    data.align_x='CENTER'
    data.align_y='CENTER'
    ob=bpy.data.objects.new('Equipment marking',data)
    scene.collection.objects.link(ob)
    ob.location=point
    if face=='front':ob.rotation_euler.x=pi/2
    ob.data.materials.append(finish)
studio=mat('Studio deck',(.013,.019,.025),.11,.68)
pad=mat('Sintered paving',(.131,.150,.157),.12,.70)
line=mat('Lane edge',(.51,.31,.16),.12,.7)
wire=mat('Armoured feeder',(.22,.16,.095),.51,.52)
labelmat=mat('Equipment identification',(.018,.061,.065),.32,.45)
lightink=mat('Marking ink',(.82,.89,.82),.06,.46)
rail=mat('Lid stiffener',(.31,.37,.41),.65,.41)
paint=mat('Latch indicator',(.55,.19,.055),.28,.41)
layouts=M['layout']
templates={}
def placed(name,pos):
    if name not in templates:
        c=bpy.data.collections.new(name+' prototype')
        for layer,data,transform in library[name]:
            ob=bpy.data.objects.new(name+' '+layer,data)
            c.objects.link(ob);ob.matrix_world=transform
        templates[name]=c
    ob=bpy.data.objects.new(name,None)
    scene.collection.objects.link(ob);ob.instance_type='COLLECTION'
    ob.instance_collection=templates[name];ob.location=pos
def court_floor(x,y,w,d):
    slab((x,y,-.07),(w,d,.11),pad)
def orth(center,eye,span):
    return camera(center,eye,span)
if key=='base_hero':
    terrain(True)
    for n,p in layouts['moon_base']:
        if n in ('Bay paver','Footing','Thermal branch'):continue
        if abs(p[0])>240 or abs(p[1])>160:
            if n not in ('Tracker wing','Tracker mast','Feeder station'):continue
            if p[1]>-450 or abs(p[0])>490:continue
        placed(n,p)
    for label,w,d in [('ore',34,22),('al',26,18),('retort',30,18),('si',38,23),('glass',40,24),('power',32,25),('gas',15,14),('freight',32,18)]:
        court_floor(*C[label],w,d)
    for side in (-1,1):court_floor(C['mre'][0]+side*16,C['mre'][1],28,16)
    for x0,y0,x1,y1 in [(-70,-28,-70,42),(18,-49,18,29),(78,18,78,43),(-78,24,-20,24)]:
        for j,finish in enumerate((wire,rail)):
            rod([(x0+j*.45,y0,.52),(x1+j*.45,y1,.52)],.115,finish)
    # Graded surface haul lane, wholly independent of external freight transport.
    court_floor(0,74,216,3)
    center=(-4,4,2.7);eye=(93,218,79);span=255
    cam=camera(center,eye,span,True)
    anchors=[(-94,62,3.3),(-46,52,.60),(36,42,3.8),(78,10,1.4),(-62,-57,.45)]
elif key=='processing_plant_cutaway':
    instance('Retort',(-3.6,.25,0),{'near'},offset={'lid':(0,0,.32)})
    instance('Gas recycle',(-3.25,2.85,0))
    instance('FFC pot',(-1.54,-1.33,0),{'near','lid'})
    instance('Al pot',(1.05,-.35,0),{'near','lid'})
    instance('Si bell',(3.80,.6,0),{'near'})
    instance('Deposition chamber',(1.9,2.85,0),{'cover'})
    rod([(-3.60,1.0,.76),(-4.75,1.0,.76),(-4.75,2.85,.76),(-4.28,2.85,.76)],.065,wire)
    # Witness samples staged for the assay boundary. No mass or yield credited here.
    sample=mat('Metrology sample carrier',(.11,.16,.18),.6,.42)
    silicon=mat('Silicon witness',(.10,.18,.30),.64,.25)
    hold=mat('Quarantine tab',(.68,.27,.035),.54,.31)
    slab((3.96,-.91,.16),(.61,.41,.05),sample)
    slab((3.93,-.91,.195),(.38,.31,.019),silicon)
    slab((4.18,-.91,.197),(.06,.32,.023),hold)
    for xx in (3.73,4.19):
        for yy in (-1.03,-.79):slab((xx,yy,.064),(.036,.036,.13),rail)
    center=(0,.85,1.10);span=12.65;cam=orth(center,(.40,-1,.63),span)
    anchors=[(-3.6,.25,.64),(-1.55,-1.33,.74),(1.04,-.35,.86),(3.8,.6,1.08),(1.9,2.85,.94)]
elif key=='exploded_plant_module':
    hide={'jacket_front','heater_front','liner_front'}
    dz={'jacket':.12,'liner':.98,'heater':.55,'spacers':1.31,'electrodes':1.34,'hood':1.60}
    instance('Cartridge',(0,0,0),hide,{k:(0,0,v) for k,v in dz.items()})
    instance('Cartridge',(1.0,-.19,0),hide|{'hood'})
    instance('Rectifier',(1.60,.87,0))
    center=(.80,.22,1.15);span=4.90;cam=orth(center,(.47,-1,.33),span)
    anchors=[(0,.06,2.20),(0,0,1.65),(0,-.05,1.27),(-.13,0,.87),(1,-.19,.33)]
elif key=='radiator_thermal_detail':
    instance('Warm radiator',(-1.42,0,0),offset={'lift':(-.84,.26,.88)})
    instance('Cold radiator',(1.58,.55,0))
    instance('Loop pump',(.13,3.30,0))
    # Two schematic warm-branch runs back to the service skid. Cold loop is separate.
    for i,(x,finish) in enumerate([(-1.98,rail),(-.86,wire)]):
        y=-2.36-i*.18
        side=-3.12-i*.19
        back=3.30+(i-.5)*.69
        rod([(x,-2.15,.35),(x,y,.35),(side,y,.35),(side,back,.35),
             (side,back,.66),(-.46,back,.66)],.043,finish)
    center=(-.30,.91,.89);span=10.8;cam=orth(center,(.46,-1,.84),span)
    anchors=[(-2.95,.0,1.28),(-1.95,-1.11,.379),(-1.98,-2.08,.35),(2.77,.44,.56),(-.22,3.0,.79)]
elif key=='mass_driver_hero':
    terrain(True);cx,cy=C['freight']
    for n,p in layouts['moon_base']:
        if n in ('Packing bench','Stillage'):placed(n,(p[0]-cx,p[1]-cy,p[2]))
    placed('Hauler',(-11,11,0))
    court_floor(0,0,32,18)
    for j in (-1,1):rod([(-15,j*1.2+6.5,.004),(15,j*1.2+6.5,.004)],.027,line)
    center=(0,-.3,.64);span=40;cam=orth(center,(.52,-1,.67),span)
    anchors=[(-11,11,1.5),(-9.675,2,1.20),(-3,-6.8,1.14),(3,-6.8,1.17)]
elif key=='mass_driver_detail':
    for n,p in layouts['moon_depot']:placed(n,p)
    # Diagrammatic berth-side service supports between the separately owned articles.
    for x in (-1.25,1.25):
        rod([(x,-2.9,.08),(x,2.9,.08)],.087,rail)
    for x,y in [(-5.2,0),(4.3,0),(0,3.0)]:
        rod([(0,0,.10),(x,y,.14)],.097,rail)
    center=(-.2,-.20,.60);span=15.7;cam=orth(center,(.66,-1,.61),span)
    anchors=[(0,-3,2.33),(1.9,2,.38),(-2,3.4,1.33),(1.32,-.95,1.53),(-5.20,.0,1.03)]
elif key=='excavator_detail':
    placed('Digger',(0,0,0));placed('Hauler',(3.9,2.25,0))
    center=(2.10,1.15,.84);span=11.3;cam=orth(center,(.66,-1,.55),span)
    anchors=[(1.20,-.31,.58),(-.75,-1,.37),(0,.37,1.45),(3.7,2.25,1.93)]
elif key=='pilot':
    terrain(True)
    for n,p in layouts['moon_pilot']:placed(n,p)
    center=(11,-71,1.1);span=78;cam=camera(center,(49,-118,12),span,True)
    anchors=[(8,-52,.95),(20,-76,2.56),(5,-73,1.06),(5,-85,1.70),(-6,-62,.21)]
else:raise ValueError(key)
if key not in ('base_hero','mass_driver_hero','pilot','mass_driver_detail'):
    slab((0,0,-.16),(span*15,span*15,.30),studio)
if key in ('base_hero','mass_driver_hero','pilot'):
    bg.inputs['Strength'].default_value=.18
    light('Low sun','SUN',(12,-13,5.7),(0,0,0),(1,.93,.83),4.0,.025)
    light('Cool bounce','SUN',(12,-4,10),(0,0,0),(.62,.76,1),.56,.24)
    light('Relief rim','SUN',(4,15,6),(0,0,0),(.75,.84,1),.48,.09)
else:
    v=Vector(center)
    light('Sun key','SUN',(-5,-8,11),(0,0,0),(1,.88,.76),2.0,.16)
    light('Large softbox','AREA',v+Vector((-1,-.86,1))*span,center,(.82,.91,1),span**2*40,span*.92)
    light('Separation rim','AREA',v+Vector((.55,.85,.85))*span,center,(.70,.83,1),span**2*85,span*.72)
    light('Solar key','SUN',(-7,-8,9),(0,0,0),(1,.86,.71),1.8,.09)
    light('Front fill','AREA',v+Vector((.75,-.48,.32))*span,center,(1,.91,.80),span**2*22,span*.72)
bpy.context.view_layer.update()
def proj(pt):
    uv=world_to_camera_view(scene,cam,Vector(pt))
    return [uv.x,1-uv.y]
p=proj(center)
axis=cam.matrix_world.to_quaternion()@Vector((1,0,0))
px_per_meter=1920*(proj(Vector(center)+axis)[0]-p[0])
data={'anchors':[proj(x) for x in anchors],'pixels_per_metre':px_per_meter,
      'perspective':cam.data.type=='PERSP','view_center':center}
if key=='exploded_plant_module':
    data['inspection_points']=[proj((0,.055,2.20)),proj((-.08,-.195,.102))]
folder=work/('preview' if preview else 'final')
folder.mkdir(exist_ok=True)
(folder/(key+'.json')).write_text(json.dumps(data))
scene.render.filepath=str(folder/(key+'.png'))
if '--project-only' not in options:
    bpy.ops.render.render(write_still=True)
