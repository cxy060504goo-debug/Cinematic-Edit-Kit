"""Animate the original six gimbals or a field of 9,216 relief keys. Fresh bpy process."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from math import cos, sin
from subprocess import check_output

import bpy  # noqa: F401  # Registers mathutils inside the isolated interpreter.
import numpy as np
from mathutils import Matrix, Vector

from craft import B, cam, light, metallic, mode, s
from optic import lathe

solar = mode == "orrery"
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.fps = 24
s.frame_end = 157
s.render.film_transparent = False
s.world.color = (0.006, 0.009, 0.019)
cam.data.sensor_fit = "HORIZONTAL"
cam.data.clip_start = 0.025
cam.data.clip_end = 140
cam.data.lens = 30
cam.data.sensor_width = 36
light("Sun core", (0, 0, 1.3), (1, 0.47, 0.08), 283, 3, 3)
light("Edge", (-4, -2, 5), (0.35, 0.57, 1), 470, 2.6, 0.15)
light("Box", (3, 4, 5), (1, 0.87, 0.64), 380, 2, 0.76)
mats = [
    metallic("PVD graphite", (0.029, 0.038, 0.056), 0.86, 0.32, 275),
    metallic("Pale brass", (0.79, 0.41, 0.115), 0.9, 0.26, 490),
    metallic("Nickel", (0.245, 0.295, 0.37), 0.89, 0.29, 420),
    metallic("Index light", (1, 0.311, 0.041), 0.55, 0.24, 0, 1.25),
    metallic("Onyx", (0.007, 0.012, 0.017), 0.46, 0.41, 280),
    metallic("Ivory", (0.93, 0.81, 0.58), 0.42, 0.27, 0, 0.12),
]
mats[3].node_tree.nodes.get("Principled BSDF").inputs[
    "Emission Strength"
].default_value = 2


def ease(a, b, t):
    u = max(0, min(1, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def shot(t):
    if solar:
        h = ease(2.84, 5.94, t)
        d = 12.95 - 3.45 * ease(-0.84, 3.76, t) - 5.02 * h
        p = Vector(
            (
                (1.05 * sin(t * 1.18 - 0.67) + 0.4) * (1 - h),
                1.35 * cos(t * 1.04) * (1 - h),
                d,
            )
        )
        roll = 0.37 * cos(t * 1.12) * (1 - h)
        pivot = Vector((0, 0, 0))
        cam.data.shift_x = (-0.135 - 0.041 * ease(-0.2, 2.75, t)) * (
            1 - ease(2.92, 5.21, t)
        )
        cam.data.lens = 33.0 + 3.5 * sin(0.91 * t) * (1 - h)
    else:
        h = ease(2.32, 4.96, t)
        p = Vector(
            (
                (-2.48 + 1.52 * sin(t)) * (1 - h),
                (-5.58 + 1.5 * t) * (1 - h),
                3.61 + 2.39 * ease(-1, 3.2, t) - 0.53 * h,
            )
        )
        pivot = Vector((0, 0, 0.16 * (1 - h)))
        roll = (-0.47 + 0.22 * t) * (1 - h)
        cam.data.lens = 30.0
    forward = (pivot - p).normalized()
    right = forward.cross(Vector((0, 1, 0))).normalized()
    up = right.cross(forward)
    cam.matrix_world = Matrix(
        (right, up, -forward)
    ).transposed().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    cam.location = p
    for prop in ("location", "rotation_euler"):
        cam.keyframe_insert(prop)
    for prop in ("shift_x", "lens"):
        cam.data.keyframe_insert(prop)


def blank(name):
    obj = B.data.objects.new(name, None)
    s.collection.objects.link(obj)
    return obj


def export(objects):
    arrays = []
    for o, k in objects:
        m = o.data
        m.calc_loop_triangles()
        vs = np.empty(len(m.vertices) * 3, "f")
        m.vertices.foreach_get("co", vs)
        fi = np.empty(len(m.loop_triangles) * 3, "i")
        m.loop_triangles.foreach_get("vertices", fi)
        vn = np.empty(len(m.loop_triangles) * 3, "f")
        m.loop_triangles.foreach_get("normal", vn)
        a = np.empty((len(fi), 7), "f")
        a[:, :3] = vs.reshape(-1, 3)[fi]
        a[:, 3:6] = np.repeat(vn.reshape(-1, 3), 3, axis=0)
        a[:, 6] = k
        arrays.append(a)
    return np.vstack(arrays)


data = {}
groups = []
if solar:
    for j, (z, r) in enumerate(
        zip(
            [7.10, 4.75, 2.10, 0.60, -0.62, -1.80], [2.65, 2.02, 2.38, 2.42, 2.77, 3.28]
        )
    ):
        group = blank(f"Gimbal {j + 1:02}")
        group.location.z = z
        groups.append(group)
        pieces = []

        def part(
            key,
            dr,
            w,
            y,
            d,
            mat,
            n=1,
            gap=0,
            phase=0,
            b=0.22,
            *,
            r=r,
            group=group,
            pieces=pieces,
        ):
            obj = lathe(key, r + dr, w, y, d, mats[mat], n, gap, phase, b)
            obj.parent = group
            pieces.append((obj, mat))

        part("Core", 0, 0.115, 0, 0.135, 0, b=0.16)
        part("Inlay", -0.104, 0.018, 0, 0.143, 1)
        part("Inner edge", -0.131, 0.009, 0.055, 0.035, 3, 9, 0.18)
        part("Notches", -0.017, 0.048, 0.138, 0.005, 1, 192, 0.806, 0)
        part("Scale", -0.021, 0.066, 0.144, 0.005, 5, 24, 0.94)
        part("Rim", 0.109, 0.016, 0, 0.151, 1)
        part("Enamel stripe", 0.091, 0.004, 0.134, 0.005, 3, 8, 0.13)
        part("Timing bezel", 0.165, 0.04, 0, 0.084, 2, 48, 0.108)
        part("Edge band", 0.208, 0.014, 0, 0.085, 1, 12, 0.036)
        part("Internal baffle", -0.16, 0.015, -0.085, 0.041, 0)
        part("Inner scale", -0.193, 0.027, -0.087, 0.021, 1, 144, 0.59)
        part("Crown", 0.284, 0.054, -0.045, 0.144, 0, 18, 0.139, 0.21 * j)
        part("Brass insert", 0.286, 0.038, 0.102, 0.009, 1, 18, 0.27, 0.21 * j)
        part("Hairline", 0.37, 0.008, -0.052, 0.055, 3, 12, 0.31, 0.3 * j)
        for k in range(3):
            part("Mill marks", -0.082 + 0.006 * k, 0.0014, 0.136, 0.002, 2)
        if j in [0, 2, 4]:
            part("Travelling track", 0.449, 0.052, 0, 0.032, 2, 8, 0.34, 0.11 * j)
            part("Marker", 0.458, 0.034, 0.039, 0.009, 1, 8, 0.39, 0.11 * j)
        data[f"mesh{j}"] = export(pieces)
    # A native preview globe. The compositor uses the uncropped SDO sequence and corona.
    B.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1.27)
    ball = B.context.object
    ball.name = "SDO • reference diameter"
    ball.data.materials.append(metallic("Core", (1, 0.245, 0.026), 0.1, 0.57, 0, 2.0))
else:
    # Recover the previous relief's bars. Map them onto an oblique opening over El Paso.
    raw = check_output(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-loglevel",
            "error",
            "-ss",
            "19",
            "-i",
            "jump.mp4",
            "-frames:v",
            "1",
            "-vf",
            "scale=128:72",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    heights = np.frombuffer(raw, "u1").reshape(72, 128).astype("f") / 255.0
    rng = np.random.default_rng(24)
    v = []
    f = []
    face = []
    attrs = []
    for j in range(72):
        for i in range(128):
            x, y = (i - 63.5) * 0.052, (35.5 - j) * 0.052
            z = (
                0.035
                + 0.46 * float(heights[j, i]) ** 2
                + 0.185 * rng.random()
                + 0.146 * (0.5 + 0.5 * sin(8 * x - 5 * y))
            )
            if (i + 3 * j) % 27 == 0:
                z += 0.15
            base = len(v)
            for dz, ds in [(-0.45, 0.02475), (z - 0.004, 0.02475), (z, 0.0219)]:
                for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                    v.append((x + a * ds, y + b * ds, dz))
                    attrs.append((x, y, z))
            for b in [0, 4]:
                for k in range(4):
                    m = (k + 1) % 4
                    f.append(
                        (base + b + k, base + b + m, base + b + 4 + m, base + b + 4 + k)
                    )
                    face.append(0 if b == 0 else 2)
            f.append((base + 8, base + 9, base + 10, base + 11))
            face.append(3 if (i + 3 * j) % 27 == 0 else 0)
    geo = B.data.meshes.new("Relief")
    geo.from_pydata(v, [], f)
    geo.update()
    obj = B.data.objects.new("El Paso / 9216 keys", geo)
    s.collection.objects.link(obj)
    for mat in mats:
        geo.materials.append(mat)
    geo.polygons.foreach_set("material_index", np.array(face, dtype="i"))
    obj.shape_key_add(name="Relief")
    flat = obj.shape_key_add(name="Flight")
    co = np.array(v, "f")
    co[:, 2] = 0
    flat.data.foreach_set("co", co.ravel())
    flat.value = 0.0
    flat.keyframe_insert("value", frame=54)
    flat.value = 1.0
    flat.keyframe_insert("value", frame=120)
    geo.calc_loop_triangles()
    ix = np.empty(len(geo.loop_triangles) * 3, "i")
    geo.loop_triangles.foreach_get("vertices", ix)
    data["mesh0"] = np.column_stack((np.asarray(v)[ix], np.asarray(attrs)[ix])).astype(
        "f"
    )
    groups = [obj]
tracks = []
for n in range(157):
    s.frame_set(n + 1)
    t = n / 24
    shot(t)
    if solar:
        for j, g in enumerate(groups):
            swing = [0.155, 0.238, 0.317, 0.57, 0.85, 1.12][j] * (
                1.0 - 0.46 * ease(3.61, 5.85, t)
            )
            a = t * 0.91 + j * 0.97
            g.rotation_euler = (
                swing * sin(a),
                swing * cos(a),
                (-1) ** j * (0.43 * t + j + 0.55 * ease(2.61, 5.2, t)),
            )
            g.keyframe_insert("rotation_euler")
    B.context.view_layer.update()
    vp = (
        cam.calc_matrix_camera(B.context.evaluated_depsgraph_get(), x=1920, y=1080)
        @ cam.matrix_world.inverted()
    )
    tracks.append(
        (
            np.array(vp),
            np.array(cam.location),
            np.asarray([np.array(g.matrix_world) for g in groups]),
        )
    )
for i, k in enumerate(["vp", "eye", "pose"]):
    data[k] = np.array([r[i] for r in tracks], dtype="f")
np.savez(mode + ".npz", **data)
s.frame_set(42)
B.ops.wm.save_as_mainfile(filepath=str(Path.cwd() / (mode + ".blend")))
