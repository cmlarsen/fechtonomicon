"""Give a solved pose joints a human can have, and stay as near as possible to the approved one. repair.py [set:NAME] [pose or play ...] [try]
Arms, trunk, legs, sword and (in a play) both men are solved together: the picture and the contacts as in solve.py and solvepairs.py, the feet under the body as in feet.py, and every joint inside limits.py.
The old pose pulls back, firmly in the plane of the picture, weakly in depth, which the picture does not show. The arms start from several swings of the elbow, because an elbow on the wrong side does not come back by itself. A pose that fails after a nudge of a quarter of a degree sits on the seam of an angle and is taken last.
Runs after all other solvers and replaces feet.py for these poses. Without names: every pose with a joint past its limit. try: print only, write nothing."""
import sys; TRY='try' in sys.argv; sys.argv=[a for a in sys.argv if a!='try']+['warm']
import solve as S, feet as F, balance as B, limits as L, numpy as np, json, os
import solvepairs as Q
from solve import *
KEEP=[(k,14,4) for k in('pel','neck','head','shR','shL','anR','anL','toR','toL','cross','tip')]+[('knR',10,2),('knL',10,2),('elR',5,.5),('elL',5,.5),('wrR',10,3),('wrL',10,3)]
full=sum(N.values()); pad=lambda p:np.r_[np.asarray(p,float),np.zeros(full-len(p))]; pos=lambda x:max(0.,x)
FL=json.load(open(S.H+'/flips.json')) if os.path.exists(S.H+'/flips.json') else {}
for n in FL:
    if n in S.G and S.G[n].get('Lz') and S.G[n].get('flip') is None: S.G[n]['flip']=FL[n]
def body(p,g):
    r,q=fk(p,g); Rh,_,_=headrot(g,r); r['Rhead']=Rh; r['headj']=r['neck']+unit(r['Rch']@Z+Rh@Z)*(HEADJ-NECK); r['head']=r['headj']+Rh@Z*(HEADC-HEADJ); r['lf']=q['lf']; return r,q
def faults(r): return {k:round(x) for k,x in L.angles(r).items() if k.split('.')[0] in L.LIMIT and not L.LIMIT[k.split('.')[0]][0]-.5<=x<=L.LIMIT[k.split('.')[0]][1]+.5}
def cost(x,names,base,pair):
    G=S.G; k=len(names); P=[x[i*full:(i+1)*full] for i in range(k)]; off=x[k*full:]; out=list(Q.joint(x,pair,G) if pair else resid(P[0],G[names[0]])); M=[body(p,G[n]) for p,n in zip(P,names)]
    if pair: Rz=rz(off[2]); d=np.r_[off[:2],0]; T=[lambda v:np.asarray(v),lambda v:Rz@np.asarray(v)+d]; out+=list((off-base[2])*(12,12,6))
    else: T=[lambda v:np.asarray(v)]
    for i,n in enumerate(names):
        r,q=M[i]; r0,q0=base[0][i]; g=G[n]; out+=[e*90 for e in L.beyond(r)]; m,of,_,_,_=B.margin(r,g.get('air',{})); out+=[of*100,pos(.07-m)*50]
        lo,hi=F.width(g); sd=np.sign(g['opp'] or 1); w=(r['anL']-r['anR'])[1]*sd; out.append((pos(lo-w)+pos(w-hi))*60)
        for (a,w_),(a0,_) in zip(F.clash(r,T[i],M[1-i][0] if pair else None,T[1-i] if pair else None),base[1][i]): out.append(pos(min(w_,max(a0,.03))-a)*90)
        for key,wx,wy in KEEP: d_=r[key]-r0[key]; out+=[d_[0]*wx,d_[1]*wy,d_[2]*wx]
        out+=list((r['Rs'][:,0]-r0['Rs'][:,0])*3)
        for s,o in('RL','LR'): out+=[pos(.088-segd(r['el'+s],r['wr'+s],r['wr'+o],r['ha'+o]))*150,pos(.100-segd(r['sh'+s],r['el'+s],r['el'+o],r['wr'+o]))*120]
        out+=[pos(.106-segd(r['shR']*.4+r['elR']*.6,r['elR'],r['shL']*.4+r['elL']*.6,r['elL']))*150,pos(.094-segd(r['elR'],r['wrR'],r['elL'],r['wrL']))*120]
        for s in 'RL': out.append(pos(np.linalg.norm(r['hi'+s]-r['an'+s])-.8215)*1500)
    return np.array(out)
