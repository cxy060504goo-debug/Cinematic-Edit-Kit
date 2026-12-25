"""Frame-accurate edits and distinct editorial styles. Input pictures are always decoded without sound."""

import argparse
import json
import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import moderngl as gl
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
story = json.loads((here / "story.json").read_text(encoding="utf-8-sig"))
p = argparse.ArgumentParser()
p.add_argument("name", choices=story)
p.add_argument("--audio", type=Path)
p.add_argument("--proof", action="store_true")
p.add_argument("--force", action="store_true")
a = p.parse_args()
name = a.name
info = story[name]
kind = list(story).index(name)
ff = os.getenv("FFMPEG", "ffmpeg")
fonts = Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts"))
W, H = 1920, 1080
N = round(24 * info["duration"])
assert sum(round(24 * x[2]) for x in info["shots"]) == N


def smooth(u):
    x = max(0.0, min(1.0, u))
    return x * x * (3 - 2 * x)


def active(rows, t):
    for i, (start, end, *row) in enumerate(rows):
        if start <= t < end:
            return i, smooth((t - start) / 0.255) * smooth((end - t) / 0.175), row
    return -1, 0.0, []


ctx = gl.create_standalone_context(require=330)
size = (800, 450) if a.proof else (W, H)
screen = ctx.simple_framebuffer(size, components=4)
screen.use()
program = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(2.*uv-1.,0.,1.);
}""",
    fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D src,slug,caption,footer;
uniform int style;
uniform float t,show,readable,endnote,fade,beat;
out vec4 outputcolor;
float sq(float a){return a*a;}
void main(){
 vec3 c=texture(src,uv).rgb;
 if(style==1 && t>=7.75){
   c=pow(c,vec3(1.091,1.026,1.03))*vec3(1.047,1.025,1.09);
   c+=.33*(c-texture(src,uv,1.44).rgb);
   c*=1.-.334*dot(uv-.5,uv-.5);
 }
 if(style==2){
   float ph=smoothstep(3.68,5.3,t);
   vec3 col=mix(vec3(dot(c,vec3(.24,.64,.12))),c,1.11);
   col=1.074*col-.032;
   col+=vec3(-.018,.023,.04)*(1.-c);
   col+=vec3(.028,.007,-.022)*c*c;
   c=mix(c,col,ph);
   c+=vec3(.27,.062,.012)*beat*exp(-sq((uv.x+.14*uv.y-.195)*16.));
   c+=vec3(.15,.123,.112)*beat;
 }
 float infoY=style==2?.786:.175;
 float infoX=style==1?.898:.094;
 float wash=exp(-sq((uv.x-infoX)*3.48)-sq((uv.y-infoY)*6.02));
 c*=1.-(style==2?.32:.66)*wash*show;
 c*=1.-.66*readable*smoothstep(.67,.962,uv.y);
 c*=1.-.73*endnote*smoothstep(.837,.997,uv.y);
 vec4 x=texture(slug,uv+vec2((style==1?-1.:1.)*.026*sq(1.-show),0.));
 vec4 y=texture(caption,uv-vec2(0.,.008*sq(1.-readable)));
 vec4 z=texture(footer,uv);
 c=mix(c,x.rgb,x.a*show);
 c=mix(c,y.rgb,y.a*readable);
 c=mix(c,z.rgb,z.a*endnote);
 outputcolor=vec4(c*fade,1.);
}""",
)
draw = ctx.vertex_array(program, [])
program["style"].value = kind
for i, k in enumerate(["src", "slug", "caption", "footer"]):
    program[k].value = i
src = ctx.texture((W, H), 3)
src.repeat_x = src.repeat_y = False


@lru_cache(None)
def font(file, n):
    return ImageFont.truetype(str(fonts / file), n)


def white(d, xy, txt, face, s, anchor="lm", color="#ffffff", stroke=0):
    d.text(
        xy,
        txt,
        font=font(face, s),
        fill=color,
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill=(8, 11, 16, 174),
    )


