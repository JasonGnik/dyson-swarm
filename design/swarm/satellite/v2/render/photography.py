"""Shared camera, optics and material treatments for the three photo entry points."""
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[5]
ASSETS = ROOT / 'web/sim/assets'


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


class Graph:
    """Build node graphs with either a data socket or a constant at each input."""
    def __init__(self, owner):
        self.tree = owner.node_tree

    def node(self, kind, **properties):
        n = self.tree.nodes.new(kind)
        for key, val in properties.items():
            setattr(n, key, val)
        return n

    def put(self, value, dest):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, dest)
        else:
            dest.default_value = value

    def math(self, op, a, b=0):
        n = self.node('ShaderNodeMath', operation=op)
        self.put(a, n.inputs[0])
        self.put(b, n.inputs[1])
        return n.outputs[0]

    def vec(self, op, a, b, result=0):
        n = self.node('ShaderNodeVectorMath', operation=op)
        self.put(a, n.inputs[0])
        self.put(b, n.inputs[1])
        return n.outputs[result]

    def noise(self, coords, scale, detail=2, distortion=0):
        n = self.node('ShaderNodeTexNoise')
        self.put(coords, n.inputs[0])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Distortion'].default_value = distortion
        return n.outputs['Fac']

    def ramp(self, val, stops):
        n = self.node('ShaderNodeValToRGB')
        r = n.color_ramp
        r.elements.remove(r.elements[1])
        for i, (pos, color) in enumerate(stops):
            e = r.elements.new(pos) if i else r.elements[0]
            e.position = pos
            e.color = (*color, 1)
        self.put(val, n.inputs[0])
        return n.outputs[0]

    def bump(self, height, shader, strength, distance):
        b = self.node('ShaderNodeBump')
        self.put(height, b.inputs['Height'])
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = distance
        self.put(b.outputs[0], shader.inputs['Normal'])


