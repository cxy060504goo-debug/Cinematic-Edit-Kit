"""Render editable bevelled lettering for two editorial packages."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from craft import B, cam, finish, letter, light, metallic, mode, point, proof, s

fonts = Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts"))
sport = mode == "sports"
font = B.data.fonts.load(str(fonts / ("msyhbd.ttc" if sport else "STZHONGS.TTF")))
s.render.resolution_x, s.render.resolution_y = (920, 340) if proof else (2736, 990)
cam.location = (0.0, -0.92 if sport else -0.24, 10.0)
point(cam)
cam.data.lens = 57
ice = metallic(
    "Enamel",
    (0.87, 0.91, 1.0) if sport else (0.98, 0.61, 0.24),
    0.44 if sport else 0.75,
    0.28,
    124,
    0.26,
)
red = metallic("Signal", (0.96, 0.065, 0.016), 0.44, 0.3, 145, 0.28)
for j, c in enumerate("凌空成阵" if sport else "太阳磁场"):
    o = letter(
        c,
        (j - 1.5) * (1.24 if sport else 1.36),
        0.02,
        1.16 if sport else 1.12,
        font,
        ice,
        0.116 if sport else 0.061,
        0.012 if sport else 0.007,
    )
    if sport:
        o.data.shear = 0.213
        o.rotation_euler = (0, 0, 0)
        b = o.copy()
        b.data = o.data.copy()
        s.collection.objects.link(b)
        b.data.materials[0] = red
        b.location.z -= 0.13
        b.location.x -= 0.032
        b.location.y -= 0.025
if sport:
    light("Box", (-2, 1, 3), (0.62, 0.72, 1), 257, 4.4, 2)
    light("Wire", (3, -2, 1), (1, 0.132, 0.044), 271, 4, 0.14)
    light("Key", (1, 2, 3), (1, 0.98, 0.87), 215, 5, 1)
    light("Rim", (-4, -2, 1), (0.93, 0.32, 0.17), 123, 2, 0.15)
else:
    light("Copper", (-4, 1, 1), (1, 0.33, 0.09), 434, 3.15, 0.24)
    light("Top", (1, 3, 2), (1, 0.8, 0.59), 486, 4, 0.34)
    light("Gradient", (-0.8, 1.36, 3), (1, 0.93, 0.87), 148, 6, 2.35)
    light("Rim", (4, -2, 0.9), (1, 0.67, 0.39), 285, 1, 0.55)
    light("Key", (0.4, -2, 3), (1, 0.73, 0.6), 123, 4, 0.6)
finish(mode)
