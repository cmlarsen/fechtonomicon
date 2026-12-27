"""Clothes made here, not taken from MakeHuman: plunderhosen with braces, a plain shirt, stockings. Everything in Oscar's rest pose (metres, z up, facing -y). Each maker returns a list of parts: name, V, F, UV, W (weights by bone), M (material per face), mats."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))

def trunk(z):
    a,b,c=sm(.975,1.045,z),sm(1.06,1.14,z),sm(1.15,1.23,z); return {'hips':1-a,'waist':a*(1-b),'ribs':a*b*(1-c),'chest':a*b*c}

def contour(P,z,c,n=48,half=.018):
    """polar outline of the points near height z, seen from c, as a function of the direction"""
    q=P[abs(P[:,2]-z)<half][:,:2]-c; t=np.arange(n)*2*np.pi/n; u=np.c_[np.cos(t),np.sin(t)]; h=(q@u.T).max(0)      # support function: cloth spans hollows
    h=(np.roll(h,1)+2*h+np.roll(h,-1))/4
    def r(d):
        k=u@d; ok=k>.05; return (h[ok]/k[ok]).min()
    return r

def plunder(P,J,two=('red','black')):
    PAN,COL=6,9; N=PAN*COL; zs=np.r_[np.linspace(1.012,.80,14),np.linspace(.78,.50,15),np.linspace(.485,.424,10)]; out=[]
    V=[];F=[];UV=[];W=[];M=[]
    prof=np.array([(.40,.070),(.424,.072),(.440,.100),(.462,.132),(.50,.156),(.56,.166),(.64,.160),(.72,.148),(.82,.132),(.92,.125),(1.02,.120)])
    hipc={z:contour(P,max(z,.86),np.array([0,.005])) for z in zs}
    for s,sg in(('.L',1),('.R',-1)):
        HP,KN,AN=(J[k+s] for k in('thigh','shin','foot')); base=len(V)
        for i,z in enumerate(zs):
            c=np.array([np.interp(z,[AN[2],KN[2],HP[2]],[p[k] for p in(AN,KN,HP)]) for k in(0,1)]); c[0]+=sg*.018*sm(.99,.75,z)*sm(.42,.52,z); c[1]-=.004
            u=i/(len(zs)-1); red=np.interp(z,[.42,.50,.70,.88,1.012],[.50,.56,.56,.44,.16])*2/PAN; blk=2/PAN-red; top=sm(.86,1.0,z); bot=sm(.53,.44,z)
            for j in range(N+1):
                p,f=divmod(j%N,COL); f/=COL; start=(p//2)*(red+blk)-blk/2; a=2*np.pi*(start+(f*blk if p%2==0 else blk+f*red))
                d=np.array([-np.cos(a)*sg,-np.sin(a)])
                rl=np.interp(z,prof[:,0],prof[:,1]); body=hipc[z]; lo,hi=0.,.4
                for _ in range(18):
                    m=(lo+hi)/2; q=c+d*m-[0,.005]; n=np.linalg.norm(q); lo,hi=(m,hi) if n<body(q/n)+.012 else (lo,m)
                k=sm(1.0,.80,z); r=lo*(1-k)+max(rl,lo*(1-sm(.88,.78,z)))*k
                puff=np.sin(np.pi*f); r*=1+.055*puff*(1-top)*(1-bot)
                r+=(.012*top*np.cos(a*21+.6*np.sin(3*a))+.010*bot*np.cos(a*23+.8*np.sin(2*a+1)))*sm(1.014,.985,z)*sm(.422,.436,z)
                r+=.0055*np.sin(a*9+14*z+sg)*sm(.95,.75,z)*sm(.44,.56,z)+.004*np.sin(a*5-31*z)*sm(.95,.75,z)*sm(.44,.56,z)
                v=np.array([*(c+d*r),z]); v[2]-=.020*sm(.80,.58,z)*sm(.43,.52,z)*(1+.5*np.sin(a*3+sg))*.5
                free=sm(.80,.73,z); x=v[0]*sg; v[0]=sg*(max(x,0)*(1-free)+x*free); V.append(v); UV.append((a*.13,z))
                th=float(sm(.985,.80,z)); sh=float(sm(.62,.435,z)); own=.5+.5*float(sm(0,.10,v[0]*sg)); own=own+(1-own)*float(free); w=trunk(z); w={b:x_*(1-th) for b,x_ in w.items()}
                w['thigh'+s]=th*(1-sh)*own; w['thigh'+('.R' if s=='.L' else '.L')]=th*(1-sh)*(1-own); w['shin'+s]=th*sh; W.append(w)
        for i in range(len(zs)-1):
            for j in range(N):
                q=[base+i*(N+1)+j,base+(i+1)*(N+1)+j,base+(i+1)*(N+1)+j+1,base+i*(N+1)+j+1]
                if all(abs(V[k][0])<1e-5 for k in q): continue
                F.append(q if sg<0 else q[::-1]); M.append(0 if (j//COL)%2 else 1)
    out.append(dict(name='plunder',V=V,F=F,UV=UV,W=W,M=M,mats=two))
    # waistband, fly and cuffs
    V=[];F=[];UV=[];W=[]
    def ring(fn,rows,n,weigh):
        b=len(V)
        for i in range(rows+1):
            for j in range(n+1): p=fn(i/rows,2*np.pi*(j%n)/n); V.append(p); UV.append((j/n,p[2])); W.append(weigh(p))
        for i in range(rows):
            for j in range(n): F.append([b+i*(n+1)+j,b+i*(n+1)+j+1,b+(i+1)*(n+1)+j+1,b+(i+1)*(n+1)+j])
    c0=np.array([0,.005]); lv=np.linspace(.995,1.105,8); cs=[contour(P,z,c0) for z in lv]
    def waist(u,a):
        z=.998+.104*np.clip(u,0,1); d=np.array([np.cos(a),np.sin(a)]); r=np.interp(z,lv,[f(d) for f in cs])+.016-.007*abs(2*u-1)**6; r+=.0035*(abs(d[0]-.012)<.035 and d[1]<0); return np.array([*(c0+d*r),z])
    ring(waist,6,60,lambda p:trunk(p[2]))
    for s in('.L','.R'):
        sg=1 if s=='.L' else -1; KN,AN=J['shin'+s],J['foot'+s]; leg=P[P[:,0]*sg>0]; cen=lambda z:np.array([np.interp(z,[AN[2],KN[2]],[p[k] for p in(AN,KN)]) for k in(0,1)]); lz=np.linspace(.36,.44,5); fs=[contour(leg,z,cen(z)) for z in lz]
        def cuff(u,a,sg=sg,cen=cen,fs=fs):
            z=.374+.060*u; d=np.array([np.cos(a),np.sin(a)]); r=np.interp(z,lz,[f(d) for f in fs])+.011-.004*abs(2*u-1)**6; return np.array([*(cen(z)+d*r),z])
        ring(cuff,4,28,lambda p,s=s:{'shin'+s:1})
        for k in(-1,1):      # the ends of the drawcord
            p0=cuff(.2,(0 if sg>0 else np.pi)+.25*k*sg); b=len(V)
            for i in range(6):
                for q in range(5): t=2*np.pi*q/4; V.append(p0+np.array([sg*(.004+.004*np.sin(i))+.0018*np.cos(t),.0018*np.sin(t)+.002*k*i,-.012*i])); UV.append((q/4,i/6)); W.append({'shin'+s:1})
            F.extend([b+i*5+q,b+i*5+q+1,b+i*5+q+6,b+i*5+q+5] for i in range(5) for q in range(4))
    out.append(dict(name='band',V=V,F=F,UV=UV,W=W,M=[0]*len(F),mats=('black',))); return out

def braces(V0,F0,W0):
    """straps that lie on the shirt; they take its weights"""
    t=BVHTree.FromPolygons([Vector(v) for v in V0],[list(f) for f in F0]); V=[];F=[];UV=[];W=[]; V0=np.array(V0)
    def weigh(p):
        k=np.argsort(((V0-p)**2).sum(1))[:3]; o={}
        for i in k:
            for b,x in W0[i].items(): o[b]=o.get(b,0)+x/3
        return o
    def lay(x,a,off):
        o=Vector((x,.0,1.22)); d=Vector((0,-np.cos(a),np.sin(a))); h=t.ray_cast(o+d*.6,-d); p=h[0] if h[0] else o+d*.2; return np.array(p)+np.array(d)*off
    for sg in(1,-1):
        A=np.linspace(-.78,np.pi+.80,64); X=np.interp(A,[-.8,.9,1.6,2.4,np.pi+.8],[.088,.092,.098,.080,.045])*sg; mid=np.array([lay(x,a,0) for x,a in zip(X,A)]); keep=mid[:,2]>1.075; A,X=A[keep],X[keep]
        for half,off,sel in((.018,.0085,slice(None)),):
            b=len(V); rows=len(A)
            for x,a in zip(X[sel],A[sel]):
                for e in(-1,-.96,-.5,0,.5,.96,1): V.append(lay(x+e*half,a,off if abs(e)<1 else .001)); UV.append((e*half,a*.2)); W.append(None)
            for i in range(b,len(V)): W[i]=weigh(V[i])
            F.extend([b+i*7+j,b+i*7+j+1,b+i*7+j+8,b+i*7+j+7] for i in range(rows-1) for j in range(6))
        for a0,h2,w2,th in((.40,.026,.024,.013),(.93,.012,.022,.011)):      # buckle and slider
            i=int(np.argmin(abs(A-a0))); p=lay(X[i],A[i],0); up=lay(X[i],A[i]+.06,0)-lay(X[i],A[i]-.06,0); up/=np.linalg.norm(up); x=np.array([1.,0,0]); n=np.cross(x,up); n*=np.sign(-n[1]); w=weigh(p); b=len(V)
            for e in((1.,0.),(.86,1.)):
                for q in((-1,-1),(1,-1),(1,1),(-1,1)): V.append(p+x*q[0]*w2*e[0]+up*q[1]*h2*e[0]+n*(.006+th*e[1])); UV.append((0,0)); W.append(w)
            F.extend([[b+4,b+5,b+6,b+7]]+[[b+k,b+(k+1)%4,b+4+(k+1)%4,b+4+k] for k in range(4)])
    return [dict(name='braces',V=V,F=F,UV=UV,W=W,M=[0]*len(F),mats=('black',))]

def second_skin(name,P,F,W,UVS,pick,ease,rounds,mat):
    """cloth that follows the body: its own faces, smoothed and moved outwards"""
    face=[k for k,f in enumerate(F) if all(pick[i] for i in f)]; ids=sorted({i for k in face for i in F[k]}); m={i:k for k,i in enumerate(ids)}; V=P[ids].copy(); G=[[m[i] for i in F[k]] for k in face]; n=len(V); E=np.array([(f[i],f[(i+1)%len(f)]) for f in G for i in range(len(f))]); key={}
    for a,b in E.tolist(): key[(min(a,b),max(a,b))]=key.get((min(a,b),max(a,b)),0)+1
    rim=np.zeros(n,bool); [rim.__setitem__([a,b],True) for (a,b),c in key.items() if c==1]; deg=np.bincount(E.ravel(),minlength=n)[:,None]
    N=np.zeros_like(V)
    for f in G: q=V[f]; N[f]+=np.cross(q[2]-q[0],q[-1]-q[1])
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; o=V.copy()
    for _ in range(rounds):
        s=np.zeros_like(V); np.add.at(s,E[:,0],V[E[:,1]]); np.add.at(s,E[:,1],V[E[:,0]]); q=s/deg; q[rim]=V[rim]; V=V*.5+q*.5
    lost=np.maximum(0,-((V-o)*N).sum(1))[:,None]
    for _ in range(rounds): q=np.zeros_like(lost); np.add.at(q,E[:,0],lost[E[:,1]]); np.add.at(q,E[:,1],lost[E[:,0]]); lost=lost*.5+q/deg*.5      # evened out, or the cloth would trace every small bump under it
    V+=N*lost; V+=N*ease
    return [dict(name=name,V=list(V),F=G,UV=None,loops=[UVS[k] for k in face],W=[W[i] for i in ids],M=[0]*len(G),mats=(mat,))]

def collar(P):
    """a low stand-up collar that hides the edge of the shirt"""
    c=np.array([P[:,0].mean()*0,.5*(P[:,1].max()+P[:,1].min())]); n=48; lz=np.linspace(1.49,1.56,6); fs=[contour(P,z,c,half=.012) for z in lz]; B=Part('collar',('shirt',)); g=[]
    for u,o in((0,.004),(.12,.0125),(.35,.0135),(.65,.0135),(.90,.0130),(1.,.0105),(.97,.0065),(.80,.0055)):      # up the outside, over the edge and a little way down the inside
        g.append([])
        for j in range(n+1):
            a=2*np.pi*(j%n)/n; d=np.array([np.cos(a),np.sin(a)]); z=1.490+.010*d[1]+u*(.046+.006*d[1]); r=min(max(np.interp(z,lz,[f(d) for f in fs]),.050),.078)+o; g[-1].append(np.array([*(c+d*r),z]))
    B.grid(g,lambda i,j:(j/n*.4,i*.008),lambda p:(lambda k:{'chest':1-k,'neck':k})(float(sm(1.475,1.54,p[2])))); return [B.done()]

class Part:
    def __init__(s,name,mats): s.name=name; s.mats=mats; s.V=[]; s.F=[]; s.UV=[]; s.W=[]; s.M=[]
    def grid(s,pts,uvs,weigh,mat=0,loop=False,skip=None):
        """pts: rows x columns x 3; loop: the last column repeats the first"""
        b=len(s.V); R,C=len(pts),len(pts[0])
        for i in range(R):
            for j in range(C): s.V.append(np.asarray(pts[i][j],float)); s.UV.append(tuple(uvs(i,j))); s.W.append(weigh(s.V[-1]))
        for i in range(R-1):
            for j in range(C-1):
                if skip and skip(i,j): continue
                s.F.append([b+i*C+j,b+i*C+j+1,b+(i+1)*C+j+1,b+(i+1)*C+j]); s.M.append(mat)
    def box(s,p,x,y,n,size,w,mat=0,inset=.85):
        b=len(s.V)
        for e in((1.,-.3),(1.,.6),(inset,1.)):
            for q in((-1,-1),(1,-1),(1,1),(-1,1)): s.V.append(p+x*q[0]*size[0]*e[0]+y*q[1]*size[1]*e[0]+n*size[2]*e[1]); s.UV.append((0,0)); s.W.append(w)
        for r in(0,4): s.F+=[[b+r+k,b+r+(k+1)%4,b+r+4+(k+1)%4,b+r+4+k] for k in range(4)]
        s.F.append([b+8,b+9,b+10,b+11]); s.M+=[mat]*9
    def stud(s,p,n,r,w,mat):
        n=n/np.linalg.norm(n); x=np.cross(n,[0,0,1.]); x/=max(np.linalg.norm(x),1e-6); y=np.cross(n,x); b=len(s.V)
        for e in((1.,0.),(.9,.45),(.5,.75)):
            for k in range(8): t=k*np.pi/4; s.V.append(p+(x*np.cos(t)+y*np.sin(t))*r*e[0]+n*r*e[1]); s.UV.append((0,0)); s.W.append(w)
        s.F+=[[b+i*8+k,b+i*8+(k+1)%8,b+i*8+8+(k+1)%8,b+i*8+8+k] for i in(0,1) for k in range(8)]+[[b+16+k for k in range(8)]]; s.M+=[mat]*17
    def done(s,weld=True): return dict(name=s.name,V=s.V,F=s.F,UV=s.UV,W=s.W,M=s.M,mats=s.mats,weld=weld)

def upper(p):
    w=trunk(p[2]); y=float(sm(1.34,1.42,p[2])*sm(.05,.13,abs(p[0]))); c=w['chest']; w['chest']=c*(1-y); w['clavicle'+('.L' if p[0]>0 else '.R')]=c*y; return w

def jacket(T,A,J):
    """quilted fencing jacket. T: points of the trunk with neck, A: {side: points of the arm}"""
    import bmesh
    c=np.array([0,.005]); out=Part('jacket',('jacket','webbing','buckle')); CH=28; PER=4; N=CH*PER
    lz=np.linspace(.90,1.30,17); fs=[contour(T,z,c) for z in lz]
    bm=bmesh.new(); [bm.verts.new(p) for p in T[(T[:,2]>1.18)&(T[:,2]<1.505)]]; bmesh.ops.convex_hull(bm,input=bm.verts); hull=BVHTree.FromBMesh(bm); mid=np.array([*c,1.28])
    def low(a): return .925-.028*np.exp(-((np.sin(a)+1)/.35)**2)+.010*np.sin(a)
    def surf(a,u,off=0.):
        d=np.array([np.cos(a),np.sin(a)])
        if u<=.62:
            z=low(a)+(1.28-low(a))*u/.62; r=np.interp(z,lz,[f(d) for f in fs])+.018+.012*np.exp(-((z-1.12)/.08)**2)+.017*sm(1.13,.99,z)*(1-.3*sm(.99,.93,z)); return np.array([*(c+d*(r+off)),z])
        t=(u-.62)/.38; lo,hi=0,np.pi/2
        def hit(ph):
            v=np.array([*(d*np.cos(ph)),np.sin(ph)]); h=next((h for e in(0,1e-3,-1e-3,3e-3) if (h:=hull.ray_cast(Vector(mid+v*.8+[e,e,0]),Vector(-v))[0])),None); return (np.array(h) if h else mid+v*.1),v
        for _ in range(16):
            m=(lo+hi)/2; p,_v=hit(m); lo,hi=(m,hi) if np.linalg.norm(p[:2]-c)>.066 else (lo,m)
        p,v=hit(lo*t); return p+v*(.018+off)
    us=np.r_[np.linspace(0,.62,17),np.linspace(.65,1,13)]
    left=-np.pi/2+.36      # the front edge, on his left
    def quilt(a,u): return .0050*(abs(np.sin(a*CH/2))**.4-.4)*(1-.7*sm(.90,1.,u))*sm(0,.03,u)
    pts=[[surf(a,u,quilt(a,u)+.004*float(-np.pi/2-.9<a<left)*sm(0,.05,u)) for a in np.linspace(-np.pi,np.pi,N+1)] for u in us]
    lip=[[p+(np.array([*c,p[2]])-p)*.10+[0,0,.012] for p in pts[0]]]; pts=lip+pts
    out.grid(pts,lambda i,j:(j/N*1.0,i*.022),upper)
    strip=[[surf(left+(k-1.5)*.030+.10*(1-u)*0+.05*(.5-u),u,.0085 if k in(1,2) else .002) for k in range(4)] for u in us]; out.grid(strip,lambda i,j:(j*.01,i*.016),upper,1)
    # belt at the back with its buckle
    zb=1.065; ub=lambda a:.62*(zb-low(a))/(1.28-low(a)); arc=np.linspace(np.pi/2-.95,np.pi/2+.95,26); belt=[[surf(a,ub(a)+(k-1.5)*.0135,.010 if k in(1,2) else .004) for a in arc] for k in range(4)]; out.grid(belt,lambda i,j:(j*.02,i*.007),upper,1)
    p=surf(np.pi/2+.12,ub(np.pi/2),.012); out.box(p,np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]),(.016,.017,.006),upper(p),2)
    # collar: two quilted rounds, the outer end closed on his left with a tab
    K=80; rows=np.linspace(0,1,10); nz=np.linspace(1.47,1.57,8); nf=[contour(T[abs(T[:,0])<.075],z,c,half=.012) for z in nz]
    def col(a,u,off=0.):
        d=np.array([np.cos(a),np.sin(a)]); z=1.494+.012*d[1]+u*(.074+.010*d[1]); r=max(np.interp(min(z,1.548),nz,[f(d) for f in nf])+.013,.068)+.005*u+.004*np.sqrt(abs(np.sin(u*np.pi*2)))+off; return np.array([*(c+d*r),z])
    neck=lambda p:(lambda k:{'chest':1-k,'neck':k})(float(sm(1.48,1.56,p[2])))
    ring=[[col(a,u) for a in np.linspace(-np.pi,np.pi,K+1)] for u in rows]; ring+=[[p+(np.array([*c,p[2]])-p)*.16-[0,0,.001] for p in ring[-1]],[p+(np.array([*c,p[2]])-p)*.19-[0,0,.03] for p in ring[-1]]]
    out.grid(ring,lambda i,j:(j/K*.4,i*.008),neck); tab=[[col(a,.16+.68*k/3,.005 if k in(1,2) else .001) for a in np.linspace(left-.45,left+.55,12)] for k in range(4)]; out.grid(tab,lambda i,j:(j*.01,i*.01),neck,0)
    # sleeves, quilted across: a part of their own, for the hands may press on the trunk but not on their own cuffs
    body=out; out=Part('sleeves',('jacket','webbing','buckle'))
    for s,sg in(('.L',1),('.R',-1)):
        SH,EL,WR=(J[k+s] for k in('upper_arm','forearm','hand')); y=WR-SH; L=np.linalg.norm(y); y/=L; x=np.array([1.,0,0]); x-=y*(x@y); x/=np.linalg.norm(x); zz=np.cross(x,y); R=np.c_[x,zz,y]; Q=(A[s]-SH)@R; bend=(EL-SH)@y
        hs=np.linspace(-.02,L-.01,30); cs=[]; fa=[]
        for h in hs: q=Q[abs(Q[:,2]-h)<.02][:,:2]; m=(q.max(0)+q.min(0))/2; cs.append(m); fa.append(contour(Q,h,m,half=.02))
        cs=np.array(cs); ST=.031; end=L-.022; H=np.r_[np.linspace(-.072,-.01,7),np.linspace(0,end,int(end/ST)*4+1)]; NC=24
        def tube(h,a,off=0.):
            d=np.array([np.cos(a),np.sin(a)]); hh=max(h,-.0); m=np.array([np.interp(hh,hs,cs[:,k]) for k in(0,1)]); r=np.interp(hh,hs,[f(d) for f in fa])+.0125+.004*np.exp(-((h-bend)/.06)**2)
            if h<.012: r*=np.sqrt(max(0,1-((.012-h)/.088)**2))
            r+=.0050*(abs(np.sin(np.pi*h/ST))**.4-.4)*float(sm(-.03,.03,h))+off; return SH+R@np.array([*(m+d*r),h])
        def hang(p,s=s):
            h=(p-SH)@y; k=float(sm(bend-.045,bend+.045,h)); t=float(sm(bend+.10,L,h))*.85; return {'upper_arm'+s:1-k,'forearm'+s:k*(1-t),'wrist'+s:k*t}
        g=[[tube(h,a) for a in np.linspace(0,2*np.pi,NC+1)] for h in H]; ax=lambda h:SH+R@np.array([np.interp(h,hs,cs[:,0]),np.interp(h,hs,cs[:,1]),h]); g+=[[p+(ax(end)-p)*.18 for p in g[-1]],[p+(ax(end)-p)*.2-y*.04 for p in g[-1]]]
        out.grid(g,lambda i,j:(i*.0078,j/NC*.36),hang); hc=end-.024
        out.grid([[tube(hc+k*.0085,a,.0065 if k in(1,2) else .001) for a in np.linspace(0,2*np.pi,NC+1)] for k in range(4)],lambda i,j:(j*.01,i*.008),hang,1)
        b0=np.pi/2; p=tube(hc+.012,b0,.009); n=p-ax(hc); n/=np.linalg.norm(n); out.box(p,np.cross(n,y),y,n,(.015,.010,.004),hang(p),2)
    return [body.done(),out.done()]

def mask(H):
    """fencing mask with bib. H: points of the bare head"""
    top=H[:,2].max(); face=H[H[:,2]>top-.20]; back,front=face[:,1].max(),face[:,1].min(); yr=back-.62*(back-front)+.012; zc=top-.112; B=Part('mask',('wire','rubber','bib','stud'))
    half=.150; wide=.112; HEAD=lambda p:{'head':1.}
    def oval(t,k=1.):      # t = 0 crown, his left at pi/2, chin at pi
        z=np.cos(t); x=np.sin(t); w=wide*(1-.20*sm(-.1,-1.,z)-.05*sm(.4,1.,z)); return np.array([np.sign(x)*abs(x)**.92*w*k,(z*half if z>0 else z*(half-.004))*k])
    def rim(t,y,off=0.,k=1.):
        o=oval(t,k); n=o/np.linalg.norm(o); o=o+n*off; tilt=.026*(o[1]/half)-.026; return np.array([o[0],y+tilt,zc+o[1]])
    TT=np.linspace(0,2*np.pi,65); depth=yr-(front-.050)
    dome=[]
    for v in np.linspace(0,1,17):
        q=np.sin(v*np.pi/2); k=(1-q**2.7)**(1/2.1); row=[]
        for t in TT:
            p=rim(t,yr); o=np.array([0,0,zc-.012*q]); c=o+(p-o)*[1,0,1]*k; c[1]=p[1]*(1-q)+yr*q-depth*q-.007*np.exp(-(c[0]/.022)**2)*q*(k>.15); row.append(c)
        dome.append(row)
    g=lambda y:lambda i,j:(TT[j]/(2*np.pi)*.80,y+i*.0145)
    def front_uv(i,j): d=dome[i][j]-np.array([0,yr+.02,zc]); return np.arctan2(d[0],-d[1])*.150,np.arctan2(d[2],np.hypot(d[0],d[1]))*.150
    B.grid(dome,front_uv,HEAD,0)
    prof=[(-.012,.0015),(-.010,.0055),(.006,.0075),(.022,.0055),(.024,.0005)]; B.grid([[rim(t,yr+a,b) for t in TT] for a,b in prof],lambda i,j:(j*.01,i*.01),HEAD,1)
    yb=yr+.095; lim=1.80; S1=np.linspace(-lim,lim,41); shr=lambda f:1-.075*f
    B.grid([[rim(t,yr+.018+(yb-yr-.018)*f,0,shr(f)) for t in S1] for f in np.linspace(0,1,6)],lambda i,j:(S1[j]/(2*np.pi)*.80,i*.0154),HEAD,0)
    B.grid([[rim(t,yb+a,b,shr(1)) for t in np.linspace(-2.45,2.45,57)] for a,b in((-.008,.0005),(-.006,.0045),(.006,.0045),(.008,-.001))],lambda i,j:(j*.01,i*.01),HEAD,1)
    for sg in(1,-1):      # side cloth between rim and back edge, with its studs
        ts=np.linspace(1.68,2.50,10)*sg; fr=np.linspace(0,1,7); B.grid([[rim(t,yr+.014+(yb-yr-.010)*f,.0045+.002*np.sin(np.pi*f)-.004*float(k in(0,)),shr(f)) for k,t in enumerate(ts)] for f in fr],lambda i,j:(i*.014,j*.013),HEAD,2)
        for t,f in((1.74,.12),(1.74,.55),(1.74,.93),(1.30,.93),(1.30,.12),(.62,.93),(.62,.10)):
            p=rim(t*sg,yr+.016+(yb-yr-.014)*f,.0065 if t>1.6 else .003,shr(f)); o=np.array([p[0],0,p[2]-zc]); B.stud(p,o,.0052,{'head':1.},3)
    # bib: hangs from the lower rim, longest under the chin
    SB=np.linspace(-1,1,61); RB=11
    def bibp(e,u):
        t=np.pi-e*1.36; f=float(sm(.52,1.,abs(e))); a=rim(t,yr+.004+(yb-yr)*f*.98,.004,shr(f)); z1=zc-.150-.118*(1-abs(e)**2.2)-.022*abs(e); ang=e*1.75; r=.118+.012*np.cos(ang); low=np.array([np.sin(ang)*r,.004-np.cos(ang)*(r+.022),z1]); m=(a+low)/2+np.array([np.sin(ang),-np.cos(ang),0])*.012
        p=(1-u)**2*a+2*u*(1-u)*m+u*u*low; seam=min(abs(e-q) for q in(-.62,-.22,.22,.62)); pad=.0075*sm(0,.09,seam)*sm(0,.10,u)*sm(1.,.90,u)*(1-.8*np.exp(-((u-.47)/.045)**2)); return p+np.array([np.sin(ang),-np.cos(ang),0])*float(pad)
    bw=lambda p:(lambda k:{'head':1-k,'neck':k})(.35*float(sm(zc-.15,zc-.28,p[2])))
    G=[[bibp(e,u) for e in SB] for u in np.linspace(0,1,RB)]; B.grid(G,lambda i,j:(j*.0075,i*.012),bw,2)
    edge=[G[k][-1] for k in range(RB)]; line=[G[k][0] for k in range(RB)]+G[-1][1:-1]+edge[::-1]; tube=[]      # piping
    for k in range(6):
        t=k*2*np.pi/5; row=[]
        for i,p in enumerate(line): d=line[min(i+1,len(line)-1)]-line[max(i-1,0)]; d/=np.linalg.norm(d); o=np.array([p[0],p[1],0.]); o/=np.linalg.norm(o); q=np.cross(d,o); row.append(p-o*.005+(o*np.cos(t)+q*np.sin(t))*.0068)
        tube.append(row)
    B.grid(tube,lambda i,j:(j*.0075,i*.004),bw,1)
    def tuck(V):      # hair that would stick through the wire
        V=V.copy(); y0=yb+.004
        for i,p in enumerate(V):
            if p[1]>y0 or p[2]<zc-.13: continue
            q=np.clip((yr-p[1])/depth,0,.98); k=(1-q**2.7)**(1/2.1)*.93; o=np.array([p[0],p[2]-zc]); r=np.linalg.norm(o)
            if r<1e-6: continue
            t=np.arctan2(o[0]/wide,o[1]/half); m=np.linalg.norm(oval(t,k)); V[i,[0,2]]=np.array([0,zc])+o*min(1,m/r)
        return V
    return [B.done()],tuck
