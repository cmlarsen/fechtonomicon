"""limbs.py NAME ... : makes the body possible. Takes the poses as they go into the physics (swords and hands in their places) and solves everything else again, all frames together: pelvis, spine, chest, neck, collarbones, elbows, hips, knees, ankles. Swords stay, hands stay on them; every joint stays inside the limits of human.py, limbs never go through each other or the trunk, also between frames, and the film decides the rest. physics.py calls solve(); alone it reports faults before and after."""
import hashlib,json,math,multiprocessing as mp,sys,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Ro
from clash import hull
from human import *
from fit import fk,rz,rv,ik,seg,cols,ell,D,X,Y,Z,V,mv,quat,free_hand
import weapon as wp
from body import *
from pathlib import Path
HERE=Path(__file__).resolve().parent
pos=torch.relu; rad=math.radians; HANDS=('armR','armL','foreR','foreL')
UP=torch.tensor(np.c_[np.eye(3)[0],np.eye(3)[2],-np.eye(3)[1]],dtype=D)
PLANES={n:torch.tensor(np.unique(ConvexHull(hull(n)).equations.round(5),axis=0),dtype=D) for n in('chest','ribs','waist','pelvis','head','neck')}
def inside(P,n,R,p):
    """distance of points P (T,k,3) to a solid part of the trunk, below 0 inside"""
    q=(P-p[:,None])@(R@UP); e=PLANES[n]; return (q@e[:,:3].T+e[:,3]).amax(-1)
def path(C,A,step,hard,off=None,turn=None):
    """cheapest smooth path through costs C (candidates, frames) at angles A (one or two each). off: what the second angle does by itself in every frame; turn: an angle of every candidate in every frame that must not jump"""
    A=np.asarray(A,float); A=A.reshape(len(A),-1); step,hard=np.atleast_1d(step),np.atleast_1d(hard); gap=lambda a,b,x=0.:np.abs((a[:,None]-b[None]+x+180)%360-180); price=lambda d,k:((d/step[k])**2+1e3*np.maximum(d-hard[k],0)).astype(np.float32); base=price(gap(A[:,0],A[:,0]),0)+sum(price(gap(A[:,k],A[:,k]),k) for k in range(2,A.shape[1])); c=C[:,0].copy(); B=[]
    for t in range(1,C.shape[1]):
        q=c[:,None]+base
        if A.shape[1]>1: q=q+price(gap(A[:,1],A[:,1],off[t-1]-off[t]),1)
        if turn is not None: q=q+(np.maximum(gap(turn[:,t-1],turn[:,t])-28,0)/5)**2
        b=q.argmin(0); B.append(b); c=q[b,np.arange(len(A))]+C[:,t]
    j=int(c.argmin()); o=[j]
    for b in B[::-1]: j=int(b[j]); o.append(j)
    return np.degrees(np.unwrap(np.radians(A[o[::-1]]),axis=0)).squeeze()
def even(x,w): k=np.exp(-.5*(np.arange(-3*w,3*w+1)/w)**2); p=np.pad(x,(3*w,3*w),mode='edge'); return np.convolve(p,k/k.sum(),'valid')
def film(name,i,lo,T):
    """what the film says about the hips of this man: which way his left hip lies from the right one (x to the right, y away), and how sure"""
    f=WORK/name/'track.npz'
    if not f.exists(): return np.zeros((T,2)),np.zeros((T,2))
    z=np.load(f); K=z['K'][lo:lo+T,i]; s=float(z['scale'][i]); h=np.zeros((T,2)); w=np.zeros((T,2)); h[:,0]=even((K[:,11,0]-K[:,12,0])/s/.2,2); w[:,0]=np.minimum(K[:,11,2],K[:,12,2]).clip(0,1)
    g=WORK/name/'depth.npz'
    if g.exists(): q=np.load(g)['K3'][lo:lo+T,i]; h[:,1]=even(q[:,11,2]-q[:,12,2],3)/.2; w[:,1]=np.minimum(q[:,11,3],q[:,12,3]).clip(0,1)*.5
    return h.clip(-1.1,1.1),w
