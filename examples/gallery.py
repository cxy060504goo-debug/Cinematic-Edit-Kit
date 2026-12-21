"""Check all published examples and rebuild README images. Needs FFmpeg and Pillow."""
import os,subprocess as sp
from pathlib import Path
from PIL import Image

from array import array


base=Path(__file__).resolve().parent
ff=os.environ.get('FFMPEG','ffmpeg')
def read(name,*args):
    return sp.check_output([ff,'-nostdin','-v','error','-xerror','-i',str(base/(name+'.mp4')),*args,'-'])

panels=[]
sheet=Image.new("RGB",(1200,7*135),"#101624")
for j,name in enumerate(["reactor","medusa","relief","ocean","solar","atlas","orbit"]):
    if name!="orbit":
        audio=array("h",read(name,"-vn","-ar","16000","-ac","1","-f","s16le"))
        assert abs(len(audio)/16000-8)<.06 and max(audio)>1000,name
    raw=read(name,"-an","-vsync","0","-vf","scale=384:216:force_original_aspect_ratio=decrease,pad=384:216:(ow-iw)/2:(oh-ih)/2","-pix_fmt","rgb24","-f","rawvideo")
    stride=384*216*3
    assert len(raw)==192*stride,(name,len(raw)/stride)
    frames=[Image.frombytes("RGB",(384,216),raw[i*stride:(i+1)*stride]) for i in range(192)]
    assert len(set(raw[i*stride:(i+1)*stride] for i in range(192)))>175,name
    for col,f in enumerate([19,45,86,132,170]):
        sheet.paste(frames[f].resize((240,135)),(240*col,135*j))
    if j<3:panels.append(frames)
    print(name,192,"frames",flush=True)

out=[]
for i in range(0,192,2):
    pic=Image.new("RGB",(1168,216),"#080b11")
    for j in range(3):pic.paste(panels[j][i],(392*j,0))
    out.append(pic)
out[0].save(base/"spatial.webp",save_all=True,append_images=out[1:],duration=83,loop=0,quality=73,method=3)
sheet.save(base/"contact.jpg",quality=94)



