"""Fits a named right-hand grip on the real hand mesh (handrig.py). The skin itself is measured against the handle: palm, ball of the thumb, web, heel and every finger segment must touch.
gripfit.py handshake|hammer|thumb|pommel|blade|loose      fits the nominal tilt, then walks out over the range; adds to grip_hands.json. "pommel", "blade" (half-sword) and "loose" are the left hand; "loose" goes on from the pommel grip as the hand opens and lies back along the hilt."""
import sys,os,json,numpy as np
from scipy.optimize import least_squares
from body import HANDLE_R
import handrig as hr
from handrig import U,D,N,FN,unit,rot
HD=os.path.dirname(os.path.abspath(__file__)); R=HANDLE_R*.985; CROSS=.0068; rad=np.radians
H=hr.Hand(1); V,W=H.V,H.W; ix=H.names.index; dom=W.argmax(1); NVR=H.NV
def seg(n,lo,hi,c=.35):      # palmar skin of one finger segment
    p,B=H.rest[n]; L=H.len[n]; t=(V-p)@B[:,1]/L; q=V-p; q=q-np.outer(q@B[:,1],B[:,1]); f=n.split('.')[0]; ww=sum(W[:,ix(f'{f}.{i}')] for i in(1,2,3)); return np.where((ww>.6)&(t>lo)&(t<hi)&(NVR@B[:,2]<-c)&(np.abs(dom-ix(n))<9))[0]
Z={f'{f}.{i}':seg(f'{f}.{i}',*((.35,.8),(.2,.8),(.15,.95))[i-1]) for f in FN for i in(1,2,3)}; Z['thumb.3']=seg('thumb.3',.2,.95); Z['thumb.2']=seg('thumb.2',.2,.8,.2)
pal=NVR@N<-.35; x,y,z=V.T
for f in FN: k=H.rest[f'{f}.1'][0]; Z['pad.'+f]=np.where(pal&(np.abs(x-k[0])<.010)&(y>k[1]-.016)&(y<k[1]+.004))[0]
Z['heel.1']=np.where(pal&(x<-.012)&(y>.020)&(y<.038))[0]; Z['heel.2']=np.where(pal&(x<-.012)&(y>.038)&(y<.056))[0]; Z['hollow']=np.where(pal&(np.abs(x+.004)<.010)&(y>.045)&(y<.070))[0]
Z['ball.1']=np.where((W[:,ix('thumb.1')]>.35)&(y<.052)&(NVR@unit([-.45,.55,-.7])>.45))[0]; Z['ball.2']=np.where((W[:,ix('thumb.1')]>.35)&(y>=.052)&(NVR@unit([-.45,.55,-.7])>.45))[0]; Z['web']=np.where((x>.018)&(y>.055)&(y<.095)&(NVR@unit([.3,.6,-.7])>.5)&(W[:,ix('thumb.3')]<.01)&(W[:,ix('index.2')]<.01))[0]
ALL=np.unique(np.concatenate(list(Z.values()))); body=np.where((y>.0)&(dom!=ix('arm')))[0]; SUB=np.unique(np.r_[ALL,body[::2]]); pos=np.full(len(V),-1); pos[SUB]=np.arange(len(SUB)); ZZ={k:pos[v] for k,v in Z.items()}
rf={}
for n in H.len: q=V-H.rest[n][0]; y_=H.rest[n][1][:,1]; t=q@y_/H.len[n]; k=(dom==ix(n))&(t>.3)&(t<.7); rf[n]=float(np.median(np.linalg.norm(q[k]-np.outer(q[k]@y_,y_),axis=1)))
PALMV=pos[np.where((W[:,[ix(f'{f}.{i}') for f in FN for i in(1,2,3)]].sum(1)<.02)&(W[:,ix('thumb.2')]+W[:,ix('thumb.3')]<.3)&(y>.01))[0]]; PALMV=PALMV[PALMV>=0]
# weight, wanted press (m) per zone
FZ={f'{f}.{i}':(400,.0008) for f in FN for i in(1,2,3)}; PZ={'pad.'+f:(300,.0015) for f in FN}
GR=dict(
 handshake=dict(tau=31,lo=19,hi=46,zone={**FZ,**PZ,'heel.1':(150,.0005),'heel.2':(500,.0015),'ball.1':(600,.0020),'web':(500,.0010),'hollow':(120,.0),'thumb.3':(350,.0005),'thumb.2':(100,.0)}),
 hammer=dict(tau=10,lo=0,hi=20,zone={**FZ,**PZ,'heel.2':(350,.0012),'ball.1':(250,.0010),'ball.2':(350,.0015),'web':(500,.0010),'hollow':(250,.0005),'thumb.2':(150,.0)}),
 thumb=dict(tau=28,lo=16,hi=43,zone={**FZ,**PZ,'heel.2':(400,.0015),'ball.1':(80,.0),'ball.2':(120,.0005),'web':(350,.0010),'hollow':(150,.0005),'thumb.3':(500,.0008),'thumb.2':(120,.0)}),
 pommel=dict(tau=28,lo=10,hi=46,zone={**FZ,**PZ,'heel.2':(400,.0015),'ball.1':(250,.0010),'ball.2':(350,.0015),'web':(500,.0010),'hollow':(250,.0005),'thumb.3':(300,.0005),'thumb.2':(150,.0)}),
 blade=dict(tau=10,lo=1,hi=25,zone={**{f'{f}.{i}':((60,.0),(400,.0005),(400,.0005))[i-1] for f in FN for i in(1,2,3)},**{'pad.'+f:(300,.0008) for f in FN},'heel.2':(200,.0),'hollow':(250,.0003),'web':(80,.0)}))
