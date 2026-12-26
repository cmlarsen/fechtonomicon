"""Oscar's hand: a real hand mesh (MakeHuman, CC0, hand_source.json) with a posable skeleton. Numpy only: used by the grip fitter and by Blender.
Hand space of a LEFT hand: x radial (thumb side), y distal (fingers), z dorsal, wrist at 0, metres. The right hand is the mirror image.
Pose: dict(index,middle,ring,little = [knuckle, middle joint, end joint, spread] in radians, 0 = straight in line with its own palm bone's plane;
           thumb = [toward the index +/away -, bend at the base, twist at the base, bend at the second joint, bend at the end joint, twist at the second joint]; cup = [ring, little] (these palm bones fold toward the thumb),
           swell = [ball of the thumb, finger roots] in metres: the muscle that bulges when the thumb closes, the flesh that bunches up under bent knuckles)"""
import json,os,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); FN=('index','middle','ring','little'); U,D,N=np.eye(3)
SCALE=dict(index=1.15,middle=1.15,ring=1.15,little=1.17,thumb=1.13)      # the source is a slim average hand: fingers longer and thicker, for a man of 1.80 m
TIP=.92; FAT=1.10
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def rot(ax,a): K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def subdivide(V,F,W):      # Catmull-Clark, weights go along
    n=len(V); X=np.c_[V,W]; E={}; FP=np.array([X[f].mean(0) for f in F]); fe=[]
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(i)
    ek=list(E); ei={e:n+len(F)+k for k,e in enumerate(ek)}; mid=np.array([(X[a]+X[b])/2 for a,b in ek]); EP=np.array([(m*2+FP[E[e]].sum(0))/4 if len(E[e])==2 else m for e,m in zip(ek,mid)])
    Q=np.zeros_like(X); R=np.zeros_like(X); cf=np.zeros(n); ce=np.zeros(n); bd=np.zeros(n,bool); B=np.zeros_like(X); cb=np.zeros(n)
    for i,f in enumerate(F): Q[f]+=FP[i]; cf[f]+=1
    for e,m in zip(ek,mid):
        for a in e:
            R[a]+=m; ce[a]+=1
            if len(E[e])==1: bd[a]=True; B[a]+=m; cb[a]+=1
    k=ce[:,None]; P=(Q/cf[:,None]+2*R/k+(k-3)*X)/k; P[bd]=(X[bd]*2+B[bd])/(2+cb[bd])[:,None]
    G=[[f[j],ei[(min(f[j],f[(j+1)%len(f)]),max(f[j],f[(j+1)%len(f)]))],n+i,ei[(min(f[j],f[j-1]),max(f[j],f[j-1]))]] for i,f in enumerate(F) for j in range(len(f))]
    Y=np.r_[P,FP,EP]; return Y[:,:3],G,Y[:,3:]
def neighbours(F,n):
    a=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); a=np.unique(np.r_[a,a[:,::-1]],axis=0); return a[:,0],a[:,1],np.bincount(a[:,0],minlength=n)
def smooth(X,nb,k=1,m=None):
    i,j,c=nb
    for _ in range(k):
        Y=np.zeros_like(X); np.add.at(Y,i,X[j]); Y/=c[:,None]; X=Y if m is None else X+(Y-X)*m[:,None]
    return X
