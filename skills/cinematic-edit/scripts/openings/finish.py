"""Composite animated field footage with Cycles passes. Run from the job folder."""

import argparse
import os
import subprocess as sp
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
ff = os.environ.get("FFMPEG", "ffmpeg")
chapters = [
    ("helios", "solar.mp4", 0.90, 1, "optic", "S O L A R   F I R E"),
    ("abyss", "sea.mp4", 11.20, 1, "lace", "L I F E   I N   T H E   A B Y S S"),
    ("cyclone", "iss.mp4", 47.2, 2.5, "vortex", "E Y E   O F   T H E   S T O R M"),
]
parser = argparse.ArgumentParser()
parser.add_argument("index", type=int, choices=range(3))
parser.add_argument("--proof", action="store_true")
parser.add_argument("--audio", type=Path)
parser.add_argument("--force", action="store_true")
parser.add_argument(
    "--pelagic",
    action="store_true",
    help="Use revised deep-sea camera and illumination",
)
args = parser.parse_args()
idx = args.index
name, src, start, rate, key, line = chapters[idx]
if args.pelagic:
    if idx != 1:
        parser.error("--pelagic requires index 1")
    name = "pelagic"
size = (800, 450) if args.proof else (1920, 1080)
rawsize = (1920, 1080) if idx == 0 else (1280, 720)
ctx = gl.create_standalone_context(require=330)
ctx.enable(gl.PROGRAM_POINT_SIZE)


def mip(tx):
    tx.repeat_x = tx.repeat_y = False
    tx.build_mipmaps()
    tx.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
    return tx


def rgba(pic):
    return mip(ctx.texture(pic.size, 4, pic.convert("RGBA").tobytes()))


def label():
    f = ImageFont.truetype(
        str(Path(os.getenv("CINE_FONTS", "C:/Windows/Fonts")) / "arial.ttf"), 72
    )
    pic = Image.new("RGBA", (1800, 128), (255, 255, 255, 0))
    draw = ImageDraw.Draw(pic)
    spacing = 15 if idx == 0 else 6
    x = (1800 - sum(f.getlength(g) + spacing for g in line) + spacing) * 0.5
    for g in line:
        draw.text((x, 63), g, font=f, anchor="lm", fill="white")
        x += f.getlength(g) + spacing
    for a, b in [(56, 190), (1610, 1744)]:
        draw.line((a, 63, b, 63), fill=(255, 255, 255, 190), width=2)
    return rgba(pic)


def heading():
    pic = Image.open(f"type{idx}.png")
    a, b, c, d = pic.getbbox()
    return rgba(pic.crop((a - 200, b - 126, c + 200, d + 126)))


def target(depth=False):
    tex = ctx.texture(size, 4)
    tex.repeat_x = tex.repeat_y = False
    return ctx.framebuffer([tex], ctx.depth_renderbuffer(size) if depth else None), tex


screen, output = target()
live = mip(ctx.texture(rawsize, 3))
plate = rgba(Image.open(key + ".png"))
art = heading()
sub = label()
shader = (here / "grade.frag").read_text(encoding="utf-8-sig")
if args.pelagic:
    shader = shader.replace("#version 330", "#version 330\n#define PELAGIC")
