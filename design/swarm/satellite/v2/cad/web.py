"""Per-master B-rep tessellation and two installed LODs with exchangeable inspection subtrees."""
from native import *
from PIL import Image,ImageDraw
import io,struct,subprocess
from OCP.BRepTools import BRepTools
WORK=BASE/'.work'
def pad(f):
    while f.tell()%4:f.write(b'\0')
def texture(kind):
    n=256; im=Image.new('RGB',(n,n));d=ImageDraw.Draw(im)
    if kind=='PV':
        # Physical repeat 62.5 mm: 60 mm diced cell, 61 mm glass. Back-contact cell.
        d.rectangle((0,0,n,n),fill=(99,67,39))
        d.rectangle((3,3,252,252),fill=(111,123,140))
        pts=[(11,6),(244,6),(250,12),(250,244),(243,250),(11,250),(6,244),(6,12)]
        d.polygon(pts,fill=(32,55,91))
        for y in range(10,247,4):d.line((8,y,248,y),fill=(39,60,94))
        d.line((7,244,7,12,13,7,241,7),fill=(69,91,128),width=2)
    else:
        # 248 mm module: windowed FR4, four packaged dies, exposed radiator through windows.
        d.rectangle((0,0,255,255),fill=(208,219,219))
        d.rounded_rectangle((3,3,252,252),radius=5,fill=(38,75,66))
        for x in (16,142):
            for y in (16,142):d.rounded_rectangle((x,y,x+96,y+96),radius=2,fill=(217,226,225))
        for x,y in ((64,128),(192,128),(128,64),(128,192)):
            d.rectangle((x-16,y-16,x+16,y+16),fill=(156,96,61))
            d.rectangle((x-12,y-12,x+12,y+12),fill=(50,54,57))
        d.line((124,8,124,248),fill=(157,113,63),width=2)
    data=io.BytesIO();im.save(data,format='PNG');return data.getvalue()

