import json,math,sys,time
from pathlib import Path
import numpy as np
import torch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from body import *
import gripuse as gu
from lean import PARTS
from track import WORK,FPS,spec
from through import through,KEYS,HAND
import weapon as wp
"""fit.py NAME ... : Oscar's skeleton through time, fitted to the tracked joints and blades of a clip. Both men and all frames are solved together."""
torch.set_num_threads(4); D=torch.float32; X,Y,Z=torch.eye(3); rad=math.radians
V=lambda *a:torch.tensor(a,dtype=D)
unit=lambda v:v/(v.norm(dim=-1,keepdim=True)+1e-6)
mv=lambda R,v:(R@v[...,None])[...,0] if v.dim()>1 else R@v
cross=lambda a,b:torch.linalg.cross(a,b)
pos=torch.relu
def rz(a):
    c,s,o,i=a.cos(),a.sin(),torch.zeros_like(a),torch.ones_like(a); return torch.stack([c,-s,o,s,c,o,o,o,i],-1).reshape(*a.shape,3,3)
def rv(v):
    th=(v*v).sum(-1).add(1e-10).sqrt(); u=v/th[...,None]; o=torch.zeros_like(th)
    K=torch.stack([o,-u[...,2],u[...,1],u[...,2],o,-u[...,0],-u[...,1],u[...,0],o],-1).reshape(*th.shape,3,3)
    return torch.eye(3)+th.sin()[...,None,None]*K+(1-th.cos())[...,None,None]*(K@K)
def quat(q):
    w,x,y,z=unit(q).unbind(-1); return torch.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(*q.shape[:-1],3,3)
def cols(*c): return torch.stack(c,-1)
EXT=.985
def ik(S,W,a,b,ref,th):
    v=W-S; d=v.norm(dim=-1).add(1e-6); u=v/d[...,None]; over=pos(d-(a+b)*EXT); dd=d.clamp(abs(a-b)+.02,(a+b)*EXT)
    ca=((a*a+dd*dd-b*b)/(2*a*dd)).clamp(-.99999,.99999); p=unit(ref-u*(ref*u).sum(-1,True)); q=cross(u,p); n=th.cos()[...,None]*p+th.sin()[...,None]*q
    return S+a*(ca[...,None]*u+(1-ca*ca).sqrt()[...,None]*n),n,over
SIZE=dict(pel=3,py=1,pt=2,sp=3,cl=4,sw=3,q=4,phi=2,tau=2,eth=2,kth=2,foot=4,air=2,fy=2,lf=2,hd=2)
class Grip:
    def __init__(s,g,side):
        lo,hi=gu.RANGE[g][1:]; s.lo,s.hi=lo,hi; k=np.arange(lo,hi+.01,1.)
        rows=[np.r_[C,a,e,z] for C,a,e,z in(gu.place(g,rad(x),side) for x in k)]; s.t=torch.tensor(np.array(rows),dtype=D); s.g=g
    def __call__(s,tau,phi):
        x=(torch.rad2deg(tau).clamp(s.lo,s.hi)-s.lo).clamp(0,len(s.t)-1.001); i=x.floor().long(); f=(x-i)[...,None]; r=s.t[i]*(1-f)+s.t[i+1]*f
        C,a,e,z=r[...,:3],unit(r[...,3:6]),r[...,6:9],r[...,9]; e=unit(e-a*(e*a).sum(-1,True)); R=rz(phi)@torch.stack([e,cross(a,e),a],-2)
        return R,Z*z[...,None]-mv(R,C),z
def free_hand(S,E,W,en,sg,hL):
    """Hand rotation matrix from forearm (E->W) + hinge normal + (flex, dev, pron) angles hL (...,3)."""
    f=unit(W-E); h=unit(cross(unit(E-S),f)+1e-3*en); n0=-sg*h
    do=mv(rv(-sg*hL[...,2:3]*f),n0); do=unit(do-f*(do*f).sum(-1,True))
    R0=cols(cross(f,do),f,do); fl,dv=hL[...,0],hL[...,1]
    return R0@rv(torch.stack([-fl,torch.zeros_like(fl),sg*dv],-1))
def fk(p,grips,blade=BLADE,pommel=POMMEL,onehand=False):
    r={}; Rp=rz(p['py'][...,0])@rv(torch.cat([p['pt'],torch.zeros_like(p['pt'][...,:1])],-1)); P=p['pel']; r['Rpel'],r['pel']=Rp,P
    st=rv(p['sp']/3); R=Rp; pt=P; prev=0; r['Rsp']=[]; r['Jsp']=[]
    for j in J: pt=pt+R[...,2]*(j-prev); prev=j; R=R@st; r['Rsp'].append(R); r['Jsp'].append(pt)
    C=lambda v:pt+mv(R,(torch.as_tensor(np.asarray(v),dtype=D)-Z*J[2]).expand(pt.shape))
    r['Rch']=R; r['neck']=C([0,0,NECK]); r['C']=C; Rs=quat(p['q']); r['Rs']=Rs; z=Rs[...,2]; sw=p['sw']; r['cross']=sw; r['tip']=sw+z*blade; r['pommel']=sw-z*pommel
    Rh=R@rz(p['hd'][...,0])@rv(p['hd'][...,1:2]*X); r['Rhead']=Rh; r['headj']=r['neck']+unit(R[...,2]+Rh[...,2])*(HEADJ-NECK); r['head']=r['headj']+Rh[...,2]*(HEADC-HEADJ)
    for i,(s,sg) in enumerate((('R',-1),('L',1))):
        m=V(sg,1,1); c0=C(CLAV*m.numpy()); up,fw=p['cl'][...,2*i],p['cl'][...,2*i+1]; Rc=R@rv(-sg*up[...,None]*Y)@rz(-sg*fw); r['Rcl'+s]=Rc; r['cl'+s]=c0
        off=torch.tensor(SHO-CLAV,dtype=D)*m; S=c0+mv(Rc,off.expand(c0.shape)); r['sh'+s]=S
        if onehand and s=='L':
            W=p['wrL']; r['wrL']=W
            r['elL'],r['enL'],r['ovL']=ik(S,W,UARM,FARM,mv(R,V(sg*.5,.45,-.75).expand(S.shape)),p['eth'][...,i])
            r['RhL']=free_hand(S,r['elL'],W,r['enL'],sg,p['hL']); r['haL']=W+r['RhL'][...,1]*.08
        else:
            G,w0,zz=grips[i](p['tau'][...,i],p['phi'][...,i]); r['Rh'+s]=Rs@G; W=sw+mv(Rs,w0); r['wr'+s]=W; r['ha'+s]=sw+z*zz[...,None]
            r['el'+s],r['en'+s],r['ov'+s]=ik(S,W,UARM,FARM,mv(R,V(sg*.5,.45,-.75).expand(S.shape)),p['eth'][...,i])
        hp=P+Rp[...,0]*sg*HIP_X; ft=-rz(p['fy'][...,i])[...,1]; a=p['lf'][...,i]; c,sn=a.cos()[...,None],a.sin()[...,None]; x=cross(ft,Z.expand(ft.shape)); Rf=cols(x,c*ft-sn*Z,c*Z+sn*ft)
        ball=mv(Rf,V(0,TOE_Y,TOE_Z).expand(ft.shape)); heel=mv(Rf,V(0,-.055,-ANKLE_Z).expand(ft.shape)); A=torch.cat([p['foot'][...,2*i:2*i+2],(torch.maximum(TOE_F-ball[...,2],-heel[...,2])+p['air'][...,i])[...,None]],-1)
        r['hi'+s]=hp; r['an'+s]=A; r['ft'+s]=ft; r['to'+s]=A+ball+ft*(.15-TOE_Y)-Z*(.05+TOE_Z); r['he'+s]=A+heel
        r['kn'+s],r['kp'+s],r['kov'+s]=ik(hp,A,THIGH,SHIN,unit(ft-Rp[...,1]*.5),p['kth'][...,i])
    return r
def seg(a,b,n,lo=0.,hi=1.): t=torch.linspace(lo,hi,n)[:,None]; return a[...,None,:]+(b-a)[...,None,:]*t
def dist(P,Q): return (P[...,:,None,:]-Q[...,None,:,:]).pow(2).sum(-1).add(1e-9).sqrt().flatten(-2).min(-1).values
def ell(P,c,R,ax): return ((P-c[...,None,:])@R/V(*ax)).pow(2).sum(-1).add(1e-9).sqrt()
def wrist(r,s,sg):
    f=unit(r['wr'+s]-r['el'+s]); Rh=r['Rh'+s]; fx=(f[...,None,:]@Rh)[...,0,:]; h=cross(unit(r['el'+s]-r['sh'+s]),f); h=unit(h+1e-3*r['en'+s]); do=unit(Rh[...,2]-f*(Rh[...,2]*f).sum(-1,True)); n0=-sg*h
    return torch.atan2(fx[...,2],fx[...,1]),torch.atan2(sg*fx[...,0],(fx[...,1]**2+fx[...,2]**2+1e-6).sqrt()),torch.atan2(-sg*(cross(n0,do)*f).sum(-1),(n0*do).sum(-1)),fx[...,1]
