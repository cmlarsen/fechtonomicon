"""nearer.py : puts the blades in the order the film shows. Spec key `nearer`: [[f0,f1,"A"],...], clip frames: this man's blade is nearer the camera where the two cross.
The swords tilt and shift in depth only, half each, so the view from the camera stays the same. In a bind they come to rest on each other."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import PchipInterpolator
from clash import *
from ground import smooth as soft,spread
PRESS=.009
def crossing(a,b):
    """where the two swords cross as the camera sees them: place on A and B in metres from the cross, and how much nearer A is there"""
    p,r=np.array(a['cross']),np.array(b['cross']); u,v=np.array(a['Rs'])[:,2],np.array(b['Rs'])[:,2]; m=np.array([[u[0],-v[0]],[u[2],-v[2]]]); d=np.linalg.det(m)
    if abs(d)<.12: return None
    x,y=np.linalg.solve(m,(r-p)[[0,2]]); return x,y,(r+v*y)[1]-(p+u*x)[1]
def half(m,s):
    """how far a sword reaches toward the camera at s metres from its cross"""
    R=np.abs(np.array(m['Rs'])[1]); 
    if s<-.02: return .05
    if s<.03: return .012+.12*R[0]
    z,w,t=np.array(ROWS).T; return np.interp(s,z,w)*R[0]+np.interp(s,z,t)*R[1]
def shifts(men,spec,lo):
    """the depth each frame needs at the crossing, in metres, + brings A nearer"""
    T=len(men[0]); d=np.zeros(T); at=[None]*T; bind=np.zeros(T,bool); on=np.zeros(T,bool)
    for a,b in spec.get('bind',[]) or []: bind[max(0,a-lo):max(0,b-lo+1)]=True
    for a,b,who in spec.get('nearer',[]):
        g=1 if who=='A' else -1
        for t in range(max(0,a-lo),min(T,b-lo+1)):
            c=crossing(men[0][t],men[1][t])
            if c is None or not(-POMMEL<c[0]<BLADE*1.03 and -POMMEL<c[1]<BLADE*1.03): continue
            x,y,dy=c; at[t]=(x,y); on[t]=True; need=half(men[0][t],x)+half(men[1][t],y)
            d[t]=g*(need-PRESS)-dy if bind[t] else g*max(0,need+.006-g*dy)
    return d,at,on,bind
def rate(d,on,bind,k=3):
    """the same shifts, brought in and out over a few frames"""
    s=np.sign(d[np.abs(d).argmax()]) if np.abs(d).max()>0 else 1; o=d.copy(); T=len(d)
    for t in range(T):
        if not bind[t]:
            w=[(1-abs(j)/(k+1))*d[t+j] for j in range(-k,k+1) if 0<=t+j<T]; o[t]=max(w,key=abs)
    q=soft(o,5); hard=on&~bind; return np.where(hard&(np.abs(q)<np.abs(d)),d,q)
def tilt(r,x,dy):
    """moves the sword so that the point x metres from its cross comes dy nearer the camera (toward -y)"""
    R=np.array(r['Rs'],float); P=np.array(r['cross'],float); z=R[:,2]; arm=max(x,0)*np.hypot(z[0],z[2]); share=np.clip((x-.10)/.25,0,1)*.8 if arm>.08 else 0; ax=np.cross(z,[0,-1.,0]); n=np.linalg.norm(ax)
    if share and n>.2: a=np.arctan2(dy*share,x*n); R=Ro.from_rotvec(ax/n*a).as_matrix()@R
    q=P+R[:,2]*x; P=P+np.array([0,-dy,0])+np.array(r['cross'])+z*x-q; return P,R
def carry(r,P,R):
    """puts a sword at P, R with both hands on it as they were"""
    R0=np.array(r['Rs'],float); P0=np.array(r['cross'],float); r['cross'],r['Rs']=P,R; r['tip']=P+R[:,2]*BLADE; r['pommel']=P-R[:,2]*POMMEL
    for h in 'RL': r['Rh'+h]=R@R0.T@np.array(r['Rh'+h]); r['wr'+h]=P+R@R0.T@(np.array(r['wr'+h])-P0); r['ha'+h]=P+R@R0.T@(np.array(r['ha'+h])-P0)
def guide(men,spec,lo):
    """spec key `guide`: {"A":[[frame,dx,dy,dz(,hx,hy,hz)],...]}: moves the point by so many metres (x right, y away from the camera, z up) while the sword turns about its cross; hx,hy,hz move the whole sword as well"""
    out=[[dict(r) for r in m] for m in men]
    for who,L in spec.get('guide',{}).items():
        L=np.array([[*q,*[0]*(7-len(q))] for q in sorted(L)],float); m=out['AB'.index(who)]; t=np.arange(len(m))+lo; d=PchipInterpolator(L[:,0],L[:,1:],extrapolate=False)(t)
        for r,x in zip(m,d):
            if np.isnan(x).any() or not x.any(): continue
            P=np.array(r['cross'],float); R=np.array(r['Rs'],float); a=R[:,2]; b=a*BLADE+x[:3]; b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); Q=Ro.from_rotvec(v/s*np.arctan2(s,a@b)).as_matrix() if s>1e-6 else np.eye(3); carry(r,P+x[3:],Q@R)
    return out
def calm(men,spec,lo):
    """spec key `calm`: {"A":[[f0,f1,width],...]}: evens out the path of the sword in these frames; width in frames (about 1 for a swing, 3 for a hold)"""
    for who,L in spec.get('calm',{}).items():
        m=men['AB'.index(who)]; t=np.arange(len(m))+lo
        for a,b,w in L:
            P=np.array([r['cross'] for r in m],float); R=Ro.from_matrix([r['Rs'] for r in m])
            for k in np.flatnonzero((t>=a)&(t<=b)):
                s=w*min(1,(t[k]-a+1)/(w+1),(b-t[k]+1)/(w+1)) if t[k]>lo and t[k]<t[-1] else 0
                if s<.2: continue
                g=np.exp(-.5*((t-t[k])/s)**2); carry(m[k],(P*g[:,None]).sum(0)/g.sum(),R[g>1e-3].mean(g[g>1e-3]).as_matrix())
    return men
def apply(men,spec,lo,log=print):
    men=calm(guide(men,spec,lo),spec,lo)
    if not spec.get('nearer'): return men
    d,at,on,bind=shifts(men,spec,lo); T=len(d); s=rate(d,on,bind); X=np.array([a if a else (np.nan,np.nan) for a in at],float)
    if not on.any(): return men
    for j in(0,1): X[:,j]=np.interp(np.arange(T),np.flatnonzero(on),X[on,j])
    out=[[dict(r) for r in m] for m in men]
    for t in np.flatnonzero(np.abs(s)>1e-4):
        for i,g in((0,1),(1,-1)):
            carry(out[i][t],*tilt(out[i][t],X[t,i],g*s[t]/2))
    k=np.abs(s).argmax(); log(f'   order as in the film: {np.abs(s)[on].mean()*100:.1f} cm between the blades on average, most {s[k]*100:+.1f} at clip {k+lo}; over 12 cm in clip frames {(np.flatnonzero(np.abs(s)>.12)+lo).tolist()}'); return out
if __name__=='__main__':
    for n in sys.argv[1:]: J=json.load(open(CACHE/'work'/n/'motion.json')); print(n); apply(J['men'],json.load(open(HERE/'specs'/f'{n}.json')),J['trim'][0])
