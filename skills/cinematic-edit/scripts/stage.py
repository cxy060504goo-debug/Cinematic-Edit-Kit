"""Run only in a fresh Blender background process, or standalone bpy."""
import bpy
import sys, json, math
from mathutils import Vector, Matrix
from pathlib import Path

job,mode=sys.argv[sys.argv.index("--")+1:]
root=Path(job).parent
data=json.loads(Path(job).read_text(encoding="utf8"))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.samples=data.get("samples",12)
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
scene.render.fps=data["fps"]
w,h=data["size"]
scene.render.resolution_x=w
scene.render.resolution_y=h
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.filepath=str(root/"frames"/"######")
scene.render.film_transparent=False
scene.view_settings.view_transform="Standard"
scene.world=bpy.data.worlds.new("Midnight")
scene.world.color=(.015,.022,.044)
shots=data["shots"]
scene.frame_end=shots[-1]["last"]
motion=data.get("motion",.5)
font=bpy.data.fonts.load(data["font"]) if data.get("font") else None

def rgb(hexcode):
    if len(hexcode)!=6: raise ValueError("Expected RRGGBB")
    return tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))

def material(name,color,glow=0,metal=.3):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    if glow:
        shader=nodes.new("ShaderNodeEmission")
        shader.inputs["Color"].default_value=(*color,1)
        shader.inputs["Strength"].default_value=glow
        m.node_tree.links.new(shader.outputs[0],nodes.get("Material Output").inputs[0])
    else:
        bs=nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value=(*color,1)
        bs.inputs["Metallic"].default_value=metal
        bs.inputs["Roughness"].default_value=.27
    return m

def assign(name,mat):
    obj=bpy.context.object
    obj.name=name
    obj.data.materials.append(mat)
    return obj

def plate(pos,width,height,mat):
    bpy.ops.mesh.primitive_plane_add(size=1,location=pos)
    o=assign("Plate",mat)
    o.scale=(width,height,1)
    return o

def text(label,pos,width,mat,cap=1.33):
    bpy.ops.object.text_add(location=pos)
    o=assign(label,mat)
    if font: o.data.font=font
    o.data.body=label
    o.data.align_x='CENTER'
    o.data.align_y='CENTER'
    o.data.extrude=.012
    o.data.bevel_depth=.004
    bpy.context.view_layer.update()
    o.scale=(min(width/max(.01,o.dimensions.x),cap/max(.01,o.dimensions.y)),)*3
    return o

def light(pos,target,color,power):
    bpy.ops.object.light_add(type="AREA",location=pos)
    o=bpy.context.object
    o.data.shape="DISK"
    o.data.size=3
    o.data.energy=power
    o.data.color=color
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()

def screen(s,x,accent):
    m=material("Footage",(1,1,1),1)
    nodes=m.node_tree.nodes
    tex=nodes.new("ShaderNodeTexImage")
    tex.image=bpy.data.images.load(s["texture"],check_existing=False)
    a,b=tex.image.size
    if not a or not b: raise ValueError(s["texture"])
    if not s.get("still"):
        tex.image.source="SEQUENCE"
        u=tex.image_user
        u.frame_start=s["first"]
        u.frame_duration=s["last"]-s["first"]+1
        u.use_auto_refresh=True
        u.use_cyclic=False
    m.node_tree.links.new(tex.outputs[0],nodes.get("Emission").inputs[0])
    height=min(2.15,3.85*b/a)
    width=height*a/b
    plate((x,0,.01),width,height,m)
    plate((x,0,-.025),width+.032,height+.032,accent)
    if s.get("title"): text(s["title"],(x,-height/2-.19,.04),width*.72,ivory,.205)
    return max(height+(.54 if s.get("title") else 0),width*h/w)

