"""Fit the skeleton + feder to every plate. Writes poses.json and overlay_*.png."""
import numpy as np, json, sys, os
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from body import *
# usage: solve.py [set:NAME] [pose ...]   NAME = meyer2, fiore ... (set_NAME.py); without it the first eight guards
SET=next((a[4:] for a in sys.argv[1:] if a.startswith('set:')),None); NAMES=[a for a in sys.argv[1:] if not a.startswith('set:')]
import importlib; G=importlib.import_module('set_'+SET if SET else 'guards').G
HERE=os.path.dirname(os.path.abspath(__file__)); H=HERE+('/sets/'+SET if SET else ''); os.makedirs(H,exist_ok=True)
rad=np.radians
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rv(v): return Ro.from_rotvec(v).as_matrix()
def unit(v): return v/(np.linalg.norm(v)+1e-9)
X,Y,Z=np.eye(3); EXT=.995 if SET in(None,'meyer2') else .985   # a fully straight limb is a singular case for the rig's IK
def ik(S,W,a,b,ref,th):
    v=W-S; d=np.linalg.norm(v)+1e-9; u=v/d; over=max(0,d-(a+b)*EXT); dd=min(max(d,abs(a-b)+.02),(a+b)*EXT)
    ca=(a*a+dd*dd-b*b)/(2*a*dd); p=unit(ref-u*(ref@u)); q=np.cross(u,p); n=np.cos(th)*p+np.sin(th)*q
    E=S+a*(ca*u+np.sqrt(max(0,1-ca*ca))*n); return E,n,over
# parameter layout
N=dict(pel=3,py=1,pt=2,sp=3,clR=2,clL=2,sw=3,sd=3,roll=1,phi=2,tau=2,eth=2,kth=2,aR=2,aL=2,fy=2,cam=3)
def split(p):
    o={};i=0
    for k,n in N.items(): o[k]=p[i:i+n]; i+=n
    return o
def fk(p,g={}):
    q=split(p); r={}; Lz=g.get('Lz'); fl=-1 if Lz and g.get('flip') else 1
    Rp=rz(q['py'][0])@rv(np.r_[q['pt'],0]); P=q['pel']; r['Rpel']=Rp; r['pel']=P
    st=rv(q['sp']/3); R=Rp; pt=P; prev=0; r['Rsp']=[]; r['Jsp']=[]
    for j in J:
        pt=pt+R@(Z*(j-prev)); prev=j; R=R@st; r['Rsp'].append(R); r['Jsp'].append(pt)
    C=lambda v: pt+R@(np.asarray(v)-Z*J[2])
    r['Rch']=R; r['neck']=C(Z*NECK); r['C']=C
    d=unit(q['sd']); z=d; e0=unit(np.cross(d,[.31,.87,.38])); e1=np.cross(d,e0); a=q['roll'][0]
    ex=np.cos(a)*e0+np.sin(a)*e1; Rs=np.c_[ex,np.cross(z,ex),z]; r['Rs']=Rs; r['cross']=q['sw']; r['tip']=q['sw']+z*BLADE; r['pommel']=q['sw']-z*POMMEL
    for i,(s,sg) in enumerate((('R',-1),('L',1))):
        m=np.array([sg,1,1]); c0=C(CLAV*m); cl=q['cl'+s]   # (raise, forward)
        Rc=R@rv(np.array([0,-sg*cl[0],0]))@rv(np.array([0,0,-sg*cl[1]])); r['Rcl'+s]=Rc; r['cl'+s]=c0
        S=c0+Rc@((SHO-CLAV)*m); r['sh'+s]=S
        ph,ta=q['phi'][i],q['tau'][i]; e=np.cos(ph)*Rs[:,0]+np.sin(ph)*Rs[:,1]
        zz=z*(fl if s=='L' else 1); y=np.sin(ta)*zz+np.cos(ta)*e; rd=np.cos(ta)*zz-np.sin(ta)*e; x=sg*rd; Rh=np.c_[x,y,np.cross(x,y)]
        gp=q['sw']+z*(R_HAND if s=='R' else Lz or L_HAND); W=gp-Rh@grip_c(ta,BLADE_DZ if s=='L' and Lz else 0); r['Rh'+s]=Rh; r['wr'+s]=W; r['ha'+s]=gp
        E,n,ov=ik(S,W,UARM,FARM,R@np.array([sg*.5,.45,-.75]),q['eth'][i]); r['el'+s]=E; r['en'+s]=n; r['ov'+s]=ov
        hp=P+Rp@np.array([sg*HIP_X,0,0]); A=np.r_[q['a'+s],ANKLE_Z]; fy=q['fy'][i]; ft=rz(fy)@-Y; r['hi'+s]=hp; r['an'+s]=A; r['ft'+s]=ft; r['to'+s]=A+ft*.15-Z*.05
        K,n,ov=ik(hp,A,THIGH,SHIN,unit(ft+Rp@(-Y)*.5),q['kth'][i]); r['kn'+s]=K; r['kp'+s]=n; r['kov'+s]=ov
    return r,q
