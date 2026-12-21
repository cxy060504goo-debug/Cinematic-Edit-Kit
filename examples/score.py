"""Deterministic original 8-second sound beds. Requires NumPy."""
from pathlib import Path
import numpy as np
import wave, sys

folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
folder.mkdir(exist_ok=True,parents=True)
sr=48000
t=np.arange(8*sr)/sr
rng=np.random.default_rng(418)
pi=np.pi

def save(name,y):
    y=y*np.clip((8-t)*3,0,1)*np.clip(t*20,0,1)
    z=np.column_stack([y,y*.89+.11*np.roll(y,431)])
    with wave.open(str(folder/(name+".wav")),"wb") as f:
        f.setparams((2,2,sr,0,"NONE",""))
        f.writeframes((z/abs(z).max()*24500).astype('<i2').tobytes())

def ping(at,f,tail=.6,attack=35):
    u=np.maximum(0,t-at)
    return (np.sin(2*pi*f*u)+.28*np.sin(2*pi*f*2.005*u))*np.exp(-u/tail)*(1-np.exp(-attack*u))

foam=np.interp(t,np.linspace(0,8,2500),rng.standard_normal(2500))
deep=.07*foam+ping(0,73.42,10,1)*.45+ping(.4,110,8,.9)*.26
for k,f in enumerate([293.66,440,659.26,587.33,329.63]):
    deep+=.38*ping(.22+k*1.44,f,1.52,3)
save("ocean",deep)
pulse=np.zeros_like(t)
for i in range(16):
    u=np.maximum(0,t-i*.5)
    pulse+=np.sin(2*pi*(48*u+3*(1-np.exp(-32*u))))*np.exp(-10*u)*(.91 if i%4==0 else .47)
    pulse+=.09*ping(i*.5+.25,[440,330,220,660][i%4],.12)
    pulse+=.09*ping(i*.5,[55,82.41,73.42,65.41][i//4],.45)
save("solar",pulse+.026*foam)
news=.028*foam
for i in range(24):
    f=[146.83,220,293.66,440,329.63,220][i%6]
    news+=ping(i/3,f,.23,100)*(.25 if i%3 else .56)
    if not i%6: news+=.37*ping(i/3,f/2,1.5,12)
save("atlas",news)

