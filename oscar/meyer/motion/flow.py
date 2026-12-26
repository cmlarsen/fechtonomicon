"""flow.py [stations] [A-B[-back] ...] [all] : moves Oscar from one guard to another.
stations [GUARD ...]: the thirteen guards turned to one opponent (he stands at +X) and eased until every joint is possible (work/flow/stations.json).
A-B: one move, solved as a whole: the sword goes the way its kind asks for, the feet step, and every joint keeps to human.py. -back: the same change with a step backwards.
via [A-B ...]: the moves that no direct way solves (or the named ones), begun from a clean route through a third guard and melted into one move.
all: every pair, in parallel. A move that exists and whose inputs did not change is not solved again. Results: work/flow/A-B.json, 30 poses a second, starting and ending exactly in the two guards."""
import hashlib,json,math,os,sys,time
from concurrent.futures import ProcessPoolExecutor,as_completed
import multiprocessing as mp
import numpy as np, torch
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro,RotationSpline
from human import *
from fit import rz,rv,seg,unit,cross,mv,V,D,X,Y,Z
from limbs import inside,gap,pos,rad,rotdiff
FLOW=WORK/'flow'; HERE=Path(__file__).resolve().parent; MEY=HERE.parent; FPS=30
SETS=dict(Ochs='',Pflug='',Tag='',Alber='',Zornhut='',Langort='',Wechsel='',Nebenhut='',Nebenhut2='modern',Schrankhut='meyer2',Hangetort='meyer2',Schluessel='meyer2',Einhorn='meyer2',Eisenport='meyer3')
SETS.update({n+'_other':'other' for n in list(SETS)}); plain_=lambda n:n.split('_')[0]; flip=lambda n:-1. if n.endswith('_other') else 1.
HIGH=('Tag','Zornhut'); LOW=('Pflug','Alber','Wechsel','Nebenhut','Nebenhut2','Schrankhut','Eisenport')
np_=lambda x:np.asarray(x,float); T_=lambda x:torch.tensor(np.asarray(x),dtype=D); wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
def drawn(n):
    """the pose as it was made from the picture, turned so that the opponent stands at +X and the middle between the feet is the origin"""
    s=SETS[n]; k='M3_Eisenport' if n=='Eisenport' else n; p=json.load(open(MEY/(f'sets/{s}/poses.json' if s else 'poses.json')))[k]; sys.path.insert(0,str(MEY)); G=__import__(f'set_{s}' if s else 'guards').G[k]; R=np.diag([-1.,-1,1]) if G['opp']<0 else np.eye(3); mid=(np_(p['anR'])+np_(p['anL']))/2*[1,1,0]; o={}
    for k in TENSORS: x=np_(p[k]); o[k]=(x if k=='lf' else R@x if x.shape==(3,3) or k[:2] in('en','ft','kp') else R@(x-mid)).tolist()
    o['Rsp']=[(R@np_(x)).tolist() for x in p['Rsp']]; o['Jsp']=[(R@(np_(x)-mid)).tolist() for x in p['Jsp']]; o.update(hR=p['hR'],hL=p['hL'],tau=p['tau'],phi=p['phi'],ov=[0,0]); return o
# ---- a pose as numbers that can be mixed, and back
def limb(S,W,a,b,ref,th,top=.9995):
    v=W-S; d=v.norm(dim=-1).add(1e-7); u=v/d[...,None]; dd=d.clamp(abs(a-b)+.02,(a+b)*top); ca=((a*a+dd*dd-b*b)/(2*a*dd)).clamp(-.999999,.999999); p=unit(ref-u*(ref*u).sum(-1,True)); q=cross(u,p); n=th.cos()[...,None]*p+th.sin()[...,None]*q
    return S+a*(ca[...,None]*u+(1-ca*ca).clamp_min(1e-9).sqrt()[...,None]*n),n,pos(d-(a+b)*top)
def swing(S,W,ref,n): u=unit(W-S); p=unit(ref-u*(ref*u).sum(-1,True)); q=cross(u,p); return torch.atan2((n*q).sum(-1),(n*p).sum(-1))
def heights(ft,a):
    c,n=a.cos()[...,None],a.sin()[...,None]; ball=ft*(c*TOE_Y+n*TOE_Z)+Z*(c*TOE_Z-n*TOE_Y); heel=ft*(-c*.055-n*ANKLE_Z)+Z*(n*.055-c*ANKLE_Z); return ball,torch.maximum(TOE_F-ball[...,2],-heel[...,2])
def pull(p):
    """one pose -> numbers; places are kept, turns relative to the part they hang on"""
    r={k:T_(p[k]) for k in TENSORS}; S=[T_(x) for x in p['Rsp']]; o={}; P=r['Rpel']; yaw=math.atan2(-float(P[0,1]),0) if 0 else math.atan2(float(-P[1,1]),float(-P[0,1])); o['yaw']=yaw; o['Rp']=rz(T_(yaw+math.pi/2)).T@P; o['pel']=r['pel']; a=P
    for j,q in enumerate(S): o[f'S{j}']=a.T@q; a=q
    o['Rhead']=r['Rhead']; o['Rs']=r['Rs']; o['cross']=r['cross']; o['lf']=r['lf']; C=r['Rch']
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        o['Rcl'+s]=C.T@r['Rcl'+s]; o['G'+s]=r['Rs'].T@r['Rh'+s]; o['off'+s]=r['Rs'].T@(r['wr'+s]-r['cross']); o['ha'+s]=r['Rs'].T@(r['ha'+s]-r['cross']); n=unit(r['el'+s]-r['sh'+s]); u=unit(r['wr'+s]-r['sh'+s]); m=n-u*(n*u).sum(); m=unit(m) if m.norm()>.02 else r['en'+s]; o['eth'+s]=swing(r['sh'+s],r['wr'+s],mv(C,V(sg*.5,.45,-.75)),m)
        ft=unit(r['ft'+s]); o['fy'+s]=T_(math.atan2(float(ft[1]),float(ft[0]))); b,h=heights(ft,r['lf'][j]); o['ball'+s]=(r['an'+s]+b)[:2]; o['air'+s]=r['an'+s][2]-h; o['kth'+s]=swing(r['hi'+s],r['an'+s],unit(ft*.7-P[:,1]),r['kp'+s])
    return o
VEC=dict(pel=3,pt=3,s0=3,s1=3,s2=3,hd=3,clR=2,clL=2,sw=3,sr=3,roll=2,tiltR=2,tiltL=2,eth=2,kth=2,foot=4,fy=2,lf=2,air=2)
def push(b,d):
    """numbers + changes -> the pose, all frames at once"""
    o={}; Rp=rz(b['yaw']+math.pi/2)@b['Rp']@rv(d['pt']); P=b['pel']+d['pel']; o['Rpel'],o['pel']=Rp,P; R=Rp; q=P; prev=0; o['Rsp']=[]; o['Jsp']=[]
    for j,z in enumerate(J): q=q+R[...,2]*(z-prev); prev=z; R=R@b[f'S{j}']@rv(d[f's{j}']); o['Rsp'].append(R); o['Jsp'].append(q)
    C=lambda v:q+mv(R,(v-Z*J[2]).expand(q.shape)); o['Rch']=R; o['neck']=C(V(0,0,NECK)); H=b['Rhead']@rv(d['hd']); o['Rhead']=H; o['headj']=o['neck']+unit(R[...,2]+H[...,2])*(HEADJ-NECK); o['head']=o['headj']+H[...,2]*(HEADC-HEADJ)
    N=rv(d['sr']); Rs=N@b['Rs']; c=b['cross']+d['sw']; o['Rs'],o['cross'],o['tip'],o['pommel']=Rs,c,c+Rs[...,2]*BLADE,c-Rs[...,2]*POMMEL; o['lf']=b['lf']+d['lf']
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        m=V(sg,1,1); Rc=R@b['Rcl'+s]@rv(-sg*d['cl'+s][...,:1]*Y)@rz(-sg*d['cl'+s][...,1]); k=C(T_(CLAV)*m); S=k+mv(Rc,(T_(SHO-CLAV)*m).expand(k.shape)); o['Rcl'+s],o['cl'+s],o['sh'+s]=Rc,k,S
        E=rz(d['roll'][...,j]); h=b['ha'+s]; tl=rv(torch.cat([d['tilt'+s],0*d['tilt'+s][...,:1]],-1)); W=h+mv(tl@E,b['off'+s]-h); o['Rh'+s]=Rs@tl@E@b['G'+s]; o['wr'+s]=c+mv(Rs,W); o['ha'+s]=c+mv(Rs,h); o['el'+s],o['en'+s],o['ov'+s]=limb(S,o['wr'+s],UARM,FARM,mv(R,b['ref'+s] if 'ref'+s in b else V(sg*.5,.45,-.75).expand(S.shape)),b['eth'+s]+d['eth'][...,j])
        y=b['fy'+s]+d['fy'][...,j]; ft=torch.stack([y.cos(),y.sin(),0*y],-1); l,hh=heights(ft,o['lf'][...,j]); A=torch.cat([b['ball'+s]+d['foot'][...,2*j:2*j+2]-l[...,:2],(hh+b['air'+s]+d['air'][...,j])[...,None]],-1); o['an'+s],o['ft'+s]=A,ft; o['to'+s]=A+l+ft*(.15-TOE_Y)-Z*(.05+TOE_Z); o['ball'+s]=A+l; o['hi'+s]=P+Rp[...,0]*sg*HIP_X; o['kn'+s],o['kp'+s],o['kov'+s]=limb(o['hi'+s],A,THIGH,SHIN,unit(ft*.7-Rp[...,1]),b['kth'+s]+d['kth'][...,j])
    return o
def poses(q,like):
    n=len(q['pel']); N={k:q[k].detach().numpy().astype(float) for k in TENSORS}; o=[]
    for t in range(n): x={k:v[t].tolist() for k,v in N.items()}; x['Rsp']=[y[t].detach().tolist() for y in q['Rsp']]; x['Jsp']=[y[t].detach().tolist() for y in q['Jsp']]; x.update({'ov'+s:0. for s in 'RL'},kovR=0.,kovL=0.,tau=like['tau'],phi=like['phi'],hR=like['hR'],hL=like['hL']); o.append(x)
    return o
