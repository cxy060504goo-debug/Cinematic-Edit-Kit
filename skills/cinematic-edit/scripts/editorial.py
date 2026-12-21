"""Single-shot moving layouts. One unit per pixel at the design resolution."""
import bpy
import json, math, sys, random
from pathlib import Path

job,mode=sys.argv[sys.argv.index('--')+1:]
root=Path(job).parent
data=json.loads(Path(job).read_text(encoding="utf8"))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
s=data["shots"][0]
layout=data["layout"]
W,H={"ocean":(1280,720),"solar":(960,960),"atlas":(800,1000)}[layout]
N=scene.frame_end=s["last"]
scene.render.engine="CYCLES"
scene.cycles.samples=data.get("samples",4)
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.cycles.pixel_filter_type="BOX"
scene.render.resolution_x,scene.render.resolution_y=data["size"]
scene.render.resolution_percentage=100
scene.render.fps=data["fps"]
scene.render.filepath=str(root/"frames"/"######")
scene.render.image_settings.file_format="PNG"
scene.view_settings.view_transform="Standard"
scene.world=bpy.data.worlds.new("Void")
scene.world.color=(0,0,0)
bpy.ops.object.camera_add(location=(0,0,1200))
cam=scene.camera=bpy.context.object
cam.data.type="ORTHO"
cam.data.ortho_scale=max(W,H)
cam.data.clip_end=5000
font=bpy.data.fonts.load(data["font"]) if data.get("font") else None
small=bpy.data.fonts.load(data["label_font"]) if data.get("label_font") else None
def ink(name,h):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    e=tree.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    tree.links.new(e.outputs[0],tree.nodes.get("Material Output").inputs[0])
    return m
def key(o,attr,pairs):
    for u,v in pairs:
        setattr(o,attr,v)
        o.keyframe_insert(attr,frame=1+round(u*(N-1)))
    return o
def put(o,x,y,z,m):
    o.location=(x-W/2,H/2-y,z)
    o.data.materials.append(m)
    return o
def rect(x,y,w,h,m,z=4):
    bpy.ops.mesh.primitive_plane_add(size=1)
    o=put(bpy.context.object,x,y,z,m)
    o.scale=(w,h,1)
    return o
def label(txt,x,y,width,m,hero=False,align="LEFT",z=8):
    if not txt:return
    bpy.ops.object.text_add()
    o=put(bpy.context.object,x,y,z,m)
    o.name=o.data.body=txt
    face=font if hero else small
    if face:o.data.font=face
    o.data.align_x=align
    o.data.align_y="CENTER"
    o.data.space_character=1 if hero else 1.12
    bpy.context.view_layer.update()
    scale=width/max(.01,o.dimensions.x)
    o.scale=(scale,)*3
    return o
def enter(o,delay=.06,dy=40):
    x,y,z=o.location
    a,b,c=o.scale
    key(o,"location",[(delay,(x,y-dy,z)),(delay+.19,(x,y,z)),(1,(x,y+dy*.14,z))])
    key(o,"scale",[(delay,(a,.0001,c)),(delay+.18,(a,b,c))])
def footage(x,y,width,height,cover=True):
    m=ink("Motion picture","ffffff")
    nodes=m.node_tree.nodes
    t=nodes.new("ShaderNodeTexImage")
    t.image=bpy.data.images.load(s["texture"])
    a,b=t.image.size
    if not s.get("still"):
        t.image.source="SEQUENCE"
        t.image_user.frame_start=1
        t.image_user.frame_duration=N
        t.image_user.use_auto_refresh=True
    m.node_tree.links.new(t.outputs[0],nodes.get("Emission").inputs[0])
    scale=(max if cover else min)(width/a,height/b)
    return rect(x,y,scale*a,scale*b,m,0)
def arc(x,y,r,a,b,m,width=1):
    d=bpy.data.curves.new("Arc","CURVE")
    d.dimensions="3D"
    d.bevel_depth=width
    d.bevel_resolution=1
    spline=d.splines.new("POLY")
    spline.points.add(128)
    for i,p in enumerate(spline.points):
        v=a+(b-a)*i/128
        p.co=(math.cos(v)*r,math.sin(v)*r,0,1)
    o=bpy.data.objects.new("Arc",d)
    scene.collection.objects.link(o)
    return put(o,x,y,5,m)