def start(r,name,i,lo,yaw=None):
    """where the pelvis and the feet point: the film leaves two answers, near and far, and the fit may have jumped between them. Cheapest smooth turn that a hip, a knee and a waist can follow"""
    T=len(r['pel']); A=np.arange(-180,180,5.); n=lambda x:x.numpy().astype(float); w=lambda a:(a+180)%360-180; P=n(deg(at2(r['Rpel'][:,1,0]-r['Rpel'][:,0,1],r['Rpel'][:,0,0]+r['Rpel'][:,1,1]))); ch=np.degrees(np.unwrap(np.arctan2(*n(r['Rch'])[:,[1,0],0].T))); ch=even(ch,2); an={s:n(r['an'+s]) for s in 'RL'}; h,hw=film(name,i,lo,T); C=np.zeros((len(A),T)); c,s_=np.cos(np.radians(A))[:,None],np.sin(np.radians(A))[:,None]
    C+=hw[:,0]*((c-h[:,0])/.3)**2+hw[:,1]*((s_-h[:,1])/.4)**2; tw=np.abs(w(A[:,None]-ch)); C+=(tw/30)**2+3*(np.maximum(tw-38,0)/6)**2; d=an['L']-an['R']; sep=d[:,0]*c+d[:,1]*s_; C+=(np.maximum(.06-sep,0)/.07)**2; C+=.6*np.minimum(np.abs(w(A[:,None]-P))/20,2)**2
    for s,sg in(('R',-1),('L',1)): f=np.degrees(np.arctan2(*n(r['ft'+s])[:,[1,0]].T))+90; e=sg*w(f-A[:,None]); C+=np.minimum((np.maximum(e-75,0)+np.maximum(-15-e,0))/15,3)**2*.7
    if yaw: C+=sum(np.where(np.arange(T)==int(k)-lo,(w(A[:,None]-a)/8)**2,0) for k,a in yaw.items())
    p=path(C,A,6,16); feet=[]
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        f=n(r['ft'+s]); F=np.degrees(np.arctan2(f[:,1],f[:,0]))+90; e=sg*w(A[:,None]-p); mv_=np.linalg.norm(np.gradient(an[s],axis=0),axis=1); C=(np.maximum(e-62,0)/8)**2+(np.maximum(-12-e,0)/8)**2+.05*((e-22)/30)**2+((np.sin(np.radians(A))[:,None]-np.sin(np.radians(F)))/.35)**2+.8*np.minimum(np.abs(w(A[:,None]-F))/25,2.5)**2; feet.append(path(C,A,5,18))
    p=even(p,2); u=np.stack([np.cos(np.radians(p)),np.sin(np.radians(p))],-1); d=an['L'][:,:2]-an['R'][:,:2]; side=(d*u).sum(1); fore=np.abs(d[:,0]*u[:,1]-d[:,1]*u[:,0]); need=np.maximum(.17-side,0)*np.clip((.42-fore)/.12,0,1); sp={s:np.linalg.norm(np.gradient(even3(an[s],1),axis=0),axis=1)+.002 for s in 'RL'}; part=even(sp['R']/(sp['R']+sp['L']),3); need=even(np.array([need[max(0,a-3):a+4].max() for a in range(T)]),2); move=need[:,None]*u; far=np.abs(u[:,1])>.35; move=np.where(far[:,None],np.stack([0*need,need/np.where(far,u[:,1],1)],-1),move)
    return p,[even(f,1) for f in feet],[even3(-move*part[:,None],1),even3(move*(1-part)[:,None],1)]
def even3(x,w): return np.stack([even(x[:,j],w) for j in range(x.shape[1])],-1)
def body(p,r,bl=BLADE,pm=POMMEL,onehand=False):
    """the pose from its parameters; swords, wrists and hands come from r"""
    N=rv(p['sr']*r['loose']); Rs=N@r['Rs']; hilt=r['cross']+p['sw']*r['loose']; o=dict(Rs=Rs,cross=hilt,tip=hilt+Rs[...,2]*bl,pommel=hilt-Rs[...,2]*pm); Rp=rz(p['py'][:,0])@rv(torch.cat([p['pt'],torch.zeros_like(p['pt'][:,:1])],-1)); st=rv(p['sp']/3); R=Rp; q=torch.zeros(len(Rp),3); prev=0; o['Rsp']=[]; Js=[]
    for j in J: q=q+R[...,2]*(j-prev); prev=j; R=R@st; o['Rsp'].append(R); Js.append(q)
    neck=r['neck']+p['nk']; P=neck-(q+R[...,2]*(NECK-J[2])); o['Jsp']=[P+x for x in Js]; o.update(Rpel=Rp,pel=P,Rch=R,neck=neck); Rh=r['Rhead']@rv(p['hd']); o['Rhead']=Rh; o['headj']=neck+unit(R[...,2]+Rh[...,2])*(HEADJ-NECK); o['head']=o['headj']+Rh[...,2]*(HEADC-HEADJ); C=lambda v:o['Jsp'][2]+mv(R,(v-Z*J[2]).expand(P.shape))
    for i,(s,sg) in enumerate((('R',-1),('L',1))):
        m=V(sg,1,1); up,fw=p['cl'][:,2*i],p['cl'][:,2*i+1]; Rc=R@rv(-sg*up[...,None]*Y)@rz(-sg*fw); c0=C(torch.tensor(CLAV,dtype=D)*m); S=c0+mv(Rc,(torch.tensor(SHO-CLAV,dtype=D)*m).expand(P.shape)); o['Rcl'+s],o['cl'+s],o['sh'+s]=Rc,c0,S
        if onehand and s=='L':
            W=r['wrL']+p['wL']; o['wrL']=W
            o['elL'],o['enL'],o['ovL']=ik(S,W,UARM,FARM,mv(R,V(sg*.5,.45,-.75).expand(S.shape)),p['eth'][:,i])
            o['RhL']=free_hand(S,o['elL'],W,o['enL'],sg,p['ht'][:,3:6]); o['haL']=W+o['RhL'][...,1]*.08
        else:
            a=p['ha'][:,i]; Q=N@rv(r['Rs'][...,2]*a[:,None]); H_=hilt+mv(N,r['ha'+s]-r['cross']); E=rv(p['ht'][:,3*i:3*i+3]); W=H_+mv(E,hilt+mv(Q,r['wr'+s]-r['cross'])-H_); o['Rh'+s],o['wr'+s],o['ha'+s]=E@Q@r['Rh'+s],W,H_; o['el'+s],o['en'+s],o['ov'+s]=ik(S,W,UARM,FARM,mv(R,V(sg*.5,.45,-.75).expand(S.shape)),p['eth'][:,i])
        ft=-rz(p['fy'][:,i])[...,1]; a=p['lf'][:,i]; c,n=a.cos()[:,None],a.sin()[:,None]; ball=ft*(c*TOE_Y+n*TOE_Z)+Z*(c*TOE_Z-n*TOE_Y); heel=ft*(-c*.055-n*ANKLE_Z)+Z*(n*.055-c*ANKLE_Z); A=torch.cat([p['foot'][:,2*i:2*i+2],(torch.maximum(TOE_F-ball[:,2],-heel[:,2])+p['air'][:,i])[:,None]],-1); o['hi'+s]=P+Rp[...,0]*sg*HIP_X; o['an'+s],o['ft'+s]=A,ft; o['to'+s]=A+ball+ft*(.15-TOE_Y)-Z*(.05+TOE_Z); o['ball'+s]=A+ball
        o['kn'+s],o['kp'+s],o['kov'+s]=ik(o['hi'+s],A,THIGH,SHIN,unit(ft*.7-Rp[...,1]),p['kth'][:,i])
    o['lf']=p['lf']; return o
