"""Two-figure plays: refine both men and where they stand together, so that the swords meet and the hit lands as drawn.
solvepairs.py set:NAME  (after solve.py set:NAME). Writes the refined poses plus pairs.json (dx, dy, turn of the second man)."""
import solve as S, numpy as np, json, sys
from solve import *
# besides the bind, what A's sword reaches on B: joint, distance of the sword axis from the joint, 'tip' or 'blade'
HIT={'FP_FaceThrust':('facef',.008,'tip'),'FP_VillanoThrust':('chestf',.008,'tip'),'MA_ZwerchCaught':('head',.25,'tip'),
 'MA_Schielhauw':('head',.126,'tip'),'MA_PrellhauwDouble':('head',.115,'blade'),'MA_PrellhauwSingle':('head',.108,'blade'),'MA_Zwerch':('neckm',.062,'blade'),'MA_Windthauw':('headup',.05,'tip'),
 'M3_Winden':('head',.105,'blade'),'M3_Kurzhau':('head',.108,'blade')}
BEYOND=('MA_PrellhauwDouble','MA_PrellhauwSingle','MA_Zwerch','M3_Kurzhau','M3_Winden')   # the blade reaches past what it hits
# drawn on the viewer's side of: the head, or a forearm
FRONT={'MA_PrellhauwDouble':('headj','head'),'MA_PrellhauwSingle':('headj','head'),'M3_Kurzhau':('headj','head')}
# who is in front where the swords meet, read off the enlarged pictures (user's review): what of B the blade of A meets, +1 A on the viewer's side / -1 A behind,
# distance of the axes, and where on A's blade and on B's blade or forearm (None = from the landmarks)
BL_=('cross','tip'); MEET={'MA_Windthauw':(('elR','wrR'),1,.050,.46,.85),'MA_PrellhauwDouble':(BL_,1,.013,.22,.08),'MA_PrellhauwSingle':(BL_,1,.013,.25,.04),'MA_Zwerch':(BL_,-1,.006,.52,.21),
 'MA_ZwerchCaught':(BL_,-1,.006,.46,.24),'MA_ZwerchCircle':(('elR','wrR'),-1,.052,.33,.58),'FP_FaceThrust':(BL_,1,.032,.51,.05),'FP_CrossMid':(BL_,1,.006,None,None),'FP_VillanoCover':(BL_,-1,.006,None,None),
 'M3_Krumphau':(BL_,1,.032,.13,.04),'M3_Unterhau':(BL_,-1,.015,.18,.31),'M3_Schnitt':(('elL','wrL'),1,.050,.19,.88),'M3_Winden':(BL_,1,.015,.25,.28),'M3_Kurzhau':(BL_,1,.026,.32,.04),'M3_Fehlen':(('elL','wrL'),1,.050,.19,.92)}
STRONG={'FP_FaceThrust':(12,80),'M3_Krumphau':(40,40),'M3_Winden':(40,60),'M3_Kurzhau':(12,40),'M3_Schnitt':(25,40),'M3_Fehlen':(40,40)}      # how firmly the meeting points on A and B are held (default 12)
LEVEL={'M3_Kurzhau':.02,'M3_Winden':-.04}      # blade this far above the middle of the head where it passes
FARSIDE=('M3_Winden',)      # the blade passes the head on the side away from the viewer
# B's blade lies in the corner between A's lower crossguard arm and A's blade: place on the arm (metres from the middle), distance of the axes toward A's point, place on B's blade
CORNER={'M3_Krumphau':(.056,.0135,.125)}
AWAY={'M3_Krumphau':(.40,.28),'M3_Winden':(.19,.13)}      # B's blade stays this far from the axis of A's trunk and from A's shoulders
WIDER={'M3_Winden':.08,'M3_Krumphau':0}      # the distance between the men is held firmly, this much wider than drawn (Winden: the plate shortens the blades)
SIDE={'M3_Winden':-.12}      # B stands this far toward the viewer (negative) or away from him
ONHEAD=('FP_LegSlip','FP_CutBehind')     # fendente: the edge comes down on the crown, not the flat on the side
def signed(a0,a1,b0,b1):
    """distance of two axes, positive when the first lies on the viewer's side (and above) of the second"""
    n=unit(np.cross(a1-a0,b1-b0)); n=n if n@np.array([0,-1,.35])>0 else -n; return (a0-b0)@n
