"""rdl_side.py [guard ...] : the set rdl from nothing but set_rdl.py. The body is put into the one stance, the sword in its place, the arms are searched from 18 starts, then everything is solved inside the joint limits (repair.py)."""
import sys; NAMES=sys.argv[1:]; sys.argv=sys.argv[:1]+['set:rdl','warm']
import json, os, numpy as np, set_rdl as L, solve as S
ZERO=np.zeros(3)
def stand(n):
    """the numbers of the man before his arms are solved"""
    s=L.side(n); f=L.AT[n][0]; q={k:np.zeros(v) for k,v in S.N.items()}; c,w,e=L.sword(n); q['pel']=np.array([0,0,L.HIPS]); y=S.G[n]['yaw']; q['py'][0]=S.rad(y[0]); q['sp'][2]=S.rad(y[1]-y[0])
    q['a'+f]=np.array([s*L.FRONT,L.APART]) if s>0 else np.array([s*L.FRONT,-L.APART]); b='R' if f=='L' else 'L'; q['a'+b]=np.array([s*L.REAR,-L.APART]) if s>0 else np.array([s*L.REAR,L.APART])
    q['fy']=np.array([S.rad(S.G[n]['foot'][x]) for x in 'RL']); q['sw'],q['sd']=c+[0,0,0],w; q['tau']=np.array([S.gu.RANGE[S.G[n]['h'+x]][0] for x in 'RL'])*np.pi/180
    from variants import roll
    q['roll'][0]=roll(S,w,e); return np.concatenate([q[k] for k in S.N])
for n,g in S.G.items():
    r,q=S.fk(stand(n),g); Rh,_,_=S.headrot(g,r); r['head']=r['neck']+S.unit(r['Rch']@S.Z+Rh@S.Z)*(S.HEADJ-S.NECK)+Rh@S.Z*(S.HEADC-S.HEADJ)
    for a in('head','shR','shL','pel','knR','knL','anR','anL','toR','toL','cross','tip'): u=S.proj(g,q,r[a]); g['px'][a]=(float(u[0]),float(-u[1]))
import repair as F, limits
from other_side import arm, apart
HILT=dict(R=(-.30,-.13),L=(-.07,.60))
def body(j):
    n,p,k=j; names,x,c,_,e=F.job(((n,),[np.array(p)],None,k)); return n,c,None if x is None else x.tolist()
def wound(n,x):
    """the forearms turned the way the guard asks for (`wound`): a pose with an arm wound the other way is possible, but he cannot leave it. `inside`: the arm whose elbow is nearer to his middle than the other hand, so that the arms cross under the handle"""
    r=F.body(np.array(x),S.G[n])[0]; a=limits.angles(r); return all(a['forearm_turn.'+s]*w>0 for s,w in S.G[n].get('wound',{}).items()) and all(L.side(n)*(r['el'+s]-r['wr'+'LR'[s=='L']])[1]>0 for s in S.G[n].get('inside','')) and handle(r)<.005
def handle(r):
    """how far the handle is inside a forearm, m: no other check looks there"""
    u=np.linspace(0,1,24)[:,None]; c,z=r['cross'],r['Rs'][:,2]; o=[]
    for s,(lo,hi) in HILT.items():
        v=np.linspace(0,1,12)[:,None]; H=c+z*(lo+(hi-lo)*u); E=r['el'+s]*(1-v)+r['wr'+s]*v; o.append((np.linspace(.047,.037,12)+.017-np.linalg.norm(H[:,None]-E,axis=2)).max())
    return max(o)
def told(n,p):
    r,_=F.body(np.array(p),S.G[n]); c,w,e=L.sword(n); a=lambda u,v:np.degrees(np.arccos(np.clip(S.unit(u)@S.unit(v),-1,1)))
    return dict(cross_cm=round(float(np.linalg.norm(r['cross']-r['pel']*[1,1,0]-c))*100,1),blade_deg=round(float(a(r['tip']-r['cross'],w))),edge_deg=round(float(a(r['Rs'][:,0],e))),point_cm=round(float(r['tip'][2])*100,1),hips_cm=round(float(r['pel'][2])*100))
if __name__=='__main__':
    from multiprocessing import Pool
    H=S.H; f=H+'/params.json'; D=json.load(open(f)) if os.path.exists(f) else {}; todo=[n for n in S.G if not NAMES or n in NAMES]; best={}
    m={n:dict(p=stand(n).tolist(),air=[0,0],bend=[[0,0,0]]*3,headturn=[0,0,0],flip=False) for n in todo}
    with Pool(int(os.environ.get('POOL',11))) as po:
        R=po.map(arm,[(n,m[n],m[n],dr,(a,b)) for n in todo for dr in(0,np.pi) for a in(0,1.3,-1.3) for b in(0,1.3,-1.3)],chunksize=1); J=[]
        for n in todo:
            keep=[]
            for _,c,p in sorted((r for r in R if r[0]==n and r[2]),key=lambda r:r[1]):
                if len(keep)<(8 if {'wound','inside'}&set(S.G[n]) else 4) and all(apart(p,(n,q))>.08 for q in keep): keep.append(p)
            J+=[(n,p,k) for p in keep for k in range(2)]
        for n,c,x in po.imap_unordered(body,J,chunksize=1):
            if x and wound(n,x) and c<best.get(n,(1e9,))[0]: best[n]=(c,x)
    D.update({n:x for n,(c,x) in best.items()}); D={n:D[n] for n in S.G if n in D}
    for n,(c,x) in sorted(best.items()): r,q=F.body(np.array(x),S.G[n]); print(f'{n:20s} cost {c:6.1f} faults {F.faults(r) or "none"} | {told(n,x)}')
    json.dump(D,open(f,'w')); json.dump({n:False for n in S.G},open(H+'/flips.json','w')); json.dump({n:S.dump(n,*S.report(n,np.array(D[n]))) for n in D},open(H+'/poses.json','w'))