# ---- what a body can do
RT=dict(thigh=torch.tensor([.080,.081,.079,.076,.070,.062,.054]),shin=torch.tensor([.058,.062,.060,.052,.046,.042]),foot=torch.full((4,),.068),arm=torch.full((4,),.047),fore=torch.linspace(.047,.037,6),hand=torch.full((3,),.052),blade=torch.full((30,),.010),guard=torch.full((5,),.012))
def parts(q):
    o={}
    for s in 'RL': o['thigh'+s]=seg(q['hi'+s],q['kn'+s],7,.1,1.); o['shin'+s]=seg(q['kn'+s],q['an'+s],6); o['foot'+s]=seg(q['an'+s]-q['ft'+s]*.02-Z*.03,q['to'+s]-q['ft'+s]*.02+Z*.02,4); o['arm'+s]=seg(q['sh'+s],q['el'+s],4,.45,1.); o['fore'+s]=seg(q['el'+s],q['wr'+s],6); o['hand'+s]=seg(q['wr'+s],q['wr'+s]+q['Rh'+s][...,1]*.085,3)+(q['Rh'+s]@T_([.008,0,-.015]))[:,None]
    o['blade']=seg(q['pommel'],q['tip'],30); e=q['Rs'][...,0]*.113; o['guard']=seg(q['cross']-e,q['cross']+e,5); return o
TIGHT=('knee','toes','spine','elbow','lean','shoulder_back','shoulder_across','shoulder_turn')
LIM={k:((a+(b-a)*.04 if k not in TIGHT else a),b-(b-a)*(.04 if k!='elbow' else 0)) for k,(a,b) in LIMIT.items()}
def possible(q,add,quick=False,arm=''):
    """what no body may do: past a joint's range or speed, through itself, through the floor. quick: one arm and the sword only"""
    a=angles(q); T=len(q['pel'])
    for k,x in a.items():
        b=k.split('.')[0]
        if arm and k[-2:]!='.'+arm: continue
        if b in LIM: lo,hi=LIM[b]; w=.4 if 'shoulder' in b and 'turn' not in b else 2.; e=torch.nan_to_num((pos(x-hi)+pos(lo-x))/w,nan=0.); add('limit',e**2+e)
        if b in SPEED and T>1: y=x[1:]-x[:-1]; y=torch.nan_to_num(torch.remainder(y+180,360)-180,nan=0.); e=pos(y.abs()-.72*SPEED[b])/2; add('speed',e**2+e); add('smooth',2*((1+((y[1:]-y[:-1])/3.)**2).sqrt()-1),.4)
    P=parts(q); mid=lambda x,w:x[:-1]*(1-w)+x[1:]*w; add('floor',(pos(.022-P['blade'][...,2])/.006)**2)
    for w in((0.,.5) if T>1 and not quick else (0.,)):
        h=P if w==0 else {k:mid(v,w) for k,v in P.items()}
        for x in(() if quick else ('thigh','shin','foot')):
            for y in('thigh','shin','foot'): v=gap(h[x+'R'],h[y+'L'],RT[x],RT[y]); add('through',(v/.006)**2+v/.006)
        for x,y in() if quick else (('foreR','foreL'),('foreR','handL'),('foreL','handR'),('armR','foreL'),('armL','foreR'),('armR','handL'),('armL','handR')): v=gap(h[x],h[y],RT[x[:-1]],RT[y[:-1]]); add('through',(v/.006)**2+v/.006)
        for s in arm or 'RL':
            for x in('fore','hand','arm'):
                for l in 'RL': v=gap(h[x+s],h['thigh'+l],RT[x],RT['thigh']); add('through',(v/.006)**2)
            for y in('thigh','shin','foot'):
                for x in('blade','guard'): v=gap(h[x],h[y+s],RT[x],RT[y]+.004); add('through',(v/.006)**2+v/.006)
        for x in[a_+s_ for a_ in('fore','arm') for s_ in arm or 'RL']: v=gap(h['blade'][:,12:],h[x],RT['blade'][12:],RT[x[:-1]]); add('through',(v/.006)**2+v/.006)
    for b_,R_,p_ in(('chest',q['Rch'],q['Jsp'][2]),('ribs',q['Rsp'][1],q['Jsp'][1]),('waist',q['Rsp'][0],q['Jsp'][0]),('pelvis',q['Rpel'],q['pel']),('head',q['Rhead'],q['headj']),('neck',q['Rch'],q['neck'])):
        v=pos(.016-inside(torch.cat([P['blade'],P['guard']],1),b_,R_,p_)); add('through',(v/.006)**2+v/.006)
        for s in arm or 'RL':
            for x in('fore','hand')+(('arm',) if b_ in('head','neck') else ()): v=pos(RT[x]-.004-inside(P[x+s],b_,R_,p_)); add('through',(v/.006)**2+v/.006)
    for s in arm or 'RL': add('reach',(pos((q['wr'+s]-q['sh'+s]).norm(dim=-1)-.985*(UARM+FARM))/.004)**2); add('reach',(q['kov'+s]/.003)**2+(pos((q['an'+s]-q['hi'+s]).norm(dim=-1)-.992*(THIGH+SHIN))/.004)**2)
    lat=q['Rpel'][...,0].detach(); add('sides',(pos(.12-dot(q['knL']-q['knR'],lat))/.03)**2); add('sides',(pos(.02-dot(q['anL']-q['anR'],lat))/.04)**2,.6); return a
LR=dict(pel=.004,pt=.008,s0=.006,s1=.006,s2=.006,hd=.006,clR=.006,clL=.006,sw=.005,sr=.012,roll=.012,tiltR=.005,tiltL=.006,eth=.02,kth=.012,foot=.005,fy=.012,lf=.008,air=.004)
def even(T,w=1.6):
    """changes are spread over neighbouring frames, so that none can jump alone: 1 mm of jitter in the hips is already half the weight of the body"""
    i=torch.arange(T)[:,None]; K=sum(torch.exp(-((i-j)/w)**2/2) for j in(i.T,-i.T,2*(T-1)-i.T)); return K/K.sum(1,True)
def descend(b,cost,T,iters,d0=None,mask=1.):
    d={k:(d0[k].clone() if d0 else torch.zeros(T,n)).requires_grad_(True) for k,n in VEC.items()}; opt=torch.optim.Adam([dict(params=[v],lr=LR[k],base=LR[k]) for k,v in d.items()]); S=even(T) if T>8 else torch.eye(T); hold=lambda:{k:(S@v)*mask for k,v in d.items()}
    for it in range(iters):
        f=it/iters; firm=1+5*max(0,f-.5)*2
        for g in opt.param_groups: g['lr']=g['base']*min(1,(it+1)/25)*(.5+.5*math.cos(math.pi*f))+1e-5
        opt.zero_grad(); E={}; cost(push(b,hold()),hold(),lambda k,v,w=1.:E.__setitem__(k,E.get(k,0)+(v*w).sum())); l=sum(v*(firm if k in('through','limit','speed') else 1) for k,v in E.items()); l.backward()
        for v in d.values(): v.grad=torch.nan_to_num(v.grad) if v.grad is not None else torch.zeros_like(v); torch.nn.utils.clip_grad_norm_([v],1e4)
        opt.step()
    with torch.no_grad(): h=hold(); E={}; q=push(b,h); cost(q,h,lambda k,v,w=1.:E.__setitem__(k,E.get(k,0)+float((v*w).sum())))
    return q,h,E
rho=lambda x:2*((1+x*x).sqrt()-1)
# ---- a guard made possible
FREE=dict(Schrankhut=dict(starts=((80,0),(80,20),(110,0)),sword=.03,elbow=.08,lock=16))
def ease(n):
    """the drawn guard with as little change as makes it possible. FREE: guards whose drawn arm is wound the wrong way round: other starts for the elbows (right, left), more room for sword and right elbow, and no locked elbow, which would only hide what the shoulder cannot do"""
    own=dict(dict(starts=((0,0),(20,0),(-20,0),(0,20),(0,-20),(60,0),(-60,0),(100,0),(-100,0),(150,0),(0,60),(0,-60),(0,110),(0,-110)),sword=.012,elbow=.015,lock=0),**FREE.get(n,{}))
    p=drawn(n); b={k:T_(v)[None] if not torch.is_tensor(v) else v[None] for k,v in pull(p).items()}; r={k:T_(p[k])[None] for k in TENSORS}
    def cost(q,d,add):
        a=possible(q,add); add('sword',(d['sw']/own['sword'])**2); add('sword',(d['sr']/rad(3))**2)
        for k,w in(('head',.012),('pel',.015),('neck',.015),('elR',own['elbow']),('elL',.015),('knR',.02),('knL',.02)): add('like',rho((q[k]-r[k])/w))
        for k,w in(('foot',.012),('fy',rad(6)),('lf',rad(8)),('air',.003),('roll',rad(12)),('tiltR',rad(6)),('tiltL',rad(12)),('clR',rad(6)),('clL',rad(6)),('pt',rad(6)),('s0',rad(6)),('s1',rad(6)),('s2',rad(6)),('hd',rad(6)),('kth',rad(12)),('eth',rad(25))): add('like',(d[k]/w)**2,.5)
        for s in 'RL': add('ease',(pos(own['lock']-a['elbow.'+s])/4)**2); add('ease',.5*(pos(torch.nan_to_num(a['forearm_turn.'+s],nan=0.).abs()-60)/12)**2); add('ease',.5*(a['shoulder_turn.'+s]/6)**2)
        add('balance',(pos(sway(q)-.03)/.02)**2)
    q0=push(b,{k:torch.zeros(1,m) for k,m in VEC.items()}); best=None; ways=[]
    for e0,e1 in own['starts']: d0={k:torch.zeros(1,m) for k,m in VEC.items()}; d0['eth'][0]=T_([rad(e0),rad(e1)]); x=descend(b,cost,1,500,d0); ways.append((e0,e1,round(sum(x[2].values()),1))); best=min((x,best) if best else (x,),key=lambda y:sum(y[2].values()))
    q,d,E=best; o=poses(q,p)[0]; mm=lambda a,b_:{k:round(float((a[k]-b_[k]).norm())*1000) for k in('head','cross','tip','pel','elR','elL','wrR','wrL','knR','knL','anR','anL')}
    f=test(dict(name=n,trim=[0,8],fps=30,men=[[o]*9]),deep=6,slack=.5)[0]; back=max(mm(q0,r).values()); return n,o,f,mm(q,r),back,ways,{k:round(float(v[0]),1) for k,v in joints([o]*2).items() if k[-2:] in('.R','.L') and k.split('.')[0] in('elbow','forearm_turn','shoulder_turn','shoulder_across','wrist_bend','wrist_side')}