GR['loose']=dict(GR['pommel'],tau=10,lo=-41,hi=10); NATO=dict(index=(.30,.40,.25),middle=(.32,.42,.25),ring=(.36,.45,.25),little=(.40,.45,.25))
opening=lambda g,t: float(np.clip((rad(10)-t)/rad(40),0,1)) if g=='loose' else 0.
NAT=dict(index=(.95,1.30,.60),middle=(1.10,1.35,.65),ring=(1.2,1.30,.65),little=(1.25,1.20,.60))
NATG=dict(hammer=dict(index=(1.15,1.35,.80),middle=(1.20,1.35,.80),ring=(1.25,1.30,.80),little=(1.25,1.20,.80)),blade=dict(index=(1.25,1.6,.8),middle=(1.35,1.6,.8),ring=(1.4,1.55,.8),little=(1.4,1.5,.8)))
def pose(v): return dict({f:v[4*k:4*k+4] for k,f in enumerate(FN)},thumb=v[16:22],cup=v[22:24],swell=v[27:29])
def handle(v,t): ax=rot(U,0)@(np.cos(t)*U+np.sin(t)*D); q=np.sin(t)*U-np.cos(t)*D; ax=unit(ax+np.tan(v[26])*N); return np.array([0,v[24],v[25]]),ax
def rod(p,C,ax): q=p-C; return np.linalg.norm(q-np.outer(q@ax,ax),axis=1)-R
def capsule(o,f,ts=(.1,.35,.6,.85)): return np.array([o[f'{f}.{i}'][0]+o[f'{f}.{i}'][1]@D*H.len[f'{f}.{i}']*(t if i<3 else t*.75) for i in(1,2,3) for t in ts]),np.array([rf[f'{f}.{i}'] for i in(1,2,3) for _ in ts])
def edge(v,g,t):      # direction of the true edge, place of the cross (pommel: place of the hand on the sword)
    C,ax=handle(v,t); q=np.sin(t)*U-np.cos(t)*D
    if g=='thumb': F=np.cos(v[30])*-N+np.sin(v[30])*q; F=unit(F-ax*(F@ax)); return np.cross(F,ax)*np.sign(np.cross(F,ax)@(-N)),v[29]
    if g=='blade': n=unit(N-ax*(N@ax)); d=np.cross(n,ax); a=v[30]-rad(52.5); return np.cos(a)*d+np.sin(a)*n,v[29]      # an edge toward the finger roots, flat on the palm, rolled by up to 22 degrees
    e=-q-N*.25; return unit(e-ax*(e@ax)),v[29]
