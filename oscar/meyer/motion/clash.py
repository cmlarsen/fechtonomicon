"""clash.py FILE.json ... [verbose] : where the solid shapes of the swords and the two men overlap, also between frames."""
import json,math,os,sys
from pathlib import Path
import numpy as np, mujoco as mj
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Ro,Slerp
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent))
from body import *
_src=(HERE.parent/'build.py').read_text(); _ns={'np':np,'math':math,'foot_lift':foot_lift,'TOE_Y':TOE_Y,'TOE_Z':TOE_Z,'unit':lambda v:np.asarray(v,float)/np.linalg.norm(v)}
exec(_src[_src.index('def limb(d,n,kind)'):_src.index('def restsolve')],_ns); frames=_ns['frames']
def spine(r):
    """the spine joints from the pelvis up"""
    p=np.array(r['pel'],float); R=np.array(r['Rpel'],float); o=[]; z=0
    for j,Q in zip(J,r['Rsp']): p=p+R[:,2]*(j-z); z=j; R=np.array(Q,float); o.append(p.tolist())
    return dict(r,Jsp=o)
CACHE=Path(os.path.expanduser('~/Library/Caches/oscar-motion')); SHAPES=json.load(open(CACHE/'shapes.json'))
ROWS=[(-.0,.0115,.0030),(.010,.0125,.0030),(.015,.0255,.0030),(.021,.0285,.0030),(.055,.0270,.0029),(.085,.0215,.0028),(.112,.0150,.0027),(.14,.0135,.0027),(.50,.0122,.0021),(.86,.0110,.0014),(.925,.0125,.0013),(.945,.0130,.0012),(BLADE,.0060,.0010)]
CUTS=[.012,.055,.085,.112,.14,.20,.26,.32,.38,.44,.50,.56,.62,.68,.74,.80,.86,.925,BLADE]; JOINTS=[.14,.26,.38,.50,.62,.74,.86]
BODY={'pelvis':'hips','waist':'waist','ribs':'ribs','chest':'chest','neck':'neck','head':'head',**{f'{a}.{s}':b+'.'+s for s in 'RL' for a,b in(('shoulder','upper_arm'),('yoke','clavicle'),('upper arm','upper_arm'),('elbow','forearm'),('forearm','forearm'),('thigh','thigh'),('knee','shin'),('shin','shin'),('foot','foot'),('hand','hand'))}}
BONES=list(dict.fromkeys(BODY.values()))
def hull(name,n=90):
    q=np.array(SHAPES['Oscar '+name]['v'])
    if name.startswith('foot'): m=np.eye(4)
    q=q[ConvexHull(q).vertices]
    if len(q)>n:
        d=np.array(Ro.random(n*2,random_state=1).apply([0,0,1.])); q=q[np.unique((q@d.T).argmax(0))]
    return q
def blade_boxes():
    z,w,t=np.array(ROWS).T
    for a,b in zip(CUTS,CUTS[1:]):
        k=np.linspace(a,b,9); yield a,b,float(np.interp(k,z,w).mean()),float(np.interp(k,z,t).mean())
def quat(R): x=Ro.from_matrix(R).as_quat(); return x[...,[3,0,1,2]]
def assets():
    return ''.join(f'<mesh name="{n}" vertex="{" ".join("%.5f"%v for v in hull(n).ravel())}"/>' for n in BODY if not n.startswith('foot'))
def body_xml(m):
    o=''
    for b in BONES:
        gs=''.join((f'<geom name="{m}.{n}" type="mesh" mesh="{n}" class="flesh{m}"/>' if not n.startswith('foot') else f'<geom name="{m}.{n}" type="box" pos="0 .06 -.035" size=".045 .125 .040" class="flesh{m}"/>') for n,k in BODY.items() if k==b)
        o+=f'<body name="{m}.{b}" mocap="true">{gs}</body>'
    return o
