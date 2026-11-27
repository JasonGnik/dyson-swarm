"""Cycles plates for Run P. See panel_v4.py for build, render and compose commands.
Pass selected clean view keys after the stage path for a partial render.
"""
import sys
import json
from pathlib import Path
from math import pi, radians, sin, cos
HERE=Path(__file__).resolve().parent
BOM=json.loads((HERE/"exports/panel_v4_bom.json").read_text())
C=BOM["controls"]
G=BOM["geometry"]
V=G["side_m"]
# Camera spans in metres. Relative magnifications come from projected pixel scales.
MAIN=(1232,694)
VIEWS={
    "hero":("full",(0,0,0),(.36,-1.22,.97),1520,MAIN),
    "tip":("full",(495,495,.4),(-.55,-1.2,1.05),13.8,(600,286)),
    "hub":("hub",(0,0,-.02),(.66,-1.2,.84),11.3,MAIN),
    "busface":("hub",(.07,-1.0,-.39),(.19,-1.1,.13),7.35,(620,366)),
    "empty":("empty",(.07,-1.0,-.39),(.19,-1.1,.13),7.35,(620,366)),
    "cassette":("cassette",(-1.53,-1.16,-1.25),(.63,-1.2,.89),3.65,(600,330)),
    "vane":("vane",(296,0,.9),(1.37,-.85,.87),333,MAIN),
    "actuator":("vane",(343,-128,1.7),(-.6,-1.5,.94),13.6,(600,300)),
    "exploded":("exploded",(0,0,.25),(.61,-1.42,.61),19.5,MAIN),
    "spreader":("frame",(103.74,103.74,-.35),(-.6,-1.8,-1.2),32,(600,330)),
    "stack":("stack",(0,0,26),(.38,-1.28,.58),1820,(600,330)),
    "service":("service",(0,-2.95,.32),(1.2,-.88,.86),13.7,MAIN),
    "dock":("dock",(-.84,-2.48,.07),(.96,-1.15,.20),1.85,(600,312)),
}
EXP={"Ballast rack":(0,0,-1.90),"Wheels":(1.3,.12,1.20),"Antenna":(0,.15,2.65),
     "Metrology":(-1.55,.25,1.36),"Avionics":(-.4,-.2,1.9),"PV":(.2,-.45,2.63),
     "Canisters":(-.78,-.58,.76),"Spools":(.6,.18,-.60),"Trackers":(-1.05,.14,1.4)}
for k in range(4):EXP["Ballast cassette "+str(k+1)]=(0,-1.8,-2.18)
# Markers are projected from CAD coordinates; small leaders end at their features.
POINTS={
 "hero":{"A":(82,55,0),"B":(-211,74,0),"C":(-390,285,0),"D":(345,65,1.6),"E":(0,-222,.3),"F":(0,0,2)},
 "hub":{"1":(.98,-1.11,1.35),"2":(-1.55,-.43,1.31),"3":(-.30,.63,2.24),"4":(2.04,.17,2.08),
        "5":(.35,-.30,1.),"6":(.53,-2.28,-.22),"7":(.74,-1.58,.94),"8":(.18,-.85,1.08)},
 "vane":{"1":(351,58,1.95),"2":(395,-79,5.96),"3":(345,-126,1.6),"4":(222,-33,.3)},
 "actuator":{"A":(341.6,-128.5,1.76),"B":(345.9,-128.5,3.35)},
 "exploded":{"1":(-.26,.59,4.78),"2":(-1.58,.9,2.50),"3":(2.42,-.98,2.54),"4":(.80,-2.02,.12),
             "5":(1.1,-2.3,-3.13),"6":(-.51,-4.18,-3.43)},
 "service":{"1":(-.84,-2.49,.04),"2":(.70,-2.15,1.32),"3":(-1.89,-3.47,.85),"4":(.45,-6.45,.96),"5":(.5,-2.37,-1.25)},
 "tip":{"T":(496.1,494.7,.68)},
 "busface":{"B":(-.51,-2.5,-1.25)},"empty":{"A":(-.5,-2.39,-1.58)},
 "cassette":{"C":(-1.53,-2.46,-1.25)},"dock":{"G":(-.84,-2.48,.04)}
}

