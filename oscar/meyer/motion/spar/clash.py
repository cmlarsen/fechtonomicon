"""Two men, any two rows of moves, any distance: who touches what, and when. The shapes come from shapes.gd (sword and 14 capsules a man, 30 frames a second of the slow library). TEMPO says how much faster a fight is than the library."""
import json,os,numpy as np,torch
D=os.path.expanduser('~/Library/Caches/oscar-motion/spar/'); J=json.load(open(D+'shapes.json')); M=J['moves']; RAW=np.fromfile(D+'shapes.bin','<f4')
P=len(J['parts']); W=9+6*P; R=torch.tensor(J['radii'],dtype=torch.float32); PARTS=J['parts']; BLADE=.96; TEMPO=2.; FPS=30*TEMPO; T=150; SUB=3; TOUCH=.012
SIDE=lambda g:g.endswith('_other')
def clip(n):
    m=M[n]; r=RAW[m['at']:m['at']+m['frames']*W].reshape(-1,W); pts=np.concatenate([r[:,:6],r[:,9:]],1).reshape(len(r),-1,3); return pts,r[:,6:9],np.array(m['shift']),m['hit']*30
def row(names):
    """moves one after the other: points (frames, 2+2*P, 3), frames in which the sword strikes, frame of the hit, place at the end"""
    pts=None; base=np.zeros(3); strike=np.zeros(T,bool); hit=-1
    for i,n in enumerate(names):
        q,_,shift,h=clip(n); q=q+base; start=0
        if pts is None: pts=q
        else:
            lap=min(int(round(J['tight'].get(names[i-1]+'>'+n,0)*30)) if 'tight' in J else 6,len(pts)-1,len(q)-1); start=len(pts)-lap
            if lap: u=(np.arange(1,lap+1)/(lap+1))[:,None,None]; u=u*u*(3-2*u); pts=np.concatenate([pts[:-lap],pts[-lap:]*(1-u)+q[:lap]*u,q[lap:]])
            else: pts=np.concatenate([pts,q])
        if h>0 and i==len(names)-1: hit=start+h; strike[max(0,int(hit-14)):int(hit+7)]=True
        base=base+shift
    n=len(pts); pts=np.concatenate([pts[:T],np.repeat(pts[-1:],max(0,T-n),0)]); return dict(p=pts.astype('f4'),strike=strike,hit=hit,end=base,n=n,names=names)
def seg(a,b,c,d):
    u=b-a; v=d-c; w=a-c; uu=(u*u).sum(-1); uv=(u*v).sum(-1); vv=(v*v).sum(-1).clamp(min=1e-9); uw=(u*w).sum(-1); vw=(v*w).sum(-1); k=uu*vv-uv*uv
    s=torch.where(k>1e-9,(uv*vw-vv*uw)/k.clamp(min=1e-9),torch.zeros_like(k)).clamp(0,1); t=((uv*s+vw)/vv).clamp(0,1); s=((uv*t-uw)/uu.clamp(min=1e-9)).clamp(0,1)
    return ((a+u*s[...,None])-(c+v*t[...,None])).norm(dim=-1),s,t
def first(x):
    """first frame in which x is true, T if never"""
    return torch.where(x.any(1),x.float().argmax(1),torch.full((len(x),),T))
def clash(ap,bp,sa,sb,gap,late,hold=(.42,.42)):
    """ap, bp: points of the rows (N,T,2+2P,3); sa, sb: striking frames; late: frames B waits. Returns per exchange: hit of A, hit of B (frame, T = none), part, first contact of the blades, who gives way there"""
    N=len(ap); f=torch.arange(T)[None]-late[:,None]; f=f.clamp(min=0); b=bp[torch.arange(N)[:,None],f]; sb=sb[torch.arange(N)[:,None],f]&(torch.arange(T)[None]>=late[:,None])
    b=torch.stack([gap[:,None,None]-b[...,0],b[...,1],-b[...,2]],-1)
    def fine(x): return torch.stack([x[:,:-1]*(1-k/SUB)+x[:,1:]*(k/SUB) for k in range(1,SUB+1)],2)
    A=fine(ap); B=fine(b); ac,at,bc,bt=A[...,0,:],A[...,1,:],B[...,0,:],B[...,1,:]
    d,s,t=seg(ac,at,bc,bt); side=(torch.cross(at-ac,bt-bc,dim=-1)*(ac-bc)).sum(-1); inner=(s>0)&(s<1)&(t>0)&(t<1); n=d.flatten(1).shape
    d,s,t,side,inner=[x.flatten(1) for x in (d,s,t,side,inner)]; turn=torch.zeros_like(inner); turn[:,1:]=(side[:,1:]*side[:,:-1]<0)&inner[:,1:]&inner[:,:-1]&(d[:,1:]<.25); meet=(d<TOUCH)|turn
    c=torch.where(meet.any(1),meet.float().argmax(1),torch.full((N,),T*SUB)); g=c.clamp(max=meet.shape[1]-1); i=torch.arange(N); al,bl=s[i,g],t[i,g]
    def lands(tip,cross,parts,on):
        x,_,_=seg(cross[...,None,:],tip[...,None,:],parts[...,0::2,:],parts[...,1::2,:]); ok=(x<R+.006).any(2)&on[:,1:,None]; h=first(ok.any(2)); g=h.clamp(max=T-2); return h,torch.argmax((x[i,g]<R+.006).float().amax(1),1)
    ha,pa=lands(at,ac,B[...,2:,:],sa); hb,pb=lands(bt,bc,A[...,2:,:],sb); c=c//SUB
    w=lambda on,al:.5*(1-al)+torch.where(on[i,c.clamp(max=T-1)],.42,.30); fa=w(sa,al); fb=w(sb,bl); bind=c<T
    cut_a=bind&(c<=ha)&(fa<fb); cut_b=bind&(c<=hb)&(fb<=fa); ch=PARTS.index('chest'); mid=lambda x:(x[...,2+2*ch,:]+x[...,3+2*ch,:])/2; near=(mid(ap)[...,[0,2]]-mid(b)[...,[0,2]]).norm(dim=-1); return dict(near=near,a=torch.where(cut_a,T,ha),b=torch.where(cut_b,T,hb),pa=pa,pb=pb,meet=torch.where(bind,c,T),al=al,bl=bl,raw_a=ha,raw_b=hb,weak=torch.where(bind,torch.where(fa<fb,0,1),-1))