def seg2(a,b,c,d):
    u,v,w=b-a,d-c,a-c; A,B,C,D,E=u@u,u@v,v@v,u@w,v@w; den=A*C-B*B
    s=np.clip((B*E-C*D)/den if den>1e-9 else 0,0,1); t=np.clip((B*s+E)/C,0,1); s=np.clip((B*t-D)/A,0,1); return s,t,(a+u*s)-(c+v*t)
def line2(a,b,c,d):
    u,v,w=b-a,d-c,a-c; A,B,C,D,E=u@u,u@v,v@v,u@w,v@w; den=max(A*C-B*B,1e-4); return (B*E-C*D)/den,(A*E-B*D)/den
def plate(ga,gb):
    q=lambda g,k:np.array(g['px'][k],float); ca,ta,cb,tb=q(ga,'cross'),q(ga,'tip'),q(gb,'cross'),q(gb,'tip')
    st=np.linalg.solve(np.c_[ta-ca,cb-tb],cb-ca); return np.clip(st,.02,1) if (-.15<st[0]<1.02 and -.15<st[1]<1.02) else None
CUR=None
def foreign(out,a,b,T,hit):
    """sword of a against body of b; T maps a's world into b's"""
    c,t_=T(a['cross']),T(a['tip']); P_=seg(T(a['pommel']),t_,24); cc=b['C']([0,.005,.40]); hg=lambda x,w:out.append(max(0,x)*w)
    for p in P_[:-1] if hit else P_:
        hg(1-ell(p,b['head'],b['Rhead'],np.array([.094,.117,.142])),14); hg(1-ell(p,cc,b['Rch'],np.array([.165,.118,.20])+(.012 if MEET.get(CUR) else 0)),40 if MEET.get(CUR) else 14); hg(1-ell(p,b['neck']+b['Rch']@Z*.04,b['Rch'],np.array([.062,.062,.07])),14); hg(1-ell(p,b['pel']+b['Rpel']@Z*.06,b['Rpel'],np.array([.165,.115,.15])),14)
    for s in 'RL':
        for x,y,r_ in((b['sh'+s],b['el'+s],.068),(b['el'+s],b['wr'+s],.052),(b['hi'+s],b['kn'+s],.092),(b['kn'+s],b['an'+s],.066),(b['wr'+s],b['ha'+s],.058)): hg(r_-segd(x,y,c,t_),60)