milk=ink("Porcelain","f5f1df")
cyan=ink("Ice","98e5ed")
orange=ink("Vermilion","fe5727")
navy=ink("Ink","0d2330")
pi=math.pi
if layout=="ocean":
    image=footage(W/2,H/2,W,H)
    key(image,"scale",[(0,(W*1.14,H*1.14,1)),(1,(W*1.015,H*1.015,1))])
    rng=random.Random(23)
    for i in range(58):
        x,y=rng.uniform(0,W),rng.uniform(-120,H+120)
        dot=arc(x,y,rng.uniform(.6,1.45),0,2*pi,cyan,.54)
        key(dot,"location",[(0,(x-W/2,H/2-y,5)),(1,(x-W/2+20,H/2-y+rng.uniform(20,142),5))])
    label(data.get("eyebrow","PELAGIC    /    01"),68,68,203,cyan)
    line=rect(69,121,1.5,60,cyan)
    key(line,"scale",[(0,(1.5,0,1)),(.23,(1.5,58,1))])
    enter(label(s["title"],58,318,450,milk,True),.08,34)
    enter(label(data.get("subtitle",""),74,502,333,cyan),.19,14)
    label(data.get("footer",""),70,657,490,milk)
elif layout=="solar":
    image=footage(480,470,790,790,False)
    a,b,_=image.scale
    key(image,"scale",[(u,(a*v,b*v,1)) for u,v in [(0,1.95),(.24,.92),(.46,1.02),(.5,1.2),(.55,.95),(.88,.93),(1,1.38)]])
    for j in range(3):
        o=arc(480,470,380+j*16,-1.2+j*2,.38+j*2,milk if j else orange,1.5)
        key(o,"rotation_euler",[(0,(0,0,-.8)),(1,(0,0,2.7+j))])
    for j in range(60):
        v=j*pi/30
        o=rect(480+425*math.cos(v),470-425*math.sin(v),18 if j%5==0 else 6,2,orange if j%5==0 else milk)
        o.rotation_euler.z=v
    label(data.get("eyebrow",""),40,42,204,milk)
    label(data.get("subtitle",""),920,42,156,milk,False,"RIGHT")
    title=label(s["title"],480,464,839,milk,True,"CENTER")
    a=title.scale.x
    key(title,"scale",[(u,(a*k,a*v,a)) for u,k,v in [(0,.55,.001),(.12,.9,.22),(.25,1,1),(.45,1,1),(.5,.94,1.27),(.58,1,1),(.83,1,1),(.99,1,.001)]])
    label(data.get("footer",""),480,920,398,milk,False,"CENTER")
else:
    rect(400,500,810,1010,milk,-1)
    # Fixed matte protects the map's aspect ratio, including portrait exports.
    image=footage(400,552,800,450,False)
    for y in [72,846,939]:rect(400,y,708,2,navy)
    label(data.get("eyebrow",""),46,43,258,navy)
    label(data.get("edition",""),754,43,110,navy,False,"RIGHT")
    enter(label(s["title"],39,185,697,navy,True),.01,20)
    label(data.get("subtitle",""),49,286,365,navy)
    label(data.get("footer",""),49,892,432,navy)
    label(data.get("index",""),750,892,95,orange,False,"RIGHT")
    rect(400,806,704,2,navy)
    for j in range(17):rect(48+j*44,806,2,15 if j%4==0 else 7,navy)
    mark=rect(48,806,10,30,orange)
    key(mark,"location",[(0,(-352,-306,7)),(1,(352,-306,7))])
    action=mark.animation_data.action
    curves=action.layers[0].strips[0].channelbags[0].fcurves if hasattr(action,"layers") and action.layers else action.fcurves
    for fc in curves:
        for kp in fc.keyframe_points: kp.interpolation="LINEAR"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"edit.blend"),relative_remap=True)
if mode=="proof":
    for u in [0,.25,.5,.75,1]:
        f=round((N-1)*u)+1
        scene.frame_set(f)
        scene.render.filepath=str(root/"frames"/f"{f:06}.png")
        bpy.ops.render.render(write_still=True)
elif mode!="build":
    bpy.ops.render.render(animation=True)


