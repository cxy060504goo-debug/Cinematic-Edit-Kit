"""Render a shot from Blender geometry and animated camera matrices. No source audio."""

import argparse
import os
import subprocess as sp
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser()
parser.add_argument("scene", choices=["orrery", "riser"])
parser.add_argument("--proof", action="store_true")
args = parser.parse_args()
base = Path(__file__).resolve().parent
solar = args.scene == "orrery"
frames = 432 if solar else 120
size = (768, 432) if args.proof else (1920, 1080)
ff = os.getenv("FFMPEG", "ffmpeg")
fonts = Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts"))


def read(key):
    return (base / key).read_text(encoding="utf-8-sig")


def lines():
    im = Image.new("RGBA", (2048, 192))
    draw = ImageDraw.Draw(im)
    text = (
        "S O L A R    M A G N E T I S M"
        if solar
        else "F R E E F A L L      /      E L   P A S O"
    )
    f = ImageFont.truetype(
        str(fonts / ("arial.ttf" if solar else "bahnschrift.ttf")), 84 if solar else 75
    )
    draw.text(
        (1024, 94), text, font=f, fill="#ffdfab" if solar else "white", anchor="mm"
    )
    if not solar:
        for x in (152, 178, 1840, 1866):
            draw.polygon(
                [(x, 50), (x + 22, 50), (x - 2, 142), (x - 24, 142)], fill="#ff3816"
            )
    return im


ctx = gl.create_standalone_context(require=330)


def tex(t):
    t.repeat_x = t.repeat_y = False
    t.build_mipmaps()
    t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
    return t


def plate(im):
    return tex(ctx.texture(im.size, 4, im.convert("RGBA").tobytes()))


im = Image.open("magnetic.png" if solar else "sports.png")
a, b, c, d = im.getbbox()
w = c - a
h = d - b
card = plate(
    im.crop(
        (
            a - round(w * 0.115),
            b - round(w * 0.191 - h * 0.5),
            c + round(w * 0.115),
            d + round(w * 0.191 - h * 0.5),
        )
    )
)
small = plate(lines())
rig = np.load(args.scene + ".npz")
dynamics = {k: rig[k] for k in ["vp", "pose", "eye"]}
key = "brass" if solar else "riser"
p = ctx.program(vertex_shader=read(key + ".vert"), fragment_shader=read(key + ".frag"))
assemblies = []
for i in range(6 if solar else 1):
    array = rig[f"mesh{i}"]
    fields = (
        ("3f 3f 1f", "position", "normal", "material")
        if solar
        else ("3f 3f", "position", "cell")
    )
    assemblies.append(ctx.vertex_array(p, [(ctx.buffer(array), *fields)]))
fullscreen = """#version 330
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
final = ctx.program(vertex_shader=fullscreen, fragment_shader=read("editor.frag"))
quad = ctx.vertex_array(final, [])
final["kind"].value = 0 if solar else 1
res = tuple(int(x * (1 if args.proof else 1.25)) for x in size)
geometry = tex(ctx.texture(res, 4))
world = ctx.framebuffer([geometry], ctx.depth_renderbuffer(res))
output = ctx.framebuffer([ctx.texture(size, 4)])


class Clip:
    def __init__(self, path, start, size, total):
        self.tex = tex(ctx.texture(size, 3))
        self.count = size[0] * size[1] * 3
        vf = f"fps=24,scale={size[0]}:{size[1]}:flags=lanczos"
        self.pipe = sp.Popen(
            [
                ff,
                "-nostdin",
                "-v",
                "error",
                "-ss",
                str(start),
                "-i",
                path,
                "-an",
                "-vf",
                vf,
                "-frames:v",
                str(total),
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            stdout=sp.PIPE,
        )

    def read(self, update):
        buf = self.pipe.stdout.read(self.count)
        if len(buf) != self.count:
            raise RuntimeError("Short clip")
        if update:
            self.tex.write(buf)
            self.tex.build_mipmaps()

    def close(self):
        self.pipe.stdout.close()
        if self.pipe.wait():
            raise RuntimeError("Decode failed")


back = (
    Clip("disk.webm", 1, (720, 720), frames)
    if solar
    else Clip("jump.mp4", 19.25, (1920, 1080), frames)
)
field = Clip("nasa.m4v", 12.8, (1280, 720), frames) if solar else None


def render(frame):
    t = frame / 24.0
    n = min(155, int(frame))

    def at(k):
        x = dynamics[k]
        return x[n] + (x[n + 1] - x[n]) * min(1.0, frame - n)

    vp = at("vp")
    xy = vp[:2, 3] / vp[3, 3]
    final["pivot"].value = (0.5 + 0.5 * xy[0], 0.5 - 0.5 * xy[1])
    final["radius"].value = float(0.5 * np.linalg.norm(vp[1, :3]) * 1.27 / vp[3, 3])
    world.use()
    world.clear(0.017, 0.024, 0.043, 0)
    if t < 6.36:
        ctx.enable(gl.DEPTH_TEST)
        p["vp"].write(vp.T.copy().tobytes())
        p["t"].value = t
        if solar:
            p["camera"].value = tuple(at("eye"))
        else:
            back.tex.use(0)
        for i, vao in enumerate(assemblies):
            if solar:
                p["pose"].write(at("pose")[i].T.copy().tobytes())
            vao.render()
        ctx.disable(gl.DEPTH_TEST)
    geometry.build_mipmaps()
    output.use()
    for i, (k, x) in enumerate(
        [
            ("rendered", geometry),
            ("live", back.tex),
            ("card", card),
            ("matte", small),
            ("model", field.tex if field else back.tex),
        ]
    ):
        x.use(i)
        final[k].value = i
    final["t"].value = t
    quad.render(vertices=3)
    return output.read(components=3, alignment=1)


out = None
if not args.proof:
    out = sp.Popen(
        [
            ff,
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            "24",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "12",
            "-threads",
            "8",
            "-pix_fmt",
            "yuv420p",
            args.scene + ".mp4",
        ],
        stdin=sp.PIPE,
    )
try:
    for i in range(frames):
        make = not args.proof or i in (
            0,
            15,
            33,
            53,
            74,
            86,
            99,
            111,
            119,
            128,
            137,
            155,
            180,
            206,
            227,
            288,
            354,
            428,
        )
        back.read(make)
        if field:
            field.read(make)
        if not make:
            continue
        if args.proof or i > 152:
            buf = render(i)
        else:
            samples = 4 if 68 < i < 122 else 2
            accumulator = np.zeros(size[0] * size[1] * 3, "uint16")
            for j in range(samples):
                accumulator += np.frombuffer(
                    render(max(0, i + (0.5 * (j + 0.5) / samples - 0.25))), np.uint8
                )
            buf = ((accumulator + samples // 2) // samples).astype("u1").tobytes()
        if out:
            out.stdin.write(buf)
        else:
            Image.frombytes("RGB", size, buf).save(f"{args.scene}{i}.jpg", quality=97)
        if i % 24 == 0 or args.proof:
            print(args.scene, i, flush=True)
finally:
    if out:
        out.stdin.close()
        if out.wait():
            raise RuntimeError("Encode failed")
back.close()
if field:
    field.close()