def proj(g,q,pt):
    s=g['s']*np.exp(q['cam'][0]); e=EL
    return np.array([q['cam'][1]+pt[0], q['cam'][2]+pt[2]*np.cos(e)+pt[1]*np.sin(e)])*s   # up-positive
EL=rad(10)
W2=dict(head=.35,cross=.6,tip=.6,pel=.35,toR=.3,toL=.3,shR=.2,shL=.2,elR=.4,elL=.4,wrR=.4,wrL=.4,pommel=.5,knR=.5,knL=.5)
# limb angles matter more than absolute positions: the woodcut bodies are shorter than Oscar
DIRS=[('pel','shm',6),('shm','head',4),('shR','shL',3),('pel','knR',5),('pel','knL',5),('knR','anR',4),('knL','anL',4),('shR','elR',3),('shL','elL',3),('elR','wrR',3),('elL','wrL',3),('cross','tip',7)]
RELS=[('head','cross',.9),('head','wrL',.5),('shR','cross',.4),('shR','elR',.7),('shL','elL',.7)]
def hinge(x): return max(0,x)
def ell(p,c,R,ax): return np.linalg.norm((R.T@(p-c))/ax)
def headrot(g,r):
    f=unit(np.array([g['opp'],-.22,-.10])); loc=r['Rch'].T@f
    yaw=np.arctan2(loc[0],-loc[1]); yaw=np.clip(yaw,-rad(78),rad(78)); pit=np.clip(np.arcsin(np.clip(loc[2],-1,1)),-.6,.6)
    return r['Rch']@rz(yaw)@rv(np.array([pit*-1,0,0])),yaw,pit
def seg(a,b,n): return [a+(b-a)*t for t in np.linspace(0,1,n)]
def segd(a,b,c,d):
    P=np.array(seg(a,b,9)); Q=np.array(seg(c,d,9)); return np.linalg.norm(P[:,None]-Q[None],axis=2).min()
def wristangles(r,s,sg):
    f=unit(r['wr'+s]-r['el'+s]); Rh=r['Rh'+s]; fx=f@Rh; rd=sg*fx[0]
    h=np.cross(-r['en'+s],f); h=unit(np.cross(unit(r['el'+s]-r['sh'+s]),f)) if np.linalg.norm(np.cross(unit(r['el'+s]-r['sh'+s]),f))>.05 else unit(np.cross(f,-r['en'+s])*-1)
    do=Rh[:,2]-f*(Rh[:,2]@f); do=unit(do); n0=h*(-sg); pr=np.arctan2(np.cross(n0,do)@f*(-sg),n0@do)
    return np.arctan2(fx[2],fx[1]),np.arctan2(rd,np.hypot(fx[1],fx[2])),pr,f@Rh[:,1]