def clean(stage,keys):
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    # Use the archived lighting rig and instrument materials. The archived module
    # imports no v3 parameters. Disable bytecode writes in the read-only source tree.
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(HERE.parent/"v3"))
    from mirror_blender import illuminate,surface_details
    for key in keys:
        kind,center,vecdir,span,size=VIEWS[key]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        paths=([HERE/"exports/panel_v4.glb"] if kind in ("full","stack","frame") else
               [stage/"vane.glb"] if kind=="vane" else [stage/"hub.glb"])
        if kind in ("service","dock"):paths.append(stage/"tug.glb")
        for path in paths:bpy.ops.import_scene.gltf(filepath=str(path))
        for ob in list(scene.objects):
            if ob.type!="MESH":continue
            group=ob.name.split(" |")[0]
            if ((kind=="frame" and group!="Boom 1") or (kind=="empty" and group.startswith("Ballast cassette")) or
                (kind=="cassette" and group!="Ballast cassette 1") or
                (kind=="exploded" and (group.startswith("Boom ") or group=="Film roots")) or
                (key=="actuator" and group in ("Sweep","Limits"))):
                bpy.data.objects.remove(ob,do_unlink=True);continue
            if kind=="exploded":ob.location+=Vector(EXP.get(group,(0,0,0)))
            if kind=="stack":
                if group.startswith("Vane "):offset=230
                elif group.startswith("Radial trim"):offset=145
                elif group.startswith(("Boom ","Tip ")) or group in ("Edge stays","Cords"):offset=-150
                elif group in ("Ripstop","Seams","Doublers","Edge belts"):offset=18
                else:offset=0
                ob.location.z+=offset
            ob.data.set_sharp_from_angle(angle=pi/4)
        for record in BOM["display_markings"]:
            group=record["group"]
            if kind in ("full","stack","frame","vane") or (kind=="empty" and group.startswith("Ballast cassette")):continue
            if kind=="cassette" and group!="Ballast cassette 1":continue
            if group=="Service tug" and kind not in ("service","dock"):continue
            font=bpy.data.curves.new("Etched identification","FONT");font.body=record["text"]
            font.align_x="CENTER";font.align_y="CENTER";font.size=record["height_m"]
            obj=bpy.data.objects.new(record["text"],font);scene.collection.objects.link(obj)
            obj.location=Vector(record["at_m"])+Vector(EXP.get(group,(0,0,0)) if kind=="exploded" else (0,0,0))
            obj.rotation_euler=[radians(v) for v in record["rotation_deg"]]
            ink=bpy.data.materials.get("Stencil ink") or bpy.data.materials.new("Stencil ink")
            ink.diffuse_color=(.018,.027,.036,1);font.materials.append(ink)
        surface_details(bpy,aperture=False)
        for mat in bpy.data.materials:
            if not mat.use_nodes:continue
            nt=mat.node_tree
            bs=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None)
            if not bs:continue
            if mat.name.startswith(("Grade ","Vane foil")):
                tex=nt.nodes.new("ShaderNodeTexCoord")
                stretch=nt.nodes.new("ShaderNodeVectorMath");stretch.operation="MULTIPLY"
                stretch.inputs[1].default_value=(2.8,1.1,.8)
                nt.links.new(tex.outputs["Generated"],stretch.inputs[0])
                noise=nt.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=8
                noise.inputs["Detail"].default_value=3.1;noise.inputs["Distortion"].default_value=.75
                nt.links.new(stretch.outputs[0],noise.inputs[0])
                bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.25
                bump.inputs["Distance"].default_value=.22
                nt.links.new(noise.outputs["Fac"],bump.inputs["Height"]);nt.links.new(bump.outputs[0],bs.inputs["Normal"])
                ramp=nt.nodes.new("ShaderNodeValToRGB");base=tuple(bs.inputs["Base Color"].default_value)
                for element,ratio,pos in zip(ramp.color_ramp.elements,[.58,1.30],[.18,.82]):
                    element.position=pos;element.color=tuple(min(1,c*ratio) for c in base[:3])+(1,)
                nt.links.new(noise.outputs["Fac"],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs["Base Color"])
                bs.inputs["Metallic"].default_value=.67
            if mat.name.startswith("Sweep limit"):
                bs.inputs["Emission Color"].default_value=(1.,.49,.12,1)
                bs.inputs["Emission Strength"].default_value=.42
                bs.inputs["Alpha"].default_value=.15
                bs.inputs["Base Color"].default_value=(.98,.39,.04,1)
        center=Vector(center);direction=Vector(vecdir).normalized()
        bpy.ops.object.camera_add(location=center+direction*span*2)
        cam=bpy.context.object;cam.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
        cam.data.type="ORTHO";cam.data.ortho_scale=span
        cam.data.clip_start=span*.0001;cam.data.clip_end=span*6
        scene.camera=cam
        illuminate(bpy,scene,center,span,direction,key in ("hero","stack","vane"))
        if key in ("hero","stack","vane"):
            reflected=Vector((-direction.x,-direction.y,direction.z))
            for i,(shift,tint) in enumerate([((-.27,-.11,.13),(.70,.85,1.)),((.29,.16,-.04),(1.,.83,.64))]):
                lamp=bpy.data.lights.new("Long reflection card","AREA");lamp.shape="RECTANGLE"
                lamp.size=span*.59;lamp.size_y=span*.17;lamp.energy=span**2*.32;lamp.color=tint
                card=bpy.data.objects.new("Reflection card",lamp);scene.collection.objects.link(card)
                card.location=center+(reflected*.67+Vector(shift))*span
                card.rotation_euler=(center-card.location).to_track_quat("-Z","Y").to_euler()
        scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=16
        scene.cycles.use_denoising=True;scene.cycles.denoiser="OPENIMAGEDENOISE"
        scene.cycles.max_bounces=5;scene.cycles.transparent_max_bounces=8
        scene.render.threads_mode="FIXED";scene.render.threads=3
        scene.render.resolution_x,scene.render.resolution_y=size;scene.render.resolution_percentage=100
        scene.render.film_transparent=True
        scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast"
        scene.view_settings.exposure=.23 if key in ("hero","vane","stack") else -.45
        scene.render.image_settings.file_format="TIFF";scene.render.image_settings.color_mode="RGBA"
        scene.render.filepath=str(stage/f"{key}.tif")
        bpy.context.view_layer.update()
        projected={}
        for label,pt in POINTS.get(key,{}).items():
            q=world_to_camera_view(scene,cam,Vector(pt))
            projected[label]=[q.x,1-q.y]
        (stage/f"{key}.json").write_text(json.dumps(projected))
        bpy.ops.render.render(write_still=True)
        print(f"Finished clean {key}",flush=True)

