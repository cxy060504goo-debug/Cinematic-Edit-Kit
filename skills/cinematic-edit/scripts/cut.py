"""Cinematic Edit. Standard library except optional rhythm analysis."""
import argparse, json, os, subprocess, shutil
from pathlib import Path

FF=os.getenv("FFMPEG","ffmpeg")
def ff(*args, capture=False,cwd=None):
    return subprocess.run([FF,"-nostdin","-v","error","-n",*map(str,args)],
                          stdout=subprocess.PIPE if capture else None,cwd=cwd,check=True).stdout

def source(base,value):
    path=(base/value).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    return str(path)

def plan(file):
    data=json.loads(file.read_text(encoding="utf-8-sig"))
    fps=data["fps"]
    w,h=data["size"]
    if not all(type(n)==int and n>0 for n in (fps,w,h)) or w%2 or h%2:
        raise ValueError("Use positive integer fps and positive even dimensions")
    if not isinstance(data.get("samples",12),int) or data.get("samples",12)<1:
        raise ValueError("Samples must be positive")
    if not data["shots"] or not 0<=data.get("motion",.5)<=1:
        raise ValueError("Need shots and motion in [0,1]")
    layout=data.get("layout","studio")
    spatial=layout in ("reactor","medusa","relief")
    if not spatial and layout not in ("studio","ocean","solar","atlas"):
        raise ValueError("Unknown layout")
    if layout!="studio":
        if len(data["shots"])!=1 or data["shots"][0]["style"]!="screen":
            raise ValueError("Editorial layouts require one screen shot")
        if spatial and data["shots"][0].get("still"):
            raise ValueError("Spatial layouts require moving footage")
        if not spatial and not data["shots"][0].get("title"):
            raise ValueError("Supply an editorial title")
        if not spatial and abs(w/h-{"atlas":.8,"ocean":16/9,"solar":1}[layout])>.01:
            raise ValueError("Use 4:5 atlas, 16:9 ocean or 1:1 solar")
    for key in ("music","font","label_font"):
        if data.get(key):
            data[key]=source(file.parent,data[key])
    elapsed=0
    end=0
    for i,s in enumerate(data["shots"]):
        if s["style"] not in ("screen","object","kinetic"):
            raise ValueError("Unknown shot style")
        if s["style"]=="screen":
            s["file"]=source(file.parent,s["file"])
        elif s["style"]=="kinetic" and not s.get("title","").strip():
            raise ValueError("Missing title")
        if any(ord(c)>127 for c in s.get("title","")) and not data.get("font"):
            raise ValueError("Supply a font covering your characters")
        if s.get("in",0)<0 or not 0.35<=s.get("fill",.8)<=.98:
            raise ValueError("Check source in-point and frame fill")
        elapsed+=s["duration"]
        start=end+1
        end=round(elapsed*fps)
        transition=round(fps*s.get("transition",data.get("transition",.5))) if i else 0
        if transition<0 or end<start or (i and transition>min(end-start+1,prev)):
            raise ValueError("Transition longer than a shot or empty shot")
        if i and transition//2+(last_transition+1)//2>prev:
            raise ValueError("Overlapping transitions")
        last_transition=transition
        prev=end-start+1
        s.update(first=start,last=end,blend=transition)
    if spatial and (end<12 or not 1.3<=w/h<=2.4):
        raise ValueError("Use landscape footage output and at least 12 frames")
    return data

def prepare(data,out):
    shots=data["shots"]
    for i,s in enumerate(shots):
        if s["style"]!="screen": continue
        if s.get("still"):
            s["texture"]=s["file"]
            continue
        folder=out/f"media-{i:03}"
        folder.mkdir()
        count=s["last"]-s["first"]+1
        ff("-ss",s.get("in",0),"-i",s["file"],"-an","-vf",
           f"fps={data['fps']},scale=trunc(ih*dar/2)*2:ih,setsar=1",
           "-frames:v",count,folder/"%06d.png")
        frames=list(folder.glob("*.png"))
        if len(frames)!=count:
            raise ValueError(f"Shot {i}: {len(frames)}/{count} frames. Choose an earlier in-point.")
        s["texture"]=str(folder/"000001.png")