def resid(p,g,full=False):
    r,q=fk(p,g); out=[]; k=1/g['s']
    Rh_,yaw,pit=headrot(g,r); r['Rhead']=Rh_; nk=r['neck']; r['headj']=nk+unit(r['Rch']@Z+Rh_@Z)*(HEADJ-NECK); r['head']=r['headj']+Rh_@Z*(HEADC-HEADJ)
    tot=[]
    for n,(u,v) in g['px'].items():
        if n not in r: continue
        d=(proj(g,q,r[n])-np.array([u,-v]))*k; tot.append(np.linalg.norm(d)); out+=list(d*(g.get('tipw',.6) if n=='tip' else W2.get(n,1))/.035)
    P=r['pel']; t=lambda x,w: out.append(x*w)
    L2={n:np.array([u,-v])*k for n,(u,v) in g['px'].items()}; L2['shm']=(L2['shR']+L2['shL'])/2; r['shm']=(r['shR']+r['shL'])/2
    for a,b,w in DIRS:
        if b in('elL','wrL','tip'): w*=g.get('armL',1)
        if b in('elL','elR'): w*=g.get('aw',1)
        if b=='tip': w*=g.get('bw',1)
        if b=='shm': w*=g.get('lean',1)
        if a in L2 and b in L2: out+=list((unit((proj(g,q,r[b])-proj(g,q,r[a]))*k)-unit(L2[b]-L2[a]))*w)
    for a,b,w in RELS:
        if a=='head': w*=g.get('hw',1)
        if b in('elL','wrL'): w*=g.get('armL',1)
        if a in L2 and b in L2: out+=list(((proj(g,q,r[b])-proj(g,q,r[a]))*k-(L2[b]-L2[a]))*w/.035)
    t(q['cam'][0],4)
    # balance and torso
    mid=(r['anR']+r['anL'])/2; t(P[1]-mid[1],8); t(min(0,P[2]-.60),14)
    t(P[0],3); t(P[1],10)
    # a flat plate says nothing about depth: keep the trunk and head in the fencing plane
    t(r['neck'][1]-P[1],25); t(r['head'][1]-P[1],15); t(r['anR'][1],4); t(r['anL'][1],4)
    t(q['pt'][0],3.); t(q['pt'][1],1.5)
    for i,w in enumerate((4.,2.5,1.4)): t(q['sp'][i],w); t(hinge(abs(q['sp'][i])-rad((25,20,42)[i])),15)
    t(q['py'][0]-rad(g['yaw'][0]),2.5); cy=r['Rch']@-Y; t((np.arctan2(cy[0],-cy[1])-rad(g['yaw'][1])),2.5)
    for s,sg,i in(('R',-1,0),('L',1,1)):
        c=q['cl'+s]; 
        for j,(lo,hi) in enumerate(((-8,22),(-18,30))): t(c[j],(2.2,1.)[j]); t(hinge(c[j]-rad(hi))+hinge(rad(lo)-c[j]),25)
        t(r['ov'+s],150); t(r['kov'+s],150)
        fl,dv,pr,al=wristangles(r,s,sg)
        t(fl,.8); t(hinge(abs(fl)-rad(40)),10); t(dv-rad(8),.8); t(hinge(dv-rad(36))+hinge(-rad(18)-dv),12); t(pr,.5); t(hinge(abs(pr)-rad(80)),6); t(hinge(.3-al),8)
        bl=s=='L' and g.get('Lz')
        if not bl: t(q['phi'][i],.7); t(hinge(abs(q['phi'][i])-rad(40)),10)
        ta=q['tau'][i]; tl=g.get('tauL') if s=='L' else None; t(ta-rad(tl or 15),3 if tl else 1.5); t(hinge(ta-rad(tl+3 if tl else 30))+hinge(rad(8)-ta),20)
        t(q['eth'][i],.25); t(q['kth'][i],2.5); t(hinge(abs(q['kth'][i])-.6),10)
        # foot turn-out relative to the pelvis
        pf=r['Rpel']@-Y; a=np.arctan2(pf[0],-pf[1]); d=sg*(q['fy'][i]-a); t(d-rad(25),1.8); t(hinge(d-rad(75))+hinge(-rad(12)-d),10)
        # elbow must not go behind the back; arms stay off torso and head
        el=r['Rch'].T@(r['el'+s]-r['sh'+s]); t(hinge(el[1]/UARM-.55),6)
        cc=r['C']([0,.005,.40]); hc=r['head']
        for pt,m in [(x,.045) for x in seg(r['el'+s],r['wr'+s],4)]+[(r['sh'+s]*.4+r['el'+s]*.6,.056),(r['el'+s],.050)]+[((r['sh'+s]+r['el'+s])/2*.4+r['el'+s]*.6,.05)]:
            t(hinge(1-ell(pt,cc,r['Rch'],np.array([.135,.10,.19])+m)),9); t(hinge(1-ell(pt,hc,Rh_,np.array([.085,.105,.135])+m)),18)
            t(hinge(1-ell(pt,r['C']([0,0,.25]),r['Rch'],np.array([.134,.098,.13])+m+.006)),14)
            t(hinge(1-ell(pt,P+r['Rpel']@Z*.04,r['Rpel'],np.array([.16,.11,.13])+m)),9)
        t(hinge(.085+.03-segd(r['hi'+s],r['kn'+s],r['pommel'],r['tip'])),60); t(hinge(.06+.02-segd(r['kn'+s],r['an'+s],r['pommel'],r['tip'])),60)
        t(hinge(.15-segd(r['hi'+s]*.5+r['kn'+s]*.5,r['kn'+s],r['el'+s],r['wr'+s])),40)
        t(hinge(.15-np.linalg.norm(r['ha'+s]-r['kn'+s])),40)
    t(hinge(.094-segd(r['elR'],r['wrR'],r['elL'],r['wrL'])),90)
    t(hinge(.068-segd(r['elL'],r['elL']*.15+r['wrL']*.85,r['pommel'],r['pommel']*.8+r['cross']*.2)),90)
    for s in 'RL':t(hinge(.075-segd(r['el'+s],r['wr'+s],r['cross'],r['tip'])) ,90)
    t(hinge(.095-segd(r['shR'],r['elR'],r['elL'],r['wrL'])),60); t(hinge(.095-segd(r['shL'],r['elL'],r['elR'],r['wrR'])),60)
    for s in 'RL': t(hinge(.085-segd(r['sh'+s],r['el'+s],r['cross'],r['tip'])),80)
    if SET:
        for s in 'RL': t(hinge(.104-segd(r['neck'],r['headj'],r['sh'+s]*.6+r['el'+s]*.4,r['el'+s])),60); t(hinge(.07-segd(r['an'+s]-Z*.03,r['to'+s],r['cross'],r['tip'])),60)
    cc=r['C']([0,.005,.40])
    t(hinge(1-ell(r['haR'],r['neck'],r['Rch'],np.array([.135,.135,.12]))),25)
    for pt in seg(r['pommel'],r['tip'],22):
        t(hinge(1-ell(pt,r['head'],Rh_,np.array([.10,.125,.15]))),12); t(hinge(1-ell(pt,cc,r['Rch'],np.array([.16,.13,.21]))),12); t(hinge(1-ell(pt,r['neck'],r['Rch'],np.array([.095,.095,.09]))),12)
        t(hinge(1-ell(pt,P+r['Rpel']@Z*.06,r['Rpel'],np.array([.18,.14,.16]))),12)
    if g.get('guardclear'):      # crossguard ends stay off the chest and shoulders
        for e_ in (-.13,-.09,-.05,.05,.09,.13):
            pt=r['cross']+r['Rs'][:,0]*e_; t(hinge(1-ell(pt,cc,r['Rch'],np.array([.18,.15,.23]))),60)
            for s in 'RL': t(hinge(.095-np.linalg.norm(pt-r['sh'+s])),90)
            for s in 'RL': t(hinge(.075-segd(r['sh'+s],r['el'+s],pt,pt+Z*1e-4)),90)
    ex=r['Rs'][:,0]
    if g.get('edge') is not None: t(1-ex@unit(np.array(g['edge'],float)),g.get('ew',5))
    if g.get('cross') is not None: t(1-abs(ex@unit(np.array(g['cross'],float))),8)
    if not g.get('behind'):
        for s in 'L' if g.get('free') else 'RL': t(hinge((.02 if g.get('over') else .17)-(r['ha'+s]-r['C']([0,0,.25]))@(r['Rch']@-Y)),30)
    for s,w_ in zip('RL',g.get('show','FB')):   # which side of each hand faces the viewer
        dv=r['Rh'+s][:,2]@np.array([0,-np.cos(EL),np.sin(EL)]); t(hinge(g.get('back',.45)-dv if w_=='B' else dv+.25 if w_=='F' else 0),14)
    if g.get('near'):      # this forearm passes on the viewer's side of the other
        a,b=('L','R') if g['near']=='L' else ('R','L'); t(hinge(((r['el'+a]+r['wr'+a])-(r['el'+b]+r['wr'+b]))[1]/2+.085),40)
    if g.get('rest'):      # blade lies on this upper arm
        t(segd(r['sh'+g['rest']],r['el'+g['rest']],r['cross'],r['tip'])-.087,25)
    if g.get('over'):      # blade passes behind the neck (away from the viewer)
        A_,B_=np.array(seg(r['cross'],r['tip'],25)),np.array(seg(r['neck'],r['headj'],4)); d_=np.linalg.norm(A_[:,None]-B_[None],axis=2); i_,j_=np.unravel_index(d_.argmin(),d_.shape); t(hinge(.068-(A_[i_]-B_[j_])[1]),60)
    if g.get('straight'): s_=g['straight']; t(hinge(.80-np.linalg.norm(r['hi'+s_]-r['an'+s_])),40)
    if g.get('inline'):    # point lies ahead of the front foot
        u=r['an'+g['lead']]-r['an'+('R' if g['lead']=='L' else 'L')]; u=unit(u*[1,1,0]); w_=(r['tip']-r['an'+g['lead']])*[1,1,0]; t(hinge(np.linalg.norm(w_-u*(w_@u))-.10),12)
    if g.get('ground'): t(r['tip'][2]-.012,120)
    t(hinge(.012-r['tip'][2]),120); t(hinge(.05-r['pommel'][2]),50)
    if g.get('behind'):
        for pt in seg(r['cross'],r['tip'],5)[1:4]: t(hinge((r['Rch'].T@(pt-r['C']([0,0,.4])))@(-Y)+.15),30)
    t(r['cross'][1]-g['hy'],12 if g.get('behind') else 3); t(r['tip'][1]-g['tipy'],g.get('tw',2))
    if full: return r,q,tot
    return np.array(out)