def parts(v,g,t):
    w=pose(v); C,ax=handle(v,t); P=H.skin(w,SUB); E,cx=edge(v,g,t); d=hr.surface(g,v,C,ax,E,cx,R)(P); s=(P-C)@ax; o=H.fk(w); return w,C,ax,P,d,s,o
def resid(v,g,t,full=False):
    w,C,ax,P,d,s,o=parts(v,g,t); G=GR[g]; op=opening(g,t); e={}; q=unit(np.sin(t)*U-np.cos(t)*D); e['pen']=220*np.maximum(0,-d-.0022)
    for k,(wt,pr) in G['zone'].items():
        wt=wt if k[:4]=='pad.' or k=='hollow' else wt*(1-op)+wt*.04*op
        a=d[ZZ[k]]; m=-.0007*np.log(np.mean(np.exp(-(a-a.min())/.0007)))+a.min(); e[k]=np.array([wt*np.clip(m+pr,-.004,.02),wt*.25*np.mean(np.clip(a,0,.012))])
    cap={f:capsule(o,f) for f in FN+('thumb',)}
    for a,b in zip(FN,FN[1:]):      # side by side: touching, not through each other
        A,ra=cap[a]; B,rb=cap[b]; m=np.linalg.norm(A[:,None]-B[None],axis=2)-(ra[:,None]+rb[None])*.94; mm=m.min(1); e['side.'+b]=np.r_[600*np.minimum(0,mm),(170 if a!='index' else 30)*np.maximum(0,mm[4:])]
    A,ra=cap['thumb']
    for b in('index','middle'): B,rb=cap[b]; m=np.linalg.norm(A[4:,None]-B[None],axis=2)-(ra[4:,None]+rb[None])*.93; e['thumb-'+b]=600*np.minimum(0,m.min(1))
    for f in FN: A,ra=cap[f]; m=np.linalg.norm(P[PALMV][:,None]-A[None,-3:],axis=2)-ra[-3:]*.92; e['tip-'+f]=400*np.minimum(0,m.min(0))
    si=max(((cap['index'][0]-C)@ax)[4:]+cap['index'][1][4:]); T=cap['thumb'][0][-1]; rt=rf['thumb.3']
    E,cx=edge(v,g,t)
    if g=='handshake':      # thumb across the near side, its pad just under the cross beside the index finger
        tg=C+ax*(si-rt)+unit(-N-q*.30)*(R+rt*.95); tg=tg-ax*((tg-C)@ax-(si-rt)); e['thumb']=220*(T-tg)*1.; e['cross']=np.array([300*(cx-si-CROSS)])
    if g in('hammer','blade'):      # thumb closes round the handle and lies on the middle segment of the index finger, near its knuckle
        p,B=o['index.2']; m=p+B@D*H.len['index.2']*.55; tg=m+unit((m-C)-ax*((m-C)@ax)+(-N)*.010+ax*.006)*(rf['index.2']+rt)*.97; e['thumb']=260*(T-tg); e['cross']=np.array([300*(cx-si-CROSS) if g=='hammer' else 1.5*(v[30]-rad(52.5))])
    if g in('pommel','loose'): tg=C+ax*(si-rt*1.6)+unit(-N-q*.55)*(.0145+rt*1.25); e['thumb']=170*(1-op)*(T-tg); e['place']=np.array([40*(cx+.284)])
    if g=='thumb':      # thumb stretched over the cross, its pad on the flat of the blade
        F=np.cross(E,ax); F=F*np.sign(F@(q-N)); J=o['thumb.3'][0]; r2=rf['thumb.2']; e['thumb']=np.r_[330*(T-(C+ax*(cx+.024)+F*(.0030+rt*.92))),[120*((J-C)@E),120*min(0,(J-C)@F-.0030-r2*.9)]]; e['cross']=np.array([220*(cx-si-CROSS)]); e['roll']=np.array([.5*(v[30]-rad(50))])
    for k,f in enumerate(FN): a=w[f]; n=np.array(NATG.get(g,NAT)[f])*(1-op)+np.array(NATO[f])*op; e['nat.'+f]=np.array([(.22+2*op)*(a[0]-n[0]),(.22+2*op)*(a[1]-n[1]),.8*(a[2]-n[2]),(1.0 if g not in('hammer','blade') else 2.5)*(a[3]-((.10,.0,-.10,-.24) if g not in('hammer','blade') else (.12,.05,.12,.24))[k])])
    for a,b in (zip(FN,FN[1:]) if g in('hammer','blade') else zip(FN[1:],FN[2:])): e['even.'+b]=(.35 if g not in('hammer','blade') else .8)*(np.array(w[a][:3])-w[b][:3])
    u=w['thumb']; e['nat.thumb']=np.array([.25*u[0],.25*u[1],.45*u[2],.5*(u[3]-.25),.6*(u[4]-.35),.5*u[5]]); e['cup']=np.array([.6*w['cup'][0],.6*(w['cup'][1]-.15)]); e['lean']=np.array([1.2*v[26]]); e['swell']=np.array([90*v[27],120*v[28]])
    return e if full else np.concatenate([np.ravel(x) for x in e.values()])
