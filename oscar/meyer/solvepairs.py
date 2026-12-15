"""Two-figure plays: refine both men and where they stand together, so that the swords meet and the hit lands as drawn.
solvepairs.py set:NAME  (after solve.py set:NAME). Writes the refined poses plus pairs.json (dx, dy, turn of the second man)."""
import solve as S, numpy as np, json, sys
from solve import *
# besides the bind, what A's sword reaches on B: joint, distance of the sword axis from the joint, 'tip' or 'blade'
HIT={'FP_FaceThrust':('neckm',.058,'tip'),'FP_VillanoThrust':('chestf',.008,'tip'),'FP_LegSlip':('head',.105,'blade'),'FP_CutBehind':('head',.112,'blade'),
 'MA_Schielhauw':('head',.118,'tip'),'MA_PrellhauwDouble':('head',.108,'blade'),'MA_PrellhauwSingle':('head',.108,'blade'),'MA_Zwerch':('neckm',.062,'blade'),'MA_Windthauw':('headup',.05,'tip')}
BEYOND=('FP_LegSlip','MA_PrellhauwDouble','MA_PrellhauwSingle','MA_Zwerch')   # the blade reaches past what it hits
# drawn on the viewer's side of: the head, or a forearm
FRONT={'MA_PrellhauwDouble':('headj','head'),'MA_PrellhauwSingle':('headj','head'),'FP_LegSlip':('headj','head'),'MA_Windthauw':('elR','wrR')}
def seg2(a,b,c,d):
    u,v,w=b-a,d-c,a-c; A,B,C,D,E=u@u,u@v,v@v,u@w,v@w; den=A*C-B*B
    s=np.clip((B*E-C*D)/den if den>1e-9 else 0,0,1); t=np.clip((B*s+E)/C,0,1); s=np.clip((B*t-D)/A,0,1); return s,t,(a+u*s)-(c+v*t)
def plate(ga,gb):
    q=lambda g,k:np.array(g['px'][k],float); ca,ta,cb,tb=q(ga,'cross'),q(ga,'tip'),q(gb,'cross'),q(gb,'tip')
    st=np.linalg.solve(np.c_[ta-ca,cb-tb],cb-ca); return np.clip(st,.02,1) if (-.15<st[0]<1.02 and -.15<st[1]<1.02) else None
def foreign(out,a,b,T,hit):
    """sword of a against body of b; T maps a's world into b's"""
    c,t_=T(a['cross']),T(a['tip']); P_=seg(T(a['pommel']),t_,24); cc=b['C']([0,.005,.40]); hg=lambda x,w:out.append(max(0,x)*w)
    for p in P_[:-1] if hit else P_:
        hg(1-ell(p,b['head'],b['Rhead'],np.array([.094,.117,.142])),14); hg(1-ell(p,cc,b['Rch'],np.array([.165,.118,.20])),14); hg(1-ell(p,b['neck']+b['Rch']@Z*.04,b['Rch'],np.array([.062,.062,.07])),14); hg(1-ell(p,b['pel']+b['Rpel']@Z*.06,b['Rpel'],np.array([.165,.115,.15])),14)
    for s in 'RL':
        for x,y,r_ in((b['sh'+s],b['el'+s],.060),(b['el'+s],b['wr'+s],.052),(b['hi'+s],b['kn'+s],.092),(b['kn'+s],b['an'+s],.066),(b['wr'+s],b['ha'+s],.045)): hg(r_-segd(x,y,c,t_),60)