class Hand:
    def __init__(s,level=1):
        d=json.load(open(HD+'/hand_source.json')); V=np.array(d['V']); W=np.array(d['W']); F=d['F']; s.names=d['bones']; J={k:np.array(v) for k,v in d['J'].items()}; ix=s.names.index
        # featureless: each fingertip is drawn onto a rounded pad, the nails disappear
        nb=neighbours(F,len(V))
        for f in FN+('thumb',):
            a,b=J[f+'.3']; L=np.linalg.norm(b-a); y=(b-a)/L; t=(V-a)@y/L; w=W[:,ix(f+'.3')]+W[:,ix(f+'.2')]; k=(w>.5)&(t>-.1)&(t<.45); q=V[k]-a; q=q-np.outer(q@y,y); c=(q.max(0)+q.min(0))/2; r=np.median(np.linalg.norm(q-c,axis=1)); a,b=a+c,b+c*.7; y=unit(b-a); m=np.where(w>.5,np.clip((t-.10)/.35,0,1),0); r1=r*TIP
            def pad(X): h=np.clip((X-a)@y,0,L-r1*.75); o=a+np.outer(h,y); e=X-o; return o+e/np.maximum(np.linalg.norm(e,axis=1),1e-6)[:,None]*(r+(r1-r)*h/L)[:,None]
            for _ in range(12): V=V+(pad(V)-V)*m[:,None]; V=smooth(V,nb,1,m*.6)
            V=V+(pad(V)-V)*m[:,None]
        # the wrist stub runs straight back along the forearm and stays inside it
        k=V[:,1]<.004; A=np.c_[np.ones(k.sum()),V[k,1]]; c,*_=np.linalg.lstsq(A,V[k][:,[0,2]],rcond=None); t=np.clip((.014-V[:,1])/.026,0,1); t=t*t*(3-2*t); q=V[:,[0,2]]-(c[0]+np.outer(V[:,1],c[1]))*t[:,None]; l=np.linalg.norm(q,axis=1); V=V.copy(); V[:,[0,2]]=q*(1-t+t*np.minimum(1,.0225/np.maximum(l,1e-6)))[:,None]
        # longer and thicker fingers, scaled about the knuckle
        for f in FN+('thumb',):
            q=s.SC=SCALE[f]; o=J[f+'.1'][0].copy(); w=W[:,[ix(f'{f}.{i}') for i in(1,2,3)]]; k=w.sum(1) if f!='thumb' else w[:,1:].sum(1)+w[:,0]*.5; V=V+(V-o)*((q-1)*k)[:,None]
            for i in(1,2,3): J[f'{f}.{i}']=o+(J[f'{f}.{i}']-o)*q
        for f in FN+('thumb',):      # thicker without growing longer
            for i in(1,2,3): a,b=J[f'{f}.{i}']; y=unit(b-a); q=V-a; V=V+(q-np.outer(q@y,y))*((FAT-1)*W[:,ix(f'{f}.{i}')]*(1 if (f,i)!=('thumb',1) else .3))[:,None]
        for _ in range(level): V,F,W=subdivide(V,F,W)
        W=np.maximum(W,0); s.nb=neighbours(F,len(V))
        W=smooth(W,s.nb,1+level); W/=W.sum(1)[:,None]; s.V,s.F,s.W,s.J=V,F,W,J
        # rest frames: columns side, along, back of the finger; offsets of each joint in its parent
        s.rest={'hand':(np.zeros(3),np.eye(3))}; s.par={}; s.len={}; s.a0={}
        for f in FN:
            c,k=J['palm.'+f]; y=unit(k-c); x=unit(U-y*(U@y)); s.rest['palm.'+f]=(c,np.c_[x,y,np.cross(x,y)]); s.par['palm.'+f]='hand'
        for f in FN+('thumb',):
            p=[J[f+'.1'][0],J[f+'.2'][0],J[f+'.3'][0],J[f+'.3'][1]]; dd=[unit(b-a) for a,b in zip(p,p[1:])]; side=unit(np.cross(dd[1]+dd[2],dd[0])) if f!='thumb' else unit(np.cross(dd[0],-(dd[2]-dd[0])))
            if f!='thumb': side=unit(side*.5+unit(U*np.sign(side[0])-dd[0]*(dd[0][0]*np.sign(side[0])))*.5); side*=np.sign(side[0])
            for i in range(3):
                y=unit(p[i+1]-p[i]); x=unit(side-y*(side@y)); s.rest[f'{f}.{i+1}']=(p[i],np.c_[x,y,np.cross(x,y)]); s.len[f'{f}.{i+1}']=np.linalg.norm(p[i+1]-p[i]); s.par[f'{f}.{i+1}']=f'{f}.{i}' if i else ('palm.'+f if f!='thumb' else 'hand')
        s.order=['palm.'+f for f in FN]+[f'{f}.{i}' for f in FN+('thumb',) for i in(1,2,3)]
        s.loc={n:(s.rest[s.par[n]][1].T@(s.rest[n][0]-s.rest[s.par[n]][0]),s.rest[s.par[n]][1].T@s.rest[n][1]) for n in s.order}
        for f in FN:      # resting bend of each joint, so that pose angles are absolute
            for i in(1,2,3): R=s.loc[f'{f}.{i}'][1]; s.a0[f'{f}.{i}']=-np.arctan2(R[2,1],R[1,1])
        s.IB={n:(R.T,-R.T@p) for n,(p,R) in s.rest.items()}; s.NV=s.normals(V)
        ix=s.names.index; n=s.NV; a=W[:,ix('thumb.1')]*np.clip((n@unit([-.45,.35,-.8])-.0)/.5,0,1); f=np.zeros(len(V))
        for g in FN: p,R=s.rest[g+'.1']; t=(V-p)@R[:,1]/s.len[g+'.1']; f=np.maximum(f,(W[:,ix(g+'.1')]+W[:,ix('palm.'+g)]).clip(0,1)*np.clip(-n@R[:,2]/.5,0,1)*np.clip(1-np.abs(t-.22)/.45,0,1))
        s.SW=smooth(np.c_[a/a.max(),f],s.nb,6)
    def normals(s,V):
        F=np.array(s.F); n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); o=np.zeros_like(V)
        for k in range(4): np.add.at(o,F[:,k],n)
        return o/np.maximum(np.linalg.norm(o,axis=1),1e-12)[:,None]
    def fk(s,w):
        o={'hand':s.rest['hand']}; cup=dict(zip(('ring','little'),w.get('cup',(0,0)))); v=list(w['thumb'])+[0]*6
        for n in s.order:
            p,R=o[s.par[n]]; l,Q=s.loc[n]; f,i=n.split('.') if n[0]!='p' else (n[5:],'p')
            if i=='p': X=rot(U,-cup.get(f,0))@rot(D,-.5*cup.get(f,0))
            elif f=='thumb': X={'1':rot(N,v[0])@rot(D,v[2])@rot(U,-v[1]),'2':rot(D,v[5])@rot(U,-v[3]),'3':rot(U,-v[4])}[i]
            else: X=(rot(N,-w[f][3]) if i=='1' else np.eye(3))@rot(U,-(w[f][int(i)-1]-s.a0[n]))
            o[n]=(p+R@l,R@Q@X)
        return o
    def mats(s,w):
        o=s.fk(w); o['arm']=s.rest['hand']; IB=dict(s.IB,arm=s.IB['hand']); return np.array([np.c_[o[n][1]@IB[n][0],o[n][0]+o[n][1]@IB[n][1]] for n in s.names])
    def sign(s,q):      # each bone's quaternion on the side of its parent, also when a finger is bent by more than 180 degrees in all
        ix=s.names.index
        if q[ix('arm')]@q[ix('hand')]<0: q[ix('arm')]*=-1
        for n in s.order:
            if q[ix(n)]@q[ix(s.par[n])]<0: q[ix(n)]*=-1
    def press(s,P,dist,pull=.0022,it=8):
        """Flesh against the sword (dist = signed distance): nothing goes inside, skin that faces it closely lies flat on it, and the pressed-out flesh swells beside the contact."""
        def both(X): e=2e-4; d=dist(X); g=np.stack([dist(X+e*a)-dist(X-e*a) for a in np.eye(3)],1); return d,g/np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]
        n=s.normals(P); d,o=both(P); inn=d<0; f=np.clip((-(n*o).sum(1)-.25)/.35,0,1)
        m=np.where(inn,-d,-np.where(d<pull,d,np.maximum(0,2*pull-d))*f); b=smooth(np.maximum(m,0)[:,None],s.nb,10)[:,0]; u=o*m[:,None]
        for _ in range(it): k=smooth(u,s.nb,1); u=np.where((inn|(d<pull)&(f>.5))[:,None],u,k)
        X=P+u+n*(np.clip(b*.35,0,.0012)*~inn)[:,None]
        for k in range(4):
            d,o=both(X); X=X+o*np.maximum(0,.00005-d)[:,None]
            if k<3: near=np.clip(1-np.abs(d)/.004,0,1); Y=smooth(X,s.nb,1); X=X+(Y-X)*(.35*near)[:,None]
        return X
    def skin(s,w,ix=None,M=None):
        """Dual-quaternion skinning: keeps the volume at bent joints (Blender: Armature modifier, Preserve Volume)."""
        M=s.mats(w) if M is None else M; V=s.V+s.NV*(s.SW@np.array(w.get('swell',(0,0))))[:,None]; V=V if ix is None else V[ix]; W=s.W if ix is None else s.W[ix]; q=np.array([quat(m[:,:3]) for m in M]);  s.sign(q); t=np.c_[np.zeros(len(M)),M[:,:,3]]; e=.5*qm(t,q)
        Q=W@q; E=W@e; n=np.linalg.norm(Q,axis=1)[:,None]; Q/=n; E/=n; c=Q*[1,-1,-1,-1]; T=2*qm(E,c)[:,1:]; a=Q[:,1:]; return V+2*np.cross(a,np.cross(a,V)+Q[:,:1]*V)+T
    def blend(s,M):      # the rotation that skin() gives each vertex
        q=np.array([quat(m[:,:3]) for m in M]); s.sign(q); Q=s.W@q; Q/=np.linalg.norm(Q,axis=1)[:,None]; w,x,y,z=Q.T
        return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],-1),np.stack([2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],-1),np.stack([2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1)],1)
