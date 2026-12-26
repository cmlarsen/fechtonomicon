"""left.py : A, the attacker, always stands on the left in the film, the model and on the page. Where the video has him on the right (a man alone: facing left), both men and the impacts are turned half round about the vertical. Stills beside the video (look, arms, over, close) stay as filmed."""
import numpy as np
def half(k,v):
    if isinstance(v,str) or v is None: return v
    a=np.array(v,float)
    if k[0]=='R' and a.shape[-2:]==(3,3): return (a*np.array([-1.,-1.,1.])[:,None]).tolist()
    return (a*[-1.,-1.,1.]).tolist() if a.shape[-1:]==(3,) else v
def turned(mo):
    A,*o=mo['men']; return A[0]['pel'][0]>o[0][0]['pel'][0] if o else sum(r['cross'][0]-r['pel'][0] for r in A)<0
def left(mo):
    if turned(mo): mo['men']=[[{k:half(k,v) for k,v in r.items()} for r in m] for m in mo['men']]; [e.update(at=half('at',e['at'])) for e in mo.get('impacts',[])]
    return mo