# ---- the moves
# Meyer 1570, chapter 3 (17, 18): every stroke runs along a line through three guards. The middle one is passed, never held.
LINES={('Tag','Alber'):'Langort',('Tag','Wechsel'):'Langort',('Zornhut','Wechsel'):'Langort',('Zornhut','Alber'):'Langort',('Zornhut','Nebenhut'):'Langort',('Tag','Nebenhut'):'Langort',('Tag','Pflug'):'Langort',('Zornhut','Pflug'):'Langort',('Tag','Eisenport'):'Langort',('Zornhut','Eisenport'):'Langort',('Tag','Schrankhut'):'Langort',('Zornhut','Schrankhut'):'Langort',
 ('Wechsel','Zornhut'):'Langort',('Wechsel','Tag'):'Langort',('Nebenhut','Einhorn'):'Langort',('Nebenhut','Tag'):'Langort',('Alber','Tag'):'Langort',
 ('Schrankhut','Einhorn'):'Hangetort',('Eisenport','Einhorn'):'Hangetort',('Wechsel','Ochs'):'Hangetort',('Nebenhut','Ochs'):'Hangetort',('Schrankhut','Ochs'):'Hangetort',('Alber','Ochs'):'Hangetort'}
LINES.update({tuple(x.replace('Nebenhut','Nebenhut2') for x in k):v for k,v in LINES.items()})
LINES.update({(a+x,b+y):v+y for (a,b),v in LINES.items() for x in('','_other') for y in('','_other') if x or y})
EDGE={'Wechsel':-1,'Alber':-1,'Nebenhut':1,'Nebenhut2':1}      # which edge goes first when a low guard strikes up: long +1, short -1
EDGE.update({n+'_other':e for n,e in EDGE.items()})
def kind(a,b):
    a,b=plain_(a),plain_(b)
    if a==b: return 'change'
    if a in HIGH and b in LOW+('Langort',): return 'cut'
    if a in EDGE and b in('Tag','Zornhut','Einhorn') and (a,b) in LINES or a[:8]=='Nebenhut' and b=='Langort': return 'rise'
    return 'thrust' if b=='Langort' else 'change'
def lead(p): return 'R' if p['anR'][0]>p['anL'][0] else 'L'
def ramp(t,a,b): x=((t-a)/(b-a)).clamp(0,1); return x**3*(10-15*x+6*x*x)
def slerp(A,B,s): w=T_(Ro.from_matrix((A.T@B).numpy().astype(float)).as_rotvec()); return A@rv(w*s[:,None])
def turned(z,x): z=unit(V(*map(float,z))); x=V(*map(float,x)); x=unit(x-z*(x*z).sum()); return torch.stack([x,cross(z,x),z],-1)
def carry(a,b,v): k=np.cross(a,b); c=a@b; v=v+np.cross(k,v)+np.cross(k,np.cross(k,v))/max(1+c,1e-3); v=v-b*(v@b); return v/np.linalg.norm(v)
nrm=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
PASS=[(),((.2,0,1),),((.35,-.9,.1),),((.35,.9,.1),),((.85,0,-.45),),((-.55,.45,.7),),((-.6,-.5,.6),)]; WAYS=[(w,r,o) for o in(0.,.14) for w in range(2*len(PASS)) for r in(0,1)]
def blade(ks,tn,spin):
    """the sword along its keys (time, place, turn or only a direction): the point takes the shortest way over the sphere, the edge turns evenly; spin 1: the edge turns the other way round"""
    tk=np.array([k[0] for k in ks]); d=nrm(np.array([k[2][:,2] if len(np.shape(k[2]))==2 else k[2] for k in ks],float)); T=tk[-1]; fine=np.linspace(0,T,241); S=[]
    for i,x in enumerate(fine):
        k=min(int(np.searchsorted(tk,x,'right'))-1,len(tk)-2); f=(x-tk[k])/(tk[k+1]-tk[k]); g=f if len(tk)>2 else f**3*(10-15*f+6*f*f); an=math.acos(np.clip(d[k]@d[k+1],-1,1)); S.append((math.sin((1-g)*an)*d[k]+math.sin(g*an)*d[k+1])/math.sin(an) if an>.02 else d[k]+(d[k+1]-d[k])*g)
    S=nrm(np.array(S)); 
    if len(tk)>2:
        w=14; k=np.exp(-.5*(np.arange(-2*w,2*w+1)/w)**2); k/=k.sum(); q=np.stack([np.convolve(np.pad(S[:,c],2*w,mode='edge'),k,'valid') for c in range(3)],-1); e=np.clip(np.minimum(fine,T-fine)/.22,0,1); e=(e*e*(3-2*e))[:,None]; S=nrm(S*(1-e)+nrm(q)*e); u=fine/T
    x=[np.array(ks[0][2],float)[:,0]]
    for i in range(1,len(S)): x.append(carry(S[i-1],S[i],x[-1]))
    x=np.array(x); y=np.cross(S,x); full=[(k[0],np.array(k[2],float)[:,0]) for k in ks if len(np.shape(k[2]))==2]; an=[]
    for tt,e in full: i=np.abs(fine-tt).argmin(); an.append(math.atan2(e@y[i],e@x[i]))
    an=np.unwrap(an); 
    if spin: an[1:]-=2*math.pi*np.sign(an[1]-an[0] or 1)
    tt=np.array([f[0] for f in full]); a=PchipInterpolator(tt,an)(fine) if len(tt)>2 else an[0]+(an[-1]-an[0])*(lambda f:f**3*(10-15*f+6*f*f))(fine/T); X_=x*np.cos(a)[:,None]+y*np.sin(a)[:,None]; g=np.array([np.interp(tn,fine,c) for c in np.concatenate([S,X_],1).T]).T; z=nrm(g[:,:3]); e=nrm(g[:,3:]-z*(g[:,3:]*z).sum(1,keepdims=True)); return T_(np.stack([e,np.cross(z,e),z],-1)),float(np.abs(np.diff(an)).sum())
def soft(t,T,w=.26):
    """the same time, but starting and ending at rest"""
    h=lambda s:2*s**2-s**3; return np.where(t<w,w*h(np.clip(t/w,0,1)),np.where(t>T-w,T-w*h(np.clip((T-t)/w,0,1)),t))
def floor_point(q):
    """where the push of the floor has to act, frame by frame, for the body to move as it does (the zero moment point), from the weights of its parts and the sword"""
    held=lambda x:torch.cat([x[:1]]*2+[x]+[x[-1:]]*2); W=[(w,(q[a]+q[b])/2) for a,b,w in PARTS]; k=sum(w for w,_ in W); W=[(w/k*80,x) for w,x in W]+[(1.45,q['cross']+q['Rs'][...,2]*.07)]; top=bot=0
    for w,x in W: y=held(x); a=((y[2:]-2*y[1:-1]+y[:-2])*FPS**2)[1:-1]; g=(9.81+a[:,2:]); top=top+w*(g*x[:,:2]-a[:,:2]*x[:,2:]); bot=bot+w*g
    return top/bot
CORNER=[(i,j) for i in range(8) for j in range(i)]
def standing(q,air):
    """eight corners a frame of the area under the feet that are on the floor, 3 cm to each side of the middle of a foot; and whether any is"""
    P=[]; on=[]
    for j,s in enumerate('RL'):
        f=q['ft'+s]; e=torch.stack([-f[...,1],f[...,0]],-1)*.03; heel=(q['an'+s]-f*.045)[...,:2]; ball=q['ball'+s][...,:2]; toe=(q['ball'+s]+f*.05)[...,:2]; d=air[j]<.008; flat=d&(q['lf'][...,j]<rad(9)); h=torch.where(flat[:,None],heel,ball); P+=[toe+e,toe-e,h+e,h-e]; on+=[d]*4
    P=torch.stack(P,1); on=torch.stack(on,1); first=on.float().argmax(1); P=torch.where(on[...,None],P,P[torch.arange(len(P)),first][:,None]); return P.detach(),on.any(1)
def under(P,x):
    """the point of that area nearest to x"""
    a,b=P[:,[c[0] for c in CORNER]],P[:,[c[1] for c in CORNER]]; e=b-a; L=(e*e).sum(-1); n=torch.stack([-e[...,1],e[...,0]],-1); sd=(n[:,:,None]*(P[:,None]-a[:,:,None])).sum(-1); sx=(n*(x[:,None]-a)).sum(-1); out=((L>1e-7)&(((sd.amin(-1)>-1e-6)&(sx<0))|((sd.amax(-1)<1e-6)&(sx>0)))).any(1); k=(((x[:,None]-a)*e).sum(-1)/L.clamp(1e-7)).clamp(0,1); y=a+e*k[...,None]; i=((y-x[:,None])**2).sum(-1).argmin(1); return torch.where(out[:,None],y[torch.arange(len(x)),i],x)
def carried(q,air):
    """how the whole body has to shift on its way so that the standing foot can carry it: he pushes off, passes over the foot, brakes on the new one. Starts and ends at rest. Returns the shift and what is still missing, in m"""
    with torch.no_grad():
        P,on=standing(q,air); z=floor_point(q); h=sum(w*(q[a]+q[b])[...,2]/2 for a,b,w in PARTS)/sum(w for *_,w in PARTS); n=len(z);
        up=torch.zeros(n,n); i=torch.arange(n); up[i,i]=-2.; up[i[1:],i[1:]-1]=1.; up[i[:-1],i[:-1]+1]=1.; up*=FPS**2; J3=torch.diff(torch.cat([torch.zeros(2,n),torch.eye(n),torch.zeros(2,n)]),n=3,dim=0); M=torch.eye(n)-h[:,None]/9.81*up; w=on.float()*3; pin=torch.zeros(n); pin[[0,1,-2,-1]]=1e4
        K=torch.linalg.solve(torch.eye(n)*.004+torch.diag(pin)+J3.T@J3*60+(M.T*w)@M,(M.T*w)); d=torch.zeros(n,2)
        for _ in range(250): d=K@(under(P,z+M@d)-z)
        left=(under(P,z+M@d)-z-M@d).norm(dim=-1)*on; return d,left