def hilt_xml(m): return f'<geom name="{m}:cross" type="capsule" fromto="-.113 0 -.004 .113 0 -.004" size=".0078" class="steel{m}"/><geom name="{m}:grip" type="cylinder" fromto="0 0 -.262 0 0 -.008" size=".0145" class="steel{m}"/><geom name="{m}:pommel" type="ellipsoid" pos="0 0 -.302" size=".0215 .0215 .024" class="steel{m}"/>'
def blade_xml(m,k,a,b,w,t,z0=0): return f'<geom name="{m}:blade{k}" type="box" pos="0 0 {(a+b)/2-z0:.5f}" size="{w:.5f} {t:.5f} {(b-a)/2:.5f}" class="steel{m}"/>'
def model(n=2):
    d=''.join(f'<default class="flesh{m}"><geom contype="0" conaffinity="0"/></default><default class="steel{m}"><geom contype="0" conaffinity="0"/></default>' for m in 'AB')
    w=''.join(body_xml(m)+f'<body name="{m}.feder" mocap="true">'+hilt_xml(m)+'</body>'+''.join(f'<body name="{m}.seg{j}" mocap="true">'+''.join(blade_xml(m,k,*x,z0=z) for k,x in enumerate(blade_boxes()) if z-1e-6<=x[0]<e-1e-6)+'</body>' for j,(z,e) in enumerate(zip([0,*JOINTS],[*JOINTS,2]))) for m in 'AB'[:n])
    return mj.MjModel.from_xml_string(f'<mujoco><default>{d}</default><asset>{assets()}</asset><worldbody>{w}</worldbody></mujoco>')
def segments(p,R,bend):
    """place and turn of the pieces of a bent blade"""
    o=[(p,R)]; z=0
    for j,h in enumerate(JOINTS): p=p+R[...,2]*(h-z); z=h; c,s=np.cos(bend[:,j]),np.sin(bend[:,j]); X=np.zeros((len(c),3,3)); X[:,0,0]=1; X[:,1,1]=X[:,2,2]=c; X[:,1,2]=-s; X[:,2,1]=s; R=R@X; o.append((p,R))
    return o
class Track:
    """bone matrices of both men over continuous time (frames)"""
    def __init__(s,men):
        s.T=len(men[0]); s.B=[[frames(spine(r)) for r in m] for m in men]; s.n=len(men); s.pos={}; s.rot={}
        for i,m in enumerate(s.B):
            for b in [*BONES,'feder']:
                M=np.array([x[b] for x in m]); s.pos[i,b]=M[:,:3,3]; s.rot[i,b]=Slerp(np.arange(s.T),Ro.from_matrix(M[:,:3,:3]))
        s.bend=[np.array([r.get('bend') or [0]*len(JOINTS) for r in m]) for m in men]
    def at(s,t):
        t=np.asarray(t,float); k=np.minimum(t.astype(int),s.T-2); f=(t-k)[:,None]
        q={a:(p[k]*(1-f)+p[k+1]*f,s.rot[a](t).as_matrix()) for a,p in s.pos.items()}
        for i,b in enumerate(s.bend):
            for j,x in enumerate(segments(*q[i,'feder'],b[k]*(1-f)+b[k+1]*f)): q[i,f'seg{j}']=x
        return q
def put(M,D,q,k):
    for (i,b),(p,R) in q.items(): j=M.body(f"{'AB'[i]}.{b}").mocapid[0]; D.mocap_pos[j]=p[k]; D.mocap_quat[j]=quat(R[k])
def pairs(M,n):
    g=[M.geom(i).name for i in range(M.ngeom)]; o=[]
    st={m:[i for i,x in enumerate(g) if x.startswith(m+':')] for m in 'AB'}; fl={m:[i for i,x in enumerate(g) if x.startswith(m+'.')] for m in 'AB'}
    for a in st['A']: o+=[(a,b,'sword on sword') for b in st['B']]
    for m,k in(('A','B'),('B','A')):
        for a in st[m]: o+=[(a,b,'other man') for b in fl[k]]; o+=[(a,b,'own body') for b in fl[m] if 'hand' not in g[b]]
    return o,g
