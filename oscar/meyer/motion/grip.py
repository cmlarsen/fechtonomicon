"""grip.py : the handle and the hilt against his own forearms, which human.py and flow.py left out: the hand that holds one end must not have the other end of the sword through its arm."""
import numpy as np, torch
from fit import seg
from limbs import pos
HILT=dict(R=(-.30,-.13),L=(-.07,.60)); MESSER=dict(R=(-.175,-.13),L=(-.07,.60))
def beside(q,at,over=.004,hilt=HILT):
    """how far the handle and the blade are inside the forearm of the hand that does not hold that end, m; at: also halfway between two frames"""
    o=[]
    for s,(lo,hi) in hilt.items():
        z=q['Rs'][...,2]; H=seg(q['cross']+z*lo,q['cross']+z*hi,24); F=seg(q['el'+s],q['wr'+s],12); r=torch.linspace(.047,.037,12)+.017+over; h=[(H,F)]
        if at and len(H)>1: h.append(((H[1:]+H[:-1])/2,(F[1:]+F[:-1])/2))
        o+=[pos(r-(a[...,:,None,:]-b[...,None,:,:]).norm(dim=-1)).flatten(-2).amax(-1) for a,b in h]
    return o
def free(possible):
    """the cost possible() with the handle kept out of the forearms"""
    def more(q,add,quick=False,arm=''):
        a=possible(q,add,quick,arm)
        if not quick:
            for v in beside(q,len(q['pel'])>1): add('through',(v/.006)**2+v/.006,1.5)
        return a
    return more
def held(M):
    q={k:torch.tensor(np.array([p[k] for p in M],float)).float() for k in('cross','Rs','elR','wrR','elL','wrL')}; v=max(float(x.max()) for x in beside(q,True,0.,MESSER if M[0].get('hL')=='free' else HILT)); return [f'HANDLE in a forearm: {v*1000:.0f} mm'] if v>.005 else []