def plan(a,b,A,B,back=False,way=0,spin=0,out=0.,plain=False,slow=1.):
    """when and where: times in seconds, the way of the feet, and the guard in between that the sword passes. The weight travels all the way, the chest is ahead of the sword, the foot lands with the stroke (Meyer, chapter 7)"""
    k='change' if plain else kind(a,b); a_,b_,turn_side=plain_(a),plain_(b),flip(b); la,lb=lead(A),lead(B); PA,PB=pull(A),pull(B); step=la!=lb; m=dict(kind=k,**{'from':a,'to':b},through=None if plain else LINES.get((a,b)),step=('back' if back else 'pass') if step else 'gather' if k!='change' else 'none',lead=[la,lb]); far=float(torch.arccos((PA['Rs'][:,2]*PB['Rs'][:,2]).sum().clamp(-1,1)))
    stay=(la if not back else 'RL'[la=='R']) if step else 'RL'[la=='R']; go='RL'[stay=='R']; adv=V(.28,0) if m['step']=='gather' else V(0.,0); shift=PA['ball'+stay]-PB['ball'+stay]+adv; mv2=torch.cat([shift,V(0.)]); keys=[]; end=PB['pel']+mv2
    if k in('cut','rise'):
        T,hit=(1.05,.90) if b_=='Langort' else (1.3,.80) if k=='cut' else (1.4,.80); m['hit']=hit; foot=(hit-.64,hit+.02); m['sweep']=[hit-.40,T-.12]; body=(0.,max(hit+.10,T-.18))
        if b_!='Langort':
            if k=='cut': side=dict(Wechsel=.55,Pflug=.35,Eisenport=.35,Schrankhut=-.25,Alber=0.,Nebenhut=-.35,Nebenhut2=-.35)[b_]*turn_side; side=.35 if b=='Schrankhut_other' else side; keys.append((hit,[.60,.12*side,.02],turned((.93,-.10*side,.30),(.25,side,-.85)).numpy()))
            else: side=(-.45 if a_[:8]=='Nebenhut' else .5 if a_=='Wechsel' else 0.)*flip(a); e=EDGE[a_]; keys.append((hit,[.57,.14*side,-.06],turned((.93,.05*side,.22),(e*.25,-e*side,e*.85) if e>0 else (-.25,side,-.85)).numpy()))
    elif k=='thrust':
        T=1.0; body=(0.,.95); foot=(.24,.90); m['line']=.45
        if PA['Rs'][0,2]<.6: T=1.25; body=(0.,1.18); foot=(.50,1.14); m['line']=.60; keys.append((.58,[.36,.15 if PA['cross'][1]>0 else -.12,-.42],turned((.95,.02,.24),(.25,.45,-.85)).numpy()))
        m['hit']=foot[1]
    else:
        T=(.95 if step else .75)+.2*max(0,far-1.4); foot=(.14,T-.14); body=(0.,T-.05)
        if m['through']: T=max(T,1.1); foot=(.2,T-.2); body=(0.,T-.05); keys.append((T*.55,[.50,-.10*turn_side,.10],turned((.80,-.05*turn_side,-.55),(.60,.05*turn_side,.80)).numpy()))
    walk=float((PB['ball'+go]+shift-PA['ball'+go]).norm()); air=.20+.30*walk; end_=foot[1]; tail=.26 if b_=='Langort' and k!='change' else .12 if step or m['step']=='gather' else 0.
    if k=='change': c=(foot[0]+foot[1])/2; T=max(T,air+(.56 if walk>.5 else .40)); c=T/2 if walk>.03 else c; foot=(c-air/2,c+air/2) if walk>.03 else foot; body=(0.,T-.05); tail=0.
    else: foot=(end_-air,end_); late=max(0.,.30-foot[0]); T+=late+tail; foot=tuple(x+late for x in foot); body=(0.,T-.05); keys=[(x+late,c,r_) for x,c,r_ in keys]; m.update({x:m[x]+late for x in('hit','line') if x in m}); m.update({'sweep':[x+late for x in m['sweep']]} if 'sweep' in m else {})
    T*=slow; foot=tuple(x*slow for x in foot); body=tuple(x*slow for x in body); tail*=slow; keys=[(x*slow,c,r_) for x,c,r_ in keys]; m.update({x:m[x]*slow for x in('hit','line') if x in m}); m.update({'sweep':[x*slow for x in m['sweep']]} if 'sweep' in m else {}); m['slow']=slow
    n=round(T*FPS)+1; t=torch.arange(n)/FPS; T=(n-1)/FPS; tn=t.numpy().astype(float); Ts=T-round(tail*FPS)/FPS*.8; Ts=round(Ts*FPS)/FPS; tn=np.minimum(tn,Ts); m.update(T=T,n=n,foot=list(foot),stay=stay,go=go,shift=shift.tolist()); s=ramp(t,*body); early=ramp(t,body[0],body[1]-.08)
    lin=lambda x,y,w:x+(y-x)*w[:,None] if x.dim() else x+(y-x)*w; o={}; o['yaw']=lin(T_(PA['yaw']),T_(PB['yaw']),s)
    for x in('Rp','S0','S1','S2','RclR','RclL','GR','GL'): o[x]=slerp(PA[x],PB[x],early if x[0]=='S' else s)
    o['Rhead']=slerp(PA['Rhead'],PB['Rhead'],s); o['pel']=lin(PA['pel'],end,s)
    if step: x=((t-max(0,foot[0]-.30))/(min(T,foot[1]+.25)-max(0,foot[0]-.30))).clamp(0,1); o['pel']=o['pel']+Z*(.5*(1-torch.cos(2*math.pi*x))*max(0,.72-float(PA['pel'][2]+end[2])/2)*.85)[:,None]
    R=rz(o['yaw']+math.pi/2)@o['Rp']; mid=o['pel']; prev=0
    for j,z in enumerate(J): mid=mid+R[...,2]*(z-prev); prev=z; R=R@o[f'S{j}']
    mid=(mid+R[...,2]*(SHO[2]-J[2])).numpy().astype(float); f=-R[...,1].numpy().astype(float); turn_=np.unwrap(np.arctan2(f[:,1],f[:,0]))*(1 if way<len(PASS) else 0); Q=np.stack([np.stack([np.cos(turn_),-np.sin(turn_),0*turn_],-1),np.stack([np.sin(turn_),np.cos(turn_),0*turn_],-1),np.stack([0*turn_,0*turn_,0*turn_+1],-1)],1)
    ks=[(0.,PA['cross'].numpy()-mid[0],PA['Rs'].numpy()),*[(x,np.array(c),r) for x,c,r in keys],(Ts,(PB['cross']+mv2).numpy()-mid[-1],PB['Rs'].numpy())]
    for z in PASS[way%len(PASS)]: ks.append(((m['sweep'][0]+.08 if k in('cut','rise') else Ts*.45 if not keys else keys[0][0]*.5),None,np.array(z)))
    ks=[(x,None if c is None else np.asarray(c,float)@Q[int(round(x*FPS))],Q[int(round(x*FPS))].T@np.asarray(r_,float)) for x,c,r_ in sorted(ks,key=lambda x:x[0])]; Rs_,turn=blade(ks,soft(tn,Ts) if len(ks)>2 else tn,spin); o['Rs']=T_(Q)@Rs_; m['turn']=turn; ks=[x for x in ks if x[1] is not None]; tk=np.array([x[0] for x in ks]); w=ramp(t,0,Ts); rel=np.array([x[1] for x in ks]); ln=np.linalg.norm(rel,axis=1); dr=rel/ln[:,None]
    if len(ks)==2: g=w.numpy().astype(float); an=math.acos(np.clip(dr[0]@dr[1],-1,1)); u=(np.sin((1-g)*an)[:,None]*dr[0]+np.sin(g*an)[:,None]*dr[1])/max(math.sin(an),1e-6) if an>.02 else dr[0]+(dr[1]-dr[0])*g[:,None]; l=ln[0]+(ln[1]-ln[0])*g
    else: u=nrm(PchipInterpolator(tk,dr)(soft(tn,Ts))); l=PchipInterpolator(tk,ln)(soft(tn,Ts))
    u=np.einsum('tij,tj->ti',Q,u)
    x=np.clip(tn/Ts,0,1); o['cross']=T_(mid+u*np.minimum(l+out*(16*(x*(1-x))**2),np.maximum(l,.66))[:,None])
    for j,x in enumerate('RL'):
        for y in('off','ha'): o[y+x]=lin(PA[y+x],PB[y+x],s)
        o['kth'+x]=PA['kth'+x]+wrap(float(PB['kth'+x]-PA['kth'+x]))*s; o['eth'+x]=0*t
        u=ramp(t,*foot) if x==go else ramp(t,foot[0]+.22,foot[1]+.18) if m['step']=='gather' else ramp(t,foot[0]-.05,foot[1]); e=PB['ball'+x]+shift; o['fy'+x]=lin(PA['fy'+x],PB['fy'+x],u); o['ball'+x]=lin(PA['ball'+x],e,u); far_=float((e-PA['ball'+x]).norm()); v0,v1=[f+c for f,c in zip(foot if x==go or m['step']!='gather' else (foot[0]+.22,foot[1]+.18),(-.05,.05))]; arc=ramp(t,v0,v0+.20)*(1-ramp(t,v1-.20,v1)); o['air'+x]=lin(PA['air'+x],PB['air'+x],u)+arc*(min(.055,.2*far_) if far_>.03 else 0)
        o.setdefault('_lf',[]).append(lin(PA['lf'][j],PB['lf'][j],u)+torch.sin(math.pi*u)*(1-u)*rad(34)*min(1,far_/.6))
    o['lf']=torch.stack(o.pop('_lf'),-1); still={x:torch.zeros(n,y) for x,y in VEC.items()}; q=push(o,still); air=[o['airR'],o['airL']]; go_,left=carried(q,air); go_=torch.cat([go_,0*go_[:,:1]],-1); o['pel']=o['pel']+go_; o['cross']=o['cross']+go_; m['weight']=[round(float(go_.norm(dim=-1).max()),3),round(float(left.max()),3)]; q=push(o,still)
    for x in 'RL':
        loc=lambda v:(v[...,None,:]@q['Rch'])[...,0,:]; u=loc(unit(q['wr'+x]-q['sh'+x])).double(); e=loc(q['en'+x]).double()
        def ends(P): C,S_=T_(P['Rch']),T_(P['sh'+x]); v=unit(T_(P['wr'+x])-S_); h=unit(T_(P['el'+x])-S_); h=h-v*(h*v).sum(); return unit((unit(h) if h.norm()>.02 else T_(P['en'+x]))@C).double()
        N=[ends(A)]
        for i in range(1,n): k=torch.linalg.cross(u[i-1],u[i]); c=(u[i-1]*u[i]).sum(); v=N[-1]; v=v+torch.linalg.cross(k,v)+torch.linalg.cross(k,torch.linalg.cross(k,v))/(1+c); v=v-u[i]*(v*u[i]).sum(); N.append(v/v.norm())
        z=ends(B); d=math.atan2(float((z*torch.linalg.cross(u[-1],N[-1])).sum()),float((z*N[-1]).sum())); o['ref'+x]=torch.stack(N).float(); o['eth'+x]=d*s
    return m,o,t