if __name__=="__main__" and "--" in sys.argv:
    arg=sys.argv[sys.argv.index("--")+1:]
    clean(Path(arg[0]),arg[1:] or list(VIEWS))

# Plate layout uses the v3 navy field, pale leaders, orthographic scale bars and
# title block. Keyed leaders stay local to each feature at very different scales.
INK="#e9f2f5"; MUTE="#a9bdc7"; BLUE="#83d0d4"; GOLD="#eab875"
RULE="#385160"; FIELD="#102333"; DARK="#0a1722"; WHITE="#f3f6f6"
PLATES=[
 ("hero","Statite panel","Sun-facing aperture and deployed hardware"),
 ("hub_detail","Avionics and deployment hub","Central equipment deck, flight controls and boom roots"),
 ("vane_detail","Steering and radial trim","One of four independent optical control stations"),
 ("ballast_states","Removable ballast","Light insertion and ballasted service at the same scale"),
 ("exploded","Assembly breakdown","Hub equipment and panel layers in exploded projection"),
 ("service","Recovery and collection","Servicer capture at the panel’s removable film-reel interface"),
]
FONTDIR=Path("/usr/share/fonts/truetype/sand-box/google")
from functools import lru_cache

@lru_cache(None)
def font(size,style="normal"):
    from PIL import ImageFont
    fn={"normal":("Barlow Semi Condensed","BarlowSemiCondensed-Regular"),
        "bold":("Barlow Semi Condensed","BarlowSemiCondensed-SemiBold"),
        "mono":("IBM Plex Mono","IBMPlexMono-Medium")}
    folder,name=fn[style];path=FONTDIR/folder/(name+".ttf")
    if not path.exists():path=Path("/usr/share/fonts/truetype/dejavu")/("DejaVuSans"+("Mono" if style=="mono" else "-Bold" if style=="bold" else "")+".ttf")
    return ImageFont.truetype(str(path),size)


