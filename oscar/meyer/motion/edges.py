"""edges.py NAME ... : which edge of A's sword meets B. For every impact and for the hold: angle between the true edge and the direction to what it touches (0 true edge, 90 flat, 180 false edge), the place on the blade, and how long the contact lasts."""
import json,sys
import numpy as np
from physics import WORK,FPS,JOINTS,BLADE
from clash import segments
import weapon as wp
SKULL=np.array([.075,.095,.125])
def line(r,n=220,w=None):
    """points along the bent blade with the turn of the piece they lie on"""
    w=w or wp.get(None); jts,bl=w['joints'],w['blade']
    p,R=np.array(r['cross'],float)[None],np.array(r['Rs'],float)[None]; seg=segments(p,R,np.array(r.get('bend') or [0]*len(jts),float)[None],jts); e=[0,*jts,bl]; u=np.linspace(0,bl,n); k=np.clip(np.searchsorted(e,u,side='right')-1,0,len(e)-2)
    return np.array([seg[j][0][0]+seg[j][1][0][:,2]*(x-e[j]) for j,x in zip(k,u)]),np.array([seg[j][1][0] for j in k]),u
def angle(R,d):
    d=d-R[:,2]*(d@R[:,2]); d=d/max(np.linalg.norm(d),1e-9); return float(np.degrees(np.arccos(np.clip(R[:,0]@d,-1,1))))
def skull(a,o,w=None):
    """gap between A's blade and the other man's head in cm, edge angle, place on the blade in metres"""
    P,R,u=line(a,w=w); H=np.array(o['head'],float); Q=np.array(o['Rhead'],float); q=(P-H)@Q; s=np.linalg.norm(q/SKULL,axis=1); g=(s-1)*np.linalg.norm(q,axis=1)/s; k=g.argmin(); n=q[k]/SKULL**2; return g[k]*100,angle(R[k],-Q@n),u[k],q[k]
def steel(a,b,w=None):
    """gap between the two blades in cm, angle on A's sword and on B's, places on both"""
    P,R,u=line(a,w=w); V,W,v=line(b,w=w); D=np.linalg.norm(P[:,None]-V[None],axis=-1); i,j=np.unravel_index(D.argmin(),D.shape); n=np.cross(R[i][:,2],W[j][:,2]); n=n/max(np.linalg.norm(n),1e-9); n=n*np.sign(n@(V[j]-P[i]) or 1); return D[i,j]*100,angle(R[i],n),angle(W[j],-n),u[i],v[j]
word=lambda x:'true edge' if x<35 else 'false edge' if x>145 else 'FLAT' if 60<x<120 else 'between edge and flat'
def report(J):
    w=wp.get(J); lo=J['trim'][0]; A,B=J['men']; f=J['fps']; out=[]
    for e in J['impacts']:
        k=min(len(A)-1,round(e['t']*f)); s=set(p[:2] for p in e['parts'])
        if s=={'A:','B:'}: g,a,b,u,v=steel(A[k],B[k],w); out.append(f"   clip {e['t']*FPS+lo:.1f} steel: A {word(a)} ({a:.0f}) at {u*100:.0f} cm, B {word(b)} ({b:.0f}) at {v*100:.0f} cm")
        elif s=={'A:','B.'}:
            if 'head' in ''.join(e['parts']): g,a,u,q=skull(A[k],B[k],w); out.append(f"   clip {e['t']*FPS+lo:.1f} head: A {word(a)} ({a:.0f}) at {u*100:.0f} cm")
            else: out.append(f"   clip {e['t']*FPS+lo:.1f} {e['parts']}")
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        J=json.load(open(WORK/n/'physics.json')); w=wp.get(J); lo=J['trim'][0]; A,B=J['men']; print(n); print('\n'.join(report(J)))
        G=np.array([skull(a,b,w)[0] for a,b in zip(A,B)]); D=np.array([steel(a,b,w)[0] for a,b in zip(A,B)]); k=len(A)-1; g,a,u,q=skull(A[k],B[k],w); d,sa,sb,x,y=steel(A[k],B[k],w); m=G.argmin()
        print(f"   end: head {g:.1f} cm away, {word(a)} ({a:.0f}) at {u*100:.0f} cm; blades {d:.1f} cm apart, A {word(sa)} ({sa:.0f}) at {x*100:.0f} cm, B at {y*100:.0f} cm; nearest to the head {G[m]:.1f} cm at clip {m/J['fps']*FPS+lo:.1f}")