def gap(a,b,ra,rb): d=(a[...,:,None,:]-b[...,None,:,:]).pow(2).sum(-1).add(1e-8).sqrt(); return pos(ra[:,None]+rb[None]-d).flatten(-2)
def apart(men,i):
    """1 where the sword of this man is far from everything of the other man, 0 where the two may touch: only there it may move a little"""
    if len(men)<2: return torch.ones(len(men[0]),1)
    L=lambda M,a,b:np.array([np.linspace(r[a],r[b],24) for r in M],float); A,B=men[i],men[1-i]; near=lambda P,Q:np.linalg.norm(P[:,:,None]-Q[:,None],axis=-1).min((1,2)); a=L(A,'pommel','tip'); d=near(a,L(B,'pommel','tip')); e=np.min([near(a,L(B,x+s,y+s)) for x,y in(('sh','el'),('el','wr'),('hi','kn'),('kn','an')) for s in 'RL']+[near(a,L(B,'pel','head'))-.1],0); w=np.clip((np.minimum(d,e)-.15)/.2,0,1); w=np.array([w[max(0,t-5):t+6].min() for t in range(len(w))]); return torch.tensor(even(w,2),dtype=D)[:,None]
def one(name,men,i,spec,lo,iters,other=None):
    M=men[i]; wk=wp.get(spec); bl,pm=wk['blade'],wk['pommel']; oh=M[0].get('hL')=='free'; L=spec.get('land') or {}; struck=[(L.get('by','A'),L.get('on','head'),L['at'])] if L else []; struck+=[(h.get('by','A'),h['on'],h['f'][0]) for h in spec.get('hit',[])]
    r=tensors(M); ro=tensors(other) if other is not None else None; T=len(M); who='AB'[i]; own=spec.get(who,{}); t=torch.arange(T)+lo; yaw,feet,aside=start(r,name,i,lo,own.get('turn')); near=lambda f:((t-f+4)/4.).clamp(0,1) ; r['loose']=apart(men,i); hit={x for w,x,_ in struck if w!=who}; F={x:near(f) for w,x,f in struck if w!=who}
    n=lambda x:x.numpy().astype(float); g=lambda x:torch.tensor(np.asarray(x),dtype=D); Rp0=r['Rpel']; p={}
    for j,s in enumerate('RL'): x=torch.cat([g(aside[j]),torch.zeros(T,1)],-1); r['an'+s]=r['an'+s]+x; r['to'+s]=r['to'+s]+x
    p['py']=g(np.radians(yaw))[:,None]; py0=at2(Rp0[:,1,0]-Rp0[:,0,1],Rp0[:,0,0]+Rp0[:,1,1]); e=rz(py0).transpose(-1,-2)@Rp0; p['pt']=torch.stack([e[:,2,1]-e[:,1,2],e[:,0,2]-e[:,2,0]],-1)/2

    ch=Ro.from_matrix(n(r['Rch'])); k=np.exp(-.5*((np.arange(T)[:,None]-np.arange(T))/2.5)**2); k/=k.sum(1,keepdims=True); jump=np.r_[0,np.degrees((ch[:-1].inv()*ch[1:]).magnitude())]>14; jump=np.convolve(jump,np.ones(9),'same')>0; chs=Ro.concatenate([ch.mean(k[a]) if jump[a] else ch[a] for a in range(T)]); Rch0=g(chs.as_matrix())
    if own.get('chest'): k=sorted((float(a),b) for a,b in own['chest'].items()); Rch0=rz(g(np.radians(even(np.interp(np.arange(T)+lo,*zip(*k)),2))))@Rch0
    sp=(rz(p['py'][:,0])@rv(torch.cat([p['pt'],torch.zeros(T,1)],-1))).transpose(-1,-2)@Rch0; p['sp']=g(Ro.from_matrix(n(sp)).as_rotvec()); p['nk']=torch.zeros(T,3); p['hd']=torch.zeros(T,3); cl=[]; eth=[]; air=[]; ft0=[]; kth=[]
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        Q=r['Rch'].transpose(-1,-2)@r['Rcl'+s]; cl+=[-sg*at2(Q[:,0,2],Q[:,2,2]),-sg*at2(Q[:,1,0],Q[:,1,1])]
    p['cl']=torch.stack(cl,-1); p['ha']=torch.zeros(T,2); p['sw']=torch.zeros(T,3); p['ht']=torch.zeros(T,6); p['sr']=torch.zeros(T,3); p['eth']=torch.zeros(T,2); p['foot']=torch.cat([r['anR'][:,:2],r['anL'][:,:2]],-1); p['fy']=g(np.radians(np.stack(feet,-1))); p['lf']=r['lf'].clone(); p['air']=torch.zeros(T,2); p['kth']=torch.zeros(T,2); cl0=p['cl'].clone()
    if oh: p['wL']=torch.zeros(T,3)
    with torch.no_grad():
        if oh: fl0,dv0,pr0,_=wrist(r,'L',1); p['ht'][:,3:6]=torch.stack([fl0,dv0,pr0],-1)
        q=body(p,r,bl,pm,oh)
        for j,s in enumerate('RL'): p['air'][:,j]=(r['an'+s][:,2]-q['an'+s][:,2])
        free=[M[0].get(k) in('pommel','loose','free') for k in('hR','hL')]; spin=[]
        for s in 'RL':
            if oh and s=='L': spin.append(np.zeros(T)); continue
            q=n(r['Rs'].transpose(-1,-2)@r['Rh'+s]); x=np.einsum('tji,tjk->tik',q[:-1],q[1:]); x=np.einsum('tij,tjk,tlk->til',q[:-1],x,q[:-1]); spin.append(np.degrees(np.unwrap(np.r_[0,np.cumsum(np.arctan2(x[:,1,0]-x[:,0,1],x[:,0,0]+x[:,1,1]))])))
        def arms(both,A=np.array([(a,b,0,0) for a in np.arange(-180,180,15.) for b in np.arange(-180,180,20.)]),room=0):
            p['ht']=torch.zeros(T,6); p['eth']=torch.zeros(T,2); p['ha']=torch.zeros(T,2); p['sr']=torch.zeros(T,3)
            if oh: p['wL']=torch.zeros(T,3)
            lim_=lambda x,m,w:(pos(x.abs()-rad(m))/rad(w))**2
            for j in sorted((0,1),key=lambda k:free[k]):
                s,sg=(('R',-1),('L',1))[j]; o_='LR'[j]; second=j!=sorted((0,1),key=lambda k:free[k])[0]; C_=np.full((len(A),T),1e6); PR=np.zeros((len(A),T))
                for a_,(a,b,tx,ty) in enumerate(A):
                    if oh and j==1:
                        if tx or ty or abs(b)>85: continue
                        p['ht'][:,3:6]=torch.stack([torch.zeros(T),torch.zeros(T),torch.full((T,),rad(b))],-1)
                        p['eth'][:,j]=rad(a)
                    else:
                        if (abs(b)>90 or tx or ty) and not free[j]: continue
                        p['ht'][:,3*j:3*j+3]=r['Rs'][...,0]*rad(tx)+r['Rs'][...,1]*rad(ty)
                        p['eth'][:,j]=rad(a); p['ha'][:,j]=rad(b)
                    q=body(p,r,bl,pm,oh); U,h,el,si,fo=shoulder(q,s,sg); v=overarm(U,h,el,si,fo); fl,dv,pr,_=wrist(q,s,sg); up_,fa=seg(q['sh'+s],q['el'+s],4,.55,1.),seg(q['el'+s],q['wr'+s],5,0.,.9); near_=(q['el'+s]-r['el'+s]).norm(dim=-1); PR[a_]=n(deg(pr))
                    c=(v[0]/.04)**2+(v[1]/.04)**2+(v[2]/rad(8))**2+(v[3]/rad(5))**2+(1+19*room)*(lim_(fl,50+20*room,8-4*room)+(pos(dv-rad(36+6*room))/rad(5-2*room))**2+(pos(-rad(20+5*room)-dv)/rad(5-2*room))**2+lim_(pr,75+12*room,8-4*room)*(si/.2).clamp(0,1))+(near_/.05).clamp(0,3)**2+(tx*tx+ty*ty)/(900+2400*room)+((b/90)**2 if free[j] else (b/45)**2*(1+80*(1-r['loose'][:,0])))+sum((pos(.035-inside(torch.cat([up_,fa],1),b_,R_,p_))/.012).pow(2).sum(-1) for b_,R_,p_ in(('chest',q['Rch'],q['Jsp'][2]),('ribs',q['Rsp'][1],q['Jsp'][1]),('head',q['Rhead'],q['headj']),('neck',q['Rch'],q['neck'])))
                    if second and both: o1,o2=seg(q['sh'+o_],q['el'+o_],5,.4,1.),seg(q['el'+o_],q['wr'+o_],7); w5,w4,w7=torch.full((5,),.042),torch.full((4,),.042),torch.full((7,),.042); c=c+((gap(fa,o2,w5,w7)/.012)**2).sum(-1).clamp(0,60)+((gap(fa,o1,w5,w5)/.012)**2).sum(-1).clamp(0,60)+((gap(up_,o2,w4,w7)/.012)**2).sum(-1).clamp(0,60)
                    C_[a_]=n(c)
                e=path(C_,A,[9,14,9,9],[30,31,21,21],spin[j],PR); p['eth'][:,j]=g(np.radians(even(e[:,0],1)))
                if oh and j==1: p['ht'][:,3:6]=torch.stack([torch.zeros(T),torch.zeros(T),g(np.radians(even(e[:,1],1)))],-1)
                else: p['ha'][:,j]=g(np.radians(even(e[:,1],1))); p['ht'][:,3*j:3*j+3]=r['Rs'][...,0]*g(np.radians(even(e[:,2],1)))[:,None]+r['Rs'][...,1]*g(np.radians(even(e[:,3],1)))[:,None]
            k_=[j for j in(0,1) if not free[j]]; roll=p['ha'][:,k_[0]].clone() if k_ else torch.zeros(T); p['ha'][:,0]-=roll
            if not oh: p['ha'][:,1]-=roll
            p['sr']=r['Rs'][...,2]*roll[:,None]
            return {k:p[k].clone() for k in('eth','ha','sr','ht')}
        starts=[arms(True),arms(False),{k:torch.zeros(T,m) for k,m in(('eth',2),('ha',2),('sr',3),('ht',6))}]
    base={k:v.clone() for k,v in p.items()}; lr=dict(py=.012,pt=.008,sp=.008,nk=.003,hd=.006,cl=.006,ha=.01,sw=.004,ht=.006,sr=.006,eth=.02,foot=.006,fy=.012,lf=.01,air=.004,kth=.012,**(dict(wL=.005) if oh else {})); p0={k:v.clone() for k,v in base.items()}; rho=lambda x:2*((1+x*x).sqrt()-1)
    stand={}; still_={}
    for j,s in enumerate('RL'):
        ba=n(r['an'+s]+unit(r['ft'+s])*TOE_Y); sp_=np.linalg.norm(np.gradient(ba,axis=0),axis=1); low=n(p0['air'][:,j])<.035; pl=np.convolve(((sp_<.016)&low).astype(float),np.ones(3)/3,'same')>.6; stand[s]=torch.tensor(pl.astype(np.float32)); still_[s]=stand[s][1:]*stand[s][:-1]
    spun=g(np.radians(np.diff(np.stack(spin,-1),axis=0)))
    RT=dict(thigh=torch.tensor([.080,.081,.079,.076,.070,.062,.054]),shin=torch.tensor([.058,.062,.060,.052,.046,.042]),foot=torch.full((4,),.057),arm=torch.full((4,),.047),fore=torch.linspace(.047,.037,6),hand=torch.full((3,),.052),blade=torch.full((30,),.010))
    def parts(q): 
        o={}
        for s in 'RL': o['thigh'+s]=seg(q['hi'+s],q['kn'+s],7,.1,1.); o['shin'+s]=seg(q['kn'+s],q['an'+s],6); o['foot'+s]=seg(q['an'+s]-q['ft'+s]*.02-Z*.03,q['to'+s]-q['ft'+s]*.02+Z*.02,4); o['arm'+s]=seg(q['sh'+s],q['el'+s],4,.45,1.); o['fore'+s]=seg(q['el'+s],q['wr'+s],6); o['hand'+s]=seg(q['wr'+s],q['wr'+s]+q['Rh'+s][...,1]*.085,3)+(q['Rh'+s]@torch.tensor([.008,0,-.015]))[:,None]
        o['blade']=seg(q['pommel'],q['tip'],30); return o
    mid=lambda x,w:x[:-1]*(1-w)+x[1:]*w; lim={k:((a+(b-a)*.04 if k not in('knee','toes','spine','elbow','lean','shoulder_back','shoulder_across','shoulder_turn') else a),b-(b-a)*.04) for k,(a,b) in LIMIT.items()}; hold=torch.stack([sum((F.get(x+s,0*t) for x in('arm','fore')),0*t) for s in 'RL'],-1); hh=F.get('head',0*t)[:,None]
    Po=parts(ro) if ro is not None else None
    oJsp=[g([x['Jsp'][k] for x in other]) for k in range(3)] if other is not None else None
    oRsp=[g([x['Rsp'][k] for x in other]) for k in range(3)] if other is not None else None
    give=[1.]
    def loss(p,firm=1.):
        q=body(p,r,bl,pm,oh); E={}; add=lambda k,v,w=1.: E.__setitem__(k,E.get(k,0)+(v*w).sum())
        add('neck',rho((q['neck']-r['neck'])/.012*(1+1.5*hh))); add('neck',rho((q['head']-r['head'])/.012*(1+2*hh))); add('neck',(p['hd']/rad(6))**2)
        if oh:
            y=torch.remainder(p['ha'][1:,:1]-p['ha'][:-1,:1]+spun[:,:1]+math.pi,2*math.pi)-math.pi; add('smooth',(y/rad(10))**2,.15); e=pos(y.abs()-rad(24))/rad(2); add('speed',e**2+e)
            add('ha',(p['ht'][:,:3]/rad(4))**2); add('ha',(pos(p['ht'][:,:3].abs()-rad(8))/rad(1.5))**2); add('ha',(p['ht'][:,3:6]/torch.tensor([rad(40),rad(25),rad(65)]))**2,.3)
            add('film',rho(p['wL']/torch.tensor([.03,.06,.03])),.8); add('smooth',((p['wL'][2:]-2*p['wL'][1:-1]+p['wL'][:-2])/.006)**2,.8)
            add('ha',(2*(p['ha'][:,:1]/2).sin()/rad(6))**2)
        else:
            y=torch.remainder(p['ha'][1:]-p['ha'][:-1]+spun+math.pi,2*math.pi)-math.pi; add('smooth',(y/rad(10))**2,.15); e=pos(y.abs()-rad(24))/rad(2); add('speed',e**2+e)
            te=torch.tensor([rad(30 if f else 4) for f in free]).repeat_interleave(3); add('ha',(p['ht']/te)**2); add('ha',(pos(p['ht'].abs()-2*te)/rad(1.5))**2)
            add('ha',(2*(p['ha']/2).sin()/torch.tensor([rad(90 if f else 6) for f in free]))**2)
        add('chest',rho(rotdiff(Rch0,q['Rch'])/rad(5))); add('pel',rho((q['pel']-r['pel'])/torch.tensor([.03,.06,.03]))); add('pel',(p['pt']/rad(14))**2*.3); add('pel',(p['sp']/rad(30))**2*.3); add('pel',rho((torch.remainder(p['py'][:,0]-p0['py'][:,0]+math.pi,2*math.pi)-math.pi)/rad(10)),.6); add('smooth',((p['ht'][2:]-2*p['ht'][1:-1]+p['ht'][:-2])/rad(4))**2); add('sword',(p['sw']/torch.tensor([.02,.045,.02])/give[0])**2); along=dot(p['sr'],r['Rs'][...,2]); add('sword',((p['sr']-r['Rs'][...,2]*along[:,None])/rad(4)/give[0])**2); add('sword',(along/rad(25)/give[0])**2); add('smooth',((p['sw'][2:]-2*p['sw'][1:-1]+p['sw'][:-2])/.003)**2); add('smooth',((p['sr'][2:]-2*p['sr'][1:-1]+p['sr'][:-2])/rad(.7))**2); add('cl',((p['cl']-cl0)/rad(8))**2,.5)
        for j,(s,sg) in enumerate((('R',-1),('L',1))):
            d=(q['an'+s]-r['an'+s])/torch.tensor([.022,.08,.022]); add('film',rho(d)); e=pos((q['an'+s][1:]-q['an'+s][:-1]).norm(dim=-1)-.17)/.01; add('speed',e**2+e); add('film',rho((q['to'+s]-r['to'+s])[:,0]/.035),.5); add('film',rho((q['kn'+s]-r['kn'+s])[:,[0,2]]/.045),.7); add('elbow',rho((q['el'+s]-r['el'+s])/.035*(1+4*hold[:,j:j+1])),.6)
            add('foot',((p['lf']-r['lf'])[:,j]/rad(12))**2,.5); add('foot',(p['air'][:,j]/.004)**2*stand[s]); add('foot',((p['air']-p0['air'])[:,j]/.03)**2,.5); add('foot',(pos(-p['air'][:,j])/.003)**2); add('foot',(p['kth'][:,j]/rad(25))**2,.5); add('foot',((q['ball'+s][1:]-q['ball'+s][:-1])/.003).pow(2).sum(-1)*still_[s],.6)
            add('reach',(q['ov'+s]/.0015)**2); add('reach',(q['kov'+s]/.004)**2)
        a=angles(q)
        for k,x in a.items():
            b=k.split('.')[0]
            if b in lim: lo_,hi_=lim[b]; w=.4 if 'shoulder' in b and 'turn' not in b else 2.; e=(pos(x-hi_)+pos(lo_-x))/w; e=torch.nan_to_num(e,nan=0.); add('limit',e**2+e)
            if b in SPEED: y=x[1:]-x[:-1]; y=torch.remainder(y+180,360)-180; e=pos(torch.nan_to_num(y,nan=0.).abs()-(.9 if b in('forearm_turn','wrist_bend','wrist_side') else .7)*SPEED[b])/2; add('speed',e**2+e); y=torch.nan_to_num(y,nan=0.); add('smooth',rho((y[1:]-y[:-1])/3.),.25)
        for k,s_ in(('knR',.007),('knL',.007),('anR',.009),('anL',.009),('elR',.007),('elL',.007),('pel',.004),('shR',.004),('shL',.004)): x=q[k]; add('smooth',rho((x[2:]-2*x[1:-1]+x[:-2])/s_),.5)
        Pt=parts(q); add('floor',(pos(.03-Pt['blade'][...,2])/.01)**2)
        for w in(0.,.33,.67):
            h=Pt if w==0 else {k:mid(v,w) for k,v in Pt.items()}
            for a_ in('thigh','shin','foot'):
                for b_ in('thigh','shin','foot'): v=gap(h[a_+'R'],h[b_+'L'],RT[a_],RT[b_]); add('through',(v/.006)**2+v/.006)
            for a_,b_ in(('foreR','foreL'),('foreR','handL'),('foreL','handR'),('armR','foreL'),('armL','foreR'),('armR','handL'),('armL','handR')): v=gap(h[a_],h[b_],RT[a_[:-1]]-.004,RT[b_[:-1]]-.004); add('through',(v/.006)**2+v/.006)
            for s in 'RL':
                for a_ in('fore','hand'):
                    for l_ in 'RL': v=gap(h[a_+s],h['thigh'+l_],RT[a_],RT['thigh']); add('through',(v/.006)**2)
                for b_ in('thigh','shin','foot'): v=gap(h['blade'],h[b_+s],RT['blade'],RT[b_]); add('through',(v/.006)**2)
        for b_,R_,p_ in(('chest',q['Rch'],q['Jsp'][2]),('ribs',q['Rsp'][1],q['Jsp'][1]),('waist',q['Rsp'][0],q['Jsp'][0]),('pelvis',q['Rpel'],q['pel']),('head',q['Rhead'],q['headj']),('neck',q['Rch'],q['neck'])):
            v=pos(.012-inside(Pt['blade'],b_,R_,p_)); add('through',(v/.006)**2)
            for s in 'RL':
                for a_ in('fore','hand')+(('arm',) if b_ in('head','neck') else ()): v=pos(RT[a_]+(.008 if oh and s=='L' and a_=='hand' else -.004)-inside(Pt[a_+s],b_,R_,p_)); add('through',(v/.006)**2+v/.006)
        if Po is not None:
            for a_ in('armL','foreL','handL','armR','foreR','handR'):
                for b_ in('armR','foreR','handR','armL','foreL','handL'):
                    v=gap(Pt[a_],Po[b_],RT[a_[:-1]]+.002,RT[b_[:-1]]+.002); add('close',(v/.010)**2+v/.010,.35)
            if i==0:
                for a_ in('armL','foreL','handL'):
                    v=gap(Pt[a_],Po['blade'],RT[a_[:-1]]+.010,RT['blade']+.010); add('close',(v/.010)**2+v/.010,.25)
            for b_,R_,p_ in(('chest',ro['Rch'],oJsp[2]),('ribs',oRsp[1],oJsp[1]),('waist',oRsp[0],oJsp[0]),('pelvis',ro['Rpel'],ro['pel'])):
                for s in 'RL':
                    for a_ in('fore','hand'): v=pos(RT[a_]+.002-inside(Pt[a_+s],b_,R_,p_)); add('close',(v/.010)**2+v/.010,.35)
        lat=q['Rpel'][...,0].detach(); add('sides',(pos(.13-dot(q['knL']-q['knR'],lat))/.03)**2); add('sides',(pos(.02-dot(q['anL']-q['anR'],lat))/.04)**2,.6)
        both_=stand['R']*stand['L']; add('balance',(pos(sway(q)-.03)/.025)**2*(.15+.85*both_))
        return sum(v*(firm if k in('through','limit','speed') else 1) for k,v in E.items()),E
    t0=time.time()
    def descend(p,opt,a,b):
        for it in range(a,b):
            f=it/iters
            for gr in opt.param_groups: gr['lr']=gr['base']*min(1,(it+1)/30)*(.5+.5*math.cos(math.pi*f))+1e-5
            opt.zero_grad(); l,E=loss(p,1+5*max(0,f-.5)*2); l.backward()
            for v in p.values(): v.grad=torch.nan_to_num(v.grad); torch.nn.utils.clip_grad_norm_([v],1e4)
            opt.step()
        return float(l),float(E['limit']+E['speed'])
    tries=[]
    def attempt(st_):
        q={k:st_.get(k,v).clone().requires_grad_(True) for k,v in base.items()}; opt=torch.optim.Adam([dict(params=[v],lr=lr[k],base=lr[k]) for k,v in q.items()]); tries.append((*descend(q,opt,0,140),q,opt))
    for st_ in starts: attempt(st_)
    if min(tries,key=lambda x:x[0])[1]>200:
        with torch.no_grad(): st_=arms(True,np.array([(a,b,x,y) for a in np.arange(-180,180,20.) for b in np.arange(-180,180,30.) for x,y in((0,0),(20,0),(40,0),(-20,0),(-40,0),(0,20),(0,40),(0,-20),(0,-40))]),1)
        give[0]=3.; attempt(st_)
    first=[round(x[0]) for x in tries]; order=sorted(tries,key=lambda x:x[0]+4*x[1]); done=[]
    for x in [order[0],tries[-1]] if len(tries)>3 and order[0] is not tries[-1] else order[:1]: done.append((*descend(x[2],x[3],140,iters),x[2])); first.append(round(done[-1][1]))
    p=min(done,key=lambda x:x[0]+4*x[1])[2]
    with torch.no_grad(): q=body(p,r,bl,pm,oh); l,E=loss(p); mvd=lambda k:float((q[k]-r[k]).norm(dim=-1).max()*100)
    say=(f"   {who} body {time.time()-t0:.0f}s, starts {first}: "+', '.join(f'{k} {float(v):.0f}' for k,v in E.items())+' | moved up to cm: '+', '.join(f'{k} {mvd(k):.0f}' for k in('head','cross','tip','neck','pel','elR','elL','knR','knL','anR','anL')))
    q['lf']=p['lf'].detach(); o=[]; N={k:q[k].detach().numpy().astype(float) for k in TENSORS}; Rs=[x.detach().numpy() for x in q['Rsp']]; Js=[x.detach().numpy() for x in q['Jsp']]
    for a in range(T): x=dict(M[a]); x.update({k:v[a].tolist() for k,v in N.items()}); x['Rsp']=[y[a].tolist() for y in Rs]; x['Jsp']=[y[a].tolist() for y in Js]; o.append(x)
    return o,say