def rhythm(file):
    import numpy as np
    pcm=ff("-i",file.resolve(),"-ac",1,"-ar",12000,"-f","s16le","-",capture=True)
    x=np.frombuffer(pcm,"<i2").astype(float)/32768
    if len(x)<24000 or np.max(np.abs(x))<1e-5:
        raise ValueError("Need at least two seconds of audible music")
    windows=np.lib.stride_tricks.sliding_window_view(x,1024)[::240]
    spec=np.concatenate([np.log1p(abs(np.fft.rfft(w*np.hanning(1024)))) for w in np.array_split(windows,max(1,len(windows)//512))])
    flux=np.maximum(0,np.diff(spec,axis=0)).mean(axis=1)
    hits=[i for i in range(5,len(flux)-5) if flux[i]>flux.mean()+flux.std() and flux[i]==max(flux[i-5:i+6])]
    changes=[]
    for i in range(100,len(spec)-100,10):
        score=np.linalg.norm(spec[i:i+100].mean(0)-spec[i-100:i].mean(0))
        changes.append((float(score),i))
    marks=[]
    for score,i in sorted(changes,reverse=True):
        if score>0 and all(abs(i-j)>=250 for j in marks): marks.append(i)
        if len(marks)>=max(1,len(spec)//650): break
    print(json.dumps(dict(seconds=len(x)/12000,onsets=[round(i*.02+.06,3) for i in hits],
                          possible_changes=[round(i*.02+.04,3) for i in sorted(marks)])))

def render(file,out,mode):
    data=plan(file)
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    if mode in ("preview","proof"):
        w,h=data["size"]
        scale=min(1,640/max(w,h))
        data["size"]=[max(2,round(k*scale/2)*2) for k in (w,h)]
        data["samples"]=2
    prepare(data,out)
    (out/"frames").mkdir()
    job=out/"timeline.json"
    job.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf8")
    script=Path(__file__).with_name("stage.py" if data.get("layout","studio")=="studio" else "editorial.py").resolve()
    if data.get("layout") in ("reactor","medusa","relief"): script=script.with_name("spatial.py")
    module=os.getenv("BPY_PYTHON")
    if not module and not os.getenv("BLENDER") and not shutil.which("blender") and os.name=="nt":
        local=Path(os.environ["LOCALAPPDATA"])/"CinematicEdit/runtime/python.exe"
        if local.is_file(): module=str(local)
    command=[module,str(script)] if module else [os.getenv("BLENDER","blender"),"-b","--factory-startup","--python-exit-code","1","-P",str(script)]
    subprocess.run(command+["--",str(job),mode],check=True)
    if mode in ("proof","build"): return
    mux(out)

def mux(out):
    out=out.resolve()
    data=json.loads((out/"timeline.json").read_text(encoding="utf8"))
    count=data["shots"][-1]["last"]
    if len(list((out/"frames").glob("*.png")))!=count:
        raise RuntimeError("Unexpected frame count")
    if any(not (out/f"frames/{i:06}.png").is_file() for i in range(1,count+1)):
        raise RuntimeError("Incomplete render")
    audio=["-i",data["music"],"-map","0:v","-map","1:a:0","-c:a","aac","-strict","-2","-b:a","192k"] if data.get("music") else ["-an"]
    dest=out/"edit.mp4"
    ff("-framerate",data["fps"],"-start_number",1,"-i","frames/%06d.png",*audio,
       "-t",count/data["fps"],"-c:v","libx264","-crf",17,"-pix_fmt","yuv420p","-movflags","+faststart","edit.mp4",cwd=out)
    ff("-xerror","-i",dest,"-f","null","-")
    print(dest)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["check","mux","rhythm","proof","preview","build","final"])
    p.add_argument("file",type=Path)
    p.add_argument("out",nargs="?",type=Path)
    a=p.parse_args()
    if a.mode=="check": print(json.dumps(plan(a.file),indent=2,ensure_ascii=False))
    elif a.mode=="rhythm": rhythm(a.file)
    elif a.mode=="mux": mux(a.file)
    elif a.out: render(a.file,a.out,a.mode)
    else: p.error("Provide a new output folder")

