"""Validate every stream and build previews that include the actual programme."""

import os
import subprocess as sp
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
ff = os.getenv("FFMPEG", "ffmpeg")
films = [
    ("tribute", 334, 25, [105, 240, 282, 320]),
    ("magnetism", 432, 24, [51, 114, 224, 372]),
    ("passage", 504, 24, [52, 128, 247, 441]),
    ("freefall", 480, 24, [56, 117, 225, 445]),
]


def decode(name, *args):
    return sp.check_output(
        [
            ff,
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(root / (name + ".mp4")),
            *args,
            "-",
        ]
    )


sheet = Image.new("RGB", (1458, 828), "#0d1117")
for row, (name, count, fps, times) in enumerate(films):
    sound = np.frombuffer(
        decode(name, "-vn", "-ar", "12000", "-ac", "1", "-f", "s16le"), "<i2"
    )
    frames = np.frombuffer(
        decode(
            name,
            "-an",
            "-vsync",
            "0",
            "-vf",
            "scale=576:324:flags=lanczos",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
        ),
        "u1",
    ).reshape(-1, 324, 576, 3)
    assert len(frames) == count and abs(len(sound) / 12000 - count / fps) < 0.06
    assert 500 < np.max(abs(sound.astype("i"))) <= 32768
    step = np.abs(np.diff(frames[:, ::5, ::5, :].astype("f"), axis=0)).mean(
        axis=(1, 2, 3)
    )
    assert min(step[j : j + fps].mean() for j in range(0, count - fps, fps)) > 0.24
    print(
        name,
        len(frames),
        round(len(sound) / 12000, 3),
        round(step.max(), 1),
        flush=True,
    )
    for i, index in enumerate(times):
        sheet.paste(
            Image.fromarray(frames[index]).resize((360, 202), Image.Resampling.LANCZOS),
            (366 * i, 208 * row),
        )
    if row:
        motion = [Image.fromarray(frames[i]) for i in range(0, count, 3)]
        motion[0].save(
            root / (name + ".webp"),
            save_all=True,
            append_images=motion[1:],
            duration=125,
            loop=0,
            quality=76,
            method=3,
        )
        del motion
    del frames
sheet.save(root / "programmes.jpg", quality=95, subsampling=0)
