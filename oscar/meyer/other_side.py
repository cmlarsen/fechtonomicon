import sys; NAMES=sys.argv[1:]; sys.argv=sys.argv[:1]+['set:other','warm']
import json, os, numpy as np, repair as F, solve as S, variants as V, set_other as L
from scipy.optimize import least_squares
H=S.H; TURN=(0,1.3,-1.3,2.6,-2.6)
def man(n):
    g,p,r,s,k=L.source(n[:-6]); return dict(p=list(p),air=[g.get('air',{}).get(x,0) for x in 'RL'],bend=[[0,0,0]]*3,headturn=[0,0,0],flip=False)
def placed(n,m):
    o=L.PLACE.get(n)
    if not o: return m
    q=S.split(np.array(m['p'])); q={k:v.copy() for k,v in q.items()}; c=np.array(L.world(n,o['cross'])); d=S.unit(np.array(L.world(n,o['way']))); c[:2]+=q['pel'][:2]; q['sw'],q['sd']=c,d; q['roll'][0]=V.roll(S,d,np.array(L.world(n,o['edge']))); return dict(m,p=np.concatenate([q[k] for k in S.N]).tolist())
def arm(j):
    n,m,old,dr,et=j; r=V.arms_start((dict(S.G[n]),m,old,False,dr,et)); return (n,*r) if r else (n,1e9,None)
def body(j):
    n,p,k=j; names,x,c,_,e=F.job(((n,),[np.array(p)],None,k)); return n,c,None if x is None else x.tolist()
def apart(p,q): a,b=S.fk(np.array(p),S.G[q[0]])[0],S.fk(np.array(q[1]),S.G[q[0]])[0]; return max(np.linalg.norm(a[k]-b[k]) for k in('elR','elL','haR','haL','cross','tip'))
if __name__=='__main__':
    from multiprocessing import Pool
    f=H+'/params.json'; D=json.load(open(f)) if os.path.exists(f) else {}
    todo=[n for n in S.G if not NAMES or n in NAMES or n[:-6] in NAMES]; old={n:man(n) for n in todo}; m={n:placed(n,V.mirror(S,old[n])) for n in todo}; best={}
    with Pool(int(os.environ.get('POOL',11))) as po:
        R=po.map(arm,[(n,m[n],old[n],dr,(a,b)) for n in todo for dr in(0,np.pi) for a in TURN for b in TURN],chunksize=1); J=[]
        for n in todo:
            keep=[D[n]] if n in D else []
            for _,c,p in sorted((r for r in R if r[0]==n and r[2]),key=lambda r:r[1]):
                if len(keep)<5 and all(apart(p,(n,q))>.08 for q in keep): keep.append(p)
            J+=[(n,p,k) for p in keep for k in range(3)]
        for n,c,x in po.imap_unordered(body,J,chunksize=1):
            if x and c<best.get(n,(1e9,))[0]: best[n]=(c,x)
    D.update({n:x for n,(c,x) in best.items()}); D={n:D[n] for n in S.G if n in D}
    for n,(c,x) in best.items(): r,q=F.body(np.array(x),S.G[n]); print(f'{n:14s} cost {c:6.1f} faults {F.faults(r) or "none"}')
    json.dump(D,open(f,'w')); json.dump({n:False for n in S.G},open(H+'/flips.json','w')); json.dump({n:S.dump(n,*S.report(n,np.array(D[n]))) for n in D},open(H+'/poses.json','w'))