def init(g,rng,j):
    k=1/g['s']; px=g['px']; b=px['anR'],px['anL']; gy=max(px['anR'][1],px['anL'][1])*k+ANKLE_Z
    f=lambda n,y:np.array([px[n][0]*k,y,gy-px[n][1]*k-y*np.sin(EL)]); x0=px['pel'][0]*k
    o={k_:np.zeros(n) for k_,n in N.items()}
    pe=f('pel',0); pe[0]-=x0; o['pel']=pe; o['py'][0]=rad(g['yaw'][0]); o['cam'][:]=[0,x0,-gy]
    c=f('cross',g['hy']); t=f('tip',g['tipy']); c[0]-=x0;t[0]-=x0; o['sw']=c; o['sd']=unit(t-c); o['roll'][0]=rng.uniform(-np.pi,np.pi)
    ed=g.get('edge')
    if ed is not None:
        d=o['sd'];e0=unit(np.cross(d,[.31,.87,.38]));e1=np.cross(d,e0); o['roll'][0]=np.arctan2(np.dot(ed,e1),np.dot(ed,e0))
    for s in'RL':
        y=-(px['an'+s][1]-min(px['anR'][1],px['anL'][1]))*k/np.sin(EL); o['a'+s]=np.array([px['an'+s][0]*k-x0,np.clip(y,-.35,.35)*.6])
        dx=px['to'+s][0]-px['an'+s][0]; 
    o['fy']=o['py'][0]+rad(25)*np.array([-1,1]); o['tau'][:]=rad(15); o['eth'][:]=rng.uniform(-2,2,2)*(j>0); o['phi'][:]=rng.uniform(-.4,.4,2)*(j>0)
    if g.get('Lz'): o['phi'][1]=rng.uniform(-np.pi,np.pi)
    o['sp']=rng.normal(0,.15,3)*(j>0); p=np.concatenate([o[k_] for k_ in N]); return p