grade = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}""",
    fragment_shader=shader,
)
grade["chapter"].value = idx
quad = ctx.vertex_array(grade, [])
if idx == 2:
    terrain, land = target(True)
    # Reuse vertex elevations from the Cycles scene. Rotate the mesh through the camera.
    h = np.load("relief.npy")[::2, ::2]
    n = len(h)
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    verts = ctx.buffer(np.stack((u, v, h), axis=2).astype("f"))
    ids = np.arange(n * n, dtype="i").reshape(n, n)[:-1, :-1].ravel()
    elems = ctx.buffer(
        np.column_stack((ids, ids + 1, ids + n, ids + n, ids + 1, ids + n + 1)).astype(
            "i"
        )
    )
    clouds = ctx.program(
        vertex_shader="""#version 330
    in vec3 pos;
    uniform float t;
    out vec2 tex;
    out float shade;
    void main(){
        float start=smoothstep(-.12,1.96,t),shift=smoothstep(2.48,5.48,t);
        vec2 center=mix(vec2(.525,.65),vec2(.578-.0227*t,.479+.0128*t),smoothstep(2.2,4.15,t));
        float pitch=1.19-.355*start+.055*sin(2.*t)-.18*shift;
        float spin=-.55+.47*start+t*.104+.36*shift;
        float dim=2.60+1.64*(1.-start)-.39*shift;
        vec2 p=mat2(cos(spin),sin(spin),-sin(spin),cos(spin))*(pos.xy-.5)*dim;
        float h=pos.z*dim*.038;
        float y=p.y*cos(pitch)-h*sin(pitch);
        float z=-p.y*sin(pitch)-h*cos(pitch);
        float w=1.+z*.31;
        vec2 screen=(center-.5)*w+vec2(p.x/1.77777778,y);
        gl_Position=vec4(2.*screen,z*.26,w);
        tex=pos.xy;
        shade=1.-.34*max(0.,z);
    }""",
        fragment_shader="""#version 330
    in vec2 tex;
    in float shade;
    out vec4 color;
    uniform sampler2D rock;
    void main(){
        float edge=1.-smoothstep(.34,.497,length(tex-.5));
        vec3 c=texture(rock,tex).rgb;
        vec2 delta=tex-.5;
        float a=atan(delta.y,delta.x);
        float d=length(delta);
        float radius=d+.008*sin(2.*a+d*18.);
        float lines=0.;
        for(int i=0;i<5;i++){
            float dist=radius-(.084+.048*float(i))-.017*cos(a*3.+float(i));
            float vis=pow(.5+.5*sin(a*3.+float(i)*1.82),2.);
            lines+=exp(-abs(dist)*1060.)*vis;
        }
        c=c*vec3(.846,.89,.938)+vec3(.74,.476,.202)*lines;
        c+=vec3(.048,.05,.063);
        color=vec4(mix(vec3(.05,.09,.15),c*shade,edge),1.);
    }""",
    )
    grid = ctx.vertex_array(clouds, [(verts, "3f", "pos")], elems)
particles = ctx.program(
    vertex_shader="""#version 330
in vec4 seed;
uniform float t;
uniform int chapter;
uniform float resolution;
out float power;
out float fuzzy;
void main(){
    float travel=smoothstep(2.92,5.42,t);
    vec3 a=vec3(seed.xy*2.-1.,seed.z);
    float speed=chapter==1?.043:.024;
    float z=fract(a.z-.024*t-.16*travel)*1.91+.14;
    float focus=abs(z-.86);
    vec2 p=vec2(a.x*1.72-speed*t+.02*cos(t+seed.w*39.),a.y*1.55+speed*t);
    gl_Position=vec4(p/z,0.,1.);
    float radius=(1.5+2.*seed.w+14.*focus*focus)/z;
    gl_PointSize=min(106.,radius)*resolution;
    fuzzy=focus;
    power=(.26+.68*seed.w*seed.w)*(.51+.36*cos(seed.w*218.+t*.87))*
        smoothstep(.17,.49,z)*(1.-smoothstep(1.71,2.05,z))*
        (1.-smoothstep(3.3,chapter==1?7.97:5.14,t))/(1.+focus*4.);
}""",
    fragment_shader="""#version 330
in float power;
in float fuzzy;
out vec4 frag;
uniform int chapter;
void main(){
    float d=length(gl_PointCoord-.5)*2.;
    float brightness=exp(-d*d*6.)+.13*exp(-pow(abs(d-.7)*9.,2.));
    vec3 tint=chapter==0?vec3(1.,.57,.28):vec3(.53,.84,1.);
    frag=vec4(tint*brightness*power,1.);
}""",
)
particles["chapter"].value = idx
particles["resolution"].value = size[0] / 1920
dust = ctx.vertex_array(
    particles,
    [
        (
            ctx.buffer(
                np.random.default_rng(45)
                .random((1400 if idx == 1 else 730, 4))
                .astype("f")
            ),
            "4f",
            "seed",
        )
    ],
)
# Integrate the moving CG layers over half a frame. Source video keeps its native exposure.
accum = ctx.framebuffer([ctx.texture(size, 4, dtype="f2")])
resolve = ctx.framebuffer([ctx.texture(size, 4)])
blit = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}""",
    fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D frame;
