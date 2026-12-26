"""Build a 30s gameplay preview from the Bevy --reel frames and in-game foley."""
from pathlib import Path
import os, subprocess, wave
import numpy as np
root=Path(__file__).resolve().parent.parent
os.chdir(root)
ffmpeg=os.environ.get("FFMPEG","ffmpeg")
hz=48000
mix=np.zeros((hz*30,2))
cache={}
def clip(key):
    if key not in cache:
        with wave.open(f'assets/audio/{key}.wav','rb') as wav:
            pcm=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').reshape(-1,wav.getnchannels()).astype(float)/32768
            cache[key]=(pcm,wav.getframerate())
    return cache[key]
def cue(name,at,gain,rate=1.0,pan=0.0,span=None,fade=.05):
    pcm,freq=clip(name)
    i=round(hz*at)
    n=min(len(mix)-i,round(hz*(span if span else len(pcm)/freq/rate)))
    t=np.arange(n)/hz
    coord=(t*rate*freq)%len(pcm)
    env=np.minimum(1,np.minimum(t/(fade if span else .001),(n/hz-t)/fade))
    for channel,b in enumerate((1-pan,1+pan)):
        mix[i:i+n,channel]+=np.interp(coord,np.arange(len(pcm)),pcm[:,channel%pcm.shape[1]])*env*gain*np.sqrt(b)
cue('valley',0,.34,span=26.49,fade=.57)
cue('lake',0,.26,span=8.1,fade=.65)
cue('lake',16.6,.57,span=4.68,fade=.37)
cue('rain',25.87,.56,span=4.13,fade=.27)
cue('thunder',27.62,1.04,rate=.97,fade=.34)
for first,last in [(3.,3.8),(4.51,6.18),(7.17,10.03),(10.91,12.09)]:
    for i,t in enumerate(np.arange(first,last,.19)):
        cue('stone',t,.75 if i%2 else .62,1.05+.087*np.cos(i*5),(-1)**i*.2)
cue('grass',3.86,.66,.72)
cue('stone',4.16,.72,.73)
cue('open',6.19,.98,.78)
cue('stone',10.04,.55,.96)
cue('stone',10.84,.92,.74)
for i in range(9):cue('rung',12.96+i*.258,.52 if i%2 else .59,.9+.11*np.sin(i),.18*(-1)**i)
for i in range(3):cue('wood',16.64+i*.19,.65,1.03)
cue('splash',18.23,1.11,.97)
for i in range(5):cue('stroke',18.87+i*.43,.59,1.15+.1*np.sin(i),.31*(-1)**i)
for i in range(35):
    t=21.09+i*.15+[0,.025,-.017][i%3]
    if t>25.94 or 23.02<t<23.81:continue
    cue('hoof',t,.77 if i%3 else .98,1.04+.09*np.cos(4*i),.21*(-1)**i)
cue('hoof',23.815,.97,.86)
cue('grass',23.84,.48,.75)
samples=(np.tanh(1.4*mix)*31000).astype('<i2')
with wave.open('target/reel/foley.wav','wb') as wav:
    wav.setparams((2,2,hz,len(samples),'NONE','not compressed'))
    wav.writeframes(samples.tobytes())
for i in range(900):
    assert Path(f'target/reel/{i:04}.png').stat().st_size>50000, i
subprocess.run([ffmpeg,'-loglevel','error','-y','-framerate','30','-i','target/reel/%04d.png','-i','target/reel/foley.wav','-vf','fade=t=in:st=0:d=0.24,fade=t=out:st=29.51:d=0.49','-t','30','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','fast','-c:a','aac','-b:a','192k','-movflags','+faststart','previews/Auremont.mp4'],check=True)
