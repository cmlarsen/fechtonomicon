"""sound.py NAME OUT.wav : the impacts of work/NAME/physics.json as sound, made from a few ringing tones; no recording is used"""
import json,sys,wave,numpy as np
from clash import CACHE
R=44100; n,out=sys.argv[1:3]; f=CACHE/'work'/n/'physics.json'; m=json.load(open(f if f.exists() else CACHE/'work'/n/'motion.json')); T=len(m['men'][0])/m['fps']+.6; x=np.zeros(int(T*R)); rng=np.random.default_rng(1)
for e in m.get('impacts',[]):
    t=np.arange(int(.9*R))/R; a=min(1,.35+.6*e['impulse'])
    if e['kind']=='steel': y=sum(g*np.exp(-t/d)*np.sin(2*np.pi*q*t) for q,g,d in((1180,.5,.16),(2310,.8,.12),(3720,.6,.09),(5480,.4,.05),(7900,.25,.03)))+rng.normal(size=len(t))*np.exp(-t/.004)*.8
    else: y=1.2*np.exp(-t/.045)*np.sin(2*np.pi*(95*t+20*np.exp(-t/.02)))+rng.normal(size=len(t))*np.exp(-t/.008)*.25
    i=int(e['t']*R); k=min(len(y),len(x)-i); x[i:i+k]+=a*.22*y[:k]
with wave.open(out,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes())