class Web:
    def __init__(self,root,light):
        self.root=root;self.light=light;self.meshes={};self.mats={};self.textures={};self.stats={}
        self.h=json.loads((OUT/'assembly.json').read_text())
        self.file=(WORK/'web.bin').open('wb')
        self.doc={'asset':{'version':'2.0','generator':'Collector v2 / build123d -> meshoptimizer','extras':{'STEP_SHA256':self.h['step_sha256'],'assemblyIndex':'assembly.json','nativeUnits':'mm'}},
            'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],
            'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'images':[],'textures':[],'scenes':[],'scene':0}
    def append(self,key,obj):
        a=self.doc[key];a.append(obj);return len(a)-1
    def view(self,blob,target=None,stride=None):
        f=self.file;pad(f);v={'buffer':0,'byteOffset':f.tell(),'byteLength':len(blob)}
        if target:v['target']=target
        if stride:v['byteStride']=stride
        f.write(blob);return self.append('bufferViews',v)
    def access(self,a,typ,ctype,normalized=False,vertex=True,bounds=False):
        a=np.ascontiguousarray(a); comps=1 if a.ndim==1 else a.shape[1]
        width=a.dtype.itemsize*comps;stride=(width+3)//4*4 if vertex else width
        raw=a.view(np.uint8).reshape(len(a),width)
        if stride!=width:raw=np.pad(raw,((0,0),(0,stride-width)))
        idx=self.view(raw.tobytes(),34962 if vertex else 34963,stride if vertex else None)
        d={'bufferView':idx,'componentType':ctype,'count':len(a),'type':typ}
        if normalized:d['normalized']=True
        if bounds:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        return self.append('accessors',d)
    def material(self,style,tex=None):
        key=(style,tex)
        if key in self.mats:return self.mats[key]
        name,rgb,metal,rough=STYLE[style]
        p={'baseColorFactor':[*rgb,1],'metallicFactor':metal,'roughnessFactor':rough}
        if tex:
            if tex not in self.textures:
                v=self.view(texture(tex))
                img=self.append('images',dict(bufferView=v,mimeType='image/png',name=tex+' pitch atlas'))
                self.textures[tex]=self.append('textures',dict(source=img))
            p['baseColorFactor']=[1,1,1,1];p['baseColorTexture']={'index':self.textures[tex]}
        idx=self.append('materials',{'name':name+(' | '+tex if tex else ''),'pbrMetallicRoughness':p})
        self.mats[key]=idx;return idx
    def mesh(self,p):
        key=p if isinstance(p,str) else p.name
        if key in self.meshes:return self.meshes[key]
        uv=None
        if isinstance(p,str):
            w,h,z,nx,ny,style,tex=(5000,1250,.171,80,20,'glass','PV') if key=='PV' else (992,992,11.7,4,4,'FR4','Card')
            if key=='Tile back':w,h,z,style,tex=998,998,-1.525,'radiator',None
            v=np.array([[-w/2,-h/2,z],[w/2,-h/2,z],[w/2,h/2,z],[-w/2,h/2,z]])
            f=np.array([[0,1,2],[0,2,3]]);uv=np.array([[0,0],[nx,0],[nx,ny],[0,ny]],dtype='<f4')
            if key=='Tile back':f=f[:,::-1];uv=None
        else:
            BRepTools.Clean_s(p.solid.wrapped)
            fastener = 'fastener' in key.lower() or 'socket screw' in key.lower()
            coarse=self.light or fastener
            for deviation,angle in [(2.5 if coarse else .55,1.4 if coarse else .78),(.12,.35),(.02,.15)]:
                try:
                    vv,ff=p.solid.tessellate(deviation,angle)
                    break
                except AttributeError:
                    BRepTools.Clean_s(p.solid.wrapped)
            else:raise RuntimeError('Unable to tessellate '+p.name)
            v=np.array([tuple(a) for a in vv]);f=np.array(ff)
            style=p.style;tex=None
        # Store positions in true local metres, then quantize each axis independently.
        # Per-mesh decode scale preserves 25-micron films and the 52 m installation in one asset.
        v=v*.001;low=v.min(0);high=v.max(0);centre=(low+high)/2
        scale=(high-low)/2;scale[scale<1e-12]=1.
        q=np.rint((v-centre)/scale*32767).astype('<i2')
        tri=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        good=np.linalg.norm(tri,axis=1)>1e-19
        f=f[good];tri=tri[good]
        n=np.zeros_like(v);tri/=np.linalg.norm(tri,axis=1)[:,None]
        for col in range(3):np.add.at(n,f[:,col],tri)
        n*=scale;ln=np.linalg.norm(n,axis=1);n[ln==0]=[0,0,1];n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-30)
        attr={'POSITION':self.access(q,'VEC3',5122,True,bounds=True),'NORMAL':self.access(n.astype('<f4'),'VEC3',5126)}
        if uv is not None:attr['TEXCOORD_0']=self.access(uv,'VEC2',5126)
        index=f.astype('<u2' if len(v)<65536 else '<u4').flatten()
        idx=self.access(index,'SCALAR',5123 if index.itemsize==2 else 5125,vertex=False)
        mi=self.append('meshes',dict(name=key,primitives=[dict(attributes=attr,indices=idx,material=self.material(style,tex))]))
        decode=np.diag([*scale,1.]);decode[:3,3]=centre
        self.meshes[key]=(mi,decode,len(f));return self.meshes[key]
    @lru_cache(None)
    def mass(self,o):
        if isinstance(o,Part):return self.h['parts'][o.name]['unit_mass_kg']
        return sum(self.mass(i.obj) for i in o.children.values())
    def build(self,o,m,label,path,mode):
        p=isinstance(o,Part); d={'name':label,'extras':{'definition':o.name,'subsystem':o.sub,'material':'Mixed assembly','mass_kg':round(self.mass(o),10),'id':path}}
        if p:d['extras']['material']=STYLE[o.style][0]
        k=self.append('nodes',d);mat=m.copy();mat[:3,3]*=.001;tris=0
        if p:
            mesh,decode,tris=self.mesh(o);d['mesh']=mesh;mat=mat@decode
        else:
            kids=[];proxy=None;omitted=[]
            for i in o.children.values():
                skip=False
                if mode=='installed' and o.name=='Replaceable blanket cassette' and i.label.startswith('row-'):
                    skip=True;proxy='PV'
                if mode=='installed' and o.name=='Removable one-square-metre compute tile':
                    if i.label.startswith(('card-','rail','contact','edge','finish-front')):
                        skip=True;proxy='Card'
                    if self.light:skip=True;proxy='Card'
                if mode=='installed' and self.light and (i.label.startswith(('jumper','feed','via','return-','tap','contact','shear','take-up','clip','band','brace','bolt')) or 'socket screw' in i.obj.name.lower()):skip=True
                if mode=='installed' and self.light and o.name=='Replaceable blanket cassette' and i.label!='film':skip=True
                if skip:omitted.append(i.label);continue
                child,tr=self.build(i.obj,i.xf,i.obj.name+' / '+i.label,path+'/'+i.label,mode)
                kids.append(child);tris+=tr
            if proxy:
                mesh,decode,tr=self.mesh(proxy)
                kids.append(self.append('nodes',dict(name='Cover slips at cell pitch' if proxy=='PV' else 'Populated card faces',mesh=mesh,matrix=decode.T.flatten().tolist(),
                    extras={'representation':'Appearance baked at physical pitch','mass_kg':0,'subsystem':o.sub,'material':'PV glass' if proxy=='PV' else 'FR4 and ceramic'})));tris+=tr
            if proxy=='Card' and self.light:
                mesh,decode,tr=self.mesh('Tile back');kids.append(self.append('nodes',dict(name='White emitting face',mesh=mesh,matrix=decode.T.flatten().tolist(),extras={'mass_kg':0,'material':'White radiator paint','subsystem':o.sub})));tris+=tr
            if omitted:d['extras']['detailDefinition']=o.name
            if kids:d['children']=kids
        if not np.allclose(mat,np.eye(4),atol=1e-13):
            d['matrix']=mat.T.flatten().tolist()
        return k,tris
    def run(self):
        # Each detail scene is the same product definition as the installed item, at local origin.
        # Inspecting a single cassette avoids 160,000 subpixel cover slips in the wide shot.
        for title,o,mode in [('Installed collector',self.root,'installed'),('Cassette inspection',groups['Replaceable blanket cassette'],'detail'),
                ('Compute tile inspection',groups['Removable one-square-metre compute tile'],'detail'),('Hinge inspection',groups['Wing deployment clevis and cant journal'],'detail')]:
            node,tris=self.build(o,pose(rx=-90),o.name,'article' if mode=='installed' else title,mode)
            self.doc['scenes'].append(dict(name=title,nodes=[node]));self.stats[title]=tris
        pad(self.file);self.doc['buffers']=[{'byteLength':self.file.tell()}];self.file.close()
        (WORK/'web.json').write_text(json.dumps(self.doc,separators=(',',':')))
        path=OUT/('collector_v2_light.glb' if self.light else 'collector_v2.glb')
        subprocess.run(['node',str(BASE/'cad/pack.cjs'),str(WORK),str(path)],check=True)
        return dict(scenes=self.stats,bytes=path.stat().st_size,mesh_definitions=len(self.meshes),nodes=len(self.doc['nodes']),sha256=sha(path))
if __name__=='__main__':
    r=collector();reopen(r);stats={}
    for light in (False,True):
        stats['light' if light else 'full']=Web(r,light).run()
    write('web_metrics.json',stats)