LO=[.2,.5,.15,-.35]*4+[-.9,-.6,-.7,0,-.2,-.5]+[0,0]+[.045,-.055,-.30,0,0]+[-.31,rad(30)]; HI=[1.65,1.85,1.25,.45]*4+[1.0,1.0,.85,1.1,1.2,.5]+[.22,.38]+[.095,-.018,.30,.0055,.0030]+[.09,rad(75)]
def fit(g,deg,v0=None,quiet=False):
    t=rad(deg); cx=-.284 if g in('pommel','loose') else .06; S=[v0] if v0 is not None else [np.r_[np.array([NAT[f]+(0,) for f in FN]).ravel(),th,[.05,.15],yz,[0,.002,.001,cx,rad(50)]] for th in([.2,.2,0,.3,.3,0],[.5,.5,.2,.2,.3,0],[0,.5,-.3,.4,.3,0],[-.5,.2,.4,.1,.1,.2]) for yz in([.070,-.032],[.062,-.034],[.078,-.032])]
    lo,hi=np.array(LO),np.array(HI); hi[25]=-.010 if g=='blade' else hi[25]
    if g=='loose': lo[:24]=([.05,.1,.05,-.35]*4+[-.9,-.6,-.7,0,-.2,-.5]+[0,0]); hi[25]=-.012
    if g=='blade' and v0 is None: S=[np.r_[np.array([NATG[g][f]+(0,) for f in FN]).ravel(),th,[.05,.15],yz,[0,.002,.001,cx,rad(52.5)]] for th in([.2,.2,0,.3,.3,0],[.5,.5,.2,.2,.3,0],[0,.5,-.3,.4,.3,0]) for yz in([.070,-.019],[.062,-.020],[.078,-.018])]
    B=[least_squares(resid,np.clip(s,lo+1e-3,hi-1e-3),bounds=(lo,hi),args=(g,t),x_scale=np.r_[np.full(24,.3),.01,.01,.1,.003,.003,.01,.2],max_nfev=60) for s in S]; B.sort(key=lambda b:b.cost)
    if not quiet: print(g,deg,'costs',[round(float(b.cost),2) for b in B])
    return B[0].x,float(B[0].cost)