def qm(a,b): w=a[:,:1]*b[:,:1]-(a[:,1:]*b[:,1:]).sum(1)[:,None]; return np.c_[w,a[:,:1]*b[:,1:]+b[:,:1]*a[:,1:]+np.cross(a[:,1:],b[:,1:])]
def quat(R):
    K=np.array([[R[0,0]-R[1,1]-R[2,2],0,0,0],[R[0,1]+R[1,0],R[1,1]-R[0,0]-R[2,2],0,0],[R[0,2]+R[2,0],R[1,2]+R[2,1],R[2,2]-R[0,0]-R[1,1],0],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R[0,0]+R[1,1]+R[2,2]]])/3; e,v=np.linalg.eigh(K); q=v[[3,0,1,2],-1]; return q if q[0]>=0 else -q
REST=dict(index=[.1,.2,.15,0],middle=[.1,.2,.15,0],ring=[.1,.2,.15,0],little=[.1,.2,.15,0],thumb=[0]*6,cup=[0,0])

POMZ=np.array([-.325,-.323,-.317,-.305,-.289,-.275,-.265,-.262,-.2615,-.215,-.135,-.07,0]); POMR=np.array([.004,.010,.0185,.0225,.0185,.0130,.0140,.0120,.0128,.0135,.0148,.0145,.0143])      # radius along the handle (build.py: grip and pommel)
def sword(P,C,ax,E,cx,r,full=True):
    """Signed distance to the hilt. cx = where the cross sits along the axis, measured from the hand's centre C; E = true edge. full: cross and blade as well as the round handle."""
    q=P-C; a=q@ax-cx; p=q-np.outer(q@ax,ax); l=np.linalg.norm(p,axis=1); d=l-r
    if not full: return d
    e=q@E; f=q@np.cross(ax,E); h=np.maximum(a,0); d=np.where(h>0,np.hypot(np.maximum(d,0),h),d)
    c=np.hypot(a+.004,f)-(.0063+.0036*np.exp(-(e/.013)**2)); c=np.where(np.abs(e)>.122,np.hypot(np.maximum(c,0),np.abs(e)-.122),c)
    w=np.interp(a,[0,.010,.015,.021,.055,.085,.112],[.0115,.0125,.0255,.0285,.0270,.0215,.0150]); X=np.abs(e)-w; Y=np.abs(f)-.0030; b=np.where(a<0,np.sqrt(np.maximum(X,0)**2+np.maximum(Y,0)**2+a*a),np.hypot(np.maximum(X,0),np.maximum(Y,0))+np.minimum(np.maximum(X,Y),0))
    return np.minimum(np.minimum(d,c),b)
