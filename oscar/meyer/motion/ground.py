"""ground.py IN.json [OUT.json] : puts standing feet on the floor. The fit raises the feet of the man farther from the camera to match the picture. Here both men sink together by the few centimetres that need it, so arms, swords and contacts keep their places to each other, and only the legs are solved again."""
import json,sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from body import THIGH,SHIN,TOE_Y,TOE_Z,TOE_F
HEEL=np.radians(12); REACH=.98*(THIGH+SHIN); BALL=np.array([0,TOE_Y,TOE_Z]); Z=np.array([0,0,1.])
BODY=['pel','neck','headj','head','cross','tip','pommel']+[a+s for s in 'RL' for a in('cl','sh','wr','ha','el','hi')]
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def turn(ft,a): c,s=np.cos(a)[:,None],np.sin(a)[:,None]; x=np.cross(ft,Z); return np.stack([x,c*ft-s*Z,c*Z+s*ft],-1)
def smooth(x,k): h=k//2; w=np.hanning(k+2)[1:-1]; return np.convolve(np.pad(x,h,mode='edge'),w/w.sum(),'valid')
def spread(x,k,f): return np.array([f(x[max(0,t-k):t+k+1]) for t in range(len(x))])
def leg(H,A,kp):
    v=A-H; d=np.linalg.norm(v,axis=-1); u=v/d[:,None]; e=np.minimum(d,(THIGH+SHIN)*.9995); ca=np.clip((THIGH**2+e*e-SHIN**2)/(2*THIGH*e),-1,1); p=unit(kp-u*(kp*u).sum(-1,keepdims=True)); return H+THIGH*(ca[:,None]*u+np.sqrt(1-ca*ca)[:,None]*p),p,d
def ground(m,cap=.10):
    T=len(m['men'][0]); drop=np.zeros(T); feet={}
    for i,M in enumerate(m['men']):
        for j,s in enumerate('RL'):
            g=lambda k:np.array([r[k+s] for r in M]); H,A,ft,to,kp=g('hi'),g('an'),g('ft'),g('to'),g('kp'); lf=np.array([r['lf'][j] for r in M]); b0=turn(ft,lf)@BALL; ball=A+b0
            stand=(np.linalg.norm(np.gradient(ball,axis=0),axis=-1)<.012)&(ball[:,2]<TOE_F+.10); w=smooth(spread(stand.astype(float),2,min),11); w=np.where(stand,np.maximum(w,0),w)
            lf=np.where(lf<0,lf*(1-w),lf); goal=ball.copy(); goal[:,2]+=(TOE_F-ball[:,2])*w; A1=goal-turn(ft,np.minimum(lf,HEEL))@BALL; hz=np.hypot(*(A1-H)[:,:2].T); need=(H[:,2]-A1[:,2])-np.sqrt(np.maximum(REACH**2-hz**2,.02)); drop=np.maximum(drop,np.clip(need,0,cap)*(w>.3)); feet[i,j]=(ft,to-A-b0,kp,lf,goal,w)
    free=np.min([[min(r['tip'][2],r['pommel'][2]) for r in M] for M in m['men']],0)-.02; drop=smooth(spread(drop,6,max),13); room=np.maximum(free,0)
    if (drop>room).any(): drop=np.minimum(drop,smooth(spread(np.where(drop>room,room,cap),6,min),13)); drop=np.minimum(drop,room)
    for i,M in enumerate(m['men']):
        for r,d in zip(M,drop):
            for k in BODY: r[k][2]=round(r[k][2]-float(d),5)
            for q in r['Jsp']: q[2]=round(q[2]-float(d),5)
        for j,s in enumerate('RL'):
            ft,toe,kp,lf,goal,w=feet[i,j]; H=np.array([r['hi'+s] for r in M]); a=lf.copy(); todo=np.ones(T,bool); top=np.minimum(THIGH+SHIN,np.maximum(REACH,np.linalg.norm(goal-turn(ft,lf)@BALL-H,axis=-1)))
            for q in np.radians(np.arange(0,75,.5)):
                c=np.where(lf>0,np.minimum(q,lf),lf); ok=todo&(np.linalg.norm(goal-turn(ft,c)@BALL-H,axis=-1)<=top); a[ok]=c[ok]; todo&=~ok
            a=lf+smooth((a-lf)*w,5); A=goal-turn(ft,a)@BALL; K,p,d=leg(H,A,kp)
            for t in np.flatnonzero(d>(THIGH+SHIN)*.9995): A[t]=H[t]+(A[t]-H[t])*(THIGH+SHIN)*.9995/d[t]
            K,p,d=leg(H,A,kp); to=A+turn(ft,a)@BALL+toe
            for t,r in enumerate(M): r['an'+s],r['kn'+s],r['kp'+s],r['to'+s]=(np.round(x[t],5).tolist() for x in(A,K,p,to)); r['lf'][j]=round(float(a[t]),4)
    return drop
def state(m,t=-3):
    o=[]
    for i,M in enumerate(m['men']):
        for j,s in enumerate('RL'): r=M[t]; q=np.array(r['an'+s])+(turn(np.array([r['ft'+s]]),np.array([r['lf'][j]]))@BALL)[0]; o.append('%s%s heel %d ball %+.1f'%('AB'[i],s,np.degrees(r['lf'][j]),(q[2]-TOE_F)*100))
    return ', '.join(o)
def jump(m): return max(float(np.linalg.norm(np.diff(np.array([r[k] for r in M]),2,axis=0),axis=-1).max()) for M in m['men'] for k in('anR','anL','knR','knL'))*100
if __name__=='__main__':
    m=json.load(open(sys.argv[1]))
    if m.get('grounded'): sys.exit()
    a,ja=state(m),jump(m); d=ground(m); m['grounded']=True; json.dump(m,open(sys.argv[-1],'w')); print('%s: sinks %.1f cm; knee or ankle change of step %.0f -> %.0f cm; lowest point %.0f cm\n   was %s\n   now %s'%(os.path.basename(sys.argv[1])[:-5],d.max()*100,ja,jump(m),min(r['tip'][2] for M in m['men'] for r in M)*100,a,state(m)))