def joint(p,pair,G,full=False):
    global CUR; CUR=pair; ga,gb=G[pair+'_A'],G[pair+'_B']; n=(len(p)-3)//2; pa,pb,v=p[:n],p[n:2*n],p[2*n:]
    oa,ob=resid(pa,ga),resid(pb,gb); a,_,_=resid(pa,ga,True); b,_,_=resid(pb,gb,True); b['neckm']=(b['neck']+b['headj'])/2; b['chestf']=b['C']([0,-.118,.41]); b['facef']=b['head']+b['Rhead']@np.array([0,-.102,-.07]); b['headup']=b['head']+Z*.2+Y*-.05; Rz=rz(v[2]); off=np.array([v[0],v[1],0]); toW=lambda q:Rz@q+off; toB=lambda q:Rz.T@(q-off)
    qa,qb=split(pa),split(pb); dx0=qb['cam'][1]*np.exp(qb['cam'][0])-qa['cam'][1]*np.exp(qa['cam'][0]); out=[(v[0]-dx0-WIDER.get(pair,0))*(14 if pair=='M3_Fehlen' else 25 if pair in WIDER else 4),(v[1]-SIDE.get(pair,0))*(8 if pair in SIDE else 3),v[2]*2.5]; st=plate(ga,gb); info=[]
    m=MEET.get(pair)
    if pair in CORNER:
        be,ds,t0=CORNER[pair]; ex=a['Rs'][:,0]; qd=ex if ex[2]<0 else -ex; ax=a['Rs'][:,2]; b0,b1=toW(b['cross']),toW(b['tip']); s,t=line2(a['cross'],a['cross']+qd,b0,b1); g_=(b0+(b1-b0)*t)-(a['cross']+qd*s); of=np.linalg.norm(g_)*(1 if g_@ax>0 else -1)
        out+=[(s-be)*250,(of-ds)*250,(t-t0)*40]; info.append(f'on the crossguard {s*1000:.0f} mm from the middle, {of*1000:.0f} mm toward the point, at {t:.2f} of his blade')
    elif m:
        (k0,k1),sg,ds,s0,t0=m
        if s0 is None: s0,t0=st
        b0,b1=toW(b[k0]),toW(b[k1]); s,t,d=seg2(a['cross'],a['tip'],b0,b1); sd=signed(a['cross'],a['tip'],b0,b1)
        if pair[:3]=='M3_': s,t=line2(a['cross'],a['tip'],b0,b1)      # not clipped, so that the solver can come back from beyond an end
        w_,v_=STRONG.get(pair,(12,12)); out+=[(sd-sg*ds)*250,(np.linalg.norm(d)-ds)*120,(s-s0)*w_,(t-t0)*v_]; info.append(f'meets {k0}-{k1} at {s:.2f}/{t:.2f} (picture {s0:.2f}/{t0:.2f}), {"in front" if sd>0 else "behind"} by {abs(sd)*1000:.0f} mm, wanted {"in front" if sg>0 else "behind"}')
    elif st is not None:
        s,t,d=seg2(a['cross'],a['tip'],toW(b['cross']),toW(b['tip'])); g=np.linalg.norm(d); out+=[(g-.006)*250,(s-st[0])*12,(t-st[1])*12]; info.append(f'bind at {s:.2f}/{t:.2f} (plate {st[0]:.2f}/{st[1]:.2f}), axes {g*1000:.0f} mm apart')
    if pair in AWAY:
        b0,b1=toW(b['cross']),toW(b['tip']); c1=segd(b0,b1,a['pel'],a['neck']); c2=min(segd(b0,b1,a['sh'+x_],a['sh'+x_]+Z*1e-4) for x_ in 'RL'); out+=[max(0,AWAY[pair][0]-c1)*80,max(0,AWAY[pair][1]-c2)*80]; info.append(f'his blade {c1*100:.0f} cm from the trunk axis, {c2*100:.0f} cm from the shoulder')
    h=HIT.get(pair)
    if h:
        q=toW(b[h[0]]); g=np.linalg.norm(a['tip']-q) if h[2]=='tip' else np.linalg.norm(seg2(a['cross'],a['tip'],q,q+1e-5)[2]); out.append((g-h[1])*200)
        if pair in BEYOND: sb=seg2(a['cross'],a['tip'],q,q+1e-5)[0]; out.append(max(0,sb-.90)*60); info.append(f'contact at {sb:.2f} of the blade')
        if pair in FARSIDE: hy_=(a['cross']+(a['tip']-a['cross'])*seg2(a['cross'],a['tip'],q,q+1e-5)[0]-q)[1]; out+=[max(0,.085-hy_)*120,(sb-.72)*8]; info.append(f'on the far side of the head by {hy_*1000:.0f} mm')
        if pair in LEVEL: hz=(a['cross']+(a['tip']-a['cross'])*seg2(a['cross'],a['tip'],q,q+1e-5)[0]-q)[2]; out.append((hz-LEVEL[pair])*60); info.append(f'blade {hz*1000:.0f} mm above the middle of the head')
        info.append(f'{h[2]} to {h[0]} {g*1000:.0f} mm (wanted {h[1]*1000:.0f})')
    if pair in ONHEAD:     # axis of A's blade passes over the crown, in the middle, long edge down
        q=toW(b['head']); s,_,d=seg2(a['cross'],a['tip'],q,q+1e-5); u=unit(a['tip']-a['cross']); up=unit(Z-u*(u@Z)); lat=np.cross(u,up)
        out+=[(d@up-.143)*200,(d@lat)*150,(1-a['Rs'][:,0]@-up)*10,max(0,s-.93)*60,max(0,.72-s)*60]; info.append(f'blade {d@up*1000:.0f} mm above the middle of the head, {d@lat*1000:.0f} mm to the side, edge down {a["Rs"][:,0]@-up:.2f}, at {s:.2f} of the blade')
    f_=FRONT.get(pair)
    if f_: d=seg2(a['cross'],a['tip'],toW(b[f_[0]]),toW(b[f_[1]]))[2]; out.append(max(0,d[1]+.045)*120); info.append(f'in front of {f_[1]} by {-d[1]*1000:.0f} mm')
    foreign(out,a,b,toB,(h and h[2]=='tip') or pair in ONHEAD); foreign(out,b,a,toW,False)
    for x in('R','L'):       # bodies stay apart
        for y in('R','L'):
            for i,j,r_ in(('el','wr',.11),('kn','an',.13)): out.append(max(0,r_-segd(a[i+x],a[j+x],toW(b[i+y]),toW(b[j+y])))*40)
    if full: return a,b,v,dx0,info
    return np.r_[oa,ob,out]
