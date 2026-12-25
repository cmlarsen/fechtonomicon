"""hold.py FILE NAME CLIP N [SEED] [MIDDLE] [WIDTH]: how should the two men hold their swords after the hit, so that B cannot strike back?
FILE = physics.json of the solved men, CLIP = frame of the clip at which B leaves the film, N = number of tries.
MIDDLE and WIDTH are JSON lists of 8: A's hilt x y z (m), A's turn about the blade (degrees), B's hilt x y z (m), lean of B's blade.
A's blade stays on the head, the blades stay as far apart as they are, and `blow` of lock.py judges. The bodies do not follow: solve the best holds again (land.hilt, roll, guide) and run lock."""
import json,sys,time; sys.path.insert(0,'.')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial.transform import Rotation as Ro
from physics import FPS,BLADE
from nearer import carry
from edges import skull
from lock import TARGETS,blow,LAST
file,n,f,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); J=json.load(open(file)); st=J['fps']//FPS; lo=J['trim'][0]; MEN=[[{k:v for k,v in r.items() if k!='bend'} for r in m[::st]] for m in J['men']]
def turn(a,b): v=np.cross(a,b); s=np.linalg.norm(v); return Ro.from_rotvec(v/s*np.arctan2(s,a@b)).as_matrix() if s>1e-9 else np.eye(3)
def near(p,u,q,v):
    w=p-q; b=u@v; d=u@w; e=v@w; D=1-b*b; s=(b*e-d)/D; t=(e-b*d)/D; return s,t,(q+v*t)-(p+u*s)
def change(c):
    dx,dy,dz,ro,bx,by,bz,bt=c; out=[[dict(r) for r in m] for m in MEN]
    for a,b in zip(*out):
        P,R=np.array(a['cross'],float),np.array(a['Rs'],float); Q,W=np.array(b['cross'],float),np.array(b['Rs'],float); _,_,g0=near(P,R[:,2],Q,W[:,2]); s=skull(a,b)[2]; T=P+R[:,2]*s; P1=P+[dx,dy,dz]; z=(T-P1)/np.linalg.norm(T-P1); P1=T-z*np.linalg.norm(T-P1); R1=turn(R[:,2],z)@R@Ro.from_euler('z',ro,degrees=True).as_matrix(); carry(a,P1,R1)
        z1=W[:,2]+np.array([0,bt,0]); z1/=np.linalg.norm(z1); W1=turn(W[:,2],z1)@W; Q1=Q+[bx,by,bz]; _,_,g=near(P1,R1[:,2],Q1,W1[:,2]); h=np.linalg.norm(g0); sg=np.sign(g@g0) or 1; Q1=Q1+g/np.linalg.norm(g)*(sg*h-np.linalg.norm(g)); carry(b,Q1,W1)
    return out
def job(a):
    i,t,c=a; A,B=change(c); q=f-lo-4; m=4+int(np.ceil(LAST*FPS)); g=lambda M:[M[min(len(M)-1,max(0,q+j))] for j in range(m+1)]; r=blow((n,g(A),g(B),t,f)); return i,r,skull(A[f-lo],B[f-lo])[1]
if __name__=='__main__':
    t0=time.time(); G=np.random.default_rng(int(sys.argv[5]) if len(sys.argv)>5 else 0); B0=np.array(json.loads(sys.argv[6]) if len(sys.argv)>6 else [0]*8,float); W0=np.array(json.loads(sys.argv[7]) if len(sys.argv)>7 else [.06,.06,.06,15,.06,.06,.06,.2],float); C=[B0]+[B0+W0*G.uniform(-1,1,8) for _ in range(N-1)]
    with ProcessPoolExecutor(7) as P: R=list(P.map(job,[(i,t,c) for i,c in enumerate(C) for t in TARGETS]))
    L=[]
    for i,c in enumerate(C):
        r=[x for x in R if x[0]==i]; L.append((sum(x[1][2]=='HIT' for x in r),-np.mean([x[1][3] for x in r if x[1][2]=='HIT'] or [1]),i,r,c))
    print('as it is:',L[0][0],[f"{x[1][2]}{x[1][3]*1000:4.0f}" for x in L[0][3]])
    for k,_,i,r,c in sorted(L,key=lambda x:x[:2])[:12]: print(k,' '.join(f"{x[1][2]}{x[1][3]*1000:4.0f} {x[1][4]}" for x in r),'edge on head %3.0f'%r[0][2],c.round(3).tolist())
    H=np.array([l[0] for l in L]); X=np.array([l[4] for l in L]); print('correlation with hits (Ax Ay Az roll Bx By Bz Blean):',[round(float(np.corrcoef(X[:,j],H)[0,1]),2) for j in range(8)],round(time.time()-t0),'s')