def fit(name,n=16):
    g=G[name]; best=None; both=g.get('Lz') and g.get('flip') is None
    for j in range(n*2 if both else n):
        if both: g=dict(g,flip=bool(j%2))
        rng=np.random.default_rng(j); p0=init(g,rng,j)
        try: s=least_squares(resid,p0,args=(g,),loss='soft_l1',f_scale=1.5,max_nfev=120)
        except Exception as e: print(e); continue
        if best is None or s.cost<best.cost: best=s; fl=g.get('flip')
    return name,best.x,best.cost,fl
def report(name,p):
    g=G[name]; r,q,tot=resid(p,g,True); r['hv']=[round(float(r['Rh'+s][:,2]@np.array([0,-np.cos(EL),np.sin(EL)])),2) for s in 'RL']; a=[np.degrees(wristangles(r,s,sg)[:3]).round() for s,sg in(('R',-1),('L',1))]
    print(r['hv'],f"{name:9s} mean {np.mean(tot)*100:.1f}cm max {np.max(tot)*100:.1f} edge {r['Rs'][:,0].round(2)} tip {r['tip'].round(2)} cross {r['cross'].round(2)} pel {r['pel'].round(2)} over {r['ovR']:.3f},{r['ovL']:.3f},{r['kovR']:.3f},{r['kovL']:.3f} wrist(flex,uln,pron) R{a[0]} L{a[1]} spine {np.degrees(q['sp']).round()} headyaw {np.degrees(headrot(g,r)[1]):.0f}")
    return r,q
