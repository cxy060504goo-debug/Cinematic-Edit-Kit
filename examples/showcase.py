"""Decode and inspect the four openings, then build motion previews for GitHub."""

import os
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ff = os.environ.get("FFMPEG", "ffmpeg")
root = Path(__file__).resolve().parent if len(sys.argv) == 1 else Path(sys.argv[1])
sheet = Image.new("RGB", (1200, 4 * 225))
animation = []
for j, name in enumerate(("tribute", "helios", "abyss", "cyclone")):

    def decode(*args, name=name):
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

    fps = 24 if j else 25
    total = 192 if j else 334
    w, h = (384, 216) if j else (672, 378)
    audio = np.frombuffer(
        decode("-vn", "-ar", "16000", "-ac", "1", "-f", "s16le"), dtype="<i2"
    )
    assert abs(len(audio) / 16000 - total / fps) < 0.06 and np.max(audio) > 1000
    raw = decode(
        "-an",
        "-vsync",
        "0",
        "-vf",
        f"scale={w}:{h}:flags=lanczos",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
    )
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    assert len(frames) == total, (name, len(frames))

    def get(i, frames=frames):
        return Image.fromarray(frames[i])

    motion = np.abs(np.diff(frames[:, ::4, ::4, :].astype("f"), axis=0)).mean(
        axis=(1, 2, 3)
    )
    print(
        name,
        len(frames),
        "peak movement",
        int(np.argmax(motion)),
        round(float(max(motion)), 2),
        "last second",
        round(float(motion[-fps:].mean()), 2),
        flush=True,
    )
    assert motion[-fps:].mean() > 0.44 and motion.max() < 95
    pick = [119, 238, 309] if not j else ([54, 105, 163] if j == 3 else [55, 91, 166])
    for k, i in enumerate(pick):
        sheet.paste(
            get(i).resize((400, 225), Image.Resampling.LANCZOS), (400 * k, j * 225)
        )
    if j == 0:
        timeline = [get(round(i * 2.5)) for i in range(134)]
        timeline[0].save(
            root / "tribute.webp",
            save_all=True,
            append_images=timeline[1:],
            duration=100,
            loop=0,
            quality=73,
            method=3,
        )
        del timeline
    else:
        for k, i in enumerate(range(0, total, 2)):
            if j == 1:
                animation.append(Image.new("RGB", (1168, 216), "#0d1117"))
            animation[k].paste(get(i), ((j - 1) * 392, 0))
    del get, frames, raw
animation[0].save(
    root / "field.webp",
    save_all=True,
    append_images=animation[1:],
    duration=83,
    loop=0,
    quality=76,
    method=3,
)
sheet.save(root / "openings.jpg", quality=94, subsampling=0)
