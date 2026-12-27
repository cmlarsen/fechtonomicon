"""Fit the skeleton + feder to every plate. Writes poses.json and overlay_*.png."""
import numpy as np, json, sys, os
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from body import *
# usage: solve.py [set:NAME] [pose ...]   NAME = meyer2, fiore ... (set_NAME.py); without it the first eight guards
SET=next((a[4:] for a in sys.argv[1:] if a.startswith('set:')),None); WARM=bool({'warm','regrip','hold'}&set(sys.argv)); REGRIP='regrip' in sys.argv; NAMES=[a for a in sys.argv[1:] if not a.startswith('set:') and a not in('warm','regrip','hold')]     # warm: refine the stored solution only
import importlib; G=importlib.import_module('set_'+SET if SET else 'guards').G
import gripuse as gu; gu.assign(G)      # hR, hL: which fitted grip each hand has
import edits; HELD=edits.overlay(G)      # poses changed by hand in the editor: never solved again
HERE=os.path.dirname(os.path.abspath(__file__)); H=HERE+('/sets/'+SET if SET else ''); os.makedirs(H,exist_ok=True)
rad=np.radians
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rv(v): return Ro.from_rotvec(v).as_matrix()
def unit(v): return v/(np.linalg.norm(v)+1e-9)
X,Y,Z=np.eye(3); EXT=.995 if SET in(None,'meyer2') else .985   # a fully straight limb is a singular case for the rig's IK
def ik(S,W,a,b,ref,th,EXT=None):
    EXT=EXT or globals()['EXT']
    v=W-S; d=np.linalg.norm(v)+1e-9; u=v/d; over=max(0,d-(a+b)*EXT); dd=min(max(d,abs(a-b)+.02),(a+b)*EXT)
    ca=(a*a+dd*dd-b*b)/(2*a*dd); p=unit(ref-u*(ref@u)); q=np.cross(u,p); n=np.cos(th)*p+np.sin(th)*q
    E=S+a*(ca*u+np.sqrt(max(0,1-ca*ca))*n); return E,n,over
# parameter layout
N=dict(pel=3,py=1,pt=2,sp=3,clR=2,clL=2,sw=3,sd=3,roll=1,phi=2,tau=2,eth=2,kth=2,aR=2,aL=2,fy=2,cam=3,lf=2)   # lf came later: older parameter lists end before it and read as 0
def split(p):
    o={};i=0
    for k,n in N.items(): o[k]=p[i:i+n] if len(p)>=i+n else np.zeros(n); i+=n
    return o
def fk(p,g={}):
    q=split(p); r={}; Lz=g.get('Lz'); fl=-1 if Lz and g.get('flip') else 1
    Rp=rz(q['py'][0])@rv(np.r_[q['pt'],0]); P=q['pel']; r['Rpel']=Rp; r['pel']=P
    st=rv(q['sp']/3); R=Rp; pt=P; prev=0; r['Rsp']=[]; r['Jsp']=[]
    for i,j in enumerate(J):
        pt=pt+R@(Z*(j-prev)); prev=j; R=R@st; R=R@rv(np.array(g['bend'][i],float)) if g.get('bend') else R; r['Rsp'].append(R); r['Jsp'].append(pt)
    C=lambda v: pt+R@(np.asarray(v)-Z*J[2])
    r['Rch']=R; r['neck']=C(Z*NECK); r['C']=C
    d=unit(q['sd']); z=d; e0=unit(np.cross(d,[.31,.87,.38])); e1=np.cross(d,e0); a=q['roll'][0]
    ex=np.cos(a)*e0+np.sin(a)*e1; Rs=np.c_[ex,np.cross(z,ex),z]; r['Rs']=Rs; r['cross']=q['sw']; r['tip']=q['sw']+z*BLADE; r['pommel']=q['sw']-z*POMMEL
    for i,(s,sg) in enumerate((('R',-1),('L',1))):
        m=np.array([sg,1,1]); c0=C(CLAV*m); cl=q['cl'+s]   # (raise, forward)
        Rc=R@rv(np.array([0,-sg*cl[0],0]))@rv(np.array([0,0,-sg*cl[1]])); r['Rcl'+s]=Rc; r['cl'+s]=c0
        S=c0+Rc@((SHO-CLAV)*m); r['sh'+s]=S
        bl=g['h'+s]=='blade'; Rh,w0=gu.on_sword(g['h'+s],q['tau'][i],q['phi'][i],s,bl and fl<0); Rh=Rs@Rh; w0=w0+(Z*Lz if bl else 0); W=q['sw']+Rs@w0; r['Rh'+s]=Rh; r['wr'+s]=W; r['ha'+s]=q['sw']+z*(Lz if bl else gu.place(g['h'+s],q['tau'][i],s)[3])
        E,n,ov=ik(S,W,UARM,FARM,R@np.array([sg*.5,.45,-.75]),q['eth'][i],g.get('ext')); r['el'+s]=E; r['en'+s]=n; r['ov'+s]=ov
        hp=P+Rp@np.array([sg*HIP_X,0,0]); fy=q['fy'][i]; ft=rz(fy)@-Y; Rf,_=foot_lift(ft,q['lf'][i]); A=np.r_[q['a'+s],TOE_F-(Rf@np.array([0,TOE_Y,TOE_Z]))[2]+g.get('air',{}).get(s,0)]; r['hi'+s]=hp; r['an'+s]=A; r['ft'+s]=ft; r['to'+s]=A+Rf@np.array([0,TOE_Y,TOE_Z])+ft*(.15-TOE_Y)-Z*(.05+TOE_Z)
        K,n,ov=ik(hp,A,THIGH,SHIN,unit(ft+Rp@(-Y)*.5),q['kth'][i],g.get('ext')); r['kn'+s]=K; r['kp'+s]=n; r['kov'+s]=ov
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
    if g.get('upright'): y_=-unit(np.array([g['opp'],-g.get('gaze',.22),-.10])); x_=unit(np.cross(y_,Z)); return np.c_[x_,y_,np.cross(x_,y_)],yaw,pit
    Rh=r['Rch']@rz(yaw)@rv(np.array([pit*-1,0,0])); return Rh@rv(np.array(g['headturn'],float)) if g.get('headturn') else Rh,yaw,pit