def report(v,g,deg):
    e=resid(v,g,rad(deg),True); w,C,ax,P,d,s,o=parts(v,g,rad(deg)); print('handle y %.4f z %.4f lean %.1f'%(v[24],v[25],np.degrees(v[26])),'swell mm',np.round(1000*v[27:29],1),'roll %.0f cross %.4f'%(np.degrees(v[30]),v[29])); print({k:np.round(x,2).tolist() for k,x in w.items()})
    print('cost by part',{k:round(float((x**2).sum()/2),2) for k,x in e.items() if (x**2).sum()>.1}); print('gap mm',{k:round(1000*float(d[i].min()),1) for k,i in ZZ.items()},'deepest %.1f'%(1000*d.min()))
def coverage(P,C,ax,F=None,r=R,s0=None,s1=None):
    """Share of the handle's surface under the hand that the skin touches (gap below 1 mm), and the mean gap, in 5 degree x 2 mm patches."""
    if F is not None: F=np.array(F); P=np.r_[P,P[F].mean(1)]
    q=P-C; s=q@ax; u=unit(np.cross(ax,U)); v=np.cross(ax,u); p=q-np.outer(s,ax); d=np.linalg.norm(p,axis=1)-r; a=np.arctan2(p@v,p@u); s0=s0 if s0 is not None else np.percentile(s[d<.003],2); s1=s1 if s1 is not None else np.percentile(s[d<.003],98)
    n=int((s1-s0)/.002); g=np.full((n,72),np.nan); i=((s-s0)/.002).astype(int); j=((a+np.pi)/(2*np.pi)*72).astype(int)%72
    for k in np.where((i>=0)&(i<n)&(s>=s0)&(d<.03))[0]: g[i[k],j[k]]=np.nanmin([g[i[k],j[k]],d[k]])
    return float(np.mean(np.nan_to_num(g,nan=.03)<.001)),g,(s0,s1)
def record(v,g,deg,cost):
    t=rad(deg); w=pose(v); C,ax=handle(v,t); E,cx=edge(v,g,t); o=H.fk(w)
    if g in('handshake','hammer'): p=o['middle.2'][0]-C; E=unit(p-ax*(p@ax)); cap=capsule(o,'index'); cx=float(max((cap[0]-C)@ax+cap[1]))+CROSS
    return dict(pose={k:np.round(np.asarray(x,float),5).tolist() for k,x in w.items()},v=np.round(v,6).tolist(),C=C.round(6).tolist(),ax=ax.round(6).tolist(),edge=E.round(6).tolist(),cross=round(float(cx),5),cost=round(cost,2))
if __name__=='__main__':
    F=HD+'/grip_hands.json'; nom='nominal' in sys.argv
    for g in [a for a in sys.argv[1:] if a in GR]:
        q=GR[g]
        if g=='handshake': v=np.r_[json.load(open(HD+'/grip_hand.json'))['v'],.06,rad(50)]; w=pose(v); C,ax=handle(v,rad(31)); cap=capsule(H.fk(w),'index'); v[29]=max((cap[0]-C)@ax+cap[1])+CROSS; c=float((resid(v,g,rad(31))**2).sum()/2)      # approved by the user on 2026-12-15: kept as it is
        elif g=='loose': v,c=fit(g,10,np.array(json.load(open(F))['pommel']['10']['v']))
        else: v,c=fit(g,q['tau'])
        report(v,g,q['tau']); X={q['tau']:(v,c)}
        if not nom:
            for R_ in(range(q['tau']+3,q['hi']+1,3),range(q['tau']-3,q['lo']-1,-3)):
                u=v
                for d in R_: X[d]=fit(g,d,u,True); u=X[d][0]
        L=json.load(open(F)) if os.path.exists(F) else {}; L[g]={str(d):record(*((X[d][0],g,d,X[d][1]))) for d in sorted(X)}; json.dump(L,open(F,'w')); print(g,'cost by tilt',{d:round(X[d][1],1) for d in sorted(X)})
