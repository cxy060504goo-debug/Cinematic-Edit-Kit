"""Blender mesh, animation and camera authoring. Spatial presentation backend."""
import sys,json,math,random
from math import sin,cos,pi,sqrt
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from PIL import Image
rootfile,mode=sys.argv[sys.argv.index('--')+1:]
root=Path(rootfile).parent
data=json.loads(Path(rootfile).read_text(encoding="utf8"))
shot=data["shots"][0]
name=data["layout"]
N=shot["last"]
W,H=data["size"]
tau=2*pi
rng=random.Random(541)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.frame_end=N
scene.render.fps=data["fps"]
scene.render.resolution_x=W
scene.render.resolution_y=H
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Studio')
scene.world.color=(.024,.039,.068)
scene.render.engine="CYCLES"
scene.render.filepath=str(root/"native"/"######")
scene.view_settings.view_transform="Standard"
bpy.ops.object.camera_add()
camera=scene.camera=bpy.context.object
camera.data.sensor_fit='HORIZONTAL'
camera.data.clip_end=160
bpy.ops.object.light_add(type="AREA",location=(0,-4,6))
lamp=bpy.context.object
lamp.data.energy=920
lamp.data.size=5
lamp.rotation_euler=(Vector((0,0,0))-lamp.location).to_track_quat('-Z','Y').to_euler()
objs=[]
mats={}
def material(k,col):
    if k in mats:return mats[k]
    m=bpy.data.materials.new("Surface %02d"%k)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*col,1)
    bs.inputs["Metallic"].default_value=.76
    if k in (3,4,8,10):
        bs.inputs["Emission Color"].default_value=(*col,1)
        bs.inputs["Emission Strength"].default_value=2
    if k in (2,5,7):
        t=nodes.new("ShaderNodeTexImage")
        t.image=bpy.data.images.load(shot["texture"])
        t.image.source="SEQUENCE"
        t.image_user.frame_start=1
        t.image_user.frame_duration=N
        t.image_user.use_auto_refresh=True
        for slot in ("Base Color","Emission Color"):
            m.node_tree.links.new(t.outputs[0],bs.inputs[slot])
        bs.inputs["Emission Strength"].default_value=1.3
    mats[k]=m
    return m

def mesh(label,points,faces,k,col,uv=None,smooth=False):
    m=bpy.data.meshes.new(label)
    m.from_pydata(points,[],faces)
    m.update()
    if smooth: m.polygons.foreach_set("use_smooth",np.ones(len(m.polygons),dtype=bool))
    if uv is not None:
        tex=m.uv_layers.new()
        indices=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get("vertex_index",indices)
        tex.data.foreach_set("uv",np.asarray(uv,dtype='f')[indices].ravel())
    m.materials.append(material(k,col))
    obj=bpy.data.objects.new(label,m)
    scene.collection.objects.link(obj)
    objs.append((obj,k,col,uv))
    return obj

def animate(obj,fn,step=4):
    for f in sorted(set(range(1,N+1,step))|{N}):
        fn(obj,(f-1)/(N-1))
        for key in ("location","rotation_euler","scale"):obj.keyframe_insert(key,frame=f)

def grid(n,m,fn):
    pts=[];faces=[];uv=[]
    for j in range(m+1):
        for i in range(n+1):
            u,v=i/n,j/m
            p,st=fn(u,v)
            pts.append(p);uv.append(st)
            a=len(pts)-1
            if i*j:faces.append((a-n-2,a-n-1,a,a-1))
    return pts,faces,uv
def ring(label,r,thick,z,height,count,gap,k,col):
    pts=[];faces=[]
    b=min(thick,height)*.24
    cross=[(-thick,-height+b),(-thick+b,-height),(thick-b,-height),(thick,-height+b),(thick,height-b),(thick-b,height),(-thick+b,height),(-thick,height-b)]
    for piece in range(count):
        base=len(pts)
        steps=max(1,math.ceil(170/count))
        for l in range(steps+1):
            a=tau*(piece+gap/2+(1-gap)*l/steps)/count
            for x,y in cross:pts.append(((r+x)*cos(a),y,(r+x)*sin(a)))
            if l:
                j=len(pts)-8
                for t in range(8):
                    h=(t+1)%8
                    faces.append((j+t-8,j+h-8,j+h,j+t))
        faces.extend([tuple(range(base,base+8)),tuple(range(len(pts)-1,len(pts)-9,-1))])
    o=mesh(label,pts,faces,k,col)
    o.location.y=z
    return o