def seg(a,b,n): return [a+(b-a)*t for t in np.linspace(0,1,n)]
def segd(a,b,c,d):
    P=np.array(seg(a,b,9)); Q=np.array(seg(c,d,9)); return np.linalg.norm(P[:,None]-Q[None],axis=2).min()
def wristangles(r,s,sg):
    f=unit(r['wr'+s]-r['el'+s]); Rh=r['Rh'+s]; fx=f@Rh; rd=sg*fx[0]
    h=np.cross(-r['en'+s],f); h=unit(np.cross(unit(r['el'+s]-r['sh'+s]),f)) if np.linalg.norm(np.cross(unit(r['el'+s]-r['sh'+s]),f))>.05 else unit(np.cross(f,-r['en'+s])*-1)
    do=Rh[:,2]-f*(Rh[:,2]@f); do=unit(do); n0=h*(-sg); pr=np.arctan2(np.cross(n0,do)@f*(-sg),n0@do)
    return np.arctan2(fx[2],fx[1]),np.arctan2(rd,np.hypot(fx[1],fx[2])),pr,f@Rh[:,1]
HOLD={n:{k:np.array(v) for k,v in h.items()} for n,h in json.load(open(HERE+'/backup_v2/hold.json')).items()} if REGRIP or 'hold' in sys.argv else {}
HOLDW=[(k,15) for k in('pel','neck','head','shR','shL','knR','knL','anR','anL','toR','toL','cross','tip')]+[('elR',6),('elL',6)]
for n_,g_ in G.items(): g_['name']=n_
IP=list(N).index('phi'); IP=sum(list(N.values())[:IP]); IE=sum(list(N.values())[:list(N).index('eth')])
def regrip(p,g):
    """Old solution -> new grips: same tilt, each hand turned round the handle to lie as close as it can to the old hand."""
    p=p.copy(); h=HOLD[g['name']]; Rs=h['Rs']
    for i,s in enumerate('RL'):
        _,lo,hi=gu.RANGE[g['h'+s]]; ta=np.clip(h['tau'][i],rad(lo),rad(hi)); p[IP+2+i]=ta; bl=g['h'+s]=='blade'; F=np.linspace(-np.pi,np.pi,181) if not(bl or g['h'+s]=='thumb') else np.array([0,np.pi]) if bl else np.zeros(1); p[IP+i]=F[np.argmin([np.linalg.norm(Rs@gu.on_sword(g['h'+s],ta,f,s,bl and bool(g.get('flip')))[0]-h['Rh'+s]) for f in F])]
        if g['h'+s]=='handshake': p[IP+i]=np.clip(p[IP+i],-.3,.3)
    return p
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
        if b=='elR': w*=g.get('erw',1)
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
        t(r['ov'+s],600 if 'gR' in g else 150); t(r['kov'+s],150)
        fl,dv,pr,al=wristangles(r,s,sg)
        t(fl,.8); t(hinge(abs(fl)-rad(40)),10); t(dv-rad(8),.8); t(hinge(dv-rad(36))+hinge(-rad(18)-dv),12); t(pr,.5); t(hinge(abs(pr)-rad(80)),6); t(hinge(.3-al),8)
        bl=s=='L' and g.get('Lz')
        turn=(g['h'+s] in('pommel','loose') and not g.get('fixL'))     # this hand may turn freely round the handle
        if turn: t(2*np.sin(q['phi'][i]/2),.8)
        elif bl: t(np.sin(q['phi'][i]),8)      # the flat lies in the palm, either edge up
        elif g['h'+s]=='thumb': t(q['phi'][i],8); t(hinge(abs(q['phi'][i])-rad(6)),20)      # the thumb lies on the flat
        else: t(q['phi'][i],.7); t(hinge(abs(q['phi'][i])-rad(40)),10)
        ta=q['tau'][i]; tl=g.get('tauL') if s=='L' else None; t0,lo_,hi_=gu.RANGE[g['h'+s]]; tl=min(tl,hi_) if tl else tl; t(ta-rad(tl or t0),3 if tl else 1.5); t(hinge(ta-rad(hi_))+hinge(rad(lo_)-ta),20)
        kw=g.get('kn',(0,0))[i]        # middle knuckles in line with the long edge
        if kw and g['h'+s]=='handshake': t(q['phi'][i],kw); t(hinge(abs(q['phi'][i])-rad(15)),10)
        ws=g.get('wst',{}).get(s)      # straight wrist
        if ws: t(fl,ws); t(dv-rad(4),ws); t(hinge(abs(fl)-rad(18)),15); t(pr,ws*.3)
        on=s in g.get('toe',''); lf=q['lf'][i]     # heel off the floor, foot bent at the ball
        if on: t(lf-rad(g.get('lift',38)),5); t(hinge(rad(15)-lf)+hinge(lf-rad(66)),20)
        else: t(lf+rad(g.get('heelup',18))*(s in g.get('heel','')),60)
        t(q['eth'][i],.25); t(q['kth'][i],2.5); t(hinge(abs(q['kth'][i])-.6),10)
        # foot turn-out relative to the pelvis
        pf=r['Rpel']@-Y; a=np.arctan2(pf[0],-pf[1]); d=sg*(q['fy'][i]-a); fo=g.get('foot',{}).get(s); t(d-rad(12 if on else 25),.3 if fo is not None else 3 if on else 1.8); t(hinge(d-rad(75))+hinge(-rad(12)-d),10)
        if fo is not None: e_=q['fy'][i]-rad(fo); t(np.arctan2(np.sin(e_),np.cos(e_)),6)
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
    t(hinge((.034 if g['hL']=='pommel' else .068)-segd(r['elL'],r['elL']*.15+r['wrL']*.85,r['pommel'],r['pommel']*.8+r['cross']*.2)),90)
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
    if g.get('cross') is not None: t(1-abs(ex@unit(np.array(g['cross'],float))),g.get('crw',8))
    if not g.get('behind'):
        for s in 'L' if g.get('free') else 'RL': t(hinge((g['front'] if 'front' in g else .02 if g.get('over') else .17)-(r['ha'+s]-r['C']([0,0,.25]))@(r['Rch']@-Y)),30)
    for s,w_ in zip('RL',g.get('show','FB')):   # which side of each hand faces the viewer
        dv=r['Rh'+s][:,2]@np.array([0,-np.cos(EL),np.sin(EL)]); t(hinge(g.get('back',.45)-dv if w_=='B' else dv+.25 if w_=='F' else 0),14)
    if g.get('gR')=='shake':      # arms, handle and left hand stay clear of each other (the first handshake poses ran the pommel through the forearm)
        e_,w_=r['elR'],r['wrR']; t(hinge(.070-segd(e_,e_*.2+w_*.8,r['pommel'],r['cross']*.35+r['pommel']*.65)),120); t(hinge(.086-segd(e_,e_*.1+w_*.9,r['haL'],r['haL']*.5+r['wrL']*.5)),120)
        for s in 'RL':
            o_='L' if s=='R' else 'R'; t(hinge(.090-segd(r['sh'+s],r['sh'+s]+Z*1e-4,r['pommel'],r['cross'])),120); t(hinge(.136-segd(r['hi'+s],r['kn'+s],r['haL'],r['haL']+Z*1e-4)),90)
            t(hinge(.114-segd(r['sh'+s],r['el'+s],r['el'+o_],r['wr'+o_])),120); t(hinge(.112-segd(r['neck'],r['headj'],r['sh'+s]*.6+r['el'+s]*.4,r['el'+s])),90)
    side=np.sign(g['opp'] or 1)*Y             # the figure's left when he faces his opponent
    if g.get('stance'): t(hinge(g['stance']-(r['anL']-r['anR'])@side),40)      # feet do not stand on one line or cross it
    if g.get('cline'):     # sword in the vertical plane through the middle of the body
        mc=(r['C']([0,0,.3])+P)/2; t((r['cross']-mc)@side,g['cline']); t((r['tip']-mc)@side,g['cline'])
    if g.get('between'):   # sword passes between the forearms, right one far, left one near (figure facing left) or the reverse
        for s,sg in(('R',-1),('L',1)):
            for f_ in(0,.5): pt=r['el'+s]*(1-f_)+r['wr'+s]*f_; t(hinge(.05-sg*(pt-r['cross'])@side),60)
    if g.get('bicep'):     # blade lies on top of this upper arm at mid-length, away from the shoulder
        s=g['bicep']; m_=r['sh'+s]*.40+r['el'+s]*.60; u_=unit(r['tip']-r['cross']); v_=(r['cross']-m_)-u_*((r['cross']-m_)@u_); t(v_[2]-.058,50); t(np.hypot(v_[0],v_[1]),22); t(hinge(.15-np.linalg.norm((r['cross']-r['sh'+s])-u_*((r['cross']-r['sh'+s])@u_))),60)
    if g.get('behindhead'):
        B_=np.array(seg(r['cross'],r['tip'],25)); j_=np.linalg.norm((B_-r['head'])[:,[0,2]],axis=1).argmin(); t(hinge(g['behindhead']-(B_[j_]-r['head'])[1]),60)
    if g.get('elhi'):      # this elbow at least so far above the hand
        s,d_=g['elhi']; t(hinge(d_-(r['el'+s]-r['ha'+s])[2]),30)
    if g.get('elfar'):     # this elbow at least so far behind the middle of the head, seen from the viewer
        s,d_=g['elfar']; t(hinge(d_-(r['el'+s]-r['head'])[1]),40)
    if g.get('near'):      # this forearm passes on the viewer's side of the other
        a,b=('L','R') if g['near']=='L' else ('R','L'); t(hinge(((r['el'+a]+r['wr'+a])-(r['el'+b]+r['wr'+b]))[1]/2+.085),40)
    if g.get('xarms'):     # the forearms cross as the viewer sees them, this one in front
        a,b=('R','L') if g['xarms']=='R' else ('L','R'); p0,p1,q0,q1=r['el'+a],r['ha'+a],r['el'+b],r['ha'+b]; M_=np.c_[(p1-p0)[[0,2]],-(q1-q0)[[0,2]]]; det=np.linalg.det(M_); det=det if abs(det)>.004 else .004*(1 if det>=0 else -1)
        e_=(q0-p0)[[0,2]]; s_=(e_[0]*M_[1,1]-e_[1]*M_[0,1])/det; t_=(M_[0,0]*e_[1]-M_[1,0]*e_[0])/det
        for v_ in(s_,t_): t(min(hinge(.15-v_)+hinge(v_-.80),1.5),12)
        s_,t_=np.clip([s_,t_],0,1); t(hinge((p0+(p1-p0)*s_)[1]-(q0+(q1-q0)*t_)[1]+.100),60)
    if g.get('rest'):      # blade lies on this upper arm
        t(segd(r['sh'+g['rest']],r['el'+g['rest']],r['cross'],r['tip'])-.087,25)
    if g.get('over'):      # blade passes behind the neck (away from the viewer)
        A_,B_=np.array(seg(r['cross'],r['tip'],25)),np.array(seg(r['neck'],r['headj'],4)); d_=np.linalg.norm(A_[:,None]-B_[None],axis=2); i_,j_=np.unravel_index(d_.argmin(),d_.shape); t(hinge(.068-(A_[i_]-B_[j_])[1]),60)
    if g.get('square'):
        w_=g['square']; pf=r['Rpel']@-Y; wr_=lambda a:np.arctan2(np.sin(a),np.cos(a)); t(wr_(np.arctan2(cy[0],-cy[1])-rad(g['yaw'][1])),w_); t(wr_(np.arctan2(pf[0],-pf[1])-rad(g['yaw'][0])),w_); t((r['shL']-r['shR'])[2],w_); t(r['Rch'][2,0],w_*.3); out+=list(q['sp']*w_/3)
    if g.get('hipz'): t(P[2]-g['hipz'],40)
    if g.get('clear'):
        for s in 'RL':
            for pt in seg(r['el'+s],r['wr'+s],5)+[r['ha'+s]]: t(hinge(1-ell(pt,r['C']([0,0,.25]),r['Rch'],np.array([.134,.098,.13])+.045+g['clear'])),60); t(hinge(1-ell(pt,r['C']([0,.005,.40]),r['Rch'],np.array([.135,.10,.19])+.045+g['clear'])),60)
    for s,d_ in g.get('elow',{}).items(): t(hinge((r['el'+s]-r['sh'+s])[2]+d_),40)
    if g.get('sight'):
        for s in 'RL': t(hinge(g['sight']-segd(r['sh'+s]*.5+r['el'+s]*.5,r['el'+s],r['head'],r['head']+np.array([g['opp']*.5,0,0]))),80)
    if g.get('bare'):      # the opponent sees the whole face: no arm or hand in front of it
        for s in 'RL':
            for pt in seg(r['el'+s],r['ha'+s],7): d_=pt-r['head']; t(np.clip(d_[0]*g['opp']/.05,0,1)*hinge(1-np.hypot(d_[1]/(.09+g['bare']),d_[2]/(.12+g['bare']))),60)
    for s,d_ in g.get('crook',{}).items():      # this elbow bent by at least so many degrees
        t(hinge(unit(r['el'+s]-r['sh'+s])@unit(r['wr'+s]-r['el'+s])-np.cos(rad(d_))),40)
    if g.get('guardoff'): [t(hinge(1-ell(r['cross']+r['Rs'][:,0]*e_,r['head'],Rh_,np.array([.10,.125,.15])+g['guardoff'])),60) for e_ in(-.12,-.06,0,.06,.12)]
    if g.get('handsoff'): [t(hinge(d_-np.linalg.norm(r[k_+s]-r['head'])),120) for s in 'RL' for k_,d_ in zip(('wr','ha'),g['handsoff'])]
    if g.get('level'): t(hinge(abs((r['shL']-r['shR'])[2])-g['level']),40)
    if g.get('side'): sb_=(r['Rpel'].T@r['Rch'])[0,2]; t(hinge(abs(np.arcsin(np.clip(sb_,-1,1)))-rad(g['side'])),60)
    if g.get('offthigh'):
        for s in 'RL':
            for pt,m in [(r['haR'],0)]+[(r['cross']+ex*e_,.052) for e_ in(-.13,-.09,.09,.13)]: t(hinge(g['offthigh']-m-segd(r['hi'+s],r['kn'+s],pt,pt+Z*1e-4)),200)
    for s in g.get('elback',''):
        u_=unit(r['wr'+s]-r['sh'+s]); h_=r['el'+s]-r['sh'+s]; h_=unit(h_-u_*(h_@u_)); t(hinge(.8-(h_@r['Rch'][:,1])),20)
    if g.get('straight'): s_=g['straight']; t(hinge(.80-np.linalg.norm(r['hi'+s_]-r['an'+s_])),40)
    if g.get('inline'):    # point lies ahead of the front foot
        u=r['an'+g['lead']]-r['an'+('R' if g['lead']=='L' else 'L')]; u=unit(u*[1,1,0]); w_=(r['tip']-r['an'+g['lead']])*[1,1,0]; t(hinge(np.linalg.norm(w_-u*(w_@u))-.10),12)
    if g.get('ground'): t(r['tip'][2]-.012,120)
    t(hinge(.012-r['tip'][2]),120); t(hinge(.05-r['pommel'][2]),50)
    if g.get('behind'):
        for pt in seg(r['cross'],r['tip'],5)[1:4]: t(hinge((r['Rch'].T@(pt-r['C']([0,0,.4])))@(-Y)+.15),30)
    h_=HOLD.get(g.get('name'))      # stay where the approved pose stood: only the hands were new on 15 December 2026
    if h_:
        for k_,w_ in HOLDW: out+=list((r[k_]-h_[k_])*w_)
        out+=list((ex-h_['Rs'][:,0])*3)
    t(r['cross'][1]-g['hy'],12 if g.get('behind') else g.get('hyw',3)); t(r['tip'][1]-g['tipy'],g.get('tw',2))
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
    for i,s in enumerate('RL'): o['lf'][i]=rad(g.get('lift',38)) if s in g.get('toe','') else 0
    if g.get('gR')=='shake': o['tau'][0]=rad(32)
    for i,s in enumerate('RL'):
        if (s=='L' and g.get('gL')=='pommel' and not g.get('fixL')) or s in g.get('turn',''): o['phi'][i]=rad((0,90,-90,180)[(j>>i)%4])+rng.uniform(-.3,.3)
    if g.get('Lz'): o['phi'][1]=rng.uniform(-np.pi,np.pi)
    o['sp']=rng.normal(0,.15,3)*(j>0); p=np.concatenate([o[k_] for k_ in N]); return p
