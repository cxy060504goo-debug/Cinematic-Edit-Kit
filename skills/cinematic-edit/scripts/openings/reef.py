"""Backlit cilia with individual highlights. Run in a fresh Blender process."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import random
from math import cos, pi, sin

import numpy as np

from craft import B, cam, finish, light, metallic, point, proof, s
from optic import mesh

rng = random.Random(1184)
r = rng.random
s.render.resolution_x = s.render.resolution_y = 900 if proof else 2800
cam.data.lens = 50
cam.location = (0, 0, 10)
point(cam)
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 9.78
cam.data.dof.aperture_fstop = 0.43
s.world.color = (0.006, 0.012, 0.045)
mats = [
    metallic("Glacial", (0.078, 0.48, 0.67), 0.68, 0.26, 0, 0.085),
    metallic("Chitin", (0.34, 0.6, 0.78), 0.83, 0.24, 0, 0.09),
    metallic("Copper", (0.95, 0.23, 0.045), 0.57, 0.25, 0, 0.49),
    metallic("Tip", (0.39, 0.88, 1.0), 0.4, 0.19, 0, 1.48),
    metallic("Pulse", (1.0, 0.425, 0.075), 0.5, 0.18, 0, 1.9),
]


def thread(name, mat, size):
    curve = B.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = size
    curve.bevel_resolution = 2
    curve.materials.append(mat)
    o = B.data.objects.new(name, curve)
    s.collection.objects.link(o)
    return curve


def spline(curve, coords, radii):
    l = curve.splines.new("POLY")
    l.points.add(len(coords) - 1)
    l.points.foreach_set(
        "co", np.column_stack([coords, np.ones(len(coords))]).astype("f").ravel()
    )
    l.points.foreach_set("radius", np.array(radii, dtype="f"))


strands = [thread("Silk", m, 0.0045) for m in mats]
beads = [([], []) for m in mats]


def orb(idx, p, sz):
    vs, fs = beads[idx]
    n = len(vs)
    for j in range(6):
        v = (j / 5.0 - 0.5) * pi
        for k in range(8):
            a = k * pi / 4
            vs.append(
                (
                    p[0] + sz * cos(v) * cos(a),
                    p[1] + sz * cos(v) * sin(a),
                    p[2] + sz * sin(v),
                )
            )
            if j:
                m = n + j * 8 + k
                h = n + j * 8 + (k + 1) % 8
                fs.append((m - 8, h - 8, h, m))


for j in range(9):
    phase = j * 2 * pi / 9
    u = np.linspace(-0.65, 4.3, 395)
    a = u + 0.16 * np.sin(u * 1.45 + phase)
    radius = (
        2.37
        + 0.49 * np.cos(u * 2.3 + phase)
        + 0.39 * np.sin(1.88 * u)
        + 0.32 * (u - 1.8) ** 2
    )
    depth = 1.06 * np.sin(u * 2.3 + phase) + 0.35 * np.sin(2 * u) + 0.2
    for k in range(19):
        offset = k / 19.0 - 0.5
        b = (
            offset * 0.41 * np.sin(4 * u + phase)
            + 0.027 * np.sin(11 * u + phase + k * 0.29)
            + 0.008 * np.sin(32 * u + phase + k * 0.34)
        )
        d = (
            depth
            + offset * 0.56 * np.cos(4 * u + phase)
            + 0.033 * np.cos(9 * u + 0.22 * k)
        )
        x = (radius + b) * np.sin(a) - 0.15
        y = (radius + b) * np.cos(a) + 0.18
        p = np.column_stack([x, y, d])
        luminous = k == 5 and j in [0, 3, 6, 7]
        col = 2 if luminous else rng.choice([0, 0, 0, 1])
        w = (0.18 + 1.13 * r() ** 2) if not luminous else 1.1
        spline(strands[col], p, w * (0.79 + 0.25 * np.sin(u * 13 + k * 0.44)))
        if k % 4 == 1 or luminous:
            for m in range(13, 380, rng.randint(3, 7)):
                rad = (0.003 + 0.012 * r() ** 4) * (1.5 + 0.6 * sin(u[m] * 7 + phase))
                orb((4 if luminous else 3) if r() < 0.25 else col, p[m], rad)
        if k in (0, 18):
            for m in range(39, 359, 4):
                v = np.linspace(0, 1, 21)
                w = 0.22 + 0.72 * r() ** 2
                b = (v * 0.8 + 0.07 * np.sin(v * 5)) * w
                branch = p[m] + np.column_stack(
                    [
                        b * np.sin(a[m] + 0.8 * v),
                        b * np.cos(a[m] + 0.8 * v),
                        v * 0.4 * np.sin(a[m] * 4 + v),
                    ]
                )
                spline(strands[col], branch, 0.37 * (1 - v * 0.94))
                if r() < 0.42:
                    orb(3, branch[-1], 0.005 + 0.006 * r())
for i, (v, f) in enumerate(beads):
    if v:
        mesh("Photophores", v, f, mats[i], True)
light("Ice", (-2, 3, 2.2), (0.24, 0.72, 1), 405, 2, 0.21, (1, 0, 0))
light("Violet", (3, -2, 3), (0.43, 0.57, 1), 278, 0.6, 2)
light("Honey", (1.1, 1.7, -2), (1, 0.34, 0.12), 438, 0.74, 2, (0, 1, 0))
light("Bioluminescence", (-1, -3, -0.8), (0.05, 0.62, 1), 430, 1.6, 0.55)
finish("lace")