def shoulder(r,s,sg):
    """upper arm in the frame of the chest (outward, forward, up), turn of the upper arm about itself (rad; - inward, + outward), angle inside the elbow (rad), its sine, and where the forearm of a raised arm folds (rad; 0 = over the head, + forward, - behind the head)"""
    loc=lambda v:(v[...,None,:]@r['Rch'])[...,0,:]*V(sg,-1,1); U=unit(loc(r['el'+s]-r['sh'+s])); F=unit(loc(r['wr'+s]-r['el'+s])); u0=unit(V(.5,.6,-.6)); f0=V(0,.7,.7); f0=unit(f0-u0*(f0*u0).sum()); u0,f0=u0.expand(U.shape),f0.expand(U.shape)
    k=cross(u0,U); n=f0+cross(k,f0)+cross(k,cross(k,f0))/(1+(U*u0).sum(-1,True)).clamp(.02); f=F-U*(F*U).sum(-1,True); si=f.norm(dim=-1); return U,torch.atan2((cross(n,f)*U).sum(-1),(n*f).sum(-1)+1e-6),torch.acos((-(U*F).sum(-1)).clamp(-.9999,.9999)),si,fold(U,f)
def fold(U,f):
    t=V(0,1,0).expand(U.shape); t=t-U*(t*U).sum(-1,True); return torch.atan2((f*t).sum(-1),(f*cross(U,t)).sum(-1)+1e-6)
def overarm(U,h,el,si,fo):
    """how far beyond what a shoulder and an elbow can do: elbow behind the body, elbow across the body without going forward, upper arm turned too far (a hanging arm folds forward, a raised one over or behind the head: forward at most 25 degrees when it points straight up), elbow shut"""
    e=U[...,2]; up=pos(fo-rad(90)+rad(65)*((e-.35)/.6).clamp(0,1))*((e-.35)/.2).clamp(0,1)
    return pos(-U[...,1]-(.38-.18*U[...,2])),pos(-U[...,0]-.12-.95*pos(U[...,1])),(pos(h-rad(75))+pos(-rad(112)-h)+up)*si.clamp(0,.5)*2,pos(rad(32)-el)
PART=dict(upperarmR=('shR','elR'),upperarmL=('shL','elL'),forearmR=('elR','wrR'),forearmL=('elL','wrL'),handR=('wrR','haR'),handL=('wrL','haL'),head=('headj','head'),neck=('neck','headj'),chest=('pel','neck'),blade=('cross','tip'),grip=('pommel','cross'),thighR=('hiR','knR'),thighL=('hiL','knL'))
THICK=dict(head=.10,neck=.06,chest=.11,blade=.01,grip=.02,handR=.035,handL=.035)
def order(r,a,i,b,j):
    """where the two parts cross in the picture: depth of a minus depth of b (m, below 0 = a is nearer the camera), and the gap they need"""
    A=seg(r[PART[a][0]][:,i],r[PART[a][1]][:,i],9); B=seg(r[PART[b][0]][:,j],r[PART[b][1]][:,j],9); d=((A[:,:,None]-B[:,None])[...,[0,2]]).pow(2).sum(-1).detach().flatten(1); w=torch.softmax(-d/.0025,1); return (w*(A[:,:,None,1]-B[:,None,:,1]).flatten(1)).sum(1),THICK.get(a,.045)+THICK.get(b,.045)
class Camera:
    def __init__(s,W,H,scale): s.F=1.15*W; s.c=(W/2,H/2); s.d=s.F/scale; s.p=torch.tensor([1.5,.0,0.],requires_grad=True)
    def __call__(s,x):
        h,a,dz=s.p; p=x-torch.stack([torch.zeros(()),-(s.d+dz),h]); dep=p[...,1]*a.cos()-p[...,2]*a.sin(); up=p[...,1]*a.sin()+p[...,2]*a.cos()
        return torch.stack([s.c[0]+s.F*p[...,0]/dep,s.c[1]-s.F*up/dep],-1)
KP=dict(shL=(5,1),shR=(6,1),elL=(7,1.2),elR=(8,1.2),wrL=(9,1.2),wrR=(10,1.2),hiL=(11,.5),hiR=(12,.5),knL=(13,1),knR=(14,1),anL=(15,1.2),anR=(16,1.2),toL=(20,.9),toR=(21,.9),heL=(24,.8),heR=(25,.8))
LIMB=[('shR','elR',6,8,3),('shL','elL',5,7,3),('elR','wrR',8,10,3),('elL','wrL',7,9,3),('hiR','knR',12,14,4),('hiL','knL',11,13,4),('knR','anR',14,16,4),('knL','anL',13,15,4),('anR','toR',16,21,1.5),('anL','toL',15,20,1.5)]
def series(T,d,n=2):
    """annotations {frame: values} -> values and weights per frame; linear between marks not more than 12 frames apart"""
    v=np.zeros((T,n)); w=np.zeros(T); ks=sorted(int(k) for k in d)
    for k in ks: v[k]=d[str(k)]; w[k]=1
    for a,b in zip(ks,ks[1:]):
        if b-a<=12:
            for t in range(a,b+1): f=(t-a)/(b-a); v[t]=np.array(d[str(a)])*(1-f)+np.array(d[str(b)])*f; w[t]=max(w[t],.6)
    return v,w
def mask(T,ranges):
    m=torch.zeros(T)
    for r in ranges: m[int(r[0]):int(r[1])+1]=1
    return m
