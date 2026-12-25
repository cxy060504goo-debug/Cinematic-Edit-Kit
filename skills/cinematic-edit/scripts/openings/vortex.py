"""Dorian visualisation, using luminance as a design input only."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image

from craft import B, cam, finish, light, metallic, point, proof, s

s.render.resolution_x = s.render.resolution_y = 920 if proof else 2880
cam.data.type = "ORTHO"
cam.data.ortho_scale = 8.0
cam.location = (0, 0, 10)
point(cam)
s.world.color = (0.049, 0.077, 0.153)
N = 600 if proof else 1216
# Real satellite structure on the outer rain bands. Sculpt the blown-out center separately.
u, v = np.meshgrid(np.linspace(-1, 1, N, dtype="f"), np.linspace(1, -1, N, dtype="f"))
r = np.hypot(u, v)
a = np.arctan2(v, u)
img = Image.open("dorian.jpg").convert("L")
cx, cy = int(img.width * 0.501), int(img.height * 0.508)
w = int(img.width * 0.382)
sat = (
    np.asarray(img.crop((cx - w, cy - w, cx + w, cy + w)).resize((N, N)), dtype="f")
    / 255
)
rng = np.random.default_rng(618)


def noise(x, y, f):
    table = rng.normal(size=(512, 512)).astype("f")
    x = x * f + 2048
    y = y * f + 2048
    i = x.astype(int)
    j = y.astype(int)
    dx = x - i
    dy = y - j
    dx = dx * dx * (3.0 - 2.0 * dx)
    dy = dy * dy * (3.0 - 2.0 * dy)

    def val(xx, yy):
        return table[(i + xx) % 512, (j + yy) % 512]

    return (
        (val(0, 0) * (1 - dx) + val(1, 0) * dx) * (1 - dy)
        + (val(0, 1) * (1 - dx) + val(1, 1) * dx) * dy
    ).astype("f")


spiral = a - 2.94 * np.log(0.082 + r) + 0.125 * np.sin(6 * r)
x = r * np.cos(spiral)
y = r * np.sin(spiral)
x += 0.032 * noise(x, y, 10) + 0.006 * noise(x, y, 33)
y += 0.029 * noise(x, y, 10) + 0.006 * noise(x, y, 33)
turb = sum(noise(x, y, 6 * 2**i) * (0.58**i) for i in range(7))
high = sum(noise(u, v, 28 * 2**i) * (0.65**i) for i in range(5))
rib = np.sin(spiral * 5 + 1.16 * turb)
blend = np.clip((r - 0.23) * 3.0, 0, 1)
body = np.clip(
    0.61 * (sat**1.8 * blend + 1 - blend)
    + 0.41 * np.exp(-4.0 * r * r)
    + 0.09 * turb
    + 0.124 * rib
    + 0.065 * high,
    0,
    1.55,
)
eye = np.clip((r - 0.022 + 0.004 * high + 0.004 * turb) * 26, 0, 1)
eye = eye * eye * (3 - 2 * eye)
lift = 0.27 * np.exp(-(((r - 0.069) / 0.038) ** 2))
depth = eye * (body + lift)
z = 0.324 * depth + 0.027 * np.maximum(0, high) * depth
np.save("relief.npy", z)
coords = np.column_stack([u.ravel() * 4, -v.ravel() * 4, z.ravel()]).astype("f")
ids = np.arange(N * N, dtype="i").reshape(N, N)[:-1, :-1].ravel()
quads = np.column_stack((ids, ids + 1, ids + 1 + N, ids + N))
geo = B.data.meshes.new("Cloud mesh")
geo.vertices.add(len(coords))
geo.vertices.foreach_set("co", coords.ravel())
geo.loops.add(quads.size)
geo.loops.foreach_set("vertex_index", quads.ravel())
geo.polygons.add(len(ids))
geo.polygons.foreach_set("loop_start", np.arange(len(ids), dtype="i") * 4)
geo.polygons.foreach_set("use_smooth", np.ones(len(ids), dtype=bool))
geo.update()
attr = geo.attributes.new("Cloud", "FLOAT", "POINT")
attr.data.foreach_set("value", depth.astype("f").ravel())
o = B.data.objects.new("Dorian relief", geo)
s.collection.objects.link(o)
m = metallic("Water vapour", (0.76, 0.85, 0.93), 0.1, 0.82, 246)
geo.materials.append(m)
tree = m.node_tree
nodes = tree.nodes
read = nodes.new("ShaderNodeAttribute")
read.attribute_name = "Cloud"
read.location = (-920, 400)
ramp = nodes.new("ShaderNodeValToRGB")
ramp.location = (-600, 450)
a, b = ramp.color_ramp.elements
a.position = 0.025
a.color = (0.003, 0.008, 0.016, 1.0)
b.position = 0.93
b.color = (0.93, 0.93, 0.935, 1.0)
for pos, col in [
    (0.24, (0.022, 0.054, 0.09)),
    (0.53, (0.21, 0.33, 0.47)),
    (0.82, (0.645, 0.713, 0.79)),
]:
    ramp.color_ramp.elements.new(pos).color = (*col, 1.0)
p = nodes.get("Principled BSDF")
tree.links.new(read.outputs["Fac"], ramp.inputs[0])
tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
tree.links.new(ramp.outputs[0], p.inputs["Emission Color"])
p.inputs["Emission Strength"].default_value = 0.078
p.inputs["Subsurface Weight"].default_value = 0.21
p.inputs["Subsurface Scale"].default_value = 0.06
light("Dawn", (-3, 4, 2.45), (1, 0.734, 0.49), 650, 3.4, 1.6)
light("Sky", (2, -1, 5), (0.36, 0.59, 1.0), 265, 4, 5)
light("Polar glow", (4, 2, 1.65), (0.39, 0.68, 1), 300, 2, 1)
finish("vortex")