@lru_cache(None)
def panel(category, number):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    if number >= 0:
        if category == "footer":
            white(
                d,
                (960, 1023),
                "The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement.",
                "arial.ttf",
                24,
                "mm",
                "#eeeeef",
                1,
            )
        elif category == "copy":
            white(
                d,
                (960, 972),
                info["copy"][number][2],
                "msyhbd.ttc",
                44,
                "mm",
                "#fafafa",
                2,
            )
        else:
            _, _, cn, en = info["titles"][number]
            if kind == 0:
                d.rectangle((105, 126, 193, 131), fill="#f4b85f")
                white(d, (104, 181), cn, "msyhbd.ttc", 42, stroke=1)
                white(
                    d, (106, 238), en, "bahnschrift.ttf", 26, color="#ffdda3", stroke=1
                )
            elif kind == 1:
                white(d, (1809, 146), cn, "STZHONGS.TTF", 52, "rm", stroke=1)
                white(d, (1807, 201), en, "bahnschrift.ttf", 27, "rm", "#c3f5fc", 1)
                d.rectangle((1712, 239, 1805, 242), fill="#9de5ea")
            else:
                f = font("msyhbd.ttc", 46)
                w = max(
                    f.getlength(cn) + 95,
                    font("bahnschrift.ttf", 25).getlength(en) + 100,
                )

                def stripe(x, y, width, height, col):
                    d.polygon(
                        [
                            (x + 20, y),
                            (x + 20 + width, y),
                            (x + width, y + height),
                            (x, y + height),
                        ],
                        fill=col,
                    )

                stripe(86, 791, 18, 88, "#ff4114")
                stripe(112, 791, w, 88, (8, 14, 22, 234))
                stripe(101, 881, w - 50, 44, "#ae2110")
                white(d, (154, 832), cn, "msyhbd.ttc", 46)
                white(d, (133, 903), en, "bahnschrift.ttf", 25)
    tex = ctx.texture((W, H), 4, im.tobytes())
    tex.repeat_x = tex.repeat_y = False
    tex.build_mipmaps()
    return tex


def render(b, i):
    src.write(b)
    src.build_mipmaps()
    src.use(0)
    t = i / 24
    j, show, _ = active(info["titles"], t)
    k, reading, _ = active(info["copy"], t)
    panel("title", j).use(1)
    panel("copy", k).use(2)
    panel("footer", 0 if kind == 2 else -1).use(3)
    program["show"].value = show
    program["readable"].value = reading
    program["endnote"].value = smooth((t - 16.41) / 0.28) if kind == 2 else 0
    program["beat"].value = max(
        0, 1 - min(abs(t - c) for c in [6.5, 8.31, 10.5, 13.25, 16.5]) * 9.0
    )
    program["t"].value = t
    program["fade"].value = 1.0 - smooth((i - N + 8) / 7.0) * 0.91
    draw.render(vertices=3)
    return screen.read(components=3, alignment=1)


output = Path(name + ".mp4")
if not a.proof and not a.force and output.exists():
    p.error("Use a fresh folder or --force")
enc = None
if not a.proof:
    opts = [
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
    ]
    if a.audio:
        opts += [
            "-i",
            str(a.audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:a",
            "aac",
            "-strict",
            "-2",
            "-b:a",
            "224k",
        ]
    else:
        opts += ["-an"]
    opts += [
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "slow",
        "-threads",
        "9",
        "-pix_fmt",
        "yuv420p",
        "-t",
        str(info["duration"]),
        "-movflags",
        "+faststart",
        str(output),
    ]
    enc = sp.Popen(opts, stdin=sp.PIPE)
i = 0
try:
    for path, start, duration in info["shots"]:
        print(name, i, path, start, duration, flush=True)
        count = round(24 * duration)
        with sp.Popen(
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
                "fps=24,scale=1920:1080:flags=lanczos",
                "-frames:v",
                str(count),
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            stdout=sp.PIPE,
        ) as decoder:
            for _ in range(count):
                frame = decoder.stdout.read(W * H * 3)
                if len(frame) != W * H * 3:
                    raise RuntimeError((path, i))
                if enc:
                    enc.stdin.write(render(frame, i))
                elif i % 24 == 13 or i in (48, N - 12):
                    Image.frombytes("RGB", size, render(frame, i)).save(
                        name + str(i) + ".jpg", quality=96
                    )
                i += 1
        if decoder.returncode:
            raise RuntimeError("decode failed")
finally:
    if enc:
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("encode failed")
assert i == N