uniform float weight;
out vec4 color;
void main(){color=texture(frame,uv)*weight;}""",
)
copy = ctx.vertex_array(blit, [])


def expose(i):
    samples = 1 if args.proof or i >= 140 else 6 if 71 <= i <= 121 else 4
    if samples == 1:
        evaluate(i / 24)
        return screen.read(components=3, alignment=1)
    accum.clear(0.0, 0.0, 0.0, 0.0)
    for offset in range(samples):
        evaluate((i + ((offset + 0.5) / samples - 0.5) * 0.5) / 24)
        accum.use()
        output.use(0)
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        blit["weight"].value = 1.0 / samples
        copy.render(vertices=3)
        ctx.disable(gl.BLEND)
    resolve.use()
    accum.color_attachments[0].use(0)
    blit["weight"].value = 1.0
    copy.render(vertices=3)
    return resolve.read(components=3, alignment=1)


def evaluate(t):
    if idx == 2:
        terrain.use()
        terrain.clear(0.05, 0.09, 0.15, 1.0)
        if t < 5.8:
            ctx.enable(gl.DEPTH_TEST)
            clouds["t"].value = t
            plate.use(0)
            grid.render()
            ctx.disable(gl.DEPTH_TEST)
    screen.use()
    grade["t"].value = t
    for i, (k, tex) in enumerate(
        [
            ("live", live),
            ("hero", land if idx == 2 else plate),
            ("heading", art),
            ("caption", sub),
        ]
    ):
        tex.use(i)
        grade[k].value = i
    quad.render(vertices=3)
    if idx != 2:
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        particles["t"].value = t
        dust.render(gl.POINTS)
        ctx.disable(gl.BLEND)


def main():
    bg = Path(name + ".mp4")
    if bg.exists() and not args.force and not args.proof:
        parser.error(
            "Refusing to replace existing film. Use --force or another job folder."
        )
    vf = f"setpts=(PTS-STARTPTS)/{rate},fps=24"
    if idx == 2:
        vf += ",hflip,vflip"
    reader = [
        ff,
        "-nostdin",
        "-loglevel",
        "error",
        "-ss",
        str(start),
        "-i",
        src,
        "-an",
        "-vf",
        vf,
        "-frames:v",
        "192",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    writer = [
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
    if args.audio:
        writer += [
            "-i",
            str(args.audio),
            "-map",
            "0:v",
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
        writer += ["-an"]
    writer += [
        "-c:v",
        "libx264",
        "-threads",
        "8",
        "-preset",
        "slow",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-t",
        "8",
        str(bg),
    ]
    encoder = None
    try:
        if not args.proof:
            encoder = sp.Popen(writer, stdin=sp.PIPE)
        with sp.Popen(reader, stdout=sp.PIPE) as decoder:
            count = rawsize[0] * rawsize[1] * 3
            for i in range(192):
                frame = decoder.stdout.read(count)
                if len(frame) != count:
                    raise RuntimeError(f"{src}: incomplete frame {i}")
                if args.proof and i not in (
                    0,
                    16,
                    40,
                    62,
                    80,
                    89,
                    98,
                    108,
                    121,
                    137,
                    158,
                    191,
                ):
                    continue
                live.write(frame)
                live.build_mipmaps()
                result = expose(i)
                if encoder:
                    encoder.stdin.write(result)
                else:
                    Image.frombytes("RGB", size, result).save(
                        f"{name}-{i}.jpg", quality=96
                    )
                if i % 24 == 0 or args.proof:
                    print(name, i, flush=True)
        if decoder.returncode:
            raise RuntimeError("Decoder failed")
    finally:
        if encoder:
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("Encoder failed")


if __name__ == "__main__":
    main()