def finishes(shot):
    for mat in bpy.data.materials:
        if not mat.use_nodes: continue
        g = Graph(mat)
        bs = g.tree.nodes.get('Principled BSDF')
        if not bs: continue
        name = mat.name.lower()
        coord = g.node('ShaderNodeTexCoord').outputs['Generated']
        if any(k in name for k in ('mirror foil','protected aluminium','tile foil','steering mirror','coated optical','relay optic')):
            # A figured sector is much flatter than a tensioned kilometre blanket.
            figured = 'optic' in name
            v = g.vec('MULTIPLY', coord, (4,18,2))
            h = g.noise(v, 2.4, 2.5, 1.3)
            g.bump(h, bs, .18, .00035 if figured else .0018)
            g.put(g.ramp(h,[(.15,(.095,)*3),(.85,(.26,)*3)]),bs.inputs['Roughness'])
            bs.inputs['Base Color'].default_value = (.49,.61,.65,1) if figured else (.75,.77,.76,1)
            bs.inputs['Metallic'].default_value = .93
            bs.inputs['Anisotropic'].default_value = .48
            if shot=='engine_over_sun' and name in ('protected aluminium front','steering mirror'):
                # One optical bay per 10 m. Filtered crease and edge response
                # gives the near instances texture and averages out at distance.
                axis=g.node('ShaderNodeSeparateXYZ');g.put(coord,axis.inputs[0])
                def seam(channel):
                    phase=g.math('FRACT',g.math('MULTIPLY',axis.outputs[channel],100))
                    return g.math('MINIMUM',phase,g.math('SUBTRACT',1,phase))
                edge=g.math('MINIMUM',seam('X'),seam('Y'))
                g.put(g.ramp(edge,[(0,(.14,.15,.15)),(.044,(.46,.52,.55)),(.13,(.76,.79,.82))]),bs.inputs['Base Color'])
                crease=g.noise(g.vec('MULTIPLY',coord,(4,10,1)),4,2,.65)
                g.bump(crease,bs,.27,.004)
                g.put(g.ramp(crease,[(.25,(.10,)*3),(.8,(.26,)*3)]),bs.inputs['Roughness'])
                # The thermal coating lies microns behind the front. Resolve
                # both finishes on one surface to avoid distant depth aliasing.
                reverse=g.node('ShaderNodeBsdfPrincipled')
                bank=name=='steering mirror'
                g.put(g.ramp(edge,[(0,(.028,.031,.037)),(.08,(.16,.14,.12) if bank else (.091,.10,.12)),(.30,(.24,.22,.2) if bank else (.13,.15,.18))]),reverse.inputs['Base Color'])
                reverse.inputs['Metallic'].default_value=.33
                reverse.inputs['Roughness'].default_value=.40
                g.bump(crease,reverse,.24,.003)
                mix=g.node('ShaderNodeMixShader')
                g.put(g.node('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
                g.put(bs.outputs[0],mix.inputs[1]);g.put(reverse.outputs[0],mix.inputs[2])
                g.put(mix.outputs[0],g.tree.nodes['Material Output'].inputs[0])
        elif 'kapton' in name and 'quilted' in name:
            g.bump(g.noise(g.vec('MULTIPLY',coord,(3,1,2)),15,3,1.6),bs,.32,.001)
        elif 'pv cover glass |' in name:
            # Resolve the released 80 x 20 UV repeats on each blanket
            # cassette. Each cover slip has a slightly different AR response.
            uv=g.node('ShaderNodeTexCoord').outputs['UV']
            axes=g.node('ShaderNodeSeparateXYZ');g.put(uv,axes.inputs[0])
            edges=[]
            for channel in ('X','Y'):
                phase=g.math('FRACT',axes.outputs[channel])
                edges.append(g.math('MINIMUM',phase,g.math('SUBTRACT',1,phase)))
            cell=g.node('ShaderNodeVectorMath',operation='FLOOR');g.put(uv,cell.inputs[0])
            variation=g.node('ShaderNodeTexWhiteNoise');g.put(cell.outputs[0],variation.inputs[0])
            base=g.ramp(variation.outputs[0],[(.05,(.013,.027,.065)),(.92,(.035,.081,.16))])
            edge=g.math('MINIMUM',*edges)
            metal=g.ramp(edge,[(0,(.35,.24,.14)),(.018,(.16,.14,.12)),(.038,(0,0,0))])
            g.put(g.vec('ADD',base,metal),bs.inputs['Base Color'])
            rand=g.node('ShaderNodeObjectInfo').outputs['Random']
            g.put(g.ramp(rand,[(.03,(.14,)*3),(.95,(.38,)*3)]),bs.inputs['Roughness'])
            bs.inputs['Coat Weight'].default_value = .38
            bs.inputs['Coat Roughness'].default_value = .21
        elif name=='solder mask':
            wave=g.node('ShaderNodeTexWave',bands_direction='DIAGONAL')
            g.put(coord,wave.inputs[0]);wave.inputs['Scale'].default_value=123
            g.put(g.ramp(wave.outputs[0],[(.49,(.012,.071,.062)),(.59,(.025,.135,.093))]),bs.inputs['Base Color'])
            g.bump(wave.outputs[0],bs,.08,.000009)
        elif name=='rear selective emitter':
            fleck=g.noise(coord,135,2)
            g.put(g.ramp(fleck,[(.15,(.043,.047,.049)),(.83,(.105,.098,.093))]),bs.inputs['Base Color'])
            g.bump(fleck,bs,.13,.000013)
        elif 'radiator paint' in name:
            wear = g.noise(coord, 25, 3.5)
            g.put(g.ramp(wear,[(.22,(.54,.52,.48)),(.53,(.81,.82,.8)),(.82,(.9,.9,.87))]),bs.inputs['Base Color'])
        elif 'cryostat' in name:
            bs.inputs['Metallic'].default_value=.82
            bs.inputs['Anisotropic'].default_value=.6


def world(scene):
    w = bpy.data.worlds.new('Orbital reflection field')
    scene.world = w
    w.use_nodes = True
    g = Graph(w)
    tc = g.node('ShaderNodeTexCoord').outputs['Generated']
    # Separate the dim extended reflection source from what the lens sees.
    # A soft blue limb and the zodiacal band provide low-frequency radiance
    # to non-camera rays without introducing a second solar disk.
    facing=g.vec('DOT_PRODUCT',tc,Vector((.16,.59,.79)).normalized(),'Value')
    planet=g.ramp(g.math('ADD',.5,g.math('MULTIPLY',.5,facing)),[
        (0,(.020,.021,.025)),(.55,(.044,.052,.068)),(.69,(.053,.067,.088)),
        (.73,(.65,.75,.89)),(.79,(.39,.51,.67)),(1,(.27,.34,.47))])
    latitude=g.vec('DOT_PRODUCT',tc,Vector((.53,-.12,.84)).normalized(),'Value')
    belt=g.math('EXPONENT',g.math('MULTIPLY',-38,g.math('MULTIPLY',latitude,latitude)))
    bounce=g.vec('ADD',planet,g.vec('MULTIPLY',belt,(.15,.105,.067)))
    indirect=g.node('ShaderNodeBackground')
    g.put(bounce,indirect.inputs[0]);indirect.inputs[1].default_value=.80
    stars = g.node('ShaderNodeTexVoronoi')
    g.put(tc,stars.inputs[0])
    stars.inputs['Scale'].default_value=188
    specks = g.ramp(stars.outputs['Distance'],[(.012,(1.2,1.05,.89)),(.047,(.001,.0014,.0024))])
    sky = g.node('ShaderNodeTexEnvironment')
    sky.image = bpy.data.images.load(str(ASSETS/'sky.jpg'))
    milky = g.vec('MULTIPLY',sky.outputs[0],(.048,.053,.065))
    visible = g.node('ShaderNodeBackground')
    g.put(g.vec('ADD',specks,milky),visible.inputs[0])
    mix = g.node('ShaderNodeMixShader')
    g.put(g.node('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
    g.put(indirect.outputs[0],mix.inputs[1])
    g.put(visible.outputs[0],mix.inputs[2])
    g.put(mix.outputs[0],g.tree.nodes['World Output'].inputs[0])


def fitted(bounds, direction, roll=0, coverage=.90, lens=60):
    eye=Vector(direction).normalized()
    q=(-eye).to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(roll))
    right,up=q@Vector((1,0,0)),q@Vector((0,1,0))
    ranges=[(min(p.dot(v) for p in bounds),max(p.dot(v) for p in bounds)) for v in (right,up,eye)]
    center=sum((v*((a+b)/2) for v,(a,b) in zip((right,up,eye),ranges)),Vector())
    tan=18/lens
    dist=max((p-center).dot(eye)+max(abs((p-center).dot(right)),abs((p-center).dot(up))*16/9)/(tan*coverage) for p in bounds)
    return center,eye,dist,lens,roll


def photograph(shot, base, bounds=None, frame=None):
    scene=bpy.context.scene
    if bounds is not None:
        setups={'overview':((.61,-.80,1.29),-18,.94,48),
                'exploded_hinge':((.84,-1.55,.59),8,.88,65),
                'compute_cutaway':((.72,-1.36,.74),-5,.96,60)}
        frame=fitted(bounds,*setups[shot])
        if shot=='compute_cutaway':
            # Follow the raised card back to its keyed power rails and emitter.
            frame=(Vector((-.134,-.122,.114)),Vector((.48,-1,.32)),1.13,55,6)
    center,eye,dist,lens,roll=frame
    eye=Vector(eye).normalized()
    bpy.ops.object.camera_add(location=Vector(center)+eye*dist)
    cam=bpy.context.object
    cam.rotation_euler=((-eye).to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(roll))).to_euler()
    cam.data.lens=lens
    cam.data.clip_start=max(.000015,dist*.00008)
    cam.data.clip_end=dist*160
    if shot not in ('overview','outflow_engine','engine_over_sun'):
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=dist
        cam.data.dof.aperture_fstop={'exploded_hinge':11,'bay_closeup':45,'compute_cutaway':13}.get(shot,5.6)
    scene.camera=cam
    finishes(shot)
    world(scene)
    star=bpy.data.objects.get('Granulated photosphere')
    light=bpy.data.lights.new('Solar continuum · 5772 K','POINT' if star else 'SUN')
    light.energy=4.0
    light.use_nodes=True
    spectrum=light.node_tree.nodes.new('ShaderNodeBlackbody')
    spectrum.inputs[0].default_value=5772
    light.node_tree.links.new(spectrum.outputs[0],light.node_tree.nodes['Emission'].inputs['Color'])
    light.color=(1,1,1)
    if not star:
        light.angle=math.radians(.82 if shot=='overview' else .53)
    sun=bpy.data.objects.new('Solar key',light)
    scene.collection.objects.link(sun)
    key={'overview':(-.28,.26,1),'planet_control':(.80,-.56,-.53),
         'comet_shepherd':(.92,.27,.5),'engine_over_sun':(.24,.46,1),
         'station_or_receiver':(-.40,-.80,.58),'compute_cutaway':(-.94,-.14,.48),'bay_closeup':(-.76,-.49,-.62)}.get(shot,(-.65,-.52,.81))
    sun.rotation_euler=(-Vector(key)).to_track_quat('-Z','Y').to_euler()
    if star:
        # In the compressed wide shots the local solar direction varies across
        # the field. Use the photosphere centre as the single key position.
        sun.location=star.location
        distance={'engine_over_sun':20,'outflow_engine':3}.get(shot,(star.location-Vector(center)).length)
        light.energy=4*4*math.pi*distance**2
        light.shadow_soft_size=distance*math.tan(math.radians(.39 if shot=='engine_over_sun' else 1.33))
    if shot not in ('engine_over_sun','outflow_engine'):
        # Broad reflected light reveals polished bearings and deep recesses.
        # Irradiance falls below the solar key and scales with framing distance.
        right=cam.rotation_euler.to_quaternion()@Vector((1,0,0))
        up=cam.rotation_euler.to_quaternion()@Vector((0,1,0))
        fill=bpy.data.lights.new('Extended cool reflection','AREA')
        fill.shape='DISK';fill.size=dist*1.15;fill.energy=1.55*dist**2
        fill.color=(.69,.81,1.0)
        reflector=bpy.data.objects.new(fill.name,fill);scene.collection.objects.link(reflector)
        reflector.location=Vector(center)+(eye*.63+right*.67+up*.38).normalized()*dist
        reflector.rotation_euler=(Vector(center)-reflector.location).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES'
    c=scene.cycles
    c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True;c.samples=24;c.adaptive_min_samples=4;c.adaptive_threshold=.067
    c.max_bounces=5;c.volume_bounces=1;c.sample_clamp_indirect=3
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    pct=int(os.environ.get('PHOTO_PERCENT','100'))
    scene.render.resolution_percentage=pct
    if pct<100: c.samples=8
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.film_transparent=False
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.file_format='PNG'
    scene.use_nodes=True
    g=Graph(scene);g.tree.nodes.clear()
    source=g.node('CompositorNodeRLayers')
    glow=g.node('CompositorNodeGlare',glare_type='FOG_GLOW',quality='MEDIUM',size=8,threshold=1.08,mix=-.77)
    g.put(source.outputs['Image'],glow.inputs['Image'])
    lensfx=g.node('CompositorNodeLensdist',use_fit=True)
    lensfx.inputs['Dispersion'].default_value=.0008
    g.put(glow.outputs[0],lensfx.inputs['Image'])
    g.put(lensfx.outputs[0],g.node('CompositorNodeComposite').inputs[0])
    target=base/('renders' if pct==100 else '.work')/(shot+'_photo.png')
    scene.render.filepath=str(target.with_suffix('.partial.png'))
    bpy.ops.render.render(write_still=True)
    Path(scene.render.filepath).replace(target)
