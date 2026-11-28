"""Illustrative optical/thermal coupons, separate from the installed STEP."""
def samples(mesh_object, finish_color, film):
    import math
    import bpy
    from mathutils import Vector
    gold=finish_color('Quilted gold MLI',(.77,.42,.10),.83,.28)
    foil=film(finish_color('Aluminized polymer coupon',(.78,.82,.85),.94,.17),.015)
    white=finish_color('White rear radiator coating',(.83,.86,.84),.03,.77)
    black=finish_color('Black selective rear coating',(.021,.026,.032),.12,.62)
    copper=finish_color('Drawn copper',(.64,.24,.083),.88,.23)
    def sheet(x,mat,fold,level=0):
        verts=[];faces=[];steps=44
        for j in range(steps+1):
            v=j/steps
            for i in range(steps+1):
                u=i/steps
                waves=math.cos(10*u+2*math.sin(6*v))+.4*math.sin(21*v+u)+.26*math.sin(34*u-26*v)
                sag=fold*(waves+1.8*abs(u-.48))
                verts.append((x+(u-.5)*.79,(v-.5)*.94,sag+level))
                a=j*(steps+1)+i
                if i and j:faces.append((a-steps-2,a-steps-1,a,a-1))
        obj=mesh_object(mat.name,verts,faces,[mat])
        for f in obj.data.polygons:f.use_smooth=True
    sheet(-2,foil,.025)
    for i in range(4):sheet(-1+i*.017,gold,.038,i*.026)
    sheet(0,white,.013);sheet(1,black,.013)
    for i in range(3):
        curve=bpy.data.curves.new('Exposed lead','CURVE');curve.dimensions='3D';curve.bevel_depth=.023;curve.bevel_resolution=4
        spline=curve.splines.new('POLY');spline.points.add(80)
        for k,p in enumerate(spline.points):
            t=k/80; a=18*t+2.094*i
            p.co=(2+.31*math.sin(5*t-1)+.028*math.cos(a),t-.5,.12+.10*math.cos(t*5)+.028*math.sin(a),1)
        obj=bpy.data.objects.new('Copper harness sample',curve);bpy.context.scene.collection.objects.link(obj);curve.materials.append(copper)
    return Vector((0,0,.03)),Vector((0,-.82,1.3)),5.4
