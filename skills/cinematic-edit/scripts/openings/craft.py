"""Blender 4.5: physically lit title and macro optical plates. Use fresh bpy only."""

import os
import sys
from pathlib import Path

import bpy as B
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
mode = args[0]
proof = "proof" in args
out = Path.cwd()
B.ops.wm.read_factory_settings(use_empty=True)
s = B.context.scene
s.render.engine = "CYCLES"
s.render.film_transparent = True
s.cycles.max_bounces = 6
s.cycles.transparent_max_bounces = 10
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.045 if proof else 0.014
s.cycles.adaptive_min_samples = 3 if proof else 8
s.cycles.samples = 10 if proof else 96
s.cycles.use_denoising = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA"
s.render.image_settings.color_depth = "16"
s.render.image_settings.compression = 15
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.render.resolution_percentage = 100
s.render.resolution_x, s.render.resolution_y = (900, 360) if proof else (2700, 1080)
s.world = B.data.worlds.new("Dark studio")
s.world.color = (0.042, 0.049, 0.066)
if os.getenv("CINE_HIP") == "1":
    opts = B.context.preferences.addons["cycles"].preferences
    opts.compute_device_type = "HIP"
    opts.refresh_devices()
    for d in opts.devices:
        d.use = d.type == "HIP"
    if any(d.use and d.type == "HIP" for d in opts.devices):
        s.cycles.device = "GPU"
B.ops.object.camera_add(location=(0, -0.38, 10))
cam = s.camera = B.context.object


def point(obj, at=(0, 0, 0)):
    obj.rotation_euler = (Vector(at) - obj.location).to_track_quat("-Z", "Y").to_euler()


point(cam)
cam.data.lens = 57
cam.data.clip_end = 200


def light(name, xyz, col, power, a, b, at=(0, 0, 0)):
    B.ops.object.light_add(type="AREA", location=xyz)
    l = B.context.object
    l.name = name
    l.data.shape = "RECTANGLE"
    l.data.energy = power
    l.data.color = col
    l.data.size = a
    l.data.size_y = b
    point(l, at)
    return l


def metallic(name, base, metal, rough, noise=0, glow=0):
    mat = B.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    p = nodes.get("Principled BSDF")
    for k, v in [
        ("Base Color", (*base, 1)),
        ("Roughness", rough),
        ("Metallic", metal),
        ("Emission Color", (*base, 1)),
        ("Emission Strength", glow),
    ]:
        p.inputs[k].default_value = v
    if noise:
        n = nodes.new("ShaderNodeTexNoise")
        n.location = (-600, -50)
        n.inputs["Scale"].default_value = noise
        n.inputs["Detail"].default_value = 5.0
        n.inputs["Roughness"].default_value = 0.68
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-360, -100)
        bump.inputs["Distance"].default_value = 0.0016
        bump.inputs["Strength"].default_value = 0.21
        tree.links.new(n.outputs[0], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], p.inputs["Normal"])
        mix = nodes.new("ShaderNodeValToRGB")
        mix.location = (-375, 280)
        mix.color_ramp.elements[0].position = 0.27
        mix.color_ramp.elements[0].color = tuple(v * 0.42 for v in base) + (1,)
        mix.color_ramp.elements[1].position = 0.71
        mix.color_ramp.elements[1].color = (*base, 1)
        tree.links.new(n.outputs[0], mix.inputs[0])
        tree.links.new(mix.outputs[0], p.inputs["Base Color"])
    return mat


def finish(key):
    B.ops.wm.save_as_mainfile(filepath=str(out / (key + ".blend")), relative_remap=True)
    s.render.filepath = str(out / (key + ".png"))
    B.ops.render.render(write_still=True)


def letter(c, x, y, height, font, m, depth, r):
    B.ops.object.text_add(location=(x, y, 0))
    o = B.context.object
    o.name = c
    o.data.body = c
    o.data.font = font
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.resolution_u = 20
    o.data.extrude = depth
    o.data.bevel_depth = r
    o.data.bevel_resolution = 5
    o.data.materials.append(m)
    B.context.view_layer.update()
    o.scale = (height / max(0.01, o.dimensions.x),) * 3
    o.rotation_euler = (0.035, 0.022 * x, 0)
    return o


def title(i):
    a, b, c = [
        ("恒星之火", "STZHONGS.TTF", (0.96, 0.58, 0.204)),
        ("深海浮生", "STSONG.TTF", (0.56, 0.91, 0.95)),
        ("风暴之眼", "STZHONGS.TTF", (0.79, 0.84, 0.96)),
    ][i]
    font = B.data.fonts.load(str(Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts")) / b))
    mat = metallic("Hammered foil", c, 0.75, 0.285, 112, 0.19)
    for j, g in enumerate(a):
        letter(g, (j - 1.5) * 1.32, 0, 1.105, font, mat, 0.053, 0.006)
    light("Edge", (-4, 1, 1), (0.55, 0.72, 1) if i else (1, 0.44, 0.19), 480, 2.4, 0.15)
    light("Top", (1, 3, 2), (1, 0.84, 0.61) if not i else (0.72, 0.89, 1), 550, 4, 0.34)
    light("Gradient", (-0.8, 1.36, 3), (1, 0.93, 0.87), 112, 6, 2.35)
    light("Rim", (4, -2, 0.9), (1, 0.67, 0.39), 260, 1, 0.55)
    light(
        "Pearl", (0.4, -2, 3), (0.75, 0.83, 1) if i else (1, 0.68, 0.33), 95, 3.8, 0.66
    )
    finish("type" + str(i))


if mode == "type":
    title(int(args[1]))
