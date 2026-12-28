"""film_measure.py NAME=OUT[:FROM-TO] ... : what film_poses.py found, as numbers a duel can be compared with (stage/spar/test/feel.gd). Scale from the leg, hip to ankle 0.84 m. Frames where the two men are not both seen, or not equally far from the camera, are left out."""
import sys,glob,numpy as np
q=lambda x,p=(5,25,50,75,95):' '.join(f'{v:.2f}' for v in np.percentile(x,p)) if len(x) else '-'
def med(x,k=3):
    p=np.pad(x,((k//2,k//2),)+((0,0),)*(x.ndim-1),mode='edge'); return np.median(np.stack([p[i:i+len(x)] for i in range(k)]),0)
def load(out):
    Z=[np.load(f) for f in sorted(glob.glob(out+'.*.npz'),key=lambda f:int(f.split('.')[-2]))]; return np.concatenate([z['t'] for z in Z]),np.concatenate([z['k'] for z in Z])
def two(K):
    """left and right man of every picture; nan where there are not two of like size"""
    o=np.full((len(K),2,26,3),np.nan)
    for i,k in enumerate(K):
        c=[p for p in k if p[:17,2].mean()>.35 and np.ptp(p[:,1])>150 and p[[5,6,11,12,13,14,15,16],2].min()>.2]; c.sort(key=lambda p:-np.ptp(p[:,1]))
        if len(c)>1 and np.ptp(c[1][:,1])>.62*np.ptp(c[0][:,1]): o[i]=sorted(c[:2],key=lambda p:p[[5,6,11,12],0].mean())
    return o
def measure(name,out,a,b):
    t,K=load(out); w=(t>=a)&(t<b); t,K=t[w],K[w]; o=two(K); ok=~np.isnan(o[:,0,0,0]); n=len(t); dt=np.median(np.diff(t)); P=o[...,:2].copy()
    for i in(0,1):
        for j in range(26):
            for x in(0,1): P[:,i,j,x]=np.interp(t,t[ok],P[ok,i,j,x])
    near=np.convolve(~ok,np.ones(3),'same')==0; P=med(P); seg=lambda a,b:np.linalg.norm(P[:,:,a]-P[:,:,b],axis=-1); leg=(seg(11,13)+seg(13,15)+seg(12,14)+seg(14,16))/2
    s=np.stack([[np.percentile(leg[max(0,k-15):k+16,i],85)/.84 for i in(0,1)] for k in range(n)]); even=(s.max(1)/s.min(1))<1.35; chest=P[:,:,[5,6,11,12]].mean(2); d=np.abs(chest[:,0,0]-chest[:,1,0])/s.mean(1); use=near&even&(d<5)
    wr=P[:,:,[9,10]].mean(2)-chest; v=np.linalg.norm(np.gradient(wr,dt,axis=0),axis=-1)/s; sm=np.convolve(np.pad(d,2,mode='edge'),np.ones(5)/5,'valid'); g=np.gradient(sm,dt)
    hip=P[:,:,[11,12]].mean(2); foot=P[:,:,[15,16]]; stance=np.abs(foot[:,:,0,0]-foot[:,:,1,0])/s; height=(foot[...,1].max(2)-hip[...,1])/s
    def knee(h,k,a): u,w=P[:,:,h]-P[:,:,k],P[:,:,a]-P[:,:,k]; return 180-np.degrees(np.arccos(np.clip((u*w).sum(-1)/np.linalg.norm(u,axis=-1)/np.linalg.norm(w,axis=-1),-1,1)))
    bend=np.stack([knee(11,13,15),knee(12,14,16)]); quiet=use&(v<.8).all(1); on=use&(d<3.2); rel=(foot-hip[:,:,None])/s[:,:,None,None]; fs=np.linalg.norm(np.gradient(med(rel,3),dt,axis=0),axis=-1); steps=0
    for i in(0,1):
        for f in(0,1):
            m=(fs[:,i,f]>.7)&use; steps+=np.sum(np.diff(m.astype(int))==1)
    hands=(chest[...,1]-P[:,:,[9,10],1].mean(2))/s
    print(f'FILM {name} {use.sum()*dt:.0f} of {n*dt:.0f} s usable, scale {np.median(s):.0f} px/m')
    print('  distance        ',q(d[use]),f' below 2.0 {np.mean(d[use]<2):.0%} beyond 2.6 {np.mean(d[use]>2.6):.0%}'); print('  closing m/s     ',q(g[use]),f' |g|<.3 {np.mean(abs(g[use])<.3):.0%}')
    print('  hand speed      ',q(v[use].ravel()),f' still {np.mean(v[use]<.6):.0%} fast {np.mean(v[use]>2):.0%}'); print('  foot to foot    ',q(stance[quiet].ravel()),' hip above foot',q(height[quiet].ravel()))
    print('  knee bend, more and less bent leg',q(bend.max(0)[quiet].ravel()),'|',q(bend.min(0)[quiet].ravel())); print('  hands above chest middle, quiet',q(hands[quiet].ravel()),f'  foot moves a second and man {steps/2/max(1,use.sum()*dt):.2f}')
    np.savez(out+'-m.npz',t=t,d=d,v=v,g=g,use=use,s=s,P=P)
if __name__=='__main__':
    for x in sys.argv[1:]:
        name,out=x.split('='); a,b=0,1e9
        if ':' in out: out,r=out.split(':'); a,b=map(float,r.split('-'))
        measure(name,out,a,b)
