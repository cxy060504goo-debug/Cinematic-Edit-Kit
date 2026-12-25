import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import os
from math import cos, pi, sin

import numpy as np

from craft import B, cam, finish, letter, light, metallic, mode, point, proof, s


def mesh(name, pts, faces, mat, smooth=False):
    geo = B.data.meshes.new(name)
    geo.from_pydata(pts, [], faces)
    geo.update()
    geo.materials.append(mat)
    if smooth:
        geo.polygons.foreach_set("use_smooth", np.ones(len(geo.polygons), dtype=bool))
    obj = B.data.objects.new(name, geo)
    s.collection.objects.link(obj)
    return obj


def lathe(name, r, w, z, h, m, count=1, gap=0, offset=0, b=0.2):
    points = []
    faces = []
    bevel = min(w, h) * b
    shape = [
        (r - w, z - h + bevel),
        (r - w + bevel, z - h),
        (r + w - bevel, z - h),
        (r + w, z - h + bevel),
        (r + w, z + h - bevel),
        (r + w - bevel, z + h),
        (r - w + bevel, z + h),
        (r - w, z + h - bevel),
    ]
    for i in range(count):
        n = max(2, int(720 / count))
        a = len(points)
        for k in range(n + 1):
            angle = 2 * pi * (i + gap * 0.5 + (1 - gap) * k / n) / count + offset
            for x, y in shape:
                points.append((x * cos(angle), x * sin(angle), y))
            if k:
                j = len(points) - 8
                for q in range(8):
                    p = (q + 1) % 8
                    faces.append((j + q - 8, j + q, j + p, j + p - 8))
        faces.append(tuple(range(a, a + 8)))
        faces.append(tuple(range(len(points) - 1, len(points) - 9, -1)))
    return mesh(name, points, faces, m)


if mode == "lens":
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 8.75
    cam.location = (0, 0, 10)
    point(cam)
    s.render.resolution_x = s.render.resolution_y = 900 if proof else 3200
    dark = metallic("Black oxide", (0.038, 0.046, 0.057), 0.77, 0.265, 340)
    ti = metallic("Turned titanium", (0.16, 0.168, 0.19), 0.9, 0.28, 265)
    gold = metallic("Anodised copper", (0.64, 0.26, 0.073), 0.92, 0.26, 195)
    etch = metallic("Engraving", (0.69, 0.68, 0.57), 0.46, 0.29, 0, 0.09)
    amber = metallic("Optic edge", (0.93, 0.24, 0.028), 0.3, 0.23, 0, 0.72)
    lathe("Optical barrel", 3.14, 1.105, -0.29, 0.24, dark, b=0.14)
    lathe("Aperture bevel", 2.125, 0.098, 0.015, 0.085, gold)
    for j in range(11):
        lathe(
            "Glare baffle",
            2.22 + j * 0.024,
            0.009,
            0.067 + 0.011 * j,
            0.025,
            dark,
            b=0.65,
        )
    lathe("Retaining ring", 2.515, 0.051, 0.186, 0.042, ti)
    lathe("Fine edge", 2.46, 0.009, 0.201, 0.012, amber)
    lathe("Index collar", 2.812, 0.255, 0.148, 0.048, dark)
    lathe("Scale", 2.666, 0.066, 0.199, 0.002, etch, 240, 0.843)
    lathe("Scale major", 2.694, 0.091, 0.202, 0.003, etch, 48, 0.93)
    lathe("Turned rim", 3.09, 0.041, 0.182, 0.061, gold)
    lathe("Knurl base", 3.37, 0.218, 0.1, 0.09, dark)
    lathe("Knurl grip", 3.355, 0.206, 0.195, 0.067, ti, 375, 0.28, b=0.41)
    lathe("Support", 3.69, 0.096, 0.148, 0.124, dark)
    for j in range(6):
        lathe(
            "Turned detail",
            3.79 + j * 0.042,
            0.019,
            0.167 - 0.014 * j,
            0.042,
            ti if j == 1 else dark,
        )
    lathe("Case", 4.19, 0.165, 0.05, 0.09, dark)
    font = B.data.fonts.load(
        str(Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts")) / "consola.ttf")
    )
    for i in range(24):
        a = pi / 2 - i * 2 * pi / 24
        string = str(i * 15).zfill(3)
        o = letter(
            string, 2.922 * cos(a), 2.922 * sin(a), 0.254, font, etch, 0.001, 0.0004
        )
        o.location.z = 0.202
        o.rotation_euler = (0, 0, a - pi / 2)
    for i in range(12):
        a = 2 * pi * (i + 0.5) / 12
        x, y = 3.694 * cos(a), 3.694 * sin(a)
        for r, z, m, v in [
            (0.068, 0.277, dark, 48),
            (0.053, 0.28, ti, 48),
            (0.027, 0.284, dark, 6),
        ]:
            B.ops.mesh.primitive_cylinder_add(
                vertices=v, radius=r, depth=0.004, location=(x, y, z)
            )
            B.context.object.data.materials.append(m)
    light("Corona", (2.22, -1.1, 0.76), (1, 0.277, 0.069), 410, 0.27, 2.31, (-2, 1, 0))
    light("Slot", (-2, 2, 1.65), (1, 0.73, 0.48), 350, 4, 0.136, (1, -1, 0))
    light("Steel", (-4, -2, 2.22), (0.29, 0.48, 0.84), 240, 2, 1.5)
    light("Edge", (1, 4, 3), (0.83, 0.94, 1), 185, 1.7, 0.26)
    finish("optic")