class Plate:
    def __init__(self,stage,n,title,subtitle):
        from PIL import Image,ImageDraw
        import numpy as np
        self.stage=stage
        yy,xx=np.mgrid[:1080,:1920]
        halo=np.exp(-((xx-782)/825)**2-((yy-463)/535)**2)
        bg=np.stack([base+halo*lift for base,lift in ((8,9),(19,14),(29,20))],axis=-1)
        self.img=Image.fromarray(bg.astype("uint8")).convert("RGBA")
        self.pen=ImageDraw.Draw(self.img)
        self.line((47,47,1873,47),RULE)
        self.pen.rectangle((47,44,143,49),fill=BLUE)
        self.txt(47,17,"JASON KING   /   STELLAR ENGINE",17,"mono",INK)
        self.txt(616,17,"CASE S     /     POLAR STATITE CAP",17,"mono",MUTE)
        self.txt(1873,17,f"CAD  V4      •      PANEL SERIES     /     P–{n:02}",17,"mono",BLUE,"ra")
        self.txt(45,55,title,67,"bold",WHITE)
        self.txt(48,134,subtitle,26,"normal",MUTE)
        self.txt(1873,96,"MISSION HARDWARE",18,"mono",GOLD,"ra")
        self.txt(1873,127,f'{G["shell_radius_AU"]:.3f} AU   /   {G["rings"]} RINGS   /   NORTH SHELL',16,"mono",MUTE,"ra")
        self.line((47,178,1873,178),RULE)
        self.line((1311,195,1311,879),RULE)
        self.line((47,891,1873,891),RULE)
        self.line((47,1000,1873,1000),RULE)
        self.txt(48,1020,"UNVERIFIED concept CAD - v4",21,"bold",GOLD)
        self.txt(449,1024,"ILLUSTRATIVE HARDWARE    /    LOADS AND QUALIFICATION OPEN",15,"mono",MUTE)
        self.txt(1873,1020,f"DESIGN ENGINEERING      /      P–{n:02}  OF  06",17,"mono",MUTE,"ra")

    def txt(self,x,y,text,size,style="normal",color=INK,anchor="la"):
        self.pen.text((x,y),text,font=font(size,style),fill=color,anchor=anchor)
    def line(self,xy,color=RULE,width=1):
        self.pen.line(xy,fill=color,width=width)
    def field(self,key,box):
        from PIL import Image
        x,y,w,h=box
        im=Image.open(self.stage/f"{key}.tif").convert("RGBA")
        im.thumbnail((w,h),Image.Resampling.LANCZOS)
        dx,dy=(w-im.width)//2,(h-im.height)//2
        self.img.alpha_composite(im,(x+dx,y+dy))
        return (x+dx,y+dy,im.width,im.height)
    def scale(self,frame,key,metres,x,y,small=False):
        span=VIEWS[key][3];w=frame[2]*metres/span
        self.line((x,y,x+w,y),MUTE,2)
        for px in (x,x+w*.5,x+w):self.line((px,y-4,px,y+3),MUTE,2)
        self.txt(x+w+9,y-10,f"{metres:g} m",14 if small else 16,"mono",MUTE)
    def label(self,x,y,heading,details,number=None):
        if number is not None:
            self.badge(x+13,y+16,number);x+=40
        self.txt(x,y,heading,27,"bold",INK)
        for k,line in enumerate(details):self.txt(x,y+34+24*k,line,21,"normal",MUTE)
    def badge(self,x,y,code):
        self.pen.rounded_rectangle((x-13,y-13,x+13,y+13),radius=4,fill=DARK,outline=BLUE,width=1)
        self.txt(x,y,code,16,"mono",BLUE,"mm")
    def mark(self,key,frame,code,dx,dy,xyz=None):
        import numpy as np
        if xyz is None:u,v=json.loads((self.stage/f"{key}.json").read_text())[code]
        else:
            _,center,di,span,wh=VIEWS[key]
            look=np.array(di)/np.linalg.norm(di);right=np.cross([0,0,1],look);right/=np.linalg.norm(right)
            up=np.cross(look,right);off=np.array(xyz)-center
            u=.5+np.dot(off,right)/span;v=.5-np.dot(off,up)/span*wh[0]/wh[1]
        x,y,w,h=frame
        x+=w*u;y+=h*v
        tx,ty=x+dx,y+dy
        elbow=tx-(9 if dx>=0 else -9)
        self.line((x,y,elbow,ty,tx,ty),"#081721",4);self.line((x,y,elbow,ty,tx,ty),"#acdade",2)
        self.pen.ellipse((x-3,y-3,x+3,y+3),fill=BLUE,outline=DARK)
        self.badge(tx,ty,code)
    def inset(self,key,x,y,w,h,bar,main_frame,main_key,caption):
        self.pen.rectangle((x,y,x+w,y+h),fill="#0b1b29",outline=RULE)
        frame=self.field(key,(x+2,y+2,w-4,h-4))
        factor=(frame[2]/VIEWS[key][3])/(main_frame[2]/VIEWS[main_key][3])
        self.txt(x+1,y+h+5,caption,20,"bold")
        self.txt(x+w,y+h+8,(f"{factor:.1f}×" if factor>=.1 else f"{factor:.4f}×"),14,"mono",BLUE,"ra")
        self.scale(frame,key,bar,x+10,y+h-13,True)
        return frame
    def metrics(self,items):
        for n,(name,value,note) in enumerate(items):
            x=[48,652,1261][n]
            if n:self.line((x-20,909,x-20,983),RULE)
            self.txt(x,901,name.upper(),15,"mono",BLUE)
            self.txt(x,924,value,36,"bold",INK)
            self.txt(x,969,note,18,"normal",MUTE)
    def save(self,name):
        self.img.convert("RGB").save(HERE/"renders"/f"panel_{name}.png",optimize=True)