def solve(name,men,spec,lo,iters=700,log=print):
    """both men at once, each in a process of its own; the answer is kept in limbs.json until the poses, the spec or this file change"""
    plain=[[{k:np.asarray(v).tolist() if not isinstance(v,(str,list)) else [np.asarray(x).tolist() for x in v] if isinstance(v,list) else v for k,v in r.items()} for r in M] for M in men]; key=hashlib.md5((json.dumps([plain,{k:spec.get(k) for k in('land','hit','weapon','close')},[spec.get(m,{}).get(k) for m in 'AB' for k in('turn','chest')],iters])+''.join((HERE/f).read_text() for f in('limbs.py','human.py'))).encode()).hexdigest(); f=WORK/name/'limbs.json'
    if f.exists() and (o:=json.load(open(f))).get('key')==key: return o['men']
    if spec.get('close') and len(men)==2:
        oB,sB=one(name,plain,1,spec,lo,iters,other=plain[0]); oA,sA=one(name,plain,0,spec,lo,iters,other=oB); R=[(oA,sA),(oB,sB)]
    else:
        with ProcessPoolExecutor(len(men),mp_context=mp.get_context('spawn')) as P: R=list(P.map(one,*zip(*[(name,plain,i,spec,lo,iters) for i in range(len(men))])))
    for _,x in R: log(x)
    json.dump(dict(key=key,men=[o for o,_ in R]),open(f,'w')); return [o for o,_ in R]
def rotdiff(A,B): R=A.transpose(-1,-2)@B; return torch.stack([R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]],-1)/2
if __name__=='__main__':
    from nearer import apply
    for n in sys.argv[1:]:
        m=json.load(open(WORK/n/'motion.json')); s=json.loads((HERE/'specs'/f'{n}.json').read_text()); lo=m['trim'][0]; men=apply(m['men'],s,lo,lambda *a:0); a=test(dict(m,men=men))[0]; men=solve(n,men,s,lo); o=dict(m,men=men); b=test(o)[0]; print(f'{n}: {len(a)} faults -> {len(b)}'); [print('   ',x) for x in b]