def smooth(a,k=5):
    p=np.pad(a,[(k//2,k//2)]+[(0,0)]*(a.ndim-1),mode='edge'); return np.stack([np.median(p[i:i+k],0) for i in range(len(a))])
def fit(name,iters=1100,verbose=True):
    import cv2
    sp=spec(name); wk=wp.get(sp); BL,PM,OH=wk['blade'],wk['pommel'],wk['onehand']; z=np.load(WORK/name/'track.npz'); lo,hi=sp.get('trim',[0,len(z['K'])-1]); K=z['K'][lo:hi+1].astype(np.float32); B=z['blade'][lo:hi+1].astype(np.float32); ok=z['ok'][lo:hi+1]; T,n=K.shape[:2]
    H,W=cv2.imread(str(WORK/name/'bg.jpg')).shape[:2]; men='AB'[:n]; sh=lambda d:{str(int(k)-lo):v for k,v in d.items() if lo<=int(k)<=hi}; rg=lambda L:[[max(0,x[0]-lo),min(T-1,x[1]-lo),*x[2:]] for x in L if x[1]>=lo and x[0]<=hi]
    K[~ok,:,:,2]*=.3
    for i,m in enumerate(men):
        for j_,d_ in sp.get(m,{}).get('joints',{}).items():
            v,w=series(T,sh(d_)); u=w>0; K[u,i,KP[j_][0],:2]=v[u]; K[u,i,KP[j_][0],2]=w[u]
    scale=np.array([sp.get('scale',{}).get(m,z['scale'][i]) for i,m in enumerate(men)],float); cam=Camera(W,H,scale[0]); rel=torch.tensor(np.r_[1.,np.clip(scale[1:]/scale[0],.86,1.1)] if n==2 else [1.],dtype=D)
    M=lambda m,k,d=None:sp.get(m,{}).get(k,d)
    opp=np.zeros((T,n))
    for i in range(n): opp[:,i]=np.sign(K[:,1-i,19,0]-K[:,i,19,0]) if n==2 else sp.get('opp',1)
    grips=[[Grip(M(m,'gripR','handshake'),'R'),Grip('loose' if M(m,'looseL',[]) else M(m,'gripL','pommel'),'L')] for m in men]
    bl=B.copy(); bw=np.where(B[:,:,4]>.3,np.clip(B[:,:,4],0,1),0.); tw=bw*.25; cx=np.zeros((T,n,2)); cw=np.zeros((T,n)); dv=np.zeros((T,n)); dw=np.zeros((T,n))
    for i,m in enumerate(men):
        for a,b in rg(M(m,'noblade',[])): bw[a:b+1,i]=0; tw[a:b+1,i]=0
        v,w=series(T,sh(M(m,'tip',{}))); u=w>0; bl[u,i,2:4]=v[u]; bw[u,i]=w[u]*1.2; tw[u,i]=w[u]*1.2; bl[u,i,:2]=np.nan
        v,w=series(T,sh(M(m,'cross',{}))); cx[:,i]=v; cw[:,i]=w
        v,w=series(T,sh({k:[x] for k,x in M(m,'depth',{}).items()}),1); dv[:,i]=v[:,0]; dw[:,i]=w
    front=[(a,b,*((men.index(x[0]),x[2:]) if x[1:2]=='.' else None for x in(u,v))) for a,b,u,v in rg(sp.get('front',[]))]
    if n==2: front+=[(a,b,('AB'.index(w),'blade'),(1-'AB'.index(w),'blade')) for a,b,w in rg(sp.get('nearer',[]))]
    f3=WORK/name/'depth.npz'; dz=np.zeros((T,n,17)); dc=np.zeros((T,n,17))
    if f3.exists():
        q=np.load(f3)['K3'][lo:hi+1]; far=np.linalg.norm(q[...,:2]-K[:,:,:17,:2],axis=-1)/scale[None,:,None]; dz=np.stack([smooth(q[:,i,:,2],7) for i in range(n)],1); dc=np.clip(q[...,3]*1.4,0,1)*(far<.12); dc=np.stack([smooth(dc[:,i],5) for i in range(n)],1)
        for a,b,i in rg([[x[0],x[1],men.index(x[2])] for x in sp.get('nodepth',[])]): dc[a:b+1,i]=0
    over=np.zeros((T,n)); ov_t=np.zeros((T,n,2)); ov_l=np.zeros((T,n)); ears=np.nan_to_num((K[:,:,3,:2]+K[:,:,4,:2])/2)
    if n==2:
        for h in sp.get('hit',[]):
            if h['on'] in('head','neck'):
                for a,b in rg([h['f']]): over[a:b+1,men.index(h.get('by','A'))]=1; q=np.arange(max(0,a-6),a); over[q,men.index(h.get('by','A'))]=np.maximum(over[q,men.index(h.get('by','A'))],(q-a+7)/7)
        for a,b,m in rg(sp.get('over',[])): over[a:b+1,men.index(m)]=1
        for i in(0,1):
            j=1-i; e=smooth(ears[:,j],7); c_=np.where((cw[:,i]>0)[:,None],cx[:,i],np.where(np.isnan(bl[:,i,:2]),K[:,i,10,:2],bl[:,i,:2])); t_=bl[:,i,2:4]; d_=t_-c_; d_=d_/(np.linalg.norm(d_,axis=1,keepdims=True)+1e-6); ov_t[:,i]=np.nan_to_num((t_-e)/scale[j]); ov_l[:,i]=np.nan_to_num(((e-c_)[:,0]*d_[:,1]-(e-c_)[:,1]*d_[:,0])/scale[j]); over[:,i]*=(bw[:,i]>0)
    vel_=np.linalg.norm(np.gradient(smooth(K[:,:,5:17,:2],7),axis=0),axis=-1).mean(-1)*FPS/scale[None]; still=np.stack([np.convolve(np.pad((vel_[:,i]<.12).astype(float),4,mode='edge'),np.ones(9)/9,'valid') for i in range(n)],1); still=torch.tensor(np.clip(still*2-1,0,1),dtype=D); ovT,ovt,ovl=(torch.tensor(a,dtype=D) for a in(over,ov_t,ov_l))
    # ---- first guess
    k=smooth(K[...,:2],5); m2=lambda q,i:(q-np.array([W/2,H/2]))/scale[0]; feet=np.maximum(K[:,:,24,1],K[:,:,25,1]).max(1); gy=np.median(feet); sz=dict(SIZE,**(dict(wrL=3,hL=3) if OH else {})); p={a:torch.zeros(T,n,b) for a,b in sz.items()}
    cam.p.data[1]=float(math.atan(1.5/cam.d)-math.atan((gy-H/2)/cam.F))
    def lift(u,v,y=0.): a=float(cam.p[1]); t=(cam.d+y); X_=(u-W/2)/cam.F; Q=(H/2-v)/cam.F; zz=1.5+t*(Q*math.cos(a)-math.sin(a))/(math.cos(a)+Q*math.sin(a)); dep=t*math.cos(a)-(zz-1.5)*math.sin(a); return X_*dep,zz
    for i in range(n):
        r_=float(rel[i]); hp=k[:,i,[11,12]].mean(1); px,pz=lift(hp[:,0],hp[:,1]); p['pel'][:,i]=torch.tensor(np.c_[px,np.zeros(T),np.clip(pz/r_,.6,.95)],dtype=D)
        for part,l,r,wd in(('ch',5,6,.37),('pe',11,12,.2)):
            c=smooth(np.clip((k[:,i,l,0]-k[:,i,r,0])/(wd*scale[i]),-.97,.97),7); yw=np.arccos(c)*opp[:,i]
            if part=='ch': ch=yw
            else: pe=yw
        yy=smooth(.6*ch+.4*pe,7); y0=M(men[i],'yaw',{})
        if y0: q=sorted((int(a)-lo,b) for a,b in y0.items()); yy=np.interp(np.arange(T),[a for a,_ in q],[rad(b) for _,b in q])
        p['py'][:,i,0]=torch.tensor(yy,dtype=D)
        for s,(a,b) in enumerate(((16,21),(15,20))):
            gx,_=lift(k[:,i,a,0],k[:,i,a,1]); p['foot'][:,i,2*s]=torch.tensor(gx,dtype=D); p['foot'][:,i,2*s+1]=float((1,-1)[s]*.1*opp[0,i])
            d=(k[:,i,b,0]-k[:,i,a,0])/(.15*scale[i]); p['fy'][:,i,s]=torch.tensor(np.arccos(np.clip(-smooth(d,5)*-1,-.98,.98)),dtype=D); p['fy'][:,i,s]=torch.tensor(np.arcsin(np.clip(smooth(d,5),-.98,.98)),dtype=D)
        for s,c_ in enumerate('RL'):
            q=sorted((int(a)-lo,b) for a,b in M(men[i],'foot'+c_,{}).items())
            if q: p['foot'][:,i,2*s+1]=torch.tensor(np.interp(np.arange(T),[a for a,_ in q],[b for _,b in q]),dtype=D); p['pel'][:,i,1]=p['foot'][:,i,[1,3]].mean(1)
        wx,wz=lift(k[:,i,10,0],k[:,i,10,1]); dy0=np.where(dc[:,i,10]>.3,dz[:,i,10]-dz[:,i,[11,12]].mean(1),0*wx); p['sw'][:,i]=torch.tensor(np.c_[wx,dy0,wz/r_],dtype=D)
        if OH:
            wLx,wLz=lift(k[:,i,9,0],k[:,i,9,1]); dyL=np.where(dc[:,i,9]>.3,dz[:,i,9]-dz[:,i,[11,12]].mean(1),0*wLx); p['wrL'][:,i]=torch.tensor(np.c_[wLx,dyL,wLz/r_],dtype=D)
        d2=np.where((bw[:,i]>0)[:,None],bl[:,i,2:4]-np.where(np.isnan(bl[:,i,:2]),k[:,i,10],bl[:,i,:2]),(k[:,i,10]-k[:,i,9])); d2=d2/np.linalg.norm(d2,axis=1,keepdims=True)
        lp=np.linalg.norm(bl[:,i,2:4]-k[:,i,10],axis=1)/scale[i]; dy=np.where(dw[:,i]>0,dv[:,i]/BL,0.); dy=np.clip(dy,-.97,.97); zd=np.c_[d2[:,0]*np.sqrt(1-dy**2),dy,-d2[:,1]*np.sqrt(1-dy**2)]
        from scipy.spatial.transform import Rotation as Ro
        want=np.c_[opp[:,i],np.zeros(T),np.full(T,-.8)]; e=want-zd*(want*zd).sum(1,keepdims=True); bad=np.linalg.norm(e,axis=1)<.15; e[bad]=np.cross(zd[bad],[0,1,0]); e/=np.linalg.norm(e,axis=1,keepdims=True)
        for t in range(1,T):
            if np.dot(e[t],e[t-1])<-.3 and np.dot(zd[t],zd[t-1])>.5: e[t]=-e[t]
        q=Ro.from_matrix(np.stack([e,np.cross(zd,e),zd],-1)).as_quat()[:,[3,0,1,2]]
        for t in range(1,T):
            if np.dot(q[t],q[t-1])<0: q[t]*=-1
        p['q'][:,i]=torch.tensor(q,dtype=D)
        p['tau'][:,i,0]=rad(gu.RANGE[grips[i][0].g][0]); p['tau'][:,i,1]=rad(gu.RANGE[grips[i][1].g][0]); p['hd'][:,i,0]=torch.tensor(np.clip(opp[:,i]*np.pi/2-yy,-1.3,1.3),dtype=D)
    # ---- planted feet
    sp_=np.linalg.norm(np.gradient(smooth(K[:,:,[[16,21,25],[15,20,24]],:2],5),axis=0),axis=-1).mean(-1)*FPS/scale[None,:,None]; plant=torch.tensor(sp_<sp.get('plant',.35),dtype=D)
    for i,m in enumerate(men):
        for s,c in enumerate('RL'):
            for a,b in rg(M(m,'moving'+c,[])): plant[a:b+1,i,s]=0
            for a,b in rg(M(m,'planted'+c,[])): plant[a:b+1,i,s]=1
    Kt=torch.tensor(K); kw=Kt[...,2].clamp(0,1)**2; px=1/torch.tensor(scale,dtype=D)[None,:]; opp=torch.tensor(opp,dtype=D); blT=torch.tensor(np.nan_to_num(bl),dtype=D); bwT,twT,cwT,dwT,dvT=(torch.tensor(a,dtype=D) for a in(bw,tw,cw,dw,dv)); cxT=torch.tensor(cx,dtype=D); dzT,dcT=torch.tensor(dz,dtype=D),torch.tensor(dc,dtype=D)
    hands=[torch.tensor([g[j].lo for g in grips]) for j in(0,1)],[torch.tensor([g[j].hi for g in grips]) for j in(0,1)]
    cuts=[[(a,b,e) for a,b,e in rg(M(m,'cut',[]))] for m in men]; edges=[[(a,b,unit(V(*map(float,v)))) for a,b,v in rg(M(m,'edge',[]))] for m in men]
    auto=[sp.get(m,{}).get('auto_long',m=='B') and not cuts[i] for i,m in enumerate(men)]
    apart=torch.stack([1-mask(T,rg(M(m,'feetfree',[]))) for m in men],1)
    bowed=torch.full((T,n),12.)
    for i,m in enumerate(men):
        for a,b,d in rg(M(m,'bow',[])): bowed[a:b+1,i]=d
    loose=torch.stack([mask(T,rg(M(m,'looseL',[]))) for m in men],1)
    p={a:b.clone().requires_grad_(True) for a,b in p.items()}; opt=torch.optim.Adam([dict(params=[p[a] for a in p],lr=.02),dict(params=[cam.p],lr=.004)]); rho=lambda x:((1+x*x).sqrt()-1)*2
    limb=[('upperarmR','shR','elR'),('forearmR','elR','wrR'),('handR','wrR','knR_'),('upperarmL','shL','elL'),('forearmL','elL','wrL'),('handL','wrL','knL_'),('blade','cross','tip')]; ends={a:(b,c) for a,b,c in limb}; tangle=[]; chosen=[]
    groups=[[((i,a),(i,b)) for a in('upperarmR','forearmR','handR') for b in('upperarmL','forearmL','handL') if a[:4]!=b[:4] or a=='forearmR'] for i in range(n)]
    if n==2: groups+=[[((0,'blade'),(1,'blade'))]]+[[((1-i,'blade'),(i,a+s)) for a in('forearm','hand')] for i in(0,1) for s in 'RL']
    free=~mask(T,rg(sp['bind'])).bool() if sp.get('bind') else torch.ones(T,dtype=torch.bool)
    def crossing(r,a,b):
        end=lambda i,k:(r['wr'+k[2]]+HAND*(r['ha'+k[2]]-r['wr'+k[2]]))[:,i] if k[-1]=='_' else r[k][:,i]
        P0,P1=(end(a[0],k) for k in ends[a[1]]); Q0,Q1=(end(b[0],k) for k in ends[b[1]]); A,B=P1-P0,Q1-Q0; w=(P0-Q0).detach(); A_,B_=A.detach(),B.detach(); aa,bb,ab,aw,bw=((x*y).sum(-1) for x,y in((A_,A_),(B_,B_),(A_,B_),(A_,w),(B_,w))); den=(aa*bb-ab*ab).clamp(min=1e-7)
        u,v=(ab*bw-bb*aw)/den,(aa*bw-ab*aw)/den; N=torch.linalg.cross(A_,B_); N=N/(N.norm(dim=-1,keepdim=True)+1e-7); d=(P0+A*u.clamp(0,1)[:,None]-Q0-B*v.clamp(0,1)[:,None])
        return (d*N).sum(-1),(u>0)&(u<1)&(v>0)&(v<1),d[:,1].detach()
    def untangle():
        tangle.clear(); moved=[]
        with torch.no_grad(): r=fk_all(p)
        for t_,u_,v_,*_ in through([{k:r[k][:,i].numpy() for k in KEYS} for i in range(n)]):
            x_,y_=(('AB'.index(z[0]),z[2:]) for z in(u_,v_)); g_=next((g for g in groups if (x_,y_) in g or (y_,x_) in g),None)
            if g_ is None or sp['nopass']!=1 and not any(x[0]<=t_+lo<=x[1] for x in sp['nopass']): continue
            both=g_[0][1][1]=='blade'; blade=g_[0][0][1]=='blade'; S_=[]; I_=[]; W_=[]
            if both and not(free[t_] and free[t_+1]): continue
            for a,b in g_:
                s,inside,dy=crossing(r,a,b); w_=torch.zeros(T)
                for f0,f1,x,y in front:
                    for g,h,k in((a,b,1),(b,a,-1)):
                        if x==g and y==h: w_[f0:f1+1]=torch.sign(s[f0:f1+1])*torch.where(dy[f0:f1+1]*k<0,1.,-1.)
                S_.append(s); I_.append(inside&free if both else inside); W_.append(w_)
            S_,I_,W_=map(torch.stack,(S_,I_,W_)); k=torch.where(I_,S_.abs(),torch.tensor(99.)).argmin(0); at=torch.arange(T); s=torch.sign(S_[k,at]); inside=I_.any(0); w=W_[k,at]
            a0=t_; b1=t_+1
            while a0>0 and inside[a0-1] and s[a0-1]==s[t_]: a0-=1
            while b1<T-1 and inside[b1+1] and s[b1+1]==s[t_+1]: b1+=1
            L_=t_+1-a0; R_=b1-t_; side=float((w[a0:b1+1].sum()*4)+s[t_]*L_+s[t_+1]*R_)
            side=1. if side>0 else -1.; side=-side if not blade and any(x[0]<=t_+lo<=x[1] for x in sp.get('otherside',[])) else side; old=[c for c in chosen if c[0] is g_ and c[1]<=b1 and c[2]>=a0]
            if old: side=old[0][3]; old[0][1]=min(old[0][1],a0); old[0][2]=max(old[0][2],b1)
            else: chosen.append([g_,a0,b1,side])
            m_=torch.zeros(T); m_[a0:b1+1]=1
            for a,b in g_: tangle.append((a,b,m_,side,.045 if both else .035 if blade else .075))
            moved.append(f"{u_}/{v_} {t_+lo} {'later' if side==float(s[t_]) else 'earlier'} part moved ({R_ if side==float(s[t_]) else L_} of {L_+R_})")
        return moved
    def loss(stage,p=p,PF=None):
        r=fk_all(p); L={}
        def add(k_,v,w=1.):
            L[k_]=L.get(k_,0)+(v*w*w).sum()/n
            if PF is not None and v.dim()>=2 and tuple(v.shape[:2])==(T,n): PF.add_((v*w*w).reshape(T,n,-1).sum(-1))
        base=torch.cat([r['pel'][...,:2],torch.zeros(T,n,1)],-1).detach(); pr=lambda x:cam(base+(x-base)*rel[None,:,None]); q2={a:pr(r[a]) for a in set(KP)|{'cross','tip','head','neck','pel'}}; q2['shm']=(q2['shR']+q2['shL'])/2
        for a,(j,w) in KP.items(): add('joints',rho((q2[a]-Kt[:,:,j,:2])*px[...,None]/.035)*kw[:,:,j,None],w)
        ear=(Kt[:,:,3,:2]+Kt[:,:,4,:2])/2; add('joints',rho((q2['head']-ear)*px[...,None]/.045)*kw[:,:,[3,4]].mean(-1,True),.8); hm=Kt[:,:,19,:2]
        for a,b,j,l,w in LIMB: u=Kt[:,:,l,:2]-Kt[:,:,j,:2]; ln=(u.norm(dim=-1)*px).clamp(0,.25)/.25; add('limbs',rho((unit(q2[b]-q2[a])-unit(u))*3)*(ln*kw[:,:,j]*kw[:,:,l])[...,None],w/3)
        for a,j,o in(('wrR',10,6),('wrL',9,5),('elR',8,6),('elL',7,5)): hi_=((Kt[:,:,o,1]-Kt[:,:,j,1])*px/.15).clamp(0,1); add('raised',rho(((q2[a]-q2['head'])-(Kt[:,:,j,:2]-ear))*px[...,None]/.04)*(hi_*kw[:,:,j]*kw[:,:,[3,4]].mean(-1))[...,None],1.)
        u=unit((Kt[:,:,5,:2]+Kt[:,:,6,:2])/2-hm); add('limbs',rho((unit(q2['shm']-q2['pel'])-u)*3),2)
        d=q2['tip']-q2['cross']; has=(blT[...,:2].abs().sum(-1)>0).float(); st=torch.where(has[...,None]>0,blT[...,:2],q2['cross'].detach()); tr=blT[...,2:4]-st; ln=(tr.norm(dim=-1)*px).clamp(0,.4)/.4
        add('blade',rho((unit(d)-unit(tr))*8)*(bwT*ln)[...,None],2.2); add('blade',rho((q2['tip']-blT[...,2:4])*px[...,None]/.05)*(twT*(1-.85*ovT))[...,None],1.5); add('blade',rho((q2['cross']-cxT)*px[...,None]/.03)*cwT[...,None],1.5); dq=(r['tip'][...,1]-r['cross'][...,1]-dvT)/.12; add('blade',dq**2*dwT if sp.get('depthsq') else dq*dwT.sqrt(),1.); L['blade']=L['blade'] if 1 else 0
        P=r['pel']; mid=(r['anR']+r['anL'])/2; add('body',(P[...,1]-mid[...,1])**2,7); add('body',(r['neck'][...,1]-P[...,1])**2,9); add('body',pos(.55-P[...,2])**2,20); add('body',P[...,1:2].mean(0)**2 if n==1 else (P[:,0,1].mean()+0*P[:,1,1].mean())**2,3)
        add('body',p['pt'][...,0]**2,3); add('body',p['pt'][...,1]**2,1.5)
        for i,w,mx in((0,4,25),(1,2.5,20),(2,1.6,42)): add('body',p['sp'][...,i]**2,w); add('body',pos(p['sp'][...,i].abs()-rad(mx))**2,15)
        rise=[rad(28)*((unit(r['el'+s_]-r['sh'+s_])*r['Rch'][...,2]).sum(-1).detach()*.8+.2).clamp(0,1) for s_ in 'RL']
        for i,(lo_,hi_,w) in enumerate(((-8,34,4.),(-18,30,1.),(-8,34,4.),(-18,30,1.))): c=p['cl'][...,i]; add('body',(c-(rise[i//2] if i%2==0 else 0))**2,w); add('body',pos(c-rad(hi_))**2+pos(rad(lo_)-c)**2,25)
        lk=torch.stack([opp,-0*opp,-.05+0*opp],-1); add('body',(-r['Rhead'][...,1]-unit(lk)).pow(2).sum(-1),1.5); add('body',pos(p['hd'][...,0].abs()-rad(78))**2,10); add('body',pos(r['Rhead'][...,2,1]-torch.sin(torch.deg2rad(bowed)))**2,16); add('body',pos(p['hd'][...,1].abs()-.5)**2+.1*p['hd'][...,1]**2,8)
        for a,b,k_,j,w in(('elR','shR',8,6,1.3),('elL','shL',7,5,1.3),('wrR','shR',10,6,1.),('wrL','shL',9,5,1.),('shL','shR',5,6,1.),('elL','elR',7,8,.7)): add('depth',rho((r[a][...,1]-r[b][...,1]-dzT[:,:,k_]+dzT[:,:,j])/.09)*torch.minimum(dcT[:,:,k_],dcT[:,:,j]),w*sp.get('depthw',.7))
        for a,b,(i,u),(j,v) in front: o,gap=order(r,u,i,v,j); add('order',pos(o[a:b+1]+gap),9.); add('order',pos(o[a:b+1]+gap)**2,20.); PF is not None and PF[a:b+1,i].add_(81*pos(o[a:b+1]+gap)+400*pos(o[a:b+1]+gap)**2)
        com=sum(w*(r[a]+r[b])/2 for a,b,w in PARTS)[...,:2]/sum(w for *_,w in PARTS); fA,fB=[(r['an'+s]*.45+r['to'+s]*.55)[...,:2] for s in 'RL']; u=fB-fA; t_=((com-fA)*u).sum(-1)/(u*u).sum(-1).clamp(1e-3); off=(com-fA-u*t_.clamp(0,1)[...,None]).pow(2).sum(-1).add(1e-8).sqrt(); add('balance',pos(off-.05)**2*(.3+.7*plant[...,0]*plant[...,1]),sp.get('balance',14))
        side=torch.stack([0*opp,opp,0*opp],-1); add('body',pos(.10-((r['anL']-r['anR'])*side).sum(-1))**2*apart,5)
        for i,(s,sg) in enumerate((('R',-1),('L',1))):
            add('reach',r['ov'+s]**2,250); add('reach',r['kov'+s]**2,200); fl,dv_,pr_,al=wrist(r,s,sg)
            lz=loose*i; add('wrist',fl**2*(1-.8*lz),1.2); add('wrist',pos(fl.abs()-rad(35)-rad(20)*lz)**2,10); add('wrist',(dv_-rad(6))**2*(1-.8*lz),1.2); add('wrist',pos(dv_-rad(36))**2+pos(-rad(18)-rad(14)*lz-dv_)**2,12); sn_=cross(unit(r['el'+s]-r['sh'+s]),unit(r['wr'+s]-r['el'+s])).norm(dim=-1); add('wrist',pr_**2*sn_,.6); add('wrist',pos(pr_.abs()-rad(75))**2*sn_,3); add('wrist',pos(.3-al)**2,8)
            over=overarm(*shoulder(r,s,sg)); add('shoulder',over[0]**2+over[1]**2,16); add('shoulder',over[0]+over[1],1.5); add('shoulder',over[2]**2,7); add('shoulder',over[3]**2,14)
            g=[grips[j][i].g for j in range(n)]; fr=torch.tensor([1. if x in('pommel','loose') else 0. for x in g]); ph=p['phi'][...,i]
            if not (OH and i==1):
                add('wrist',(2*(ph/2).sin())**2*fr,.5); add('wrist',(ph**2*9+pos(ph.abs()-rad(15))**2*100)*(1-fr))
                lo_,hi_=hands[0][i],hands[1][i]; td=torch.rad2deg(p['tau'][...,i]); lo_=torch.where((lz<1)&torch.tensor([x=='loose' for x in g]),torch.tensor(float(gu.RANGE['pommel'][1]),dtype=lo_.dtype),lo_) if i else lo_; add('wrist',(pos(td-hi_)+pos(lo_-td))**2,.4); add('wrist',(p['tau'][...,i]-rad(30))**2*(1-.95*lz),1.5)
            else:
                add('wrist',p['hL']**2,1.2)
            add('body',p['eth'][...,i]**2,.25); add('body',p['kth'][...,i]**2,2.); add('body',pos(p['kth'][...,i].abs()-.6)**2,10)
            pf=-r['Rpel'][...,1]; a=torch.atan2(pf[...,0],-pf[...,1]); dd=sg*(p['fy'][...,i]-a); dd=torch.atan2(dd.sin(),dd.cos()); add('body',(dd-rad(22))**2,.8); add('body',pos(dd-rad(85))**2+pos(-rad(20)-dd)**2,8)
            pl=plant[...,i]; add('feet',p['air'][...,i]**2*(pl*900+4)); add('feet',pos(-p['air'][...,i])**2,60); lf=p['lf'][...,i]; add('feet',lf**2,1.5); add('feet',pos(lf-rad(60))**2+pos(-rad(25)-lf)**2,20)
            if T>1:
                q=pl[1:]*pl[:-1]
                v_=(r['an'+s][1:,...,:2]-r['an'+s][:-1,...,:2]).norm(dim=-1).detach(); add('feet',pos(.035*((v_-.03)/.05).clamp(0,1)-(p['air'][1:,:,i]+p['air'][:-1,:,i])/2)**2,700)
                for a_ in('to','he') : add('feet',((r[a_+s][1:]-r[a_+s][:-1]).pow(2).sum(-1))*q*(1 if a_=='to' else .3),110)
            if stage:
                el=((r['el'+s]-r['sh'+s])[...,None,:]@r['Rch'])[...,0,:]; add('clear',pos(el[...,1]/UARM-.55)**2,6); fa=seg(r['el'+s],r['wr'+s],4); cc=r['C']([0,.005,.40]); add('clear',pos(1-ell(fa,cc,r['Rch'],(.18,.145,.235)))**2,10); add('clear',pos(1-ell(fa,r['head'],r['Rhead'],(.13,.15,.18)))**2,20)
                add('clear',pos(1-ell(seg(r['sh'+s],r['el'+s],3,.6,1.),r['head'],r['Rhead'],(.14,.16,.19)))**2,20); add('clear',pos(1-ell(fa,P+r['Rpel'][...,2]*.04,r['Rpel'],(.205,.155,.175)))**2,9)
                bld=seg(r['cross'],r['tip'],14); add('clear',pos(.075-dist(fa,bld))**2,80); add('clear',pos(.075-dist(seg(r['sh'+s],r['el'+s],5,.35,1.),bld))**2,70); add('clear',pos(.11-dist(seg(r['hi'+s],r['kn'+s],5),bld))**2,60); add('clear',pos(.08-dist(seg(r['kn'+s],r['an'+s],5),bld))**2,60)
        if stage:
            ok_=torch.ones(T,n); okb=torch.ones(T)
            if tangle and p['tau'].shape[0]==T:
                for a,b,m_,side,gap in tangle:
                    s_,in_,_=crossing(r,a,b); add('clear',(pos(gap-side*s_)**2*in_*m_)[:,None],100); wrong=((side*s_.detach()<gap*.4)&in_&(m_>0)).float()
                    if a[1]!='blade': ok_[:,a[0]]=torch.minimum(ok_[:,a[0]],1-wrong)
                    elif b[1]=='blade': okb=torch.minimum(okb,1-wrong)
            add('clear',pos(.09-dist(seg(r['elR'],r['wrR'],6),seg(r['elL'],r['wrL'],6)))**2*ok_,80); add('clear',pos(.095-dist(seg(r['shR'],r['elR'],5),seg(r['elL'],r['wrL'],5)))**2*ok_,60); add('clear',pos(.095-dist(seg(r['shL'],r['elL'],5),seg(r['elR'],r['wrR'],5)))**2*ok_,60)
            add('clear',pos(.066-dist(seg(r['elR'],r['wrR'],5,0.,.8),seg(r['pommel'],r['cross'],5,0.,.65)))**2,90); add('clear',pos(.05-r['tip'][...,2])**2,60)
            if sp.get('nopass'):
                np_=mask(T,rg(sp['nopass'])).float() if sp['nopass']!=1 else torch.ones(T); np_=np_[1:]
                for w in(.25,.5,.75):
                    h={a:(1-w)*r[a][:-1]+w*r[a][1:] for a in KEYS}; h.update({'kn'+s+'_':h['wr'+s]+HAND*(h['ha'+s]-h['wr'+s]) for s in 'RL'}); g_=lambda a,b,n=12:seg(h[a],h[b],n)
                    for a,b in((('elR','wrR'),('elL','wrL')),(('shR','elR'),('elL','wrL')),(('shL','elL'),('elR','wrR')),(('elR','wrR'),('wrL','knL_')),(('elL','wrL'),('wrR','knR_')),(('shR','elR'),('wrL','knL_')),(('shL','elL'),('wrR','knR_'))): add('clear',pos(.075-dist(g_(*a),g_(*b)))**2*ok_[1:]*ok_[:-1]*np_[:,None],150)
                    if n==2:
                        for i_ in(0,1):
                            for a,b in(('elR','wrR'),('elL','wrL'),('wrR','knR_'),('wrL','knL_')): add('clear',pos(.035-dist(seg(h['cross'][:,1-i_],h['tip'][:,1-i_],30),seg(h[a][:,i_],h[b][:,i_],8)))**2,100)
                        fr_=(~mask(T,rg(sp.get('bind',[]))).bool()[1:]).float() if sp.get('bind') else torch.ones(T-1)
                        add('clear',pos(.045-dist(seg(h['cross'][:,0],h['tip'][:,0],30),seg(h['cross'][:,1],h['tip'][:,1],30)))**2*fr_*okb[1:]*okb[:-1]*np_,150)
            add('clear',pos(.13-dist(seg(r['knR'],r['anR'],5),seg(r['knL'],r['anL'],5)))**2,60); add('clear',pos(.12-dist(seg(r['anR'],r['toR'],4),seg(r['anL'],r['toL'],4)))**2,60)
            sword=seg(r['pommel'],r['tip'],24); cc=r['C']([0,.005,.40]); add('clear',pos(1-ell(sword,r['head'],r['Rhead'],(.105,.13,.155)))**2,14); add('clear',pos(1-ell(sword,cc,r['Rch'],(.165,.135,.215)))**2,14); add('clear',pos(1-ell(sword,P+r['Rpel'][...,2]*.06,r['Rpel'],(.18,.14,.16)))**2,14); add('clear',pos(1-ell(sword,r['neck'],r['Rch'],(.095,.095,.09)))**2,14)
        ex=r['Rs'][...,0]
        for i,m in enumerate(men):
            for a,b,*w_ in rg(M(m,'behind',[])): pts=seg(r['cross'][a:b+1,i],r['tip'][a:b+1,i],6,.25,.9); loc=(pts-r['C']([0,0,.4])[a:b+1,i][:,None])@r['Rch'][a:b+1,i]; add('blade',pos(.15-loc[...,1])**2,14); hb=(r['cross'][a:b+1,i]-r['neck'][a:b+1,i])
        for i in range(n):
            tp=r['cross'][:,i]+r['Rs'][:,i,:,2]*.7; vel=torch.zeros_like(tp); vel[1:-1]=(tp[2:]-tp[:-2]).detach()*FPS/2; ax=r['Rs'][:,i,:,2]; vel=vel-ax*(vel*ax).sum(-1,True); spd=vel.norm(dim=-1); u=vel/(spd[:,None]+1e-3); w=(spd/2.).clamp(0,1)
            for a,b,e in cuts[i]: s_=slice(a,b+1); c=(ex[s_,i]*u[s_]).sum(-1); add('edge',((1-c)**2 if e=='long' else (1+c)**2 if e=='short' else c**2)*w[s_],3.); PF is not None and PF[s_,i].add_(9*((1-c)**2 if e=='long' else (1+c)**2 if e=='short' else c**2)*w[s_])
            if auto[i]: c=(ex[:,i]*u).sum(-1); q=(1-c)**2*((spd-.8)/1.2).clamp(0,1); add("edge",q,3.); PF is not None and PF[:,i].add_(9*q)
            for a,b,v in edges[i]: add('edge',(1-(ex[a:b+1,i]*v).sum(-1))**2,4); PF is not None and PF[a:b+1,i].add_(16*(1-(ex[a:b+1,i]*v).sum(-1))**2)
        if n==2 and float(ovT.sum())>0:
            for i in(0,1):
                j=1-i; a_,b_,h_=(cam(r[x][:,y]) for x,y in(('cross',i),('tip',i),('head',j))); m_=cam.F/(cam.d+r['head'][:,j,1]); d_=b_-a_; d_=d_/(d_.norm(dim=-1,keepdim=True)+1e-3); l_=((h_-a_)[:,0]*d_[:,1]-(h_-a_)[:,1]*d_[:,0])/m_; add('over',rho((l_-ovl[:,i])/.025)*ovT[:,i],2.5); add('over',rho(((b_-h_)/m_[:,None]-ovt[:,i])/.05)*(ovT*twT.clamp(0,1))[:,i,None],1.5)
        if n==2 and stage:
            BA=seg(r['cross'][:,0],r['tip'][:,0],30,.02,1.); BB=seg(r['cross'][:,1],r['tip'][:,1],30,.02,1.)
            if sp.get('bind'):
                w=mask(T,rg(sp['bind'])); u_=r['tip'][:,0]-r['cross'][:,0]; v_=r['tip'][:,1]-r['cross'][:,1]; w0=r['cross'][:,0]-r['cross'][:,1]; a_,b_,c_,d_,e_=(u_*u_).sum(-1),(u_*v_).sum(-1),(v_*v_).sum(-1),(u_*w0).sum(-1),(v_*w0).sum(-1); den=(a_*c_-b_*b_).clamp(1e-3)
                s_=((b_*e_-c_*d_)/den).clamp(-.03,1.); t_=((a_*e_-b_*d_)/den).clamp(-.03,1.); gap=(w0+u_*s_[:,None]-v_*t_[:,None]).pow(2).sum(-1).add(1e-8).sqrt(); add('contact',rho((gap-.010)/.02)*w,sp.get('bindw',5)); [add('contact',(rho((s_-pa)/.05)+rho((t_-pb)/.05))[a:b+1],2.) for a,b,pa,pb in rg(sp.get('bindat',[]))]; r['gap']=gap; r['at']=torch.stack([s_,t_],-1)
            for a,b,m in rg(sp.get('above',[])):
                i=men.index(m); d_,in_,_=crossing(r,(i,'blade'),(1-i,'blade')); u_,v_=(r['tip'][:,x]-r['cross'][:,x] for x in(i,1-i)); up=torch.sign(torch.linalg.cross(u_,v_)[:,2]).detach(); add('order',pos(.012-d_*up)[a:b+1],12.); add('order',pos(.012-d_*up)[a:b+1]**2,60.)
            for h in sp.get('hit',[]):
                i=men.index(h.get('by','A')); j=1-i; w=mask(T,rg([h['f']])); bd=(BA,BB)[i]; on=h['on']
                if on=='head': e=ell(bd,r['head'][:,j],r['Rhead'][:,j],(.092,.112,.142)).min(-1).values; add('contact',rho((e-1)/.12)*w,4); r['hit']=e
                else: a_,b_,ra={'armR':('elR','wrR',.05),'armL':('elL','wrL',.05),'handR':('wrR','haR',.05),'handL':('wrL','haL',.05),'neck':('neck','headj',.06),'chest':('neck','pel',.12)}[on]; e=dist(bd,seg(r[a_][:,j],r[b_][:,j],8)); add('contact',rho((e-ra)/.02)*w,4); r['hit']=e
            for i in(0,1):
                j=1-i; bd=seg(r['cross'][:,i],r['tip'][:,i],30); add('apart',pos(1-ell(bd,r['head'][:,j],r['Rhead'][:,j],(.088,.108,.138)))**2,16); add('apart',pos(1-ell(bd,r['C']([0,.005,.40])[:,j],r['Rch'][:,j],(.165,.12,.21)))**2,14); add('apart',pos(1-ell(bd,r['pel'][:,j],r['Rpel'][:,j],(.17,.13,.16)))**2,14)
                for s in 'RL': add('apart',pos(.05-dist(bd,seg(r['el'+s][:,j],r['wr'+s][:,j],8)))**2,60); add('apart',pos(.055-dist(bd,seg(r['sh'+s][:,j],r['el'+s][:,j],8)))**2,60)
            if sp.get('close'):
                L0=[(seg(r[a][:,0],r[b][:,0],6),ra) for a,b,ra in(('knL','anL',.064),('anL','toL',.064),('hiL','knL',.084),('elL','wrL',.060),('wrL','haL',.068),('shL','elL',.060),('elR','wrR',.056),('wrR','haR',.064),('knR','anR',.064))]
                L1=[(seg(r[a][:,1],r[b][:,1],6),ra) for a,b,ra in(('knR','anR',.064),('anR','toR',.064),('hiR','knR',.084),('elR','wrR',.060),('wrR','haR',.068),('shR','elR',.060),('elL','wrL',.056),('wrL','haL',.068),('knL','anL',.064))]
                for P0,r0 in L0:
                    for P1,r1 in L1: add('apart',pos(r0+r1-dist(P0,P1))**2,110)
                for i in(0,1):
                    j=1-i; ch=r['C']([0,.005,.40])[:,j]; Rch=r['Rch'][:,j]; pel=r['pel'][:,j]; Rpel=r['Rpel'][:,j]
                    for a,b in(('elR','wrR'),('wrR','haR'),('elL','wrL'),('wrL','haL')):
                        P=seg(r[a][:,i],r[b][:,i],6)
                        add('apart',pos(1-ell(P,ch,Rch,(.22,.175,.245)))**2,65)
                        add('apart',pos(1-ell(P,pel,Rpel,(.21,.165,.195)))**2,65)
        if T>4:
            sm=sp.get('smooth',1.)
            for a,w in(('pel',2),('neck',1.5),('head',1),('shR',1),('shL',1),('elR',1),('elL',1),('wrR',1),('wrL',1),('knR',1),('knL',1),('anR',.7),('anL',.7),('tip',.55),('cross',1)): acc=r[a][2:]-2*r[a][1:-1]+r[a][:-2]; add('smooth',rho(acc.norm(dim=-1)/.006),w*.55*sm)
            for a,mx in(('elR',.10),('elL',.10),('wrR',.16),('wrL',.16)): add('speed',pos((r[a][1:]-r[a][:-1]).norm(dim=-1)-mx)**2,16)
            for a,mx in(('elR',.045),('elL',.045),('wrR',.07),('wrL',.07),('tip',.20)): add('speed',pos((r[a][2:]-2*r[a][1:-1]+r[a][:-2]).norm(dim=-1)-mx)**2,14 if a!='tip' else 7)
            q=torch.minimum(still[1:],still[:-1])
            for a,w in(('elR',14),('elL',14),('wrR',14),('wrL',14),('tip',7),('head',10),('pel',10)): add('speed',(r[a][1:]-r[a][:-1]).pow(2).sum(-1)*q,w)
            acc=ex[2:]-2*ex[1:-1]+ex[:-2]; add('smooth',acc.pow(2).sum(-1),7*sm)
            add('speed',pos((p['phi'][1:]-p['phi'][:-1]).abs()-rad(12))**2,60)
            for a in('tau','phi','kth','eth','fy','lf','hd')+(() if not OH else ('hL',)): add('smooth',(p[a][1:]-p[a][:-1])**2,{'phi':10,'tau':18,'hL':6}.get(a,3)*sm)
        return sum(L.values()),L,r
    def fk_all(p):
        R=[fk({a:b[:,i:i+1] for a,b in p.items()},grips[i],BL,PM,OH) for i in range(n)]; out={a:torch.cat([x[a] for x in R],1) for a in R[0] if a not in('Rsp','Jsp','C')}; out['Rsp']=[torch.cat([x['Rsp'][j] for x in R],1) for j in range(3)]; out['Jsp']=[torch.cat([x['Jsp'][j] for x in R],1) for j in range(3)]
        out['C']=lambda v:torch.cat([x['C'](v) for x in R],1); return out
    def mul(a,b): w,x,y,z_=a.unbind(-1); W_,X_,Y_,Z_=b.unbind(-1); return torch.stack([w*W_-x*X_-y*Y_-z_*Z_,w*X_+x*W_+y*Z_-z_*Y_,w*Y_-x*Z_+y*W_+z_*X_,w*Z_+x*Y_-y*X_+z_*W_],-1)
    def reroll(k=36):
        """The picture does not show the blade's roll. Price every roll in every frame, take the cheapest smooth path (the left hand turns back round the pommel)."""
        with torch.no_grad():
            A=torch.arange(k)*2*math.pi/k; C=torch.zeros(k,T,n); turn=lambda a:torch.stack([(a/2).cos(),0*a,0*a,(a/2).sin()],-1)
            for j,a in enumerate(A):
                q_=dict(p); q_['q']=mul(p['q'],turn(a).expand(T,n,4))
                if not OH: ph=p['phi'].clone(); ph[...,1]-=a; q_['phi']=ph
                loss(1,q_,C[j])
            ex=quat(p['q'])[...,0]; zz=quat(p['q'])[...,2]; now=torch.zeros(T,n); moved=[]
            for i in range(n):
                e=ex[1:,i]-zz[1:,i]*(ex[1:,i]*zz[1:,i]).sum(-1,True); f=ex[:-1,i]; ax=cross(zz[:-1,i],zz[1:,i]); c_=(zz[:-1,i]*zz[1:,i]).sum(-1,True); f=f+cross(ax,f)+cross(ax,cross(ax,f))/(1+c_).clamp(.05); own=torch.atan2((cross(f,ex[1:,i])*zz[1:,i]).sum(-1),(f*ex[1:,i]).sum(-1))
                c=C[:,0,i].clone(); B_=[]; dA=A[:,None]-A[None]
                for t in range(1,T): d=torch.atan2((dA.T+own[t-1]).sin(),(dA.T+own[t-1]).cos()); v,b=(c[:,None]+40*d**2).min(0); B_.append(b); c=v+C[:,t,i]
                j=int(c.argmin()); path=[j]
                for b in B_[::-1]: j=int(b[j]); path.append(j)
                a=A[path[::-1]]; p['q'].data[:,i]=mul(p['q'][:,i],turn(a))
                if not OH: p['phi'].data[:,i,1]-=a; ph=p['phi'].data[:,i,1]; ph.copy_(torch.tensor(np.unwrap(ph.numpy()))); ph-=2*math.pi*torch.round(ph.mean()/(2*math.pi))
                moved.append(float((a>.01).float().mean()))
                for t in range(1,T):
                    if (p['q'][t,i]*p['q'][t-1,i]).sum()<0: p['q'].data[t,i]*=-1
            opt.state.clear(); return moved
    def reelbow(k=30):
        """The elbow can sit anywhere on a circle between shoulder and wrist, and descent cannot cross the head to the other side. Price the whole circle in every frame, take the cheapest smooth path."""
        moved=[]
        with torch.no_grad():
            A=torch.arange(k)*2*math.pi/k
            for s_ in(0,1):
                C=torch.zeros(k,T,n)
                for j,a in enumerate(A): q_=dict(p); e=p['eth'].clone(); e[...,s_]=a; q_['eth']=e; loss(1,q_,C[j])
                dA=A[:,None]-A[None]; pen=150*(1-dA.cos())
                for i in range(n):
                    c=C[:,0,i].clone(); B_=[]
                    for t in range(1,T): v,b=(c[:,None]+pen).min(0); B_.append(b); c=v+C[:,t,i]
                    j=int(c.argmin()); path=[j]
                    for b in B_[::-1]: j=int(b[j]); path.append(j)
                    a=np.unwrap(A[path[::-1]].numpy()); a-=2*np.pi*np.round(a.mean()/(2*np.pi)); a=torch.tensor(a,dtype=D); d=torch.atan2((a-p['eth'][:,i,s_]).sin(),(a-p['eth'][:,i,s_]).cos()); far=d.abs()>rad(25); moved.append(round(float(far.float().mean()),2))
                    if far.any(): p['eth'].data[:,i,s_]=a
            opt.state.clear()
        return moved
    def regrip(k=36):
        """A hand on the pommel can turn round it, and descent can leave it stuck half a turn off for a few frames, which reads as a snap. Price the whole turn in every frame, take the cheapest smooth path."""
        moved=[]
        with torch.no_grad():
            A=torch.arange(k)*2*math.pi/k; dA=A[:,None]-A[None]; dA=torch.atan2(dA.sin(),dA.cos()).abs(); pen=20*dA**2+400*pos(dA-rad(11))**2
            for s_ in((0,) if OH else (0,1)):
                own=[i for i in range(n) if grips[i][s_].g in('pommel','loose')]
                if not own: continue
                C=torch.zeros(k,T,n)
                for j,a in enumerate(A): q_=dict(p); ph=p['phi'].clone(); ph[...,s_]=a; q_['phi']=ph; loss(1,q_,C[j])
                for i in own:
                    c=C[:,0,i].clone(); B_=[]
                    for t in range(1,T): v,b=(c[:,None]+pen).min(0); B_.append(b); c=v+C[:,t,i]
                    j=int(c.argmin()); path=[j]
                    for b in B_[::-1]: j=int(b[j]); path.append(j)
                    a=np.unwrap(A[path[::-1]].numpy()); a-=2*np.pi*np.round(a.mean()/(2*np.pi)); a=torch.tensor(a,dtype=D); d=a-p['phi'][:,i,s_]; far=torch.atan2(d.sin(),d.cos()).abs()>rad(25); moved.append(round(float(far.float().mean()),2))
                    if far.any(): p['phi'].data[:,i,s_]=a
            opt.state.clear()
        return moved
    def borrow(off=(0,-16,-10,-6,-3,3,6,10,16)):
        """A frame stuck in a bad pose may take the pose of a frame near it, if that explains its own picture better: price every offer, take the cheapest smooth path."""
        names=('py','pt','sp','cl','q','phi','tau','eth','hd')+(() if not OH else ('hL',)); snap={a:b.detach().clone() for a,b in p.items()}; ti=torch.arange(T); offers=[]; C=torch.zeros(len(off),T,n); G=[]; moved=[]
        with torch.no_grad():
            for j,o in enumerate(off):
                ix=(ti+o).clamp(0,T-1); q_={a:(snap[a][ix] if a in names else snap[a]) for a in snap}; q_['sw']=snap['pel']+snap['sw'][ix]-snap['pel'][ix]
                if OH: q_['wrL']=snap['pel']+snap['wrL'][ix]-snap['pel'][ix]
                offers.append(q_); _,_,r=loss(1,q_,C[j]); G.append(torch.cat([r[a] for a in('elR','elL','wrR','wrL','head','cross','tip')],-1))
            G=torch.stack(G); w=torch.ones(21); w[-3:]=.15
            for i in range(n):
                c=C[:,0,i].clone(); B_=[]
                for t in range(1,T): d=((G[:,None,t-1,i]-G[None,:,t,i])**2*w).sum(-1); v,b=(c[:,None]+250*d).min(0); B_.append(b); c=v+C[:,t,i]
                j=int(c.argmin()); path=[j]
                for b in B_[::-1]: j=int(b[j]); path.append(j)
                path=path[::-1]; moved.append(round(sum(x>0 for x in path)/T,2))
                for a in(*names,'sw')+(() if not OH else ('wrL',)):
                    for t,j in enumerate(path): p[a].data[t,i]=offers[j][a][t,i]
                for t in range(1,T):
                    if (p['q'][t,i]*p['q'][t-1,i]).sum()<0: p['q'].data[t,i]*=-1
            opt.state.clear()
        return moved
    t0=time.time()
    for it in range(iters):
        if it in[int(iters*x) for x in(.28,.35,.43,.55,.65)]: mvb=borrow(); verbose and print('  poses taken from a neighbour in',mvb,'of the frames')
        if it in(int(iters*.12),int(iters*.26),int(iters*.4),int(iters*.6)): mve=reelbow(); verbose and print('  elbows moved in',mve,'of the frames (A.R B.R A.L B.L)')
        if it in(int(iters*.3),int(iters*.5),int(iters*.7)): mvd=reroll(); verbose and print('  roll changed in',[round(x,2) for x in mvd],'of the frames')
        if it in(int(iters*.32),int(iters*.52),int(iters*.72)): mvg=regrip(); verbose and print('  hand turned on the pommel in',mvg,'of the frames')
        if sp.get('nopass') and iters*.3<it<iters*.9 and it%(iters//40)==0: un=untangle(); verbose and un and print('  apart:',', '.join(un))
        f=it/iters; opt.param_groups[0]['lr']=.02*(min(1,it/30))*(.5+.5*math.cos(math.pi*f))+.0004; opt.zero_grad(); l,L,r=loss(it>iters*.25); l.backward(); torch.nn.utils.clip_grad_norm_([*p.values()],2000.); opt.step()
    with torch.no_grad(): l,L,r=loss(1)
    E2=lambda a,j:((pr2(r[a])-Kt[:,:,j,:2]).norm(dim=-1)*px)
    base=torch.cat([r['pel'][...,:2],torch.zeros(T,n,1)],-1); pr2=lambda x:cam(base+(x-base)*rel[None,:,None])
    with torch.no_grad():
        err=torch.stack([E2(a,KP[a][0]) for a in KP]); print(name,f'{T} frames {time.time()-t0:.0f}s total {float(l):.0f}',{a:round(float(b)) for a,b in L.items()},'| joint error cm',(err.mean((0,1))*100).numpy().round(1),'max',(err.amax((0,1))*100).numpy().round(),'| camera',cam.p.numpy().round(2))
        f2={a:pr2(r[a]).numpy() for a in('shR','shL','elR','elL','wrR','wrL','hiR','hiL','knR','knL','anR','anL','toR','toL','pel','neck','head','cross','tip','pommel')}; f2['edge']=pr2(r['cross']+r['Rs'][...,0]*.14).numpy(); N0=len(z['K']); full=lambda a:np.concatenate([a[:1].repeat(lo,0),a,a[-1:].repeat(N0-hi-1,0)]); np.savez(WORK/name/'fit2d.npz',**{a:full(b) for a,b in f2.items()})
        mw=lambda a:[int(x)+lo for x in a]
        if 'gap' in r: b=mask(T,rg(sp['bind'])).bool(); print('  bind gap mm',(r['gap'][b]*1000).numpy().round().tolist()[::3],'place on A,B',(r['at'][b]*BL).numpy().round(2).tolist()[::6])
        if 'hit' in r: h=sp['hit'][-1]; m_=mask(T,rg([h['f']])).bool(); print('  hit',h['on'],r['hit'][m_].numpy().round(2).tolist()[::3])
        worst=(p['tau'],); wa=[[torch.rad2deg(torch.stack(wrist(r,s,sg)[:3],-1)).abs().amax(0)[i].numpy().round().tolist() for s,sg in(('R',-1),('L',1))] for i in range(n)]; print('  worst wrist flex,dev,pron R/L',wa,'| reach cm',[round(float(r[a].max()*100),1) for a in('ovR','ovL','kovR','kovL')])
        runs=lambda b:[[int(lo+a[0]),int(lo+a[-1])] for a in np.split(np.flatnonzero(b),np.flatnonzero(np.diff(np.flatnonzero(b))>1)+1) if len(a)]; bad=0
        for i in range(n):
            for s,sg in(('R',-1),('L',1)):
                o=[x[:,i].numpy() for x in overarm(*shoulder(r,s,sg))]; fa=torch.cat([seg(r['sh'+s],r['el'+s],5,.6,1.),seg(r['el'+s],r['wr'+s],9)],-2); hd=ell(fa,r['head'],r['Rhead'],(.105,.125,.155)).min(-1).values[:,i].numpy()
                for what,b in(('elbow too far behind the body',o[0]>.10),('elbow across the body but not in front of it',o[1]>.10),('upper arm turned too far',o[2]>rad(12)),('elbow shut too far',o[3]>rad(6)),('arm in the head',hd<.9)):
                    if b.sum()>1: bad+=1; print('  ARM',men[i]+'.'+s,what,'clip frames',runs(b))
                for a,j in(('el',7 if s=='L' else 8),('wr',9 if s=='L' else 10)):
                    j0=5 if s=='L' else 6; d=(r[a+s][:,i,1]-r['sh'+s][:,i,1]).numpy()-(dz[:,i,j]-dz[:,i,j0]); b=(abs(d)>.22)&(np.minimum(dc[:,i,j],dc[:,i,j0])>.5)
                    if b.sum()>3: print('  LOOK',men[i]+'.'+a+s,'depth differs from the second model by over 22 cm, clip frames',runs(b))
        for i in range(n):
            for s in (('R',) if OH else 'RL'):
                q_=r['Rs'][:,i].transpose(-1,-2)@r['Rh'+s][:,i]; q_=q_[:-1].transpose(-1,-2)@q_[1:]; a_=np.degrees(np.arccos(np.clip((q_.diagonal(dim1=-2,dim2=-1).sum(-1).numpy()-1)/2,-1,1))); b_=np.r_[False,a_>25]
                if b_.any(): bad+=1; print('  SNAP',men[i]+'.'+s,'the hand turns %.0f degrees on the sword in one frame'%a_.max(),'clip frames',runs(b_))
        for a,b,(i,u),(j,v) in front:
            o,gap=order(r,u,i,v,j); b_=np.zeros(T,bool); b_[a:b+1]=(o[a:b+1]+gap*.6).numpy()>0
            if u==v=='blade' and sp.get('bind'): b_&=~mask(T,rg(sp['bind'])).bool().numpy()
            if b_.sum()>1: bad+=not(u==v=='blade'); print('  ORDER',men[i]+'.'+u,'is not in front of',men[j]+'.'+v,'clip frames',runs(b_))
        for i in range(n):
            for a,mx in(('tip',.34),('elR',.09),('elL',.09),('wrR',.13),('wrL',.13)):
                x=r[a][:,i].numpy(); q=np.linalg.norm(x[2:]-2*x[1:-1]+x[:-2],axis=-1); b_=np.r_[False,q>mx,False]
                if b_.any(): bad+=1; print('  JUMP',men[i]+'.'+a,'%.0f cm change of step'%(q.max()*100),'clip frames',runs(b_))
            tp=(r['cross'][:,i]+r['Rs'][:,i,:,2]*.7).numpy(); v=np.gradient(tp,axis=0)*FPS; z_=r['Rs'][:,i,:,2].numpy(); v-=z_*(v*z_).sum(1,keepdims=True); sp_d=np.linalg.norm(v,axis=1); an=np.degrees(np.arccos(np.clip((r['Rs'][:,i,:,0].numpy()*v).sum(1)/(sp_d+1e-6),-1,1))); f_=sp_d>2.5
            if f_.any(): print('  edge',men[i],'angle of the true edge to the cut (0 long, 90 flat, 180 short), clip frame:angle',{int(t+lo):int(an[t]) for t in np.flatnonzero(f_)[::2]})
            if float(ovT[:,i].sum())>0: a_,b_,h_=(cam(r[x][:,y]) for x,y in(('cross',i),('tip',i),('head',1-i))); m_=cam.F/(cam.d+r['head'][:,1-i,1]); d_=b_-a_; d_=d_/d_.norm(dim=-1,keepdim=True); l_=((h_-a_)[:,0]*d_[:,1]-(h_-a_)[:,1]*d_[:,0])/m_; w=ovT[:,i]>.99; print('  blade',men[i],'against the other head: off the video by cm',((l_-ovl[:,i])[w]*100).numpy().round().tolist()[::4],'point',(((b_-h_)/m_[:,None]-ovt[:,i])[w].norm(dim=-1)*100).numpy().round().tolist()[::4])
        for t_,a,b,*_ in through([{k:r[k][:,i].numpy() for k in KEYS} for i in range(n)]): bad+='blade' not in a+b; print('  THROUGH',a,'passes through',b,'clip frames',[t_+lo,t_+1+lo])
        print('  arms:','%d faults'%bad if bad else 'no faults')
        keys=['Rpel','pel','neck','Rch','Rhead','headj','head','Rs','cross','tip','pommel']+[a+s for s in 'RL' for a in('Rcl','cl','sh','Rh','wr','ha','el','en','hi','an','ft','to','kn','kp')]
        out=[]
        for i in range(n):
            fr=[]
            for t in range(T):
                o={a:np.round(r[a][t,i].numpy(),5).tolist() for a in keys}; o['Rsp']=[np.round(x[t,i].numpy(),5).tolist() for x in r['Rsp']]; o['Jsp']=[np.round(x[t,i].numpy(),5).tolist() for x in r['Jsp']]
                o['tau']=np.round(p['tau'][t,i].numpy(),4).tolist(); o['phi']=np.round(p['phi'][t,i].numpy(),4).tolist(); o['lf']=np.round(p['lf'][t,i].numpy(),4).tolist(); o['hR'],o['hL']=grips[i][0].g,('free' if OH else grips[i][1].g); fr.append(o)
            out.append(fr)
        extra=dict(weapon=wk['name']) if wk['name']!='feder' else {}
        json.dump(dict(name=name,faults=bad,fps=FPS,men=out,trim=[lo,hi],camera=dict(F=cam.F,c=cam.c,d=cam.d,p=cam.p.tolist(),rel=rel.tolist(),size=[W,H]),**extra),open(WORK/name/'motion.json','w'))
if __name__=='__main__':
    for a in sys.argv[1:]: fit(a)