def dust(count,extent,k,col):
    pts=[];faces=[]
    for _ in range(count):
        x,y,z=[rng.uniform(-e,e) for e in extent]
        r=.002+.018*rng.random()**6
        a=len(pts)
        pts.extend([(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
        for p,q in [(0,2),(2,1),(1,3),(3,0)]:
            faces.extend([(a+p,a+q,a+4),(a+q,a+p,a+5)])
    o=mesh("Suspended grains",pts,faces,k,col)
    animate(o,lambda o,u:setattr(o,"rotation_euler",(u*.14,u*.31,u*.15)))

def solar():
    def sun(u,v):
        a=tau*u;b=pi*(v-.5)
        x,y,z=cos(b)*sin(a),cos(b)*cos(a),sin(b)
        return ((x*1.27,y*1.27,z*1.27),(.5+.413*x,.5+.413*z))
    p,f,uv=grid(140,90,sun)
    mesh("SDO / photosphere",p,f,2,(1,.27,.03),uv,True)
    for j,y in enumerate([-7.1,-4.75,-2.1,-.6,.62,1.8]):
        r=[2.65,2.02,2.38,2.42,2.77,3.28][j]
        sign=(-1)**j
        for q,(rad,wide,depth,num,gap,k,col) in enumerate([
            (0,.099,.17,18,.055,0,(.15,.18,.25)),
            (.15,.032,.13,1,0,1,(.92,.49,.19)),
            (-.122,.013,.11,6,.18,3,(1,.29,.025)),
            (-.19,.052,.034,120,.66,1,(.92,.49,.19)),
            (.27,.081,.093,36,.18,0,(.15,.18,.25)),
            (.359,.012,.09,12,.24,3,(1,.52,.08)),
            (.48,.061,.038,9,.35,1,(.92,.49,.19))]):
            o=ring("Gimbal %02d / %02d"%(j,q),r+rad,wide,y,depth,num,gap,k,col)
            def move(o,u):
                swing=.09 if j<3 else .65
                o.rotation_euler=(swing*sin(u*5+j),sign*(u*(1.26+q*.32)+j),swing*cos(u*5+j))
            animate(o,move)
    dust(2200,(10,10,7),4,(1,.45,.12))
    def path(u):
        d=12.95-8.68*math.sin(pi*u*.96)
        return ((1.23*sin(7*u)+4.2*u**2,-d,1.24*cos(u*8)),(.12*sin(u*9),0,.04),.39*cos(u*6.2),29+2*sin(u*pi))
    return path

def ocean():
    # Corrugated bell with spiral meridians, tissue ridges and trailing strands.
    def bell(u,v):
        a=tau*u
        b=v*1.74
        r=1.73*sin(b)*(1+.034*cos(a*20)*v**3+.062*cos(a*8)*v)
        return ((cos(a)*r,sin(a)*r,.21+1.21*cos(b)+.103*sin(a*12)*v**4),(u,v))
    p,f,uv=grid(240,80,bell)
    dome=mesh("Veined mantle",p,f,5,(.12,.7,1),uv,True)
    def pulse(o,u):
        beat=sin(4*tau*u)
        o.scale=(1+.079*beat,1+.079*beat,1-.084*beat)
        o.location.z=.15*sin(4*tau*u+.7)
        o.rotation_euler=(.12,-.23+.12*sin(u*5),u*.44)
    animate(dome,pulse)
    for group in range(3):
        pts=[];faces=[];coords=[]
        count=[36,11,8][group]
        for j in range(count):
            a=tau*j/count+group
            radius=rng.uniform(.32,1.43) if group==0 else rng.uniform(.25,.88)
            length=rng.uniform(2.8,6.2) if group==0 else rng.uniform(2.4,4.45)
            size=[.026,.109,.058][group]
            def strand(u,v):
                phi=a+v*(2.36+sin(a))
                R=radius*(1-.52*v)+.11*sin(v*16+a)
                x=R*cos(phi)+.18*sin(v*10+a)-v*v*1.33
                y=R*sin(phi)+.19*cos(v*11+a)
                z=.36-v*length
                w=size*(1-v**1.3)*(.85+.21*sin(v*33+a))
                return ((x+w*cos(u*tau),y+w*sin(u*tau),z),(u,v))
            p,f,uv=grid(6,76,strand)
            i=len(pts);pts+=p;coords+=uv;faces.extend(tuple(k+i for k in face) for face in f)
        o=mesh("Filaments "+str(group),pts,faces,6+group*2,[(.21,.82,1),(1,.27,.65),(.26,.42,1)][group],coords,True)
        animate(o,pulse)
    # The moving NOAA image drives the sculpted mantle and the distant observation plane.
    rect=[(-30,8,-18),(30,8,-18),(30,8,18),(-30,8,18)]
    mesh("Deep field",rect,[(0,1,2,3)],7,(.1,.3,.55),[(0,0),(1,0),(1,1),(0,1)])
    dust(3100,(12,9,8),4,(.23,.83,1))
    def path(u):
        a=-.95+u*1.76
        d=6.1+7.25*sin(pi*.91*u)
        return ((d*sin(a),-d*cos(a),3.1-5.5*u),(.75*cos(u*5),0,-.12-1.03*sin(pi*.91*u)),.24*sin(u*5-1),34+2*u)
    return path

def atlas():
    # Each column has a distinct top and wall. Texture samples use normalized screen coordinates.
    cols,rows=128,72
    points=[];faces=[];uv=[]
    for j in range(rows):
        for i in range(cols):
            b=len(points)
            for z in (0,1):
                for x,y in [(-.47,-.47),(.47,-.47),(.47,.47),(-.47,.47)]:
                    points.append(((i+x-63.5)*.118,(j+y-35.5)*.118,z))
                    uv.append(((i+x+.5)/cols,(j+y+.5)/rows))
            for face in [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                faces.append(tuple(b+v for v in face))
    o=mesh("Cloud relief",points,faces,7,(.35,.86,.92),uv)
    basis=o.shape_key_add(name="Reference")
    xyz=np.array(points,dtype="f")
    for i,frame in enumerate(sorted(set(range(1,N+1,8))|{N})):
        im=Image.open(root/"media-000"/f"{frame:06d}.png").convert("L").resize((cols,rows))
        lum=np.asarray(im,dtype="f")[::-1].ravel()/255
        keyblock=o.shape_key_add(name="Luma %03d"%frame)
        coords=xyz.copy()
        coords[:,2]*=np.repeat(.24+2.45*lum**1.6,8)
        keyblock.data.foreach_set("co",coords.ravel())
        for f,v in [(max(1,frame-8),0),(frame,1),(min(N,frame+8),0)]:
            if f==frame and v==0:continue
            keyblock.value=v
            keyblock.keyframe_insert("value",frame=f)
    for j in range(4):
        o=ring("Table perimeter",9.1+j*.32,.017,0,.014,36,.17,3,(.16,.69,.94))
        animate(o,lambda o,u:setattr(o,"rotation_euler",(pi/2,0,.28*u*(-1)**j)))
    for j in range(3):
        o=ring("Radial scale",8.76+j*.61,.11 if j==1 else .056,0,.042,180 if j==1 else 60,.74,1,(.22,.63,.78))
        animate(o,lambda o,u:setattr(o,"rotation_euler",(pi/2,0,.17*u*(-1)**j)))
    dust(940,(14,11,5),4,(.18,.72,1))
    def path(u):
        return ((-6.4+13.8*u,-6.1-4.5*sin(u*pi),3.55+10.75*sin(u*pi*.96)),(2.3-4.9*u,.15,.86),.09*sin(6*u),32+4*cos(u*tau))
    return path

path={"reactor":solar,"medusa":ocean,"relief":atlas}[name]()
for f in range(1,N+1):
    pos,target,roll,lens=path((f-1)/(N-1))
    camera.location=pos
    camera.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    camera.rotation_euler.rotate_axis('Z',roll)
    camera.data.lens=lens
    camera.data.keyframe_insert("lens",frame=f)
    camera.keyframe_insert("location",frame=f)
    camera.keyframe_insert("rotation_euler",frame=f)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"edit.blend"),relative_remap=True)
if mode!="build":
    backend=Path(__file__).with_name("gpu.py")
    exec(compile(backend.read_text(encoding="utf8"),str(backend),"exec"))