ivory=material("Porcelain",(.95,.91,.81),1.05)
black=material("Slate",(.009,.015,.026))
spacing=5.6
for i,s in enumerate(shots):
    x=i*spacing
    color=rgb(s.get("accent","ed9e51"))
    hot=material("Accent",color,1.5)
    scene.timeline_markers.new(f"{i+1} {s['style']}",frame=s["first"])
    plate((x,0,-1.42),spacing,14,black)
    for j in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.31+j*.21,minor_radius=.004 if j else .011,
            major_segments=112,minor_segments=6,location=(x,-.12,-1.06-j*.13),
            rotation=(.5+j*.16,.2,.28+j*.08))
        assign("Orbit",hot)
    light((x-2,2,3),(x,0,0),(.83,.91,1),210)
    light((x+2,-1,1),(x,0,0),color,155)
    if s["style"]=="screen":
        span=screen(s,x,hot)
    elif s["style"]=="object":
        bpy.ops.mesh.primitive_torus_add(major_radius=.78,minor_radius=.257,
            major_segments=96,minor_segments=40,location=(x,.13,0))
        o=assign("Study | replace with hero mesh",material("Anodized",color,metal=.76))
        bpy.ops.object.shade_smooth()
        for f,angle in ((s["first"],-.62),(s["last"],.76)):
            o.rotation_euler=(.74,angle,angle*.5)
            o.keyframe_insert("rotation_euler",frame=f)
        if s.get("title"): text(s["title"],(x,-1.12,.1),1.62,ivory,.24)
        span=max(2.65,2.7*h/w)
    else:
        o=text(s["title"],(x,0,.02),3.72,ivory)
        for f,z,angle in ((s["first"],-.88,-.23),(s["first"]+round(.42*(s["last"]-s["first"])),.02,0)):
            o.location.z=z
            o.rotation_euler.y=angle
            o.keyframe_insert("location",frame=f)
            o.keyframe_insert("rotation_euler",frame=f)
        span=max(2.3,4.05*h/w)
    s["distance"]=span/s.get("fill",.8)*48/36*w/h

bpy.ops.object.camera_add()
camera=scene.camera=bpy.context.object
camera.data.lens=48
camera.data.sensor_fit="HORIZONTAL"
camera.data.sensor_width=36

def pose(i,f):
    s=shots[i]
    p=min(1,max(0,(f-s["first"])/max(1,s["last"]-s["first"])))
    sign=1 if i%2==0 else -1
    x=i*spacing
    d=s["distance"]*(1+.105*motion*sign*math.cos(math.pi*p))
    return Vector((x+motion*sign*(2*p-1)*d*.24,.105*d*motion*math.sin(p*6.283),d)),Vector((x,0,0)),sign*.06*motion*math.sin(p*6.283)

i=0
for f in range(1,scene.frame_end+1):
    if f>shots[i]["last"]: i+=1
    pos,target,roll=pose(i,f)
    for j in (i,i+1):
        if not 0<j<len(shots): continue
        s=shots[j]
        n=s["blend"]
        if not n: continue
        u=(f-s["first"]+n//2+.5)/n
        if not 0<u<1: continue
        u=u*u*(3-2*u)
        a,b,c=pose(j-1,f)
        d,e,g=pose(j,f)
        pos=a.lerp(d,u)
        target=b.lerp(e,u)
        arc=math.sin(math.pi*u)
        pos.z+=1.6*arc
        pos.y+=.65*arc
        roll=c*(1-u)+g*u+arc*.155*(-1)**j
    camera.location=pos
    z=(pos-target).normalized()
    right=Vector((0,1,0)).cross(z).normalized()
    camera.rotation_euler=Matrix((right,z.cross(right),z)).transposed().to_euler()
    camera.rotation_euler.rotate_axis("Z",roll)
    camera.keyframe_insert("location",frame=f)
    camera.keyframe_insert("rotation_euler",frame=f)

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"edit.blend"),relative_remap=True)
if mode=="proof":
    frames={1,scene.frame_end}
    for shot in shots:
        frames.update([shot["first"],(shot["first"]+shot["last"])//2,shot["last"]])
    for f in sorted(frames):
        scene.frame_set(f)
        scene.render.filepath=str(root/"frames"/f"{f:06d}.png")
        bpy.ops.render.render(write_still=True)
elif mode!="build":
    bpy.ops.render.render(animation=True)
