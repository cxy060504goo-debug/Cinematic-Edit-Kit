"""Local-only inventory and contact sheets. Needs FFmpeg, no ffprobe."""
from pathlib import Path
import argparse,subprocess,os,json,re
from concurrent.futures import ThreadPoolExecutor

def run(*args):
    return subprocess.run([os.getenv("FFMPEG","ffmpeg"),"-nostdin","-hide_banner","-n",*map(str,args)],
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def inspect(pair):
    i,path=pair
    header=run("-i",path).stderr.decode("utf8","replace")
    duration=re.search(r"Duration: (\d+):(\d+):([0-9.]+)",header)
    sec=sum(float(x)*k for x,k in zip(duration.groups(),(3600,60,1))) if duration else None
    tracks=[s.strip() for s in header.splitlines() if "Video:" in s or "Audio:" in s]
    info=dict(source=path.name,seconds=sec,tracks=tracks)
    if not any("Video:" in s for s in tracks):
        if not tracks: info["error"]="Unrecognized file"
        return info
    digest=run("-v","error","-i",path,"-map","0:v:0","-c","copy","-f","md5","-")
    if not digest.returncode: info["video_stream_id"]=digest.stdout.decode().strip()
    if sec:
        sheet=f"{i:03}.jpg"
        filt=f"fps=12/{sec*.99},scale=256:144:force_original_aspect_ratio=decrease,pad=256:144:(ow-iw)/2:(oh-ih)/2,tile=4x3"
        r=run("-v","error","-threads","2","-i",path,"-vf",filt,"-frames:v","1","-q:v","3",args.out/sheet)
        if not r.returncode and (args.out/sheet).exists():
            info.update(sheet=sheet,approx_seconds=[round((j+.5)*sec*.99/12,3) for j in range(12)])
        else: info["error"]=r.stderr.decode("utf8","replace") or "No frames"
    return info

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("files",nargs="+",type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    with ThreadPoolExecutor(2) as pool:
        rows=list(pool.map(inspect,enumerate(f.resolve() for f in args.files)))
    seen={}
    for i,row in enumerate(rows):
        key=row.get("video_stream_id")
        if key:
            if key in seen: row["same_video_as_index"]=seen[key]
            else: seen[key]=i
    (args.out/"inventory.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf8")
    print(args.out/"inventory.json")