def dump(name,r,q):
    o={}
    for k,v in r.items():
        if k in('C',): continue
        o[k]=np.asarray(v).tolist()
    o['tau']=q['tau'].tolist(); o['fy']=q['fy'].tolist(); o['cam']=q['cam'].tolist(); o['s']=G[name]['s']; o['Lz']=G[name].get('Lz'); o['flip']=bool(G[name].get('flip')); return o
def overlay(res):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
    nc=7; nr=-(-len(res)//nc); fig,ax=plt.subplots(2*nr,nc,figsize=(5*nc,9*nr),squeeze=False); cells=[(ax[2*i,j],ax[2*i+1,j]) for i in range(nr) for j in range(nc)]
    for a,(n,(r,q)) in zip(cells,res.items()):
        g=G[n]; im=Image.open(HERE+'/'+g['img'] if isinstance(g['img'],str) else f"{H}/refs/{g['img']}.jpg").convert('L'); im=im.resize((int(im.width*g['k']),int(im.height*g['k'])))
        pr=lambda v:proj(g,q,v)*[1,-1]; a[0].imshow(im,cmap='gray',alpha=.6)
        xy=np.array(list(g['px'].values())); m=g['s']*.15; a[0].set_xlim(xy[:,0].min()-m,xy[:,0].max()+m);a[0].set_ylim(xy[:,1].max()+m,xy[:,1].min()-m);a[0].set_title(n)
        for vw,axx in((0,a[0]),(1,a[1])):
            f=pr if vw==0 else (lambda v:np.array([v[0],v[1]]))
            L=lambda ks,c,w=3:axx.plot(*np.array([f(r[k] if isinstance(k,str) else k) for k in ks]).T,color=c,lw=w)
            L(['hiR','knR','anR','toR'],'red');L(['hiL','knL','anL','toL'],'blue');L(['pel',*r['Jsp'],'neck','headj','head'],'lime')
            L(['shR','elR','wrR','haR'],'red');L(['shL','elL','wrL','haL'],'blue');L(['shR','shL'],'lime');L(['hiR','hiL'],'lime');L(['pommel','tip'],'orange',4)
            ex=r['Rs'][:,0]*.12;L([r['cross']-ex,r['cross'],],'black');L([r['cross'],r['cross']+ex],'magenta');L(['head',r['head']+r['Rhead']@-Y*.15],'cyan')
        a[1].set_aspect('equal');a[1].set_title('top view (viewer at bottom); magenta=long edge')
    plt.tight_layout();plt.savefig(H+'/overlay.png',dpi=60)
if __name__=='__main__':
    from multiprocessing import Pool
    names=[n for n in G if not NAMES or n in NAMES]
    with Pool(8) as po: R=po.map(fit,names,chunksize=1)
    f=H+'/params.json'; D=json.load(open(f)) if os.path.exists(f) else {}
    FL=json.load(open(H+'/flips.json')) if os.path.exists(H+'/flips.json') else {}
    for n,p,c,fl in R: D[n]=list(p); FL[n]=fl; print(n,'cost',round(c,1),'flip',fl if G[n].get('Lz') else '-')
    json.dump(FL,open(H+'/flips.json','w'))
    for n in FL:
        if n in G and G[n].get('Lz'): G[n]['flip']=FL[n]
    json.dump(D,open(f,'w')); res={n:report(n,np.array(D[n])) for n in G if n in D}
    json.dump({n:dump(n,*v) for n,v in res.items()},open(H+'/poses.json','w')); overlay(res)