def hilt_end(P,C,ax,z0):
    """Signed distance to the end of the handle with the pommel, z0 = place of the hand's centre on the sword (0 = cross, negative toward the pommel)."""
    q=P-C; z=q@ax+z0; l=np.linalg.norm(q-np.outer(q@ax,ax),axis=1); k=np.linspace(-.325,-.12,206); R=np.interp(k,POMZ,POMR); i=np.clip(((z+.325)/.001).astype(int),0,205)
    d=np.full(len(P),9.)      # nearest point of the profile within 12 mm along the axis
    for j in range(-12,13): m=np.clip(i+j,0,205); d=np.minimum(d,np.hypot(z-k[m],l-R[m]))
    return np.where((l<np.interp(z,k,R))&(z>-.325),-d,d)
BLW,BLT=.0121,.0020      # half width and half thickness of the blade where the left hand takes it
def slab(P,C,ax,E,w=BLW,t=BLT):
    """Signed distance to the flat blade under the left hand (half-sword); E = direction of an edge."""
    q=P-C; X=np.abs(q@E)-w; Y=np.abs(q@np.cross(ax,E))-t; return np.hypot(np.maximum(X,0),np.maximum(Y,0))+np.minimum(np.maximum(X,Y),0)
def surface(g,v,C,ax,E,cx,r): return (lambda P:slab(P,C,ax,E)) if g=='blade' else (lambda P:hilt_end(P,C,ax,cx)) if g in('pommel','loose') else (lambda P:sword(P,C,ax,E,cx,r,g!='handshake'))
