"""Put the feet under the body. Run after solve.py (and solvepairs.py): feet.py [set:NAME] [pose or play ...]
A picture says almost nothing about depth, so the solver's feet look right from the front and may be far off to the side of the body.
Here the trunk, arms and sword keep their shape exactly; only ankles, foot directions and knees move, and they keep their place from left to right in the picture.
When the feet come in and the knees would bend more for it, the whole man rises (in a play both men, by the same height, so that every contact stays); not when his point is on the ground.
Wanted: the centre of mass over the line between the feet and well inside them, the left foot to his left, feet 0.2-0.34 m apart across the line to the opponent."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]+'/tools')
import solve as S, balance as B, numpy as np, json, os
from solve import *
ks=list(N); ofs={k:sum(N[j] for j in ks[:i]) for i,k in enumerate(ks)}
IDX=[ofs['aR'],ofs['aR']+1,ofs['aL'],ofs['aL']+1,ofs['fy'],ofs['fy']+1,ofs['kth'],ofs['kth']+1]
pos=lambda x:max(0.,x)      # in res(): a leg longer than .8215 m is so straight that the rig no longer reaches the ankle
def width(g):
    """allowed distance of the left foot to his left of the right one, across the line to the opponent"""
    if abs(g['opp'])<.5: return -.35,.35                       # faces the viewer: the feet stand apart along the picture
    d=abs(np.degrees(np.arctan2(np.sin(rad(g['yaw'][0])-np.sign(g['opp'])*np.pi/2),np.cos(rad(g['yaw'][0])-np.sign(g['opp'])*np.pi/2))))
    return (.20,.34) if d<30 else (.18,.34)
def clash(r,T,o=None,To=None):
    """distances of this man's legs from his sword, forearms and each other, and from the other man's sword and legs: (distance, wanted)"""
    L=[]; v=lambda k:T(r[k])
    for s in 'RL':
        hi,kn,an,to=(v(k+s) for k in('hi','kn','an','to'))
        L+=[(segd(hi,kn,v('pommel'),v('tip')),.115),(segd(kn,an,v('pommel'),v('tip')),.08),(segd(an-Z*.03,to,v('cross'),v('tip')),.07)]
        for q in 'RL': L+=[(segd(hi*.5+kn*.5,kn,v('el'+q),v('wr'+q)),.15),(np.linalg.norm(v('ha'+q)-kn),.15),(segd(hi,kn,v('ha'+q),v('ha'+q)+Z*1e-4),.125)]
    L+=[(segd(v('knR'),v('anR'),v('knL'),v('anL')),.13),(segd(v('anR'),v('toR'),v('anL'),v('toL')),.13)]
    if o is not None:
        w=lambda k:To(o[k])
        for s in 'RL':
            for a,b,ra in(('hi','kn',.09),('kn','an',.066),('an','to',.05)):
                L.append((segd(v(a+s),v(b+s),w('cross'),w('tip')),ra+.015))
                for q in 'RL':
                    for c,d,rb in(('kn','an',.066),('an','to',.05)): L.append((segd(v(a+s),v(b+s),w(c+q),w(d+q)),ra+rb))
    return L
IZ=[ofs['pel']+2,ofs['sw']+2]
def bend(h,k,a): u,v=unit(k-h),unit(a-k); return np.arccos(np.clip(u@v,-1,1))
def drawn(g,s): p=g['px']; return bend(*(np.array(p[k],float) for k in('pel','kn'+s,'an'+s)))
def men(x,P0,G,names,off):
    out=[]; R_=[]
    for i,n in enumerate(names): p=P0[i].copy(); p[IDX]=x[8*i:8*i+8]; p[IZ]+=x[-1]; R_.append((p,*fk(p,G[n])))
    for (p,r,q),n in zip(R_,names): _,_,_=0,0,0; r['lf']=q['lf']; Rh,_,_=headrot(G[n],r); r['headj']=r['neck']+unit(r['Rch']@Z+Rh@Z)*(HEADJ-NECK); r['head']=r['headj']+Rh@Z*(HEADC-HEADJ)
    I=lambda p:np.asarray(p); Rz=rz(off[2]) if off is not None else None; W=lambda p:Rz@np.asarray(p)+np.r_[off[:2],0]
    Ts=[I,W]; return [(r,q,clash(r,Ts[i],R_[1-i][1] if len(names)>1 else None,Ts[1-i])) for i,(p,r,q) in enumerate(R_)]
def res(x,P0,G,names,off,base):
    out=[]; M_=men(x,P0,G,names,off)
    out+=[x[-1]*(400 if any(G[n].get('ground') for n in names) else min(G[n].get('feetup',25) for n in names)),pos(-x[-1])*400]
    for i,n in enumerate(names):
        r,q,cl=M_[i]; r0,q0,cl0=base[i]; g=G[n]; lo,hi=width(g); sd=np.sign(g['opp'] or 1); t=lambda v,w:out.append(v*w)
        m,of,_,_,c=B.margin(r,g.get('lifted',{})); w=(r['anL']-r['anR'])[1]*sd; w0=np.clip((r0['anL']-r0['anR'])[1]*sd,lo+.02,hi-.02)
        t(of,100); t(pos(.08-m),40); t(pos(lo-w)+pos(w-hi),80); t(w-w0,8)
        for k,s in enumerate('RL'):
            t(r['an'+s][0]-r0['an'+s][0],g.get('feetx',60)); t(q['fy'][k]-q0['fy'][k],4); t(q['kth'][k]-q0['kth'][k],2); t(pos(abs(q['kth'][k])-.6),10); t(pos(np.linalg.norm(r['hi'+s]-r['an'+s])-.8215),1500); t((r['kn'+s]-r0['kn'+s])[0],4); be,b0,bd=bend(r['hi'+s],r['kn'+s],r['an'+s]),bend(r0['hi'+s],r0['kn'+s],r0['an'+s]),drawn(g,s); t(pos(be-max(b0,bd+rad(5))),20); t(pos(min(b0,bd)-rad(4)-be),20)
            pf=r['Rpel']@-Y; d=(-1,1)[k]*(q['fy'][k]-np.arctan2(pf[0],-pf[1])); t(pos(d-rad(80))+pos(-rad(10)-d),6)
        for (a,w_),(a0,_) in zip(cl,cl0): t(pos(min(w_,max(a0,.03))-a),90)      # no closer than it was, or than it needs to be
    return np.array(out)
def run(a):
    names,P0,off=a; G=S.G; P0=[np.r_[p,np.zeros(sum(N.values())-len(p))] for p in P0]
    for p,n in zip(P0,names):
        for i,s in enumerate('RL'):
            if s in G[n].get('heel',''): p[ofs['lf']+i]=-rad(G[n].get('heelup',18))
    x0=np.r_[np.concatenate([p[IDX] for p in P0]),0.]; base=men(x0,P0,G,names,off); best=None
    for j in range(6):
        x=x0.copy(); rng=np.random.default_rng(j)
        for i,n in enumerate(names):
            r=base[i][0]; lo,hi=width(G[n]); c=B.com(r)[1]; sd=np.sign(G[n]['opp'] or 1); w=(lo+hi)/2*sd
            if j%2: x[8*i+1],x[8*i+3]=c-w/2,c+w/2
            x[8*i:8*i+8]+=rng.normal(0,1,8)*(0,.03,0,.03,.1,.1,.15,.15)*(j>1)
        s=least_squares(res,x,args=(P0,G,names,off,base),loss='soft_l1',f_scale=1.5,max_nfev=150); best=s if best is None or s.cost<best.cost else best
    for i,p in enumerate(P0): p[IDX]=best.x[8*i:8*i+8]; p[IZ]+=best.x[-1]
    return names,P0,best.cost
if __name__=='__main__':
    from multiprocessing import Pool
    H=S.H; G=S.G; f=H+'/params_pairs.json'; f=f if os.path.exists(f) else H+'/params.json'; D=json.load(open(f)); PJ=json.load(open(H+'/pairs.json')) if os.path.exists(H+'/pairs.json') else {}
    FL=json.load(open(H+'/flips.json')) if os.path.exists(H+'/flips.json') else {}
    for n in FL:
        if n in G and G[n].get('Lz'): G[n]['flip']=FL[n]
    jobs=[((p+'_A',p+'_B'),[np.array(D[p+'_A']),np.array(D[p+'_B'])],PJ[p]) for p in PJ if not S.NAMES or p in S.NAMES]
    jobs+=[((n,),[np.array(D[n])],None) for n in G if n in D and not(n[-2:] in('_A','_B') and n[:-2] in PJ) and (not S.NAMES or n in S.NAMES)]
    jobs=[j for j in jobs if j[0][0] not in S.HELD]; S.HELD and print('changed by hand, left alone:',*sorted(S.HELD))
    with Pool(8) as po: R=po.map(run,jobs,chunksize=1)
    for names,P,c in R:
        for n,p in zip(names,P):
            r0,q0=fk(np.r_[D[n],np.zeros(len(p)-len(D[n]))],G[n]); r,q=fk(p,G[n]); D[n]=list(p)
            print(f"{n:20s} cost {c:5.1f} | right foot moved across the picture {(r['anR']-r0['anR'])[0]*100:5.1f} in depth {(r['anR']-r0['anR'])[1]*100:5.1f} | left {(r['anL']-r0['anL'])[0]*100:5.1f} {(r['anL']-r0['anL'])[1]*100:5.1f} cm | turned {np.degrees(q['fy']-q0['fy']).round()} | raised {(r['pel']-r0['pel'])[2]*100:.1f} cm | out of reach {r['kovR']*1000:.0f} {r['kovL']*1000:.0f} mm")
    json.dump(D,open(f,'w')); import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()): out={n:report(n,np.array(D[n])) for n in G if n in D}
    json.dump({n:dump(n,*v) for n,v in out.items()},open(H+'/poses.json','w')); overlay(out)