def compose(stage,keys=None):
    from statistics import mean
    side=G["side_m"]; dry=BOM["dry_ceiling_kg"];mass=BOM["mean_supported_mass_kg"]
    loads=BOM["ring_loading_range_g_m2"];grades=BOM["film"]["zones"]
    life=BOM["life_requirement_yr"];recovery=BOM["net_recovery_requirement"]
    def metrics(*rows):return list(rows)
    for i,(name,title,subtitle) in enumerate(PLATES,1):
        if keys and name not in keys:continue
        p=Plate(stage,i,title,subtitle)
        p.txt(49,190,{"hero":"DEPLOYED  /  SUN-FACING SIDE","hub_detail":"DECK  /  LOCAL BOOM ROOTS",
            "vane_detail":"CONTROL STATION  /  FIXED FILM OMITTED","ballast_states":"TRANSFER RACK  /  MATCHED FRONT VIEWS",
            "exploded":"EQUIPMENT STACK  /  ILLUSTRATIVE OFFSETS","service":"CAPTURE SEQUENCE  /  REPRESENTATIVE VEHICLE"}[name],15,"mono",BLUE)
        sx=1333
        if name=="hero":
            f=p.field("hero",(52,212,1232,653))
            for code,dx,dy in [("A",34,-49),("B",-40,-32),("C",-60,-37),("D",57,35),("E",-12,56),("F",-49,53)]:
                p.mark("hero",f,code,dx,dy,(-224,158,0) if code=="B" else None)
            p.scale(f,"hero",200,59,862)
            for label,pt,dx,dy in [("G",(-360,-307,.1),-67,28),("H",(-247,-497,.22),-29,57)]:
                p.mark("hero",f,label,dx,dy,pt)
            p.txt(340,850,"G   BONDED RIPSTOP GRID",15,"mono",MUTE)
            p.txt(682,850,"H   SCALLOPED EDGE AND LOAD BELT",15,"mono",MUTE)
            p.txt(sx,193,"FIXED FILM  /  THREE LAMINATE GRADES",16,"mono",BLUE)
            for j,(grade,col,label) in enumerate(zip(grades,["#92acb8","#687b90","#9a846c"],["Inner gore","Middle band","Outer load belt"])):
                y=232+j*45;p.pen.rectangle((sx,y+6,sx+22,y+26),fill=col)
                p.txt(sx+33,y,f"{'ABC'[j]}   {label}",24,"bold")
                p.txt(1871,y+4,f'{grade["illustrative_g_m2"]:.3f} g/m²',18,"mono",MUTE,"ra")
            p.txt(sx,374,"Fixed-film allocations include bonded reinforcement.",20,"normal",MUTE)
            p.txt(sx,399,"Ring grades apply to the entire supported panel.",20,"normal",MUTE)
            p.line((sx,439,1870,439))
            for idx,(tag,label) in enumerate([("D","Framed steering leaf"),("E","Independent radial-trim patch"),("F","Central hub and four diagonal TRAC booms")]):
                p.badge(sx+13,469+idx*41,tag);p.txt(sx+40,451+idx*41,label,24,"bold")
            p.inset("hub",sx,593,256,156,2,f,"hero","Hub and boom roots")
            p.inset("tip",sx+277,593,262,156,2,f,"hero","Corner take-up")
            p.txt(sx,803,"Helical take-ups tie the corner doubler to the edge cords.",21,"normal",MUTE)
            p.txt(sx,833,f'Film drawn {BOM["film"]["display_thickness_m"]:.2f} m thick. Ripstop tapes widened.',21,"normal",MUTE)
            p.metrics(metrics(("Nominal aperture",f"{side/1000:g} km square",f'{G["pitch_m"]/1000:.1f} km slot pitch   /   {G["slot_gap_m"]:g} m nominal edge gap'),
                ("Mean supported mass",f"{mass:,.0f} kg",f'{BOM["mean_loading_g_m2"]:.3f} g/m² all-up   /   {loads[0]:.2f}–{loads[1]:.2f} g/m² by ring'),
                ("Deployed optical targets",f'{G["deployed_slope_RMS_mrad_per_axis"]:g} mrad slope RMS',f'{G["pointing_RMS_mrad_per_axis"]:g} mrad pointing RMS   /   both per axis')))
        elif name=="hub_detail":
            f=p.field("hub",(52,218,1232,635))
            for code,dx,dy,pt in [
                ("1",77,33,None),("2",-66,-35,None),("3",72,-12,None),("4",56,-37,None),
                ("5",49,-66,None),("6",-61,19,(-.31,-2.43,-.46)),("7",-65,29,(-.74,-1.58,.94)),("8",22,-72,(-.78,-.72,1.09))]:
                p.mark("hub",f,code,dx,dy,pt)
            p.scale(f,"hub",1,59,868)
            p.txt(sx,193,"EQUIPMENT INDEX",16,"mono",BLUE)
            rows=[("Reaction wheels","Canted housings on isolated, bolted feet."),
                  ("Star tracker","Baffled objective with stiffening rings."),
                  ("Communications","Gimballed dish and four side crosslink patches."),
                  ("Film metrology","Mast-mounted camera, laser and slope optics."),
                  ("Power","Segmented photovoltaic patch on a deck carrier."),
                  ("Cold-gas thrusters","Four-nozzle manifolds on the side faces."),
                  ("Sun sensor","Slit mask on a raised deck pedestal."),
                  ("Avionics","Finned boxes, backshells and service loops.")]
            for j,(head,line) in enumerate(rows):p.label(sx,228+j*79,head,[line],str(j+1))
            p.metrics(metrics(("Primary bus",f'{G["hub_width_m"]:g} m across',f'{G["hub_depth_m"]:g} m deep   /   clipped octagonal deck'),
                     ("Deployment","Four TRAC drums","Guide rollers, open-section booms and paired harness runs."),
                     ("Film stack","0.30 m display thickness",f'{BOM["film"]["all_mass_as_film_equivalent_um"]:.2f} µm equivalent if all supported mass were film.')))
        elif name=="vane_detail":
            f=p.field("vane",(52,225,1232,618))
            for code,dx,dy in [("1",42,-48),("2",52,32),("3",-44,31),("4",-43,-48)]:p.mark("vane",f,code,dx,dy,(363,53,2.84) if code=="1" else None)
            p.scale(f,"vane",50,59,865)
            p.txt(sx,193,"HINGE AND DRIVE",16,"mono",BLUE)
            act=p.inset("actuator",sx,231,538,222,2,f,"vane","3   Linear actuator and crank")
            p.mark("actuator",act,"A",-42,-36);p.mark("actuator",act,"B",43,-24)
            p.txt(sx,497,"A  Cylinder and rod      B  Crank at hinge shaft",21,"normal",MUTE)
            p.line((sx,540,1870,540))
            p.label(sx,556,"Steering foil",["Four framed leaves pivot about their spanwise shafts.","Each leaf occupies its own cutout in the aperture."],"1")
            p.label(sx,658,"Swept envelope",[f'Gold surfaces bound ±{C["stop_deg_plus_minus"]:g}°. Leaf shown at +{C["pictured_command_deg"]:g}°.',"Glint and commanded gap clearance remain open."],"2")
            p.label(sx,762,"Variable-reflectivity trim, both directions",["Separate cells vary pressure about a biased midpoint.","Physical patch area depends on optical contrast."],"4")
            p.metrics(metrics(("Steering inventory",f'{C["steering_area_m2"]:,.0f} m²',f'{C["vane_count"]} × {C["neutral_area_per_vane_m2"]:,.0f} m²   /   {C["leaf_span_m"]:g} × {C["leaf_chord_m"]:g} m per leaf'),
                     ("Independent radial authority",f'±{C["independent_equivalent_trim_m2_plus_minus"]:,.0f} m²',"Optical-force equivalent about mid-command."),
                     ("Illustrative physical trim",f'{C["illustrative_total_patch_area_m2"]:,.0f} m²',f'Assumed ±{C["assumed_force_coefficient_excursion_plus_minus"]:.2f} force-coefficient excursion.')))
        elif name=="ballast_states":
            for j,(key,head,tag,amount,des) in enumerate([
                ("empty","Light insertion","A",dry,["Four empty channels retain the guides and latches.","Dry mass sits below the isolated hover loading."]),
                ("busface","Ballasted service","B",mass,["Four cassettes seat against the rear port plates.","Load each panel to its ring and occupancy target."])]):
                x=54+j*630
                p.txt(x,244,head,37,"bold")
                p.txt(x,298,f"{amount:,.2f} kg",30,"mono",GOLD)
                p.pen.rectangle((x,364,x+605,696),fill=FIELD,outline=RULE)
                frame=p.field(key,(x+2,366,601,328))
                p.mark(key,frame,tag,-40,-45,(-.91,-2.29,-1.56) if key=="empty" else None)
                p.scale(frame,key,1,x+13,682,True)
                for k,line in enumerate(des):p.txt(x,720+30*k,line,23,"normal",MUTE)
            p.line((54,816,1275,816))
            p.txt(54,834,f'Bare-sun equilibrium needs about {(BOM["bare_sun_support_g_m2"]*BOM["geometry"]["nominal_area_m2"]/1000-dry):.2f} kg above the pictured dry state, or equivalent optical trim.',22,"normal",INK)
            p.txt(sx,193,"CASSETTE INTERFACE",16,"mono",BLUE)
            cf=p.inset("cassette",sx,228,537,207,.5,frame,"busface","C   Common grapple and retaining bands")
            p.mark("cassette",cf,"C",-34,-36)
            p.txt(sx,493,"SUPPORTED MASS BY OCCUPANCY",16,"mono",BLUE)
            p.txt(sx,526,"64-ring range at each scheduled stage",23,"bold")
            rows=BOM["stage_schedule"];low,high=1400,2100
            x0,y0,w,h=sx+64,742,445,146
            def yy(m):return y0-(m-low)/(high-low)*h
            for massline in (1500,1750,2000):
                y=yy(massline);p.line((x0,y,x0+w,y));p.txt(x0-8,y,str(massline),14,"mono",MUTE,"rm")
            tops=[];bottom=[];means=[]
            for j,row in enumerate(rows):
                arr=row["supported_kg_rim_to_pole"];x=x0+w*row["slot_occupancy"]
                tops.append((x,yy(max(arr))));bottom.append((x,yy(min(arr))));means.append((x,yy(mean(arr))))
            p.pen.polygon(tops+bottom[::-1],fill="#345b69");p.pen.line(tops,fill=BLUE,width=2);p.pen.line(bottom,fill=BLUE,width=2)
            p.pen.line(means,fill=GOLD,width=2)
            for x,y in means:p.pen.ellipse((x-3,y-3,x+3,y+3),fill=GOLD)
            for frac in [0,.5,1]:p.txt(x0+w*frac,y0+4,f"{frac:.0%}",14,"mono",MUTE,"ma")
            p.txt(sx,565,"kg / panel      •  shaded range     •  gold mean",14,"mono",MUTE)
            p.txt(sx,788,f'Half occupancy supports {BOM["half_occupancy_support_range_g_m2"][0]:.4f}–{BOM["half_occupancy_support_range_g_m2"][1]:.4f} g/m².',21,"normal",MUTE)
            p.txt(sx,822,"hardware & recovery BLOCKING OPEN",25,"bold",GOLD)
            p.metrics(metrics(("All-up dry ceiling",f'{BOM["dry_loading_ceiling_g_m2"]:.5f} g/m²',"Hardware allocations use the entire dry ceiling."),
                ("Bare-sun support",f'{BOM["bare_sun_support_g_m2"]:.4f} g/m²',f'Bare Sun supplies {BOM["full_ballast_bare_sun_support_fraction"][0]:.2%}–{BOM["full_ballast_bare_sun_support_fraction"][1]:.2%} of full-ballast support.'),
                ("Mean removable load",f'{mass-dry:.2f} kg',f'{len(rows)} stages   /   {BOM["mean_removable_ballast_per_cassette_kg"]:.2f} kg per cassette at mean service mass.')))
        elif name=="exploded":
            f=p.field("exploded",(52,218,1232,647))
            labels=[("1",-102,0,"Comms pedestal",(-.26,.74,3.65)),("2",-62,36,"Survey heads",(-3.59,.42,3.48)),
                    ("3",117,-16,"Wheel cluster",None),("4",99,13,"Payout drum",(2.18,-1.4,-.59)),
                    ("5",103,-24,"Transfer channels",(1.97,-.48,-2.85)),("6",-106,-20,"Cassettes",None)]
            for code,dx,dy,title_,pt in labels:p.mark("exploded",f,code,dx,dy,pt)
            p.scale(f,"exploded",2,59,866)
            p.txt(54,436,"DIAGONAL FRAME  /  UNDERSIDE",15,"mono",BLUE)
            sample=p.inset("spreader",54,470,326,184,5,f,"exploded","Spreader station")
            p.txt(54,703,"Paired guy lines, swaged ends,",20,"normal",MUTE)
            p.txt(54,729,"TRAC section and harness keepers.",20,"normal",MUTE)
            p.txt(sx,193,"EQUIPMENT GROUPS",16,"mono",BLUE)
            for j,(tag,_,__,title_,___) in enumerate(labels):
                x=sx+(j%2)*276;y=231+j//2*54
                p.badge(x+13,y+16,tag);p.txt(x+37,y,title_,23,"bold")
            p.line((sx,411,1870,411))
            p.txt(sx,432,"APERTURE LAYERS",16,"mono",BLUE)
            p.inset("stack",sx,472,537,239,250,f,"exploded","Separated optical and structural layers")
            p.txt(sx,770,"Vanes and trim sit above the reinforced film in this view.",21,"normal",MUTE)
            p.txt(sx,796,"Booms and edge stays are displaced below it.",21,"normal",MUTE)
            p.txt(sx,838,"Scale bars apply to parts; exploded gaps are arbitrary.",20,"normal",GOLD)
            p.metrics(metrics(("Illustrative dry allocations","Film 880  /  frame 210 kg","Fixed film includes its bonded seams and reinforcement."),
                              ("Bus and controls","Hub 102  /  controls 72 kg","Hub includes capture fixtures and film reels."),
                              ("Steering and ballast",f'Vanes {BOM["mass_items"][4]["mass_kg"]:.2f} kg',f'Add {mass-dry:.2f} kg removable ballast for mean service.')))
        elif name=="service":
            f=p.field("service",(52,225,1232,631))
            for code,dx,dy in [("1",51,-43),("2",64,-40),("3",-62,-34),("4",-65,32),("5",56,34)]:p.mark("service",f,code,dx,dy)
            p.scale(f,"service",2,59,865)
            p.txt(sx,193,"CAPTURE INTERFACE",16,"mono",BLUE)
            cf=p.inset("dock",sx,228,537,208,.25,f,"service","1   Grapple shoulder and manipulator jaws")
            p.mark("dock",cf,"G",52,-26)
            p.label(sx,498,"Reel exchange",["Index the payout mouth, retract the film, then grasp","the canister’s end fitting for transfer."],"2")
            p.label(sx,602,"Collection vehicle",["A jointed arm reaches the bus hardpoint. The deck","cradle accepts a returned reel for onward processing."],"3")
            p.label(sx,706,"Return cradle and ballast ports",["4  Retained reel on the vehicle deck.","5  Front-access ballast cassettes for unloading."])
            p.txt(sx,836,"Capture, rewinding and reprocessing remain unqualified.",20,"normal",GOLD)
            p.metrics(metrics(("Film service life",f"{life} years","Unverified replacement interval for the static statite."),
                      ("Net recovery",f"{recovery:.1%} required","Covers collection and usable material after reprocessing."),
                      ("Service configuration","hardware & recovery BLOCKING OPEN","Servicer is illustrative and excluded from the panel mass.")))
        p.save(name)

if __name__=="__main__" and "--compose" in sys.argv:
    arg=sys.argv[sys.argv.index("--compose")+1:]
    compose(Path(arg[0]),arg[1:] or None)