def overlaps(men,sub=8):
    M=model(len(men)); D=mj.MjData(M); T=Track(men); ts=np.arange(0,(T.T-1)*sub+1)/sub; q=T.at(ts); P,g=pairs(M,len(men)); rad=M.geom_rbound; out={}; ft=np.zeros(6)
    for k,t in enumerate(ts):
        put(M,D,q,k); mj.mj_kinematics(M,D); x=D.geom_xpos
        a=np.array([p[0] for p in P]); b=np.array([p[1] for p in P]); near=np.flatnonzero(np.linalg.norm(x[a]-x[b],axis=1)<rad[a]+rad[b]+.002)
        for j in near:
            d=mj.mj_geomDistance(M,D,int(a[j]),int(b[j]),.01,ft)
            if d<-.0015: na,nb=g[a[j]],g[b[j]]; key=(P[j][2],na.rstrip('0123456789'),nb.rstrip('0123456789')); out.setdefault(key,{}).setdefault(k,0); out[key][k]=min(out[key][k],d)
    return out,ts
def side(men,sub=8):
    """the two blades as bent lines: signed distance where they come closest, whether they cross there, and the places on both blades"""
    T=Track(men); ts=np.arange(0,(T.T-1)*sub+1)/sub; q=T.at(ts); L=[]; Zs=[]
    for i in(0,1):
        P=[]; Z=[]
        for j,(z,e) in enumerate(zip([0,*JOINTS],[*JOINTS,BLADE])):
            p,R=q[i,f'seg{j}']; P.append(np.stack([p,p+R[...,2]*(e-z)],1)); Z.append((z,e))
        L.append(np.stack(P,1)); Zs=Z
    A,B=L[0][:,:,None],L[1][:,None,:]; p,a=A[...,0,:],A[...,1,:]-A[...,0,:]; r,b=B[...,0,:],B[...,1,:]-B[...,0,:]; w=p-r; dot=lambda x,y:(x*y).sum(-1); aa,bb,ab,aw,bw=dot(a,a),dot(b,b),dot(a,b),dot(a,w),dot(b,w); den=np.maximum(aa*bb-ab*ab,1e-12); u=(ab*bw-bb*aw)/den; v=(aa*bw-ab*aw)/den; N=np.cross(a,b); N=N/(np.linalg.norm(N,axis=-1,keepdims=True)+1e-12); s_=dot(w,N); inn=(u>=0)&(u<=1)&(v>=0)&(v<=1); k=np.where(inn,np.abs(s_),9).reshape(len(ts),-1).argmin(1); n=len(Zs); t=np.arange(len(ts)); i,j=k//n,k%n; z0=np.array([z for z,_ in Zs]); dz=np.array([e-z for z,e in Zs]); return ts,s_[t,i,j],inn.any((1,2)),z0[i]+dz[i]*u[t,i,j],z0[j]+dz[j]*v[t,i,j]
if __name__=='__main__':
    for f in [a for a in sys.argv[1:] if a.endswith('.json')]:
        m=json.load(open(f)); lo=m['trim'][0]; fps=m['fps']/30; sub=max(1,round(8/fps)); o,ts=overlaps(m['men'],sub); ts,s,inn,u,v=side(m['men'],sub); ts=ts/fps; name=m['name']; print('==',name)
        fl=np.flatnonzero(inn[1:]&inn[:-1]&(s[1:]*s[:-1]<0)); runs=np.split(np.flatnonzero(inn),np.flatnonzero(np.diff(np.flatnonzero(inn))>1)+1)
        print('   blades change sides at clip frames',[(round(float(ts[k]+lo),1),) for k in fl][:20])
        for r in runs:
            if len(r)>1: print(f'   crossed {ts[r[0]]+lo:.1f}-{ts[r[-1]]+lo:.1f}: side from {s[r].min()*1000:.0f} to {s[r].max()*1000:.0f} mm')
        for k,d in sorted(o.items()): t=np.array(sorted(d)); print('  ',k[0],k[1],k[2],f'{len(t)/sub/fps:.1f} frames, clip {ts[t[0]]+lo:.1f}-{ts[t[-1]]+lo:.1f}, deepest {-min(d.values())*1000:.0f} mm')