def run(pair):
    G=S.G; D=json.load(open(S.H+('/params_pairs.json' if S.WARM else '/params.json'))); pa,pb=np.array(D[pair+'_A']),np.array(D[pair+'_B']); full_=sum(N.values()); pa,pb=(np.r_[x,np.zeros(full_-len(x))] for x in(pa,pb)); qa,qb=split(pa),split(pb); dx0=qb['cam'][1]-qa['cam'][1]; best=None
    if S.REGRIP: pa,pb=S.regrip(pa,G[pair+'_A']),S.regrip(pb,G[pair+'_B'])
    if S.WARM:
        x0=np.r_[pa,pb,json.load(open(S.H+'/pairs.json'))[pair]]; rng=np.random.default_rng(1)
        for k in range(3):      # small nudges: a start on the edge of a constraint can stop the solver where it stands
            r=least_squares(joint,x0+rng.normal(0,1,len(x0))*.005*k,args=(pair,G),loss='soft_l1',f_scale=1.5,max_nfev=90); best=r if best is None or r.cost<best.cost else best
        return pair,best.x,best.cost
    for dy in(-.18,0,.18):
        for w in(-.15,.15):
            r=least_squares(joint,np.r_[pa,pb,dx0,dy,w],args=(pair,G),loss='soft_l1',f_scale=1.5,max_nfev=45)
            if best is None or r.cost<best.cost: best=r
    return pair,best.x,best.cost
if __name__=='__main__':
    from multiprocessing import Pool
    ps=[n[:-2] for n in S.G if n.endswith('_A') and n[:-2]+'_B' in S.G and (not S.NAMES or n[:-2] in S.NAMES)]
    ps=[p for p in ps if p not in S.HELD]; S.HELD and print('changed by hand, left alone:',*sorted(S.HELD))
    with Pool(8) as po: R=po.map(run,ps,chunksize=1)
    q_=S.H+'/params_pairs.json'; D=json.load(open(q_ if os.path.exists(q_) else S.H+'/params.json')); f=S.H+'/pairs.json'; PJ=json.load(open(f)) if os.path.exists(f) else {}
    for pair,x,c in R:
        a,b,v,dx0,info=joint(x,pair,S.G,True); n=(len(x)-3)//2; D[pair+'_A'],D[pair+'_B']=list(x[:n]),list(x[n:2*n]); PJ[pair]=list(v); print(pair,f'cost {c:.1f} apart {v[0]:.2f} (plate {dx0:.2f}) dy {v[1]:.2f} turn {np.degrees(v[2]):.0f}',*info,sep=' | ')
    json.dump(PJ,open(f,'w')); json.dump(D,open(S.H+'/params_pairs.json','w')); res={n:report(n,np.array(D[n])) for n in S.G if n in D}
    json.dump({n:dump(n,*w) for n,w in res.items()},open(S.H+'/poses.json','w')); overlay(res)