def pace(a,b,A,B,back,plain):
    """the shortest time in which the feet can carry his weight through the move"""
    L=[]
    for slow in(1.,1.08,1.16,1.25,1.35,1.5):
        w=plan(a,b,A,B,back,plain=plain,slow=slow)[0]['weight'][1]; L.append((w,slow))
        if w<.03: return slow
    return min(L)[1]
def search(base,n,ROLL=(-75,-50,-25,0,25,50,75),L=(-50,0,50)):
    """the cheapest way for the turn of the grip, the elbows and the left hand along a path of the sword: every choice in every frame, then the smoothest way through them"""
    zero=lambda:{x:torch.zeros(n,y) for x,y in VEC.items()}; Rs=base['Rs']; K={s:np.array([(e,r) for e in range(-180,180,20) for r in((0,) if s=='R' else L)],float) for s in 'RL'}; C={}; E={}; H={}
    with torch.no_grad():
        for q_,r0 in enumerate(ROLL):
            for j,s in enumerate('RL'):
                k=K[s]; c_=np.zeros((len(k),n)); e_=np.zeros((len(k),n,3)); h_=np.zeros((len(k),n)); d=zero(); d['sr']=Rs[...,2]*rad(r0)
                for i,(e,r) in enumerate(k):
                    d['eth'][:,j]=rad(e); d['roll'][:,j]=rad(r); q=push(base,d); c=torch.zeros(n)
                    def add(k_,v,w=1.):
                        if k_ in('limit','through','reach') and len(v)==n: c.add_(v.reshape(n,-1).sum(1).clamp(0,400)*w)
                    a=possible(q,add,quick=True,arm=s); c_[i]=c.numpy()+(e/70)**2+(r/50)**2; e_[i]=q['el'+s].numpy(); h_[i]=torch.nan_to_num(a['forearm_turn.'+s]).numpy()
                C[q_,s],E[q_,s],H[q_,s]=c_,e_,h_
        def way(c,B,step): 
            o=c[:,0]; L=[]
            for t in range(1,n): x=o[:,None]+step(t); b=x.argmin(0); L.append(b); o=x[b,np.arange(len(b))]+c[:,t]
            i=int(o.argmin()); w=[i]
            for b in L[::-1]: i=int(b[i]); w.append(i)
            return w[::-1],float(o.min())
        ro=np.array(ROLL,float); z=len(ROLL)//2; c=np.stack([C[q,'R'].min(0)+C[q,'L'].min(0) for q in range(len(ROLL))])+(ro[:,None]/45)**2; c[:,0]=c[:,-1]=1e7; c[z,0]=c[z,-1]=0; w,_=way(c,None,lambda t:((ro[:,None]-ro[None])/14)**2); d=zero(); ev=lambda x:np.convolve(np.pad(x,3,mode='edge'),np.array([1,2,3,4,3,2,1])/16,'valid'); d['sr']=Rs[...,2]*T_(np.radians(ev(ro[w])))[:,None]; total=0
        for j,s in enumerate('RL'):
            k=K[s]; T=np.arange(n); c=np.stack([C[w[t],s][:,t] for t in T],1); e=np.stack([E[w[t],s][:,t] for t in T],1); h=np.stack([H[w[t],s][:,t] for t in T],1); i0=int(np.flatnonzero((k==0).all(1))[0]); c[:,0]=c[:,-1]=1e7; c[i0,0]=c[i0,-1]=0; rl=((k[:,None,1]-k[None,:,1])/30)**2; swing_=(np.maximum(np.abs((k[:,None,0]-k[None,:,0]+180)%360-180)-20,0)/10)**2
            v,x=way(c,None,lambda t:(np.linalg.norm(e[:,None,t-1]-e[None,:,t],axis=-1)/.05)**2+swing_+(np.maximum(np.abs(h[:,None,t-1]-h[None,:,t])-25,0)/6)**2+rl); total+=x; d['eth'][:,j]=T_(np.radians(ev(np.degrees(np.unwrap(np.radians(k[v,0])))))); d['roll'][:,j]=T_(np.radians(ev(k[v,1])))
    return d,total
def bends(p,slow=.006,mem=6.):
    """how a path turns, frame by frame, against the way it was turning before and will turn after (radians), and out of its plane: a blade that is swung in one go does neither. Creeping parts count little"""
    v=p[1:]-p[:-1]; u=v/((v*v).sum(-1,True)+slow**2).sqrt(); o=torch.linalg.cross(u[:-1],u[1:]); o=even(len(o),1.2)@o; i=torch.arange(len(o)); K=torch.exp(-(i[:,None]-i[None]).abs()/mem); back=side=0
    for M in(K*(i[None]<i[:,None]),K*(i[None]>i[:,None])): A=M@o; A=A/((A*A).sum(-1,True)+.03**2).sqrt(); c=(o*A).sum(-1,True); back=back+pos(-c[:,0]); side=side+((o-c*A)**2).sum(-1).add(1e-6).sqrt()-1e-3
    return back,side
def move(a,b,A,B,m,base,t,d0,iters=420):
    n=m['n']; k=torch.minimum(t*FPS,(n-1)-t*FPS); mask=ramp(k,0,6)[:,None]; q0=push(base,{x:torch.zeros(n,y) for x,y in VEC.items()}); planted={}
    for s in 'RL': p=base['ball'+s]; planted[s]=((torch.cat([p[1:]-p[:-1],p[-1:]*0]).norm(dim=-1)<.002)&(base['air'+s]<.006)).float()
    aim=ramp(t,m['line'],m['line']+.15)*(t<m['hit']+.02) if m['kind']=='thrust' else None
    def cost(q,d,add):      # held: he stands still before and after, so starting and braking cost effort too
        possible(q,add); held=lambda x:torch.cat([x[:1]]*3+[x]+[x[-1:]]*3); dd=lambda x:(x:=held(x))[2:]-2*x[1:-1]+x[:-2]; d3=lambda x:(x:=held(x))[3:]-3*x[2:-1]+3*x[1:-2]-x[:-3]
        add('smooth',(d3(q['cross'])/.008)**2); add('smooth',(d3(q['tip'])/.022)**2); add('smooth',(dd(q['pel'])/.004)**2); add('smooth',(d3(q['pel'])/.002)**2,.5); add('smooth',(dd(q['neck'])/.005)**2)
        for x,w in(('cross',.010),('tip',.025),('elR',.015),('elL',.015),('pel',.012)): add('ends',(torch.stack([q[x][1]-q[x][0],q[x][-1]-q[x][-2]])/w)**2)
        for x,w in(('elR',.010),('elL',.010),('knR',.009),('knL',.009),('anR',.012),('anL',.012)): add('smooth',(dd(q[x])/w)**2,.6)
        for x,w in(('roll',.02),('tiltR',.012),('tiltL',.02),('eth',.05),('kth',.03),('clR',.012),('clL',.012),('fy',.03),('lf',.03),('hd',.012)): add('smooth',(dd(d[x])/w)**2,.5)
        for x,w in(('pel',.05),('pt',rad(10)),('s0',rad(9)),('s1',rad(9)),('s2',rad(9)),('hd',rad(9)),('clR',rad(9)),('clL',rad(9)),('roll',rad(40)),('tiltR',rad(5)),('tiltL',rad(16)),('eth',rad(40)),('kth',rad(18)),('fy',rad(14)),('lf',rad(12)),('air',.02),('foot',.08)): add('like',(d[x]/w)**2,.35)
        add('sword',rho(d['sw']/.12),1.2); add('sword',rho(d['sr']/rad(24)),1.)
        for x,w in(('tip',1.),('cross',.35)): back,side=bends(q[x]); add('wave',back,60.*w); add('wave',side,12.*w)
        v_=q['tip'][1:]-q['tip'][:-1]; v_=(v_*v_).sum(-1).add(1e-7).sqrt(); top=torch.minimum(v_.cummax(0)[0],v_.flip(0).cummax(0)[0].flip(0)); add('hitch',(pos(.8*top.detach()-v_)/v_.max().detach().clamp(min=.02))**2,60.)
        for j,s in enumerate('RL'): z=planted[s][:,None]; add('stand',(d['foot'][:,2*j:2*j+2]/.002)**2*z,2.); add('stand',(d['air'][:,j]/.002)**2*z[:,0]); add('stand',(pos(-(base['air'+s]+d['air'][:,j]))/.002)**2); add('lift',(pos(base['air'+s].clamp(max=.030)-base['air'+s]-d['air'][:,j])/.004)**2*(base['air'+s]>.012))
        both=planted['R']*planted['L']; add('balance',(pos(sway(q)-.03)/.025)**2*(.02+.6*both)); P,on=standing(q,[base['air'+s]+d['air'][:,j].detach() for j,s in enumerate('RL')]); z=floor_point(q); add('carried',rho((z-under(P,z.detach())).norm(dim=-1)/.02)*on,1.)
        A=[base['air'+s]+d['air'][:,j].detach()<.008 for j,s in enumerate('RL')]
        for j,s in enumerate('RL'): one=A[j]&~A[1-j]; add('load',(pos((q['kn'+s][...,:2]-z).norm(dim=-1)-.30)/.03)**2*one)
        v=(q['cross']+q['Rs'][...,2]*.7); v=(v[1:]-v[:-1])*FPS; e=(q['Rs'][1:]+q['Rs'][:-1])/2; sp=(v*v).sum(-1).add(1e-4).sqrt(); far=q['tip'][...,2]
        if m['kind'] in('cut','rise'): sg=EDGE[m['from']] if m['kind']=='rise' else 1; w=ramp(t[1:],m['sweep'][0]-.08,m['sweep'][0]+.05)*(sp.detach()/3).clamp(0,1); add('edge',(pos(.93-sg*(v*e[...,0]).sum(-1)/sp)/.12)**2*w,2.)
        if m['kind']=='thrust': z=e[...,2]; tv=(q['tip'][1:]-q['tip'][:-1])*FPS; ts=(tv*tv).sum(-1).add(1e-3).sqrt(); add('line',(pos(.965-(tv*z).sum(-1)/ts)/.05)**2*aim[1:]*(ts.detach()/1.).clamp(0,1),1.)
    q,d,E=descend(base,cost,n,iters,d0,mask); return m,poses(q,A if A['hR']==B['hR'] else dict(A)),E