def fit(name,n=16):
    g=G[name]; best=None
    if WARM:
        f_=json.load(open(H+'/flips.json')).get(name); p0=np.array(json.load(open(H+'/params.json'))[name]); p0=np.r_[p0,np.zeros(sum(N.values())-len(p0))]; g=dict(g,flip=f_) if g.get('Lz') else g; p0=regrip(p0,g) if REGRIP else p0
        for de in((0,0),(.6,0),(-.6,0),(0,.6),(0,-.6)) if REGRIP else((0,0),):
            p1=p0.copy(); p1[IE:IE+2]+=de; s=least_squares(resid,p1,args=(g,),loss='soft_l1',f_scale=1.5,max_nfev=250); best=s if best is None or s.cost<best.cost else best
        return name,best.x,best.cost,f_
    both=g.get('Lz') and g.get('flip') is None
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
    o['tau']=q['tau'].tolist(); o['fy']=q['fy'].tolist(); o['cam']=q['cam'].tolist(); o['lf']=q['lf'].tolist(); o['hR']=G[name]['hR']; o['hL']=G[name]['hL']; o['phi']=q['phi'].tolist(); o['s']=G[name]['s']; o['Lz']=G[name].get('Lz'); o['flip']=bool(G[name].get('flip')); return o
def overlay(res):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
    nc=7; nr=-(-len(res)//nc); fig,ax=plt.subplots(2*nr,nc,figsize=(5*nc,9*nr),squeeze=False); cells=[(ax[2*i,j],ax[2*i+1,j]) for i in range(nr) for j in range(nc)]
    for a,(n,(r,q)) in zip(cells,res.items()):
        g=G[n]; f_=HERE+'/'+g['img'] if isinstance(g['img'],str) else f"{H}/refs/{g['img']}.jpg"; im=(Image.open(f_) if os.path.exists(f_) else Image.new('L',(10,10),255)).convert('L'); im=im.resize((int(im.width*g['k']),int(im.height*g['k'])))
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
    names=[n for n in G if (not NAMES or n in NAMES) and n not in HELD]; HELD and print('changed by hand, left alone:',*sorted(HELD))
    with Pool(8) as po: R=po.map(fit,names,chunksize=1)
    f=H+'/params.json'; D=json.load(open(f)) if os.path.exists(f) else {}
    FL=json.load(open(H+'/flips.json')) if os.path.exists(H+'/flips.json') else {}
    for n,p,c,fl in R: D[n]=list(p); FL[n]=fl; print(n,'cost',round(c,1),'flip',fl if G[n].get('Lz') else '-')
    if WARM and os.path.exists(H+'/params_pairs.json'): DP=json.load(open(H+'/params_pairs.json')); DP.update({n:list(p) for n,p,c,fl in R if n[-2:] not in('_A','_B')}); json.dump(DP,open(H+'/params_pairs.json','w'))
    json.dump(FL,open(H+'/flips.json','w'))
    for n in FL:
        if n in G and G[n].get('Lz'): G[n]['flip']=FL[n]
    json.dump(D,open(f,'w')); res={n:report(n,np.array(D[n])) for n in G if n in D}
    json.dump({n:dump(n,*v) for n,v in res.items()},open(H+'/poses.json','w')); overlay(res)