def joint(p,pair,G,full=False):
    ga,gb=G[pair+'_A'],G[pair+'_B']; n=(len(p)-3)//2; pa,pb,v=p[:n],p[n:2*n],p[2*n:]
    oa,ob=resid(pa,ga),resid(pb,gb); a,_,_=resid(pa,ga,True); b,_,_=resid(pb,gb,True); b['neckm']=(b['neck']+b['headj'])/2; b['chestf']=b['C']([0,-.118,.41]); b['headup']=b['head']+Z*.2+Y*-.05; Rz=rz(v[2]); off=np.array([v[0],v[1],0]); toW=lambda q:Rz@q+off; toB=lambda q:Rz.T@(q-off)
    qa,qb=split(pa),split(pb); dx0=qb['cam'][1]*np.exp(qb['cam'][0])-qa['cam'][1]*np.exp(qa['cam'][0]); out=[(v[0]-dx0)*4,v[1]*3,v[2]*2.5]; st=plate(ga,gb); info=[]
    if st is not None:
        s,t,d=seg2(a['cross'],a['tip'],toW(b['cross']),toW(b['tip'])); g=np.linalg.norm(d); out+=[(g-.006)*250,(s-st[0])*12,(t-st[1])*12]; info.append(f'bind at {s:.2f}/{t:.2f} (plate {st[0]:.2f}/{st[1]:.2f}), axes {g*1000:.0f} mm apart')
    h=HIT.get(pair)
    if h:
        q=toW(b[h[0]]); g=np.linalg.norm(a['tip']-q) if h[2]=='tip' else np.linalg.norm(seg2(a['cross'],a['tip'],q,q+1e-5)[2]); out.append((g-h[1])*200)
        if pair in BEYOND: sb=seg2(a['cross'],a['tip'],q,q+1e-5)[0]; out.append(max(0,sb-.90)*60); info.append(f'contact at {sb:.2f} of the blade')
        info.append(f'{h[2]} to {h[0]} {g*1000:.0f} mm (wanted {h[1]*1000:.0f})')
    f_=FRONT.get(pair)
    if f_: d=seg2(a['cross'],a['tip'],toW(b[f_[0]]),toW(b[f_[1]]))[2]; out.append(max(0,d[1]+.045)*120); info.append(f'in front of {f_[1]} by {-d[1]*1000:.0f} mm')
    foreign(out,a,b,toB,h and h[2]=='tip'); foreign(out,b,a,toW,False)
    for x in('R','L'):       # bodies stay apart
        for y in('R','L'):
            for i,j,r_ in(('el','wr',.11),('kn','an',.13)): out.append(max(0,r_-segd(a[i+x],a[j+x],toW(b[i+y]),toW(b[j+y])))*40)
    if full: return a,b,v,dx0,info
    return np.r_[oa,ob,out]
def run(pair):
    G=S.G; D=json.load(open(S.H+'/params.json')); pa,pb=np.array(D[pair+'_A']),np.array(D[pair+'_B']); qa,qb=split(pa),split(pb); dx0=qb['cam'][1]-qa['cam'][1]; best=None
    for dy in(-.18,0,.18):
        for w in(-.15,.15):
            r=least_squares(joint,np.r_[pa,pb,dx0,dy,w],args=(pair,G),loss='soft_l1',f_scale=1.5,max_nfev=45)
            if best is None or r.cost<best.cost: best=r
    return pair,best.x,best.cost
if __name__=='__main__':
    from multiprocessing import Pool
    ps=[n[:-2] for n in S.G if n.endswith('_A') and n[:-2]+'_B' in S.G and (not S.NAMES or n[:-2] in S.NAMES)]
    with Pool(8) as po: R=po.map(run,ps,chunksize=1)
    q_=S.H+'/params_pairs.json'; D=json.load(open(q_ if os.path.exists(q_) else S.H+'/params.json')); f=S.H+'/pairs.json'; PJ=json.load(open(f)) if os.path.exists(f) else {}
    for pair,x,c in R:
        a,b,v,dx0,info=joint(x,pair,S.G,True); n=(len(x)-3)//2; D[pair+'_A'],D[pair+'_B']=list(x[:n]),list(x[n:2*n]); PJ[pair]=list(v); print(pair,f'cost {c:.1f} apart {v[0]:.2f} (plate {dx0:.2f}) dy {v[1]:.2f} turn {np.degrees(v[2]):.0f}',*info,sep=' | ')
    json.dump(PJ,open(f,'w')); json.dump(D,open(S.H+'/params_pairs.json','w')); res={n:report(n,np.array(D[n])) for n in S.G if n in D}
    json.dump({n:dump(n,*w) for n,w in res.items()},open(S.H+'/poses.json','w')); overlay(res)