def stations(): return {k:v['pose'] for k,v in json.load(open(FLOW/'stations.json')).items()}
MARK='# ---- '+'running'; SOLVER=hashlib.md5(''.join((x:=(HERE/'flow.py').read_text().split(MARK)[0].split('# ---- a guard')) and [x[0],x[1].split('# ---- the moves')[1]]).encode()).hexdigest()
# ---- running
stamp=lambda A,B:hashlib.md5((json.dumps([A,B])+SOLVER).encode()).hexdigest()
def played(id,m,M):
    """the faults of the move as the page plays it, 60 poses a second: an almost straight arm can turn over between two poses that are both possible. Then the outside judge: could muscles and the floor do it (verify.py)"""
    import subprocess,tempfile,verify; from flow_page import pack
    with tempfile.NamedTemporaryFile('w',suffix='.json') as f:
        json.dump(dict(fps=FPS,guards={m['from']:dict(data=pack([M[0],M[0]]))},moves={id:{'from':m['from'],'to':m['to'],'length':m['T'],'shift':m['shift'],'data':pack(M)}}),f); f.flush(); r=subprocess.run(['node',str(HERE/'guards'/'run.js'),f.name,'60'],input=json.dumps([dict(ids=[id])]),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    y=json.loads(r.stdout); x=y['men']; return test(dict(name=id,trim=[0,len(x[0])-1],fps=60,men=x),deep=12)[0]+['FORCES  '+f for f in verify.faults(verify.one(x[0],60,(),True,[y['start']+m['hit']] if m['kind'] in('cut','rise') else [],m['kind']=='thrust'))]+pierced(M)
def pierced(M,room=.0):
    """the blade against the own head, trunk and legs, which no other check looks at: metres it is inside, worst part first"""
    g=lambda k:np.array([p[k] for p in M],float); c,t=g('cross'),g('cross')+np.array([p['Rs'] for p in M],float)[:,:,2]*BLADE; ip=lambda x:np.concatenate([x[:-1],(x[1:]+x[:-1])/2,x[-1:]]); c,t=ip(c),ip(t); u=np.linspace(0,1,49)[None,:,None]; B=c[:,None]*(1-u)+t[:,None]*u; o=[]
    for k,a,b,w in(('head','headj','head',.085),('trunk','pel','neck',.1),('thigh.R','hiR','knR',.07),('thigh.L','hiL','knL',.07),('shin.R','knR','anR',.05),('shin.L','knL','anL',.05)):
        A,E=ip(g(a)),ip(g(b)); v=(E-A)[:,None]; h=np.clip(((B-A[:,None])*v).sum(-1)/np.maximum((v*v).sum(-1),1e-9),0,1)[...,None]; d=float(np.linalg.norm(B-A[:,None]-v*h,axis=-1).min())-w
        if d<room: o.append((d,k))
    return [f'BLADE   goes {-1000*d:.0f} mm through the own {k}' for d,k in sorted(o)]
POINT=('Ochs','Pflug','Langort','Einhorn','Schluessel','Hangetort','Alber','Eisenport'); POINT+=tuple(n+'_other' for n in POINT)      # guards whose point is on the opponent or right below him
def stray(a,b,M):
    """between two guards that threaten with the point: how many degrees further it leaves the opponent on the way than in either of them"""
    if a not in POINT or b not in POINT: return 0.
    o=np.degrees(np.arccos(np.clip([x['Rs'][0][2] for x in M],-1,1))); return max(0.,float(o.max()-max(o[0],o[-1])))
def flaws(M):
    """the path of the tip as the eye sees it. wave: degrees it bends one way and then back the other; corner: most degrees it turns within 12 cm; hitch: how much of its speed it loses on the way and wins again (0 to 1). A blade swung in one go has none of them"""
    from scipy.interpolate import CubicSpline
    P=np.array([np_(p['cross'])+np_(p['Rs'])[:,2]*BLADE for p in M]); n=len(P); v=np.linalg.norm(np.diff(P,axis=0),axis=1); v=np.convolve(np.pad(v,1,mode='edge'),[.25,.5,.25],'valid'); top=np.minimum(np.maximum.accumulate(v),np.maximum.accumulate(v[::-1])[::-1]); hitch=float(((top-v)/max(v.max(),.02)).max())
    f=np.linspace(0,n-1,(n-1)*20+1); Q=CubicSpline(np.arange(n),P)(f); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; g=np.linspace(0,s[-1],max(4,int(s[-1]/.02))); Q=np.stack([np.interp(g,s,Q[:,i]) for i in range(3)],1); k=np.exp(-.5*(np.arange(-6,7)/2)**2); k/=k.sum()
    q=np.stack([np.convolve(np.pad(Q[:,i],6,mode='reflect',reflect_type='odd'),k,'valid') for i in range(3)],1); T=nrm(np.diff(q,axis=0)); K=np.diff(T,axis=0); a=np.degrees(np.linalg.norm(K,axis=1)); L=[]; ref=None
    for v_,x in zip(K,a):
        if x<.05: continue
        u=v_/np.linalg.norm(v_)
        if ref is None or u@ref<0: L.append([0.,0.]); ref=u
        else: ref=nrm(ref*.7+u*.3)
        L[-1][0]+=x; L[-1][1]+=.02
    L=[x for x in L if x[1]>=.05 or x[0]>8]; return dict(wave=float(sum(min(x[0],y[0]) for x,y in zip(L,L[1:]))),corner=float(np.convolve(a,np.ones(6),'same')[2:-2].max()) if len(a)>10 else 0.,hitch=hitch)
def ugly(a,b,M,z=None):
    """one number for the way of the sword, about in degrees: turned for nothing, waves, corners, stops, a point that leaves the opponent, a stroke from above that does not come over the head"""
    f=flaws(M); high=max(float(np_(p['Rs'])[2][2]) for p in M); return 3*f['wave']+2*max(0,f['corner']-40)+120*max(0,f['hitch']-.15)+wound(M)+4*stray(a,b,M)+(150*max(0,.94-high)/.5 if a in OVER and kind(a,b)=='cut' else 0)
OVER=('Tag','Tag_other')      # guards whose strokes come down over the head
CLEAN=130      # a score under this has nothing left to repair
def job(id,wide=0,point=False):
    """wide: a move that still has faults is solved again from more ways, with the parts of the body kept further apart"""
    a,b,*o=id.split('-'); S=stations(); A,B=S[a],S[b]; key=stamp(A,B); f=FLOW/f'{id}.json'; t0=time.time(); old=None
    if f.exists() and (x:=json.load(open(f))).get('key')==key:
        if not x['faults_text'] and not x.get('judged'): x['faults_text']=played(id,x['plan'],x['men'][0]); x['judged']=True; json.dump(x,open(f,'w'))
        far=stray(a,b,x['men'][0]) if not x['faults_text'] else 0.
        if not(point and far>15) and (not x['faults_text'] or not wide): return id,x['faults_text'],x['cost'],0,x['way']
        old=x
    for k in SIZE: RT[k]=SIZE[k]+wide*(.008 if k in('foot','shin') else .004)
    back='back' in o; tries=[]; first=[]; most=(7,12,20,28)[min(wide,3)]
    for plain in(False,True):
        if plain and (kind(a,b)=='change' and (a,b) not in LINES or kind(a,b) in('cut','thrust')): break
        L=[]; seen=[]; slow=pace(a,b,A,B,back,plain)
        for w,r,out in WAYS:
            m,base,t=plan(a,b,A,B,back,w,r,out,plain,slow)
            if m['turn']>math.radians(300) or not out and any(float((base['Rs']-x).abs().max())<.25 for x in seen): continue
            if not out: seen.append(base['Rs'])
            M=[dict(cross=c.tolist(),Rs=R.tolist()) for c,R in zip(base['cross'],base['Rs'])]; L.append((ugly(a,b,M)+25*m['turn']+25*(out>0),[w,r,out],m,base,t))
        L.sort(key=lambda x:x[0]); first+=[[x[1],round(x[0])] for x in L]; done=0; poor=[]
        def way_(m,base,t,d0,w):
            m,M,E=move(a,b,A,B,m,base,t,d0); f_=test(dict(name=id,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M); tries.append((len(f_)*1000+.4*sum(E.values())+ugly(a,b,M),w,m,M,E,f_))
        for g,w,m,base,t in L:
            best=min((x[0] for x in tries),default=9e9)
            if done>=most or best<140 or best<600 and g+40>best: break
            d0,_=search(base,m['n']); E=move(a,b,A,B,m,base,t,d0,110)[2]; bad=sum(E.get(k,0) for k in('limit','speed','through'))
            if bad>(900,1500,2500,4000)[min(wide,3)]: poor.append((bad,w,m,base,t,d0)); continue
            done+=1; way_(m,base,t,d0,w)
        if not tries: [way_(m,base,t,d0,w) for _,w,m,base,t,d0 in sorted(poor,key=lambda x:x[0])[:2]]
        if any(not x[5] for x in tries): break
    c,way,m,M,E,f_=min(tries,key=lambda x:x[0])
    if old and len(old['faults_text'])<len(f_): return id,old['faults_text'],old['cost'],time.time()-t0,old['way']
    json.dump(dict(key=key,judged=not f_,name=id,way=way,plan=m,cost={k:round(v,1) for k,v in E.items()},looks={k:round(v,2) for k,v in dict(flaws(M),wound=wound(M),score=c).items()},tried=[[x[1],round(x[0]),len(x[5])] for x in tries],first=first,faults_text=f_,fps=FPS,trim=[0,len(M)-1],men=[M]),open(f,'w')); return id,f_,json.load(open(f))['cost'],time.time()-t0,way
def detours(a,b,back,mv):
    """the clean routes a - g - b with one step at most, in the direction asked for; a stroke has to begin as the same stroke"""
    o=[]; same=lead(stations()[a])==lead(stations()[b])
    for g in SETS:
        for x in(f'{a}-{g}',f'{a}-{g}-back'):
            for y in(f'{g}-{b}',f'{g}-{b}-back'):
                if x not in mv or y not in mv or kind(a,b) in('cut','rise') and mv[x]['kind']!=kind(a,b) or kind(a,b)=='thrust' and mv[y]['kind']!='thrust': continue
                st=[z for z in(mv[x]['step'],mv[y]['step']) if z!='none']
                if len(st)<2 and (same and st in([],['gather']) or not same and st==['back' if back else 'pass']): o.append((mv[x]['length']+mv[y]['length'],g,x,y))
    return sorted(o)
def passed(M,G):
    """how near the sword comes to a guard on its way: degrees of the blade, cm of the hilt from the hips"""
    return min(((math.degrees(math.acos(np.clip(np_(p['Rs'])[:,2]@np_(G['Rs'])[:,2],-1,1))),100*float(np.linalg.norm(np_(p['cross'])-np_(p['pel'])-np_(G['cross'])+np_(G['pel'])))) for p in M),key=lambda z:z[0]/2+z[1])
def wound(M):
    """how many degrees the blade turns in all beyond the straight way between the two guards"""
    z=np.array([p['Rs'] for p in M],float)[:,:,2]; o=lambda c:np.degrees(np.arccos(np.clip(c,-1,1))); return float(o((z[1:]*z[:-1]).sum(1)).sum()-o(z[0]@z[-1]))
def melt(id,g,x,y,over):
    """the route x, y as the page would play it, with this overlap in seconds, is the start for the solver, which smooths it as one move. The hands, elbows and grip are already on a possible way, which no search along one sweep of the sword had found"""
    import subprocess; t0=time.time(); page=FLOW/'routes.json'; mv=json.load(open(page))['moves']; a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; r=subprocess.run(['node',str(HERE/'guards'/'run.js'),str(page),str(FPS)],input=json.dumps([dict(ids=[x,y],tight={f'{x}>{y}':over})]),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    j=json.loads(r.stdout); n=round((mv[x]['length']+mv[y]['length']-over)*FPS)+1; i=round(j['start']*FPS); M=j['men'][0][i:i+n]; t=torch.arange(n)/FPS; shift=np_(mv[x]['shift'])[:2]+np_(mv[y]['shift'])[:2]; P=[pull(p) for p in M]; P[0]=pull(A); e=pull(B)
    for z in('pel','cross'): e[z]=e[z]+T_([*shift,0])
    for s in 'RL': e['ball'+s]=e['ball'+s]+T_(shift)
    P[-1]=e; base={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; two=[json.load(open(FLOW/f'{z}.json'))['plan'] for z in(x,y)]; late=mv[x]['length']-over; w=int(two[0]['step']=='none' and two[1]['step']!='none'); q=two[w]
    m={'kind':kind(a,b),'from':a,'to':b,'through':None,'via':g,'step':q['step'],'lead':[lead(A),lead(B)],'T':(n-1)/FPS,'n':n,'foot':[z+w*late for z in q['foot']],'stay':q['stay'],'go':q['go'],'shift':shift.tolist()}
    if m['kind'] in('cut','rise'): m.update(hit=two[0]['hit'],sweep=two[0]['sweep'])
    if m['kind']=='thrust': m.update(hit=two[1]['hit']+late,line=two[1]['line']+late)
    m,M,E=move(a,b,A,B,m,base,t,None); f_=test(dict(name=id,trim=[0,n-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M); line=LINES.get((a,b)); near={z:passed(M,S[z]) for z in {g,line}-{None}}; m['through']=next((z for z in(line,g) if z and near[z][0]<20 and near[z][1]<30),None); m['near']={z:[round(v) for v in x_] for z,x_ in near.items()}
    return id,len(f_)*1000+.4*sum(E.values())+ugly(a,b,M)+(10*max(0,near[line][0]-10) if line and m['kind']!='change' else 0),['via',g,over],m,M,E,f_,time.time()-t0
def undo(id):
    """a plain change begun from the way back: the reverse move played backwards is the start for the solver. Kept if it looks better than what is there"""
    t0=time.time(); a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; f=FLOW/f'{id}.json'; g=FLOW/f"{'-'.join([b,a]+k)}.json"; old=json.load(open(f)) if f.exists() else None; key=stamp(A,B); old=old if old and old.get('key')==key else None
    if kind(a,b)!='change' or not g.exists() or (R:=json.load(open(g))).get('key')!=stamp(B,A) or R['faults_text']: return None
    was=len(old['faults_text'])*1000+.4*sum(old['cost'].values())+ugly(a,b,old['men'][0]) if old else 9e9
    if was<CLEAN: return None
    r=R['plan']; n,T=r['n'],r['T']; shift=-np_(r['shift'])[:2]; P=[pull(p) for p in R['men'][0][::-1]]
    for p in P:
        for z in('pel','cross'): p[z]=p[z]+T_([*shift,0])
        for s in 'RL': p['ball'+s]=p['ball'+s]+T_(shift)
    P[0]=pull(A); e=pull(B)
    for z in('pel','cross'): e[z]=e[z]+T_([*shift,0])
    for s in 'RL': e['ball'+s]=e['ball'+s]+T_(shift)
    P[-1]=e; base={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; m={'kind':'change','from':a,'to':b,'through':None,'undo':g.stem,'step':'back' if 'back' in k else 'pass' if r['step'] in('back','pass') else r['step'],'lead':[lead(A),lead(B)],'T':T,'n':n,'foot':[T-x for x in r['foot'][::-1]],'stay':r['stay'],'go':r['go'],'shift':shift.tolist()}
    m,M,E=move(a,b,A,B,m,base,torch.arange(n)/FPS,None); f_=test(dict(name=id,trim=[0,n-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M); c=len(f_)*1000+.4*sum(E.values())+ugly(a,b,M)
    if c<was: json.dump(dict(key=key,judged=not f_,name=id,way=['undo',g.stem],plan=m,cost={k_:round(v,1) for k_,v in E.items()},looks={k_:round(v,2) for k_,v in dict(flaws(M),wound=wound(M),score=c).items()},faults_text=f_,fps=FPS,trim=[0,n-1],men=[M]),open(f,'w'))
    return id,f_ if c<was else old['faults_text'],{'was':was,'now':c},time.time()-t0,'taken' if c<was else 'left'
def simple(x,a,b,k):
    """a path through time drawn again as one curve with k free points (cubic B-spline), at rest at both ends, moving only between the frames a and b: too few points for a corner"""
    from scipy.interpolate import BSpline
    n=len(x); t=np.clip((np.arange(n)-a)/max(b-a,1),0,1); m=k+6; kn=np.r_[[0.]*4,np.linspace(0,1,m-2)[1:-1],[1.]*4]; N=np.nan_to_num(BSpline.design_matrix(np.clip(t,0,1-1e-9),kn,3).toarray()); fix=N[:,:3].sum(1)[:,None]*x[0]+N[:,-3:].sum(1)[:,None]*x[-1]; c=np.linalg.lstsq(N[:,3:-3],x-fix,rcond=None)[0]; y=fix+N[:,3:-3]@c; y[t<=0]=x[0]; y[t>=1]=x[-1]; return y
def fair(id,all_=False):
    """a clean move whose tip still turns a corner, waves or stops: its sword gets a simpler path, two to five free points, and the body follows it from where it was. Kept if it looks better"""
    t0=time.time(); a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; f=FLOW/f'{id}.json'
    if not f.exists() or (x:=json.load(open(f))).get('key')!=stamp(A,B) or x['faults_text']: return None
    M0=x['men'][0]; w=flaws(M0); was=.4*sum(x['cost'].values())+ugly(a,b,M0)
    if not all_ and w['wave']<6 and w['corner']<40 and w['hitch']<.2: return None
    m0=x['plan']; n=len(M0); P=[pull(p) for p in M0]; own={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; t=torch.arange(n)/FPS; C=own['cross'].numpy().astype(float); R=own['Rs'].numpy().astype(float); tip=C+R[...,2]*BLADE; go=np.r_[0,np.cumsum(np.linalg.norm(np.diff(tip,axis=0),axis=1))]; go/=max(go[-1],1e-6); i0=max(0,int(np.searchsorted(go,.004))-2); i1=min(n-1,int(np.searchsorted(go,.996))+2); best=(was,None)
    for free in(2,3,4,5):
        z=simple(R[...,2],i0,i1,free); e=simple(R[...,0],i0,i1,free)
        if np.linalg.norm(z,axis=1).min()<.25 or np.linalg.norm(e,axis=1).min()<.2: continue
        z=nrm(z); e=nrm(e-z*(e*z).sum(1,keepdims=True)); base={**own,'cross':T_(simple(C,i0,i1,free)).float(),'Rs':T_(np.stack([e,np.cross(z,e),z],-1)).float()}; m={**m0,'fair':free}
        m,M,E=move(a,b,A,B,m,base,t,None,320); c=.4*sum(E.values())+ugly(a,b,M)
        if c>best[0]-5: continue
        f_=test(dict(name=id,trim=[0,n-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M)
        if not f_: best=(c,(m,M,E))
    if best[1]: m,M,E=best[1]; json.dump({**x,'judged':True,'plan':m,'cost':{k_:round(v,1) for k_,v in E.items()},'looks':{k_:round(v,2) for k_,v in dict(flaws(M),wound=wound(M),score=best[0]).items()},'men':[M]},open(f,'w'))
    v=flaws(best[1][1]) if best[1] else w; return id,[],{'was':was,'now':best[0],'wave_was':w['wave'],'wave':v['wave'],'corner_was':w['corner'],'corner':v['corner'],'hitch_was%':100*w['hitch'],'hitch%':100*v['hitch']},time.time()-t0,'points '+str(best[1][0]['fair']) if best[1] else 'left'
def straight(id):
    """between two guards whose blades point nearly the same way the tip goes in one straight line, while the blade turns evenly and the hilt goes where that puts it. Kept if it looks better than what is there"""
    t0=time.time(); a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; f=FLOW/f'{id}.json'; key=stamp(A,B); old=json.load(open(f)) if f.exists() else None; old=old if old and old.get('key')==key else None; ZA,ZB=np_(A['Rs']),np_(B['Rs'])
    if ZA[:,2]@ZB[:,2]<math.cos(rad(75)) or kind(a,b) in('cut','rise'): return None
    was=len(old['faults_text'])*1000+.4*sum(old['cost'].values())+ugly(a,b,old['men'][0]) if old else 9e9; best=(was,None)
    if was<CLEAN: return None
    slow=pace(a,b,A,B,'back' in k,False)
    for spin in(0,1):
        for arch in(0.,.10):
            m,base,t=plan(a,b,A,B,'back' in k,0,spin,0.,False,slow); T=float(t[-1]); tn=t.numpy().astype(float); Te=T-(.2 if b in('Langort','Langort_other') else .05); tn=np.minimum(tn,Te); R,turn=blade([(0.,None,ZA),(Te,None,ZB)],tn,spin)
            if turn>math.radians(300): continue
            c0,c1=base['cross'][0].numpy().astype(float),base['cross'][-1].numpy().astype(float); u=tn/Te; u=(u**3*(10-15*u+6*u*u))[:,None]; p0,p1=c0+ZA[:,2]*BLADE,c1+ZB[:,2]*BLADE; P=p0+(p1-p0)*u; base['Rs']=R.float(); base['cross']=T_(P-R.numpy()[...,2]*BLADE+np.array([arch,0,0])*(16*(u*(1-u))**2)).float(); d0,_=search(base,m['n']); E=move(a,b,A,B,m,base,t,d0,110)[2]
            if sum(E.get(x,0) for x in('limit','speed','through'))>1500: continue
            m,M,E=move(a,b,A,B,m,base,t,d0); c=.4*sum(E.values())+ugly(a,b,M)
            if c>best[0]-5: continue
            f_=test(dict(name=id,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M)
            if not f_: best=(c,(m,M,E,['straight',spin,arch]))
    if best[1]: m,M,E,w=best[1]; json.dump(dict(key=key,judged=True,name=id,way=w,plan=m,cost={k_:round(v,1) for k_,v in E.items()},looks={k_:round(v,2) for k_,v in dict(flaws(M),wound=wound(M),score=best[0]).items()},faults_text=[],fps=FPS,trim=[0,len(M)-1],men=[M]),open(f,'w'))
    return id,[] if best[1] else old['faults_text'],{'was':was,'now':best[0]},time.time()-t0,str(best[1][3]) if best[1] else 'left'
def drawn_in(id):
    """a clean move whose tip still turns a corner: its sword is drawn step by step to the plain way (the blade turns evenly; the tip goes straight, or the hilt does where the blade has far to turn) and the body follows from where it was, so the arms stay on the side of their joints they were on. Kept if it looks better"""
    t0=time.time(); a,b,*k=id.split('-'); S=stations(); A,B=S[a],S[b]; f=FLOW/f'{id}.json'
    if not f.exists() or (x:=json.load(open(f))).get('key')!=stamp(A,B) or x['faults_text'] or kind(a,b) in('cut','rise'): return None
    M0=x['men'][0]; w=flaws(M0); was=.4*sum(x['cost'].values())+ugly(a,b,M0)
    if w['wave']<6 and w['corner']<40 and w['hitch']<.2 or was<CLEAN: return None
    m0=x['plan']; n=len(M0); P=[pull(p) for p in M0]; own={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; t=torch.arange(n)/FPS; C=own['cross'].numpy().astype(float); R=own['Rs'].numpy().astype(float); T=float(t[-1]); Te=T-.05; tn=np.minimum(t.numpy().astype(float),Te); u=tn/Te; u=(u**3*(10-15*u+6*u*u))[:,None]; best=(was,None); near=R[0][:,2]@R[-1][:,2]>math.cos(rad(75)); Z=[blade([(0.,None,R[0]),(Te,None,R[-1])],tn,s)[0].numpy().astype(float) for s in(0,1)]; Z=min(Z,key=lambda q:float(np.arccos(np.clip((q[...,2]*R[...,2]).sum(-1),-1,1)).max()))
    for tipped in((True,False) if near else (False,)):
        p0,p1=C[0]+R[0][:,2]*BLADE,C[-1]+R[-1][:,2]*BLADE; goal=p0+(p1-p0)*u-Z[...,2]*BLADE if tipped else simple(C,0,int(Te*FPS),1); at=own
        for part in(.25,.5,.75,1.,1.):
            z=nrm(R[...,2]*(1-part)+Z[...,2]*part); e=R[...,0]*(1-part)+Z[...,0]*part; e=nrm(e-z*(e*z).sum(1,keepdims=True)); base={**at,'cross':T_(C*(1-part)+goal*part).float(),'Rs':T_(np.stack([e,np.cross(z,e),z],-1)).float()}; m={**m0,'drawn_in':[tipped,part]}
            m,M,E=move(a,b,A,B,m,base,t,None,260); P=[pull(p) for p in M]; at={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; c=.4*sum(E.values())+ugly(a,b,M)
            if c>best[0]-5: continue
            f_=test(dict(name=id,trim=[0,n-1],fps=FPS,men=[M]),deep=9)[0]; f_=f_ or played(id,m,M)
            if not f_: best=(c,(m,M,E))
    if best[1]: m,M,E=best[1]; json.dump({**x,'judged':True,'plan':m,'cost':{k_:round(v,1) for k_,v in E.items()},'looks':{k_:round(v,2) for k_,v in dict(flaws(M),wound=wound(M),score=best[0]).items()},'men':[M]},open(f,'w'))
    v=flaws(best[1][1]) if best[1] else w; return id,[],{'was':was,'now':best[0],'wave_was':w['wave'],'wave':v['wave'],'corner_was':w['corner'],'corner':v['corner'],'hitch_was%':100*w['hitch'],'hitch%':100*v['hitch']},time.time()-t0,'drawn in '+str(best[1][0]['drawn_in']) if best[1] else 'left'
def via(P,L):
    """every named move from its shortest routes, three overlaps each (a stroke must have landed before the overlap begins); the best is kept if it is better than what was there"""
    from flow_page import moves,pack; S=stations(); mv=moves(); json.dump(dict(fps=FPS,guards={k:dict(data=pack([p,p])) for k,p in S.items()},moves=mv,tight={}),open(FLOW/'routes.json','w')); L=L or [x for x in ids() if x not in mv]; R={x:[] for x in L}
    for q in as_completed([P.submit(melt,x,*w[1:],o) for x in L for w in detours(*x.split('-')[:2],x.endswith('-back'),mv)[:7] for o in(.3,.5,.7) if kind(*x.split('-')[:2]) not in('cut','rise') or mv[w[2]]['length']-o>=mv[w[2]]['hit']+.1]): r=q.result(); R[r[0]].append(r[1:])
    for id,W in R.items():
        if not W: print(f'{id:24s} no clean route'); continue
        c,way,m,M,E,f_,s=min(W,key=lambda x:x[0]); f=FLOW/f'{id}.json'; old=json.load(open(f)) if f.exists() else None; a,b=id.split('-')[:2]; key=stamp(S[a],S[b]); cost={k:round(v,1) for k,v in E.items()}
        if not(old and old['key']==key and len(old['faults_text'])<=len(f_)): json.dump(dict(key=key,judged=not f_,name=id,way=way,plan=m,cost=cost,tried=[[x[1],round(x[0])] for x in W],faults_text=f_,fps=FPS,trim=[0,len(M)-1],men=[M]),open(f,'w'))
        yield id,f_,cost,s,way
SIZE=dict(RT); LEFT=('Langort','Pflug','Hangetort','Eisenport','Wechsel')      # guards drawn with the sword on the left side of the body, right foot in front; in all others it is on the right side, left foot in front
def ids():
    S=stations(); return [f'{a}-{b}{x}' for a in SETS for b in SETS if a!=b and (flip(a)==flip(b) or plain_(a)==plain_(b)) for x in(('','-back') if kind(a,b)=='change' and lead(S[a])!=lead(S[b]) else ('',))]
def stage_ids():
    """the changes of the stage: within the left side, within the right side, and from every guard to its twin"""
    N=[n for n in SETS if '_' not in n and n!='Nebenhut2']; on=lambda n,left:n if (n in LEFT)==left else n+'_other'; return [f'{on(a,l)}-{on(b,l)}' for l in(True,False) for a in N for b in N if a!=b]+[x for n in N for x in(f'{n}-{n}_other',f'{n}_other-{n}')]
if __name__=='__main__':
    FLOW.mkdir(parents=True,exist_ok=True); av=sys.argv[1:]; ctx=mp.get_context('spawn'); say=lambda f:''.join(f'\n     {x}' for x in f)
    if 'stations' in av:
        with ProcessPoolExecutor(8,mp_context=ctx) as P: N=[x for x in av if x in SETS] or list(SETS); R=list(P.map(ease,N)); old=json.load(open(FLOW/'stations.json')) if len(N)<len(SETS) else {}
        json.dump({**old,**{n:dict(pose=o,moved=mv_,faults=f) for n,o,f,mv_,*_ in R}},open(FLOW/'stations.json','w')); [print(f'{n:11s} {len(f)} faults, read back within {back} mm, moved mm: '+', '.join(f'{k} {v}' for k,v in mv_.items() if v>3)+f'\n     {jt}\n     ways {wy}'+say(f)) for n,o,f,mv_,back,wy,jt in R]
    show=lambda r:print(f'{r[0]:24s} {r[3]:4.0f}s way {r[4]} {len(r[1])} faults, '+', '.join(f'{k} {v:.0f}' for k,v in r[2].items() if v>=1)+say(r[1]),flush=True)
    PASSES={'undo','fair','straight','drawn_in'}; WIDE=max([int(x[3:] or 1) for x in av if x[:3]=='fix'],default=0)
    L=stage_ids() if 'stage' in av else ids() if {'all','fix','point'}&{x.rstrip('0123456789') for x in av} else [x for x in av if '-' in x and not x.startswith('-')]
    if 'via' in av:
        with ProcessPoolExecutor(int(os.environ.get('POOL',10)),mp_context=ctx) as P:
            for r in via(P,L): show(r)
    elif PASSES&set(av):
        with ProcessPoolExecutor(int(os.environ.get('POOL',10)),mp_context=ctx) as P:
            for r in as_completed([P.submit(globals()[(PASSES&set(av)).pop()],x) for x in L]):
                if r.result(): show(r.result())
    elif L:
        with ProcessPoolExecutor(min(int(os.environ.get('POOL',10)),len(L)),mp_context=ctx) as P:
            for r in as_completed([P.submit(job,x,WIDE,'point' in av) for x in L]): show(r.result())