def bad_arms(r): f=faults(r); return [s for s in 'RL' if any(k.endswith('.'+s) and k.split('.')[0] in('shoulder_turn','shoulder_back','shoulder_across','forearm_turn','wrist_bend','wrist_side','elbow') for k in f)]
def job(a):
    names,P0,off,j=a; G=S.G; pair=names[0][:-2] if len(names)>1 else None; base0=[body(p,G[n]) for p,n in zip(P0,names)]
    if pair: Rz=rz(off[2]); d=np.r_[off[:2],0]; T=[lambda v:np.asarray(v),lambda v:Rz@np.asarray(v)+d]
    else: T=[lambda v:np.asarray(v)]
    base=(base0,[F.clash(base0[i][0],T[i],base0[1-i][0] if pair else None,T[1-i] if pair else None) for i in range(len(names))],np.array(off) if pair else None)
    x=np.concatenate(P0+([np.array(off)] if pair else [])); rng=np.random.default_rng(j); swing=(0,.7,-.7,1.4,-1.4,2.4,-2.4,3.1)[j%8]
    for i in range(len(names)):
        for s in bad_arms(base0[i][0]): x[i*full+IE+'RL'.index(s)]+=swing*(1 if s=='R' else -1)
    x+=rng.normal(0,1,len(x))*(.004 if j else 0)
    try: r=least_squares(cost,x,args=(names,base,pair),loss='soft_l1',f_scale=1.5,max_nfev=70 if pair else 150)
    except Exception as e: return names,None,1e9,j,repr(e)
    k=len(names); edge=any(faults(body(r.x[i*full:(i+1)*full]+rng.normal(0,1,full)*.004,G[n])[0]) for i,n in enumerate(names) for _ in range(12)) and not any(faults(body(r.x[i*full:(i+1)*full],G[n])[0]) for i,n in enumerate(names))
    return names,r.x,r.cost+1000*edge,j,''
if __name__=='__main__':
    from multiprocessing import Pool
    H=S.H; G=S.G; f=H+'/params_pairs.json'; f=f if os.path.exists(f) else H+'/params.json'; D=json.load(open(f)); PJ=json.load(open(H+'/pairs.json')) if os.path.exists(H+'/pairs.json') else {}
    men=[((p+'_A',p+'_B'),PJ[p]) for p in PJ]+[((n,),None) for n in G if n in D and not(n[-2:] in('_A','_B') and n[:-2] in PJ)]; J=[]
    for names,off in men:
        if any(n in S.HELD for n in names): continue
        if S.NAMES and not {*names,names[0][:-2]}&set(S.NAMES): continue
        P0=[pad(D[n]) for n in names]
        if S.NAMES or any(faults(body(p,G[n])[0]) for p,n in zip(P0,names)): J+=[(names,P0,off,j) for j in range(8)]
    best={}; left={}
    with Pool(int(os.environ.get('POOL',12))) as po:
        for names,x,c,j,e in po.imap_unordered(job,J,chunksize=1):
            e and print(names,j,e); left[names]=left.get(names,0)+1
            if x is not None and c<best.get(names,(1e9,))[0]: best[names]=(c,x,j)
            if left[names]<8: continue
            c,x,j=best[names]
            for i,n in enumerate(names):
                r0,q0=body(pad(D[n]),G[n]); r,q=body(x[i*full:(i+1)*full],G[n]); mv=lambda ks,ax:max((np.linalg.norm((r[k]-r0[k])[ax])*100,k) for k in ks); ks=[k for k,*_ in KEEP]; a,b=mv(ks,[0,2]),mv(ks,[1]); D[n]=list(x[i*full:(i+1)*full])
                print(f'{n:22s} cost {c:6.1f} start {j} | before {faults(r0)} | after {faults(r) or "none"} | moved in the picture {a[0]:.1f} cm {a[1]}, in depth {b[0]:.1f} cm {b[1]} | mass {B.margin(r,G[n].get("air",{}))[1]*100:.1f} cm off the foot line',flush=True)
            if len(names)>1: PJ[names[0][:-2]]=list(x[len(names)*full:]); print('      ',*Q.joint(x,names[0][:-2],G,True)[4],sep=' | ',flush=True)
    if not TRY:
        json.dump(D,open(f,'w')); PJ and json.dump(PJ,open(H+'/pairs.json','w')); import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()): out={n:report(n,np.array(D[n])) for n in G if n in D}
        json.dump({n:dump(n,*v) for n,v in out.items()},open(H+'/poses.json','w'))
