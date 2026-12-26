"""lean.py NAME ... : how far each man's centre of mass is, on the ground, from the line between his feet (cm). A step may lean; a guard, a bind or an end pose may not."""
import json,sys
import numpy as np
from track import WORK
PARTS=[('hiR','hiL',.10),('pel','neck',.42),('head','head',.08),('shR','elR',.028),('shL','elL',.028),('elR','wrR',.022),('elL','wrL',.022),('hiR','knR',.10),('hiL','knL',.10),('knR','anR',.06),('knL','anL',.06),('cross','tip',.02)]
def lean(man):
    g=lambda k:np.array([r[k] for r in man]); c=sum(w*(g(a)+g(b))/2 for a,b,w in PARTS)/sum(w for *_,w in PARTS); f=[(g('an'+s)*.45+g('to'+s)*.55)[:,:2] for s in 'RL']; u=f[1]-f[0]; t=np.clip(((c[:,:2]-f[0])*u).sum(1)/(u**2).sum(1).clip(1e-4),0,1); d=c[:,:2]-f[0]-u*t[:,None]; return d
if __name__=='__main__':
    for n in sys.argv[1:]:
        m=json.load(open(WORK/n/'motion.json')); lo=m['trim'][0]
        for i,x in enumerate(m['men']):
            d=np.linalg.norm(lean(x),axis=1)*100; b=np.flatnonzero(d>12); runs=[[int(a[0]+lo),int(a[-1]+lo)] for a in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(a)]; print(f"{n:15s} {'AB'[i]} first {d[0]:3.0f} last {d[-1]:3.0f} worst {d.max():3.0f} at clip frame {int(d.argmax())+lo}, over 12 cm: {runs}")
