"""Rebuild one public example with explicit opt-in downloads or a local file."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from urllib.request import urlopen

here=Path(__file__).resolve().parent
cut=here.parent/"skills/cinematic-edit/scripts/cut.py"
sources=json.loads((here/"sources.json").read_text())
aliases={"reactor":"solar","medusa":"ocean","relief":"atlas"}
p=argparse.ArgumentParser()
p.add_argument("name",choices=[*sources,*aliases])
p.add_argument("folder",type=Path)
p.add_argument("--mode",choices=["preview","final","proof","build","check"],default="proof")
g=p.add_mutually_exclusive_group(required=True)
g.add_argument("--download",action="store_true")
g.add_argument("--source",type=Path)
p.add_argument("--audio",type=Path,help="Optional cleared audio file")
p.add_argument("--font",type=Path)
p.add_argument("--label-font",type=Path)
a=p.parse_args()
info=sources[aliases.get(a.name,a.name)]
job=json.loads((here/(a.name+".json")).read_text(encoding="utf8"))
folder=a.folder.resolve()
folder.mkdir(parents=True,exist_ok=False)
if a.download:
    with urlopen(info["url"],timeout=120) as response:
        raw=response.read(32*1024*1024)
else:
    raw=a.source.read_bytes()
if hashlib.sha256(raw).hexdigest().upper()!=info["sha256"]:
    raise SystemExit("Source changed or incomplete. Review the original page and checksum before proceeding.")
(folder/job["shots"][0]["file"]).write_bytes(raw)
for key in ["font","label_font"]:
    if a.name in aliases: break
    face=getattr(a,key)
    if not face:
        face=Path("C:/Windows/Fonts")/({"solar":"arialbd.ttf","atlas":"ARIALNB.TTF","ocean":"timesi.ttf"}[a.name] if key=="font" else "consolab.ttf")
    if face.is_file(): job[key]=str(face.resolve())
    elif getattr(a,key): raise FileNotFoundError(face)
    else: print("Using built-in Blender font for",key)
if a.audio:
    job["music"]=str(a.audio.resolve(strict=True))
else:
    job.pop("music",None)
path=folder/"plan.json"
path.write_text(json.dumps(job,indent=2),encoding="utf8")
args=[sys.executable,cut,a.mode,path]
if a.mode!="check": args.append(folder/"render")
subprocess.run(args,check=True)
