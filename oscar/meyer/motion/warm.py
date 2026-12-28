"""warm.py OLD A-B ... : moves again after one of their guards was changed a little, begun from the way they had (OLD: a copy of work/flow with the old stations and moves). Tried in turn: legs from a new plan, the old legs, a new plan with 15 percent more time; trunk, arms and sword from the old move, the change of the guard faded in over the first or last 0.6 of the time. A guard whose forearms or elbows turned the other way needs flow.py and its passes instead. The old legs are kept throughout if the new plan would step otherwise or pass another guard. Kept if it is better than what is there and without a fault.
warm.py acts OLD NAME ... : the same for strokes of acts.py and quick.py (OLD: a folder with the old acts/ and flow/), always with the old legs, and the sword held ten times tighter to its old way, or the blow drifts off its target without a fault (the Krumphau by 43 cm)."""
import os,sys,time
from flow import *
import flow as F_
from acts import rotvec
LEGS=('ball','air','fy','lf','kth')
def warm(a):
    old,id=a; t0=time.time(); a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; f=FLOW/f'{id}.json'; x=json.load(open(Path(old)/f'{id}.json')); now=json.load(open(f)) if f.exists() else None; now=now if now and now['key']==stamp(A,B) else None; was=len(now['faults_text'])*1000+.4*sum(now['cost'].values())+ugly(a,b,now['men'][0]) if now else 9e9; best=(was,None); say=[]
    P=[pull(p) for p in x['men'][0]]; n=len(P); ends=[pull(A),pull(B)]; O=json.load(open(Path(old)/'stations.json')); st='ball'+x['plan']['stay']; own=np_(x['plan']['shift']).copy(); own[:2]+=((ends[0][st]-ends[1][st])-(pull(O[a]['pose'])[st]-pull(O[b]['pose'])[st])).numpy()
    for k_,mine in((1.,False),(1.,True),(1.15,False)):
        m2,base,t=plan(a,b,A,B,'back' in k,0,0,0.,False,1.); mine=mine or any(m2[z]!=x['plan'][z] for z in('step','stay','through')); r=(n-1)/FPS*k_/m2['T']; m2,base,t=plan(a,b,A,B,'back' in k,0,0,0.,False,r); m={**x['plan'],'shift':own.tolist()} if mine else m2; o={z:T_(np.stack([np_(p[z]) for p in P])).float() for z in P[0]} if mine else {z:v for z,v in base.items() if z[:3]!='ref'}; t=torch.arange(m['n'])/FPS; N=m['n']; u=np.linspace(0,n-1,N); q=torch.arange(N)/(N-1); fade=(1-ramp(q,0.,.6),ramp(q,.4,1.)); s3=T_(np.r_[np_(m['shift'])[:2],0.]).float(); s0=T_(np.r_[np_(x['plan']['shift'])[:2],0.]).float()
        for z in list(o):
            if z.startswith(LEGS) and not mine or z not in P[0]: continue
            v=np.stack([np_(p[z]) for p in P]); v=np.unwrap(v,axis=0) if z[:3] in('eth','kth') or z=='yaw' or z[:2]=='fy' else v
            if v.shape[1:]==(3,3):
                w=T_(RotationSpline(np.arange(n),Ro.from_matrix(v))(u).as_matrix()).float(); o[z]=w@rv(sum(rotvec((w[i].T@T_(np_(e[z])).float())[None])*g[:,None] for i,e,g in zip((0,-1),ends,fade))); continue
            i=np.clip(u.astype(int),0,n-2); h=(u-i).reshape(-1,*[1]*(v.ndim-1)); w=T_(v[i]*(1-h)+v[i+1]*h).float(); at=3 if z in('pel','cross') else 2 if z[:4]=='ball' else 0; w=w+(s3-s0)[:at]*fade[1][:,None] if at else w
            d=[T_(np_(e[z])).float()+(s3[:at] if at and j else 0)-w[-j] for j,e in enumerate(ends)]; d=[(c+math.pi)%(2*math.pi)-math.pi for c in d] if z[:3] in('eth','kth') or z=='yaw' or z[:2]=='fy' else d
            o[z]=w+sum(c*(g[:,None] if w.dim()>1 else g) for c,g in zip(d,fade))
        m,M,E=move(a,b,A,B,m,o,t,None,500); c=.4*sum(E.values())+ugly(a,b,M); f_=test(dict(name=id,trim=[0,N-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M); say.append((round(c),f_[:1]))
        if not f_ and c<best[0]-5: best=(c,(m,M,E))
        if best[1] and not f_: break
    if best[1]: m,M,E=best[1]; json.dump(dict(key=stamp(A,B),judged=True,name=id,way=x['way'],plan=m,cost={y:round(v,1) for y,v in E.items()},looks={y:round(v,2) for y,v in dict(flaws(M),wound=wound(M),score=best[0]).items()},faults_text=[],fps=FPS,trim=[0,len(M)-1],men=[M]),open(f,'w'))
    return id,'taken' if best[1] else 'left',say,'old',round(.4*sum(x['cost'].values())+ugly(a,b,x['men'][0])),f'{time.time()-t0:.0f}s'
def tight(b,cost,*r,**k): return descend_(b,lambda q,d,add:cost(q,d,lambda x,v,w=1.:add(x,v,w*(10. if x=='sword' else 1.))),*r,**k)
descend_=F_.descend
def stroke(a):
    old,id=a; t0=time.time(); F_.descend=tight; import acts as Z; x=json.load(open(Path(old)/'acts'/f'{id}.json')); p=x['plan']; a,b=p['from'],p['to']; S=stations(); O=json.load(open(Path(old)/'flow'/'stations.json')); A,B=S[a],S[b]; how=x['how'][2]
    if how.get('edge',1)<0: F_.EDGE[a]=-1
    P=[pull(q) for q in x['men'][0]]; n=len(P); ends=[pull(A),pull(B)]; own=np_(p['shift']).copy(); st='ball'+p['stay']; own[:2]+=((ends[0][st]-ends[1][st])-(pull(O[a]['pose'])[st]-pull(O[b]['pose'])[st])).numpy(); t=torch.arange(n)/FPS; q=t/t[-1]; h=min(.55,float(p['hit']/p['T'])+.05); best=None; say=[]
    for g1 in(h,.35,.2):
        m={**p,'shift':own.tolist()}; o={}; fade=(1-ramp(q,0.,.6),ramp(q,g1,1.)); s3=T_(np.r_[own[:2],0.]).float()
        for z in P[0]:
            v=np.stack([np_(k[z]) for k in P])
            if v.shape[1:]==(3,3): w=T_(v).float(); o[z]=w@rv(sum(rotvec((w[i].T@T_(np_(e[z])).float())[None])*g[:,None] for i,e,g in zip((0,-1),ends,fade))); continue
            turn=z[:3] in('eth','kth') or z=='yaw' or z[:2]=='fy'; w=T_(np.unwrap(v,axis=0) if turn else v).float(); at=3 if z in('pel','cross') else 2 if z[:4]=='ball' else 0; d=[T_(np_(e[z])).float()+(s3[:at] if at and j else 0)-w[-j] for j,e in enumerate(ends)]; d=[(c+math.pi)%(2*math.pi)-math.pi for c in d] if turn else d; o[z]=w+sum(c*(g[:,None] if w.dim()>1 else g) for c,g in zip(d,fade))
        m,M,E=move(a,b,A,B,m,o,t,None,500); f=test(dict(name=id,trim=[0,n-1],fps=FPS,men=[M]),deep=9)[0]; f=f or played(id,m,M); w=flaws(M); c=len(f)*1000+sum(E.values())+4*w['wave']+300*w['hitch']+w['corner']; say.append((round(c),f[:1]))
        if best is None or c<best[0]: best=(c,m,M,f)
    c,m,M,f=best; g=Z.OUT/f'{id}.json'; now=json.load(open(g)) if g.exists() else None; fits=now and max(abs(np_(now['men'][0][i][k])-np_(e[k])-(np_([*now['plan']['shift'][:2],0]) if i else 0)).max() for i,e in((0,A),(-1,B)) for k in('cross','pel'))<.004; take=not fits or c<now['cost']
    if take: json.dump(dict(name=id,cost=c,plan={k:v.tolist() if hasattr(v,'tolist') else v for k,v in m.items()},how=x['how'],faults_text=f,fps=FPS,trim=[0,n-1],men=[M]),open(g,'w'))
    return id,'taken' if take else 'left',say,'old',round(x['cost']),len(x['faults_text']),f'{time.time()-t0:.0f}s'
if __name__=='__main__' and sys.argv[1]=='acts':
    with ProcessPoolExecutor(int(os.environ.get('POOL',8)),mp_context=mp.get_context('spawn')) as P: [print(*r.result(),flush=True) for r in as_completed([P.submit(stroke,(sys.argv[2],x)) for x in sys.argv[3:]])]
elif __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ.get('POOL',8)),mp_context=mp.get_context('spawn')) as P: [print(*r.result(),flush=True) for r in as_completed([P.submit(warm,(sys.argv[1],x)) for x in sys.argv[2:]])]
