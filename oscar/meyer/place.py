"""place.py GUARD ... : a guard whose picture hides the head or the hands, posed again with the sword at the place that guards.PLACE names (from the hips and the floor: towards the opponent, to his own left, up).
The arms are searched from 50 starts, then the whole man is solved inside the joint limits (repair.py). Writes params.json, params_pairs.json and poses.json of the first eight guards."""
import sys; NAMES=sys.argv[1:]; sys.argv=sys.argv[:1]+['warm']
import json, os, numpy as np, guards, solve as S, repair as F, limits
from variants import roll
import variants as V
TURN=(0,1.3,-1.3,2.6,-2.6); H=S.H
def start(n,p):
    q={k:v.copy() for k,v in S.split(np.array(p,float)).items()}; o=guards.PLACE[n]; s=np.sign(S.G[n]['opp']); w=lambda v:np.array([v[0]*s,v[1]*s,v[2]],float)
    y=S.G[n]['yaw']; q['py'][0]=S.rad(y[0]); q['pt'][:]=0; q['sp'][:]=0,0,S.rad(y[1]-y[0]); q['sw']=w(o['cross'])+[q['pel'][0],q['pel'][1],0]; q['sd']=S.unit(w(o['way'])); q['roll'][0]=roll(S,q['sd'],w(o['edge'])); return np.concatenate([q[k] for k in S.N]).tolist()
for n in guards.PLACE:      # trunk, head and sword are read off the man as placed, legs off the picture
    g=S.G[n]; r,q=S.fk(np.array(start(n,json.load(open(H+'/params.json'))[n])),g); r['head']=r['neck']+S.unit(r['Rch']@S.Z)*(S.HEADJ-S.NECK)+S.Z*(S.HEADC-S.HEADJ)
    for a in('elR','elL','wrR','wrL'): g['px'].pop(a,None)
    for a in('head','shR','shL','cross','tip'): u=S.proj(g,q,r[a]); g['px'][a]=(float(u[0]),float(-u[1]))
def apart(p,q): a,b=S.fk(np.array(p),S.G[q[0]])[0],S.fk(np.array(q[1]),S.G[q[0]])[0]; return max(np.linalg.norm(a[k]-b[k]) for k in('elR','elL','haR','haL','cross','tip'))
def arm(j): n,m,dr,et=j; r=V.arms_start((dict(S.G[n],ext=S.G[n].get('ext',.995)),m,m,False,dr,et)); return (n,*r) if r else (n,1e9,None)
def body(j): n,p,k=j; _,x,c,_,_=F.job(((n,),[np.array(p)],None,k)); return n,c,None if x is None else x.tolist()
if __name__=='__main__':
    from multiprocessing import Pool
    D=json.load(open(H+'/params.json')); best={}
    m={n:dict(p=start(n,D[n]),air=[0,0],bend=[[0,0,0]]*3,headturn=[0,0,0],flip=False) for n in NAMES}
    with Pool(int(os.environ.get('POOL',12))) as po:
        R=po.map(arm,[(n,m[n],dr,(a,b)) for n in NAMES for dr in(0,np.pi) for a in TURN for b in TURN],chunksize=1); J=[]
        for n in NAMES:
            keep=[]
            for _,c,p in sorted((r for r in R if r[0]==n and r[2]),key=lambda r:r[1]):
                if len(keep)<8 and all(apart(p,(n,q))>.08 for q in keep): keep.append(p)
            J+=[(n,p,k) for p in keep for k in range(3)]
        for n,c,x in po.imap_unordered(body,J,chunksize=1):
            if x is None: continue
            a={'forearm_turn.R':0,'forearm_turn.L':0,**limits.angles(F.body(np.array(x),S.G[n])[0])}; ok=all(a['forearm_turn.'+s]*w>0 for s,w in S.G[n].get('wound',{}).items()); print(n,round(c,1),F.faults(F.body(np.array(x),S.G[n])[0]) or 'none',{s:round(a['forearm_turn.'+s]) for s in 'RL'},'' if ok else 'wound the other way',flush=True)
            if ok and c<best.get(n,(1e9,))[0]: best[n]=(c,x)
    for n,(c,x) in best.items(): D[n]=x; print(n,'cost',round(c,1),'faults',F.faults(F.body(np.array(x),S.G[n])[0]) or 'none')
    for f in('params.json','params_pairs.json'):
        if os.path.exists(f'{H}/{f}'): E=json.load(open(f'{H}/{f}')); E.update({n:D[n] for n in best}); json.dump(E,open(f'{H}/{f}','w'))
    P=json.load(open(H+'/poses.json')); P.update({n:S.dump(n,*S.report(n,np.array(D[n]))) for n in best}); json.dump(P,open(H+'/poses.json','w'))
