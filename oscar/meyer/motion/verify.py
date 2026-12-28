"""verify.py films | moves [ID ...] | chains [N] | plant | FILE.json ... : the outside judge. Could muscles, a floor and a real sword make this motion?
It shares no code and no limits with the solvers or with human.py, on purpose: it reads only where the joints are, and works out by Newton's laws what the floor, the joints and the hands would have to do. A fault that solver and human.py both overlook has to get past this as well.
films: the 31 filmed motions, the yardstick, since real men did them. moves: every guard move as the page plays it, writes work/flow/verified.json; guards/page.sh leaves out what fails. chains: random chains of moves. plant: puts known faults into good moves and says which of them the judge finds.
Body: 80 kg, segment masses and radii of gyration of de Leva (1996). Sword: 1.45 kg."""
import json,os,subprocess,sys,random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import multiprocessing as mp
import numpy as np
from scipy.signal import butter,filtfilt
from scipy.optimize import nnls
HERE=Path(__file__).resolve().parent; WORK=Path(os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work'))); FLOW=WORK/'flow'
G=9.81; BODY=80.; F=60
LIMB=dict(upperarm=('sh','el',.0271,.5772,.285,.158),forearm=('el','wr',.0162,.4574,.276,.121),hand=('wr','ha',.0061,.79,.628,.401),thigh=('hi','kn',.1416,.4095,.329,.149),shank=('kn','an',.0433,.4395,.251,.102),foot=('an','to',.0137,.4415,.257,.124))
SWORD=dict(mass=1.45,com=.07,inertia=.135)
MAX=dict(slip=(9,'cm a foot slides that carries him'),sink=(2.5,'cm a foot is under the floor'),fly=(.15,'s without a foot on the floor'),balance=(6,'cm his weight would have to be elsewhere, or he falls'),grip=(.8,'friction the floor would need'),press=(2.6,'body weights of push from the floor'),tremble=(.22,'body weights of fast shaking in that push'),
 ankle=(200,'Nm'),knee=(345,'Nm'),hip=(365,'Nm'),back=(420,'Nm'),shoulder=(150,'Nm'),elbow=(105,'Nm'),wrist=(25,'Nm'),hands=(420,'N from one hand on the hilt'),jolt=(14,'g at the hilt'),drift=(1.5,'cm a bone changes its length'),through=(2,'cm a limb or the sword is inside his own body'),flat=(.12,'s a fast blade goes flat first'),point=(30,'degrees the point of a thrust leaves the opponent on the way'))
THICK=dict(arm=.036,fore=.030,thigh=.058,shank=.042,trunk=.085,head=.080,blade=.004,guard=.020)
def near(A,B,C,D):
    """distance between two rods in every frame"""
    u,v,w=B-A,D-C,A-C; a,b,c,d,e=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w); den=np.maximum(a*c-b*b,1e-9); s=np.clip((b*e-c*d)/den,0,1); t=np.clip((b*s+e)/np.maximum(c,1e-9),0,1); s=np.clip((b*t-d)/np.maximum(a,1e-9),0,1); return size(w+u*s[:,None]-v*t[:,None])
PAIR=np.array([(i,j) for i in range(8) for j in range(i)])
def onto(P,x):
    """the point of the standing area nearest to x; P: eight corners a frame, corners that are not on the floor repeat one that is"""
    a,b=P[:,PAIR[:,0]],P[:,PAIR[:,1]]; e=b-a; L=(e*e).sum(-1); n=np.stack([-e[...,1],e[...,0]],-1); sd=np.einsum('tpk,tpck->tpc',n,P[:,None]-a[:,:,None]); sx=(n*(x[:,None]-a)).sum(-1); out=((L>1e-8)&(((sd.min(-1)>-1e-7)&(sx<0))|((sd.max(-1)<1e-7)&(sx>0)))).any(1)|(L.max(1)<1e-8)
    k=np.clip(((x[:,None]-a)*e).sum(-1)/np.maximum(L,1e-9),0,1); q=a+e*k[...,None]; d=((q-x[:,None])**2).sum(-1); best=q[np.arange(len(x)),d.argmin(1)]; return np.where(out[:,None],best,x)
def elsewhere(P,on,cop,h,az):
    """the smallest change of the path of his weight with which the floor can carry him: the whole path at once, since weight that is moved also has to be sped up and slowed down"""
    n=len(cop); D2=np.zeros((n,n)); i=np.arange(1,n-1); D2[i,i-1]=D2[i,i+1]=F*F; D2[i,i]=-2*F*F; M=np.eye(n)-(h/np.maximum(G+az,3.))[:,None]*D2; w=on.astype(float)*4; K=np.linalg.inv(np.eye(n)*.02+D2.T@D2*2e-6+(M.T*w)@M)@(M.T*w); d=np.zeros((n,2))
    for _ in range(300): d=K@(onto(P,cop+M@d)-cop)
    return d
def smooth(x,cut): b,a=butter(2,cut/(F/2)); return filtfilt(b,a,x,axis=0,padlen=min(30,len(x)-2))
def rate(x): return np.gradient(x,axis=0)*F
dot=lambda a,b:(a*b).sum(-1); size=lambda a:np.linalg.norm(a,axis=-1); cr=np.cross
def spin(R):
    """turning speed of a part from its turns"""
    d=np.einsum('tij,tkj->tik',rate(R),R); return np.stack([d[:,2,1]-d[:,1,2],d[:,0,2]-d[:,2,0],d[:,1,0]-d[:,0,1]],-1)/2
def judge(men,fps,contact=(),still=True,hits=None):
    """the men one by one: {what: (worst value, second)}; contact: seconds at which swords meet, where the hands feel the other man too; hits: for each man the seconds at which his blade lands on the other one, then only those strokes must lead with an edge"""
    return [one(M,fps,contact,still,None if hits is None else hits[i]) for i,M in enumerate(men)]
def one(M,fps,contact,still,hits=None,thrust=False):
    st=max(1,round(fps/F)); g=lambda k:np.array([r[k] for r in M[::st]],float); pad=30 if still else 0; hold=lambda x:np.concatenate([np.repeat(x[:1],pad,0),x,np.repeat(x[-1:],pad,0)]) if pad else x; raw=lambda k:hold(g(k)); n=len(M[::st])+2*pad; t=(np.arange(n)-pad)/F; P={}; o={}
    def note(k,v,when=None):
        v=np.nan_to_num(np.asarray(v,float)); w=np.ones(n,bool) if when is None else when; v=np.where(w,v,0); i=int(v.argmax()); o[k]=(round(float(v[i]),2),round(float(t[i]),2))
    J={k+s:raw(k+s) for k in('sh','el','wr','ha','hi','kn','an','to') for s in 'RL'}; S={k:smooth(v,8) for k,v in J.items()}; quiet=np.ones(n,bool)
    for c in contact: quiet&=(t<c-.05)|(t>c+.20)
    if not still: quiet[:9]=quiet[-9:]=False
    note('drift',np.max([np.abs(size(J[b+s]-J[a+s])-np.median(size(J[b+s]-J[a+s])))*100 for a,b in(('sh','el'),('el','wr'),('hi','kn'),('kn','an')) for s in 'RL'],0))
    parts=[]
    for s in 'RL':
        for k,(a,b,m,c,r,_) in LIMB.items(): A,B=S[a+s],S[b+s]; u=(B-A)/size(B-A)[:,None]; L=np.median(size(B-A)); parts.append((k+s,m*BODY,A+(B-A)*c,m*BODY*(r*L)**2*rate(cr(u,rate(u)))))
    pel,neck,chest,head=[smooth(raw(k),8) for k in('pel','neck','Rch','head')]; Rp,Rh=smooth(raw('Rpel'),8),smooth(raw('Rhead'),8); top=neck-pel; H=size(top).mean()
    for k,m,c,R,I in(('pelvis',.1117,pel+Rp[...,2]*.03,Rp,(.080,.090,.086)),('belly',.1633,pel+top*.38,(Rp+chest)/2,(.083,.104,.101)),('thorax',.1596,pel+top*.76,chest,(.077,.122,.112)),('head',.0694,head,Rh,(.076,.074,.063))):
        W=spin(R); parts.append((k,m*BODY,c,rate(np.einsum('tij,j,tkj,tk->ti',R,m*BODY*np.array(I)**2,R,W))))
    Rs,cross=smooth(raw('Rs'),12),smooth(raw('cross'),12); z=Rs[...,2]/size(Rs[...,2])[:,None]; onehand=M[0].get('hL')=='free'; sw_=dict(mass=.95,com=.10,inertia=.055) if onehand else SWORD; com=cross+z*sw_['com']; hd=sw_['inertia']*rate(cr(z,rate(z))); parts.append(('sword',sw_['mass'],com,hd))
    up=np.array([0,0,G]); pull={k:(m*(rate(rate(c))+up),c,h) for k,m,c,h in parts}
    def load(names,at): f=sum(pull[k][0] for k in names); return f,sum(cr(pull[k][1]-at,pull[k][0])+pull[k][2] for k in names)
    note('jolt',size(rate(rate(cross)))/G,quiet)
    fs,ts=load(['sword'],cross); hand={}; hold_={s:raw('ha'+s) for s in 'RL'}; wide=.045
    if onehand:
        hand['R']=np.c_[fs,ts-cr(hold_['R']-cross,fs)]; hand['L']=np.zeros((n,6))
    else:
        for i in range(n):
            A=np.zeros((6,12)); b=np.r_[fs[i],ts[i]]
            for j,s in enumerate('RL'): r=hold_[s][i]-cross[i]; A[:3,6*j:6*j+3]=np.eye(3); A[3:,6*j:6*j+3]=np.array([[0,-r[2],r[1]],[r[2],0,-r[0]],[-r[1],r[0],0]]); A[3:,6*j+3:6*j+6]=np.eye(3)*wide*1.
            x=np.linalg.lstsq(A,b,rcond=None)[0]
            for j,s in enumerate('RL'): hand.setdefault(s,[]).append(np.r_[x[6*j:6*j+3],x[6*j+3:6*j+6]*wide])
        for s in 'RL': hand[s]=np.array(hand[s])
    note('hands',np.maximum(size(hand['R'][:,:3]),size(hand['L'][:,:3])),quiet)
    for k,at,names in(('wrist','wr',['hand']),('elbow','el',['hand','forearm']),('shoulder','sh',['hand','forearm','upperarm'])):
        v=[]
        for s in 'RL': f,m=load([x+s for x in names],S[at+s]); v.append(size(m+hand[s][:,3:]+cr(hold_[s]-S[at+s],hand[s][:,:3])))
        note(k,np.maximum(*v),quiet)
    upper=['belly','thorax','head','sword']+[k+s for k in('upperarm','forearm','hand') for s in 'RL']; f,m=load(upper,pel+top*.08); note('back',size(m),quiet)
    every=[p[0] for p in parts]; f,m=load(every,np.zeros(3)); C=sum(p[1]*p[2] for p in parts)/sum(p[1] for p in parts); fz=np.maximum(f[:,2],1.); cop=np.stack([-m[:,1]/fz,m[:,0]/fz],-1); note('press',f[:,2]/BODY/G); jit=(f-smooth(f,3))/BODY/G; k=np.ones(25)/25; note('tremble',np.sqrt(sum(np.convolve(jit[:,j]**2,k,'same') for j in range(3))),quiet)
    foot={}; low={}
    for s in 'RL':
        a,b=J['an'+s],J['to'+s]; d=(b-a)*[1,1,0]; d=d/size(d)[:,None]; heel=a-d*.055; heel=heel*[1,1,0]+np.array([0,0,1])*(a[:,2:]-.080); toe=b*[1,1,0]+np.array([0,0,1])*(b[:,2:]-.030); foot[s]=(heel,toe,d); low[s]=np.minimum(heel[:,2],toe[:,2])
    note('sink',np.maximum(-low['R'],-low['L'])*100); down={s:low[s]<.018 for s in 'RL'}; none=~(down['R']|down['L']); run=0; w=np.zeros(n)
    for i in range(n): run=run+1 if none[i] else 0; w[i]=run/F
    note('fly',w)
    area=np.zeros((n,8,2)); share={s:np.zeros(n) for s in 'RL'}
    for i in range(n):
        pts=[]; who=[]
        for s in 'RL':
            if not down[s][i]: continue
            heel,toe,d=foot[s]; e=np.array([-d[i][1],d[i][0]])*.045
            for p in(heel[i],toe[i]):
                if p[2]<.03: pts+=[p[:2]+e,p[:2]-e]; who+=[s,s]
        if not pts: continue
        area[i]=np.array((pts*4)[:8]); A=np.array(pts).T; w_,_=nnls(np.r_[A-cop[i][:,None],np.full((1,len(pts)),10.)],np.r_[0,0,10.]); w_=w_/max(w_.sum(),1e-9);
        for x,s in zip(w_,who): share[s][i]+=x
    ok=~none; note('balance',size(elsewhere(area,ok&quiet,cop,C[:,2],rate(rate(C[:,2]))))*100); note('grip',np.linalg.norm(f[:,:2],axis=1)/np.maximum(f[:,2],.25*BODY*G),ok&quiet)
    sh={s:np.convolve(share[s],np.ones(5)/5,'same') for s in 'RL'}
    slip=np.zeros(n)
    for s in 'RL':
        heel,toe,_=foot[s]; ends=[(toe,(toe[:,2]<.012)&(sh[s]>.3)),(heel,(heel[:,2]<.012)&(sh[s]>.3))]; both=np.full(n,np.inf)
        for p,on in ends:
            d=np.where(on,0.,np.inf); go=on.copy()
            for k in range(1,31): go[k:]&=on[:-k]; go[:k]=False; d[go]=np.maximum(d,np.r_[np.zeros(k),size(p[k:,:2]-p[:-k,:2])])[go]
            both=np.minimum(both,d)
        slip=np.maximum(slip,np.where(np.isfinite(both),both,0))
    note('slip',slip*100)
    legs=dict(ankle='an',knee='kn',hip='hi')
    for k,names in(('ankle',['foot']),('knee',['foot','shank']),('hip',['foot','shank','thigh'])):
        v=[]
        for s in 'RL':
            at=S[legs[k]+s]; f1,m1=load([x+s for x in names],at); push=f*sh[s][:,None]; heel,toe,_=foot[s]; mid=(heel+toe)/2; mid=mid*[1,1,0]; ax=(toe-heel)*[1,1,0]; q=np.clip(dot(np.c_[cop,0*cop[:,:1]]-heel*[1,1,0],ax)/np.maximum(dot(ax,ax),1e-6),0,1)[:,None]; where=heel*[1,1,0]+ax*q; v.append(size(m1-cr(where-at,push)))
        note(k,np.maximum(*v),quiet)
    leg={s:((J['hi'+s],J['kn'+s],THICK['thigh']),(J['kn'+s],J['an'+s],THICK['shank'])) for s in 'RL'}; arm={s:((J['sh'+s],J['el'+s],THICK['arm']),(J['el'+s],J['wr'+s],THICK['fore'])) for s in 'RL'}; up=raw('neck')-raw('pel'); trunk=(raw('pel')+up*.12,raw('pel')+up*.72,THICK['trunk']); skull=(raw('head'),raw('head')+up*.02,THICK['head']); half=raw('Rs')[...,0]*.11; bar=(raw('cross')-half,raw('cross')+half,THICK['guard']); bl=(raw('cross')+raw('Rs')[...,2]*.10,raw('tip'),THICK['blade'])
    pairs=[(x,y) for x in leg['R'] for y in leg['L']][1:]+[(x,y) for x in arm['R'] for y in arm['L']]+[(arm[s][1],y) for s in 'RL' for y in(trunk,skull,*leg['R'],*leg['L'])]+[(bl,y) for y in(trunk,skull,*leg['R'],*leg['L'],*arm['R'],*arm['L'])]+[(bar,y) for y in(trunk,skull,*leg['R'],*leg['L'])]
    note('through',np.max([x[2]+y[2]-near(x[0],x[1],y[0],y[1]) for x,y in pairs],0)*100)
    v=rate(smooth(raw('cross')+raw('Rs')[...,2]*(.55 if onehand else .7),12)); v=v-z*dot(v,z)[:,None]; sp=size(v); y=np.abs(dot(v,raw('Rs')[...,1]))/np.maximum(sp,1e-6); bad=(sp>(max(4.,.6*np.where(quiet,sp,0).max()) if hits is None else 2.))&(y>.71)&(quiet if hits is None else np.any([(t>h-.25)&(t<h) for h in hits]+[np.zeros(n,bool)],0)); run=0; w=np.zeros(n)
    for i in range(n): run=run+1 if bad[i] else 0; w[i]=run/F
    note('flat',w)
    a=np.degrees(np.arccos(np.clip(raw('Rs')[:,0,2],-1,1))); note('point',a-max(a[0],a[-1])) if thrust else note('point',0*t)
    return o
def faults(o): return [f'{k} {v:g} {MAX[k][1]} at {t:.2f} s, possible {MAX[k][0]:g}' for k,(v,t) in o.items() if v>MAX[k][0]]
FLAT=('prellhau',)      # Meyer lands this one with the flat
def film(x,name):
    I=x.get('impacts',[]); return judge(x['men'],x['fps'],[i['t'] for i in I],False,[[i['t'] for i in I if i['kind']=='flesh' and any(p.startswith(m+':') for p in i['parts']) and not name.startswith(FLAT)] for m in 'AB'])
def films(f):
    x=json.load(open(f)); return f.parent.name,film(x,f.parent.name)
def strokes(name,start):
    """the second at which a single stroke hits; only the way to a hit has to lead with an edge"""
    m=json.load(open(FLOW/'page.json'))['moves'].get(name,{}); return [start+m['hit']] if m.get('kind') in('cut','rise') else []
def thrusts(name): m=json.load(open(FLOW/'page.json'))['moves']; return name in m and m[name]['kind']=='thrust'
def play(jobs):
    r=subprocess.run(['node',str(HERE/'guards'/'run.js'),str(FLOW/'page.json'),str(F)],input=json.dumps(jobs),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return [(m['name'],one(m['men'][0],F,(),True,strokes(m['name'],m['start']),thrusts(m['name']))) for m in map(json.loads,r.stdout.splitlines())]
PLACES=('pel','neck','headj','head','cross','tip','pommel')+tuple(k+s for k in('cl','sh','wr','ha','el','hi','an','to','kn') for s in 'RL')
def planted(M):
    """known faults put into a good move: {what is wrong: (the changed move, what the judge must say)}"""
    import copy; n=len(M); t=np.arange(n)/F; mid=n//2; bump=lambda c,w:np.exp(-((t-t[c])/w)**2); o={}
    def change(keys,by):
        X=copy.deepcopy(M)
        for i,x in enumerate(X):
            for k in keys: x[k]=list(np.array(x[k],float)+by[i])
        return X
    up=[k for k in PLACES if k[:2] not in('an','to','kn')]; X_,Y_,Z_=np.eye(3); every=lambda v,a:[a[i]*v for i in range(n)]
    g=lambda k:np.array([r[k] for r in M],float); dn=lambda s,i:min(g('to'+s)[i,2]-.03,g('an'+s)[i,2]-.08)<.01; feet=[(max(i for i in range(n) if dn(s,i))-min(i for i in range(n) if dn(s,i)),s) for s in 'RL']; still=min('RL',key=lambda s:np.linalg.norm(g('to'+s)[-1]-g('to'+s)[0]))
    o['standing foot slides 15 cm']=(change(['an'+still,'to'+still,'kn'+still],every(Y_,.15*np.clip((t-t[mid]+.25)/.5,0,1))),('slip',))
    o['whole man 6 cm in the floor']=(change(PLACES,every(-Z_,.06*bump(mid,.15))),('sink',))
    o['both feet off the floor for .3 s']=(change(PLACES,every(Z_,.08*bump(mid,.22))),('fly',))
    o['body leans 25 cm to the side for .6 s']=(change(up,every(Y_,.25*bump(mid,.35))),('balance',))
    o['the hips tremble by 4 mm']=(change(up,every(Z_,.004*np.sin(2*np.pi*6*t))),('tremble',))
    o['the hips jump 5 cm sideways']=(change(up,every(Y_,.05/(1+np.exp(-(t-t[mid])/.012)))),('balance','grip'))
    o['played 1.7 times too fast']=([M[min(n-1,int(round(i*1.7)))] for i in range(int(n/1.7)+1)],('balance','grip','press','knee','hip'))
    o['the sword snaps 40 cm in .1 s']=(change(['cross','tip','pommel','wrR','wrL','haR','haL'],every(Y_,.40/(1+np.exp(-(t-t[mid])/.012)))),('jolt','hands','wrist','elbow','shoulder','drift'))
    o['one forearm is 4 cm too long']=(change(['wrR','haR'],[x*.04*bump(mid,.2)[i] for i,x in enumerate((g('wrR')-g('elR'))/size(g('wrR')-g('elR'))[:,None])]),('drift',))
    v=g('pel')+(g('neck')-g('pel'))*.45-(g('cross')+g('Rs')[...,2]*.5); o['the blade goes through the belly']=(change(['cross','tip','pommel','wrR','wrL','haR','haL'],[v[i]*bump(mid,.12)[i] for i in range(n)]),('through',))
    v=(g('hiL')+g('knL'))/2-(g('knR')+g('anR'))/2; o['a shin goes through the other thigh']=(change(['knR','anR','toR'],[v[i]*bump(mid,.1)[i] for i in range(n)]),('through',))
    v=(g('hiR')+g('knR'))/2-g('cross'); o['the crossguard goes into the thigh']=(change(['cross','tip','pommel','wrR','wrL','haR','haL'],[v[i]*bump(mid,.12)[i] for i in range(n)]),('through',))
    X=copy.deepcopy(M)
    for x in X: R=np.array(x['Rs'],float); x['Rs']=np.stack([R[:,1],-R[:,0],R[:,2]],1).tolist()
    o['the sword is turned to strike with the flat']=(X,('flat',)); return o
def plant(id):
    r=json.loads(subprocess.run(['node',str(HERE/'guards'/'run.js'),str(FLOW/'page.json'),str(F)],input=json.dumps([dict(ids=[id])]),capture_output=True,text=True).stdout); M=r['men'][0]; hit=strokes(id,r['start']); clean=faults(one(M,F,(),True,hit))
    return id,clean,[(k,[x.split()[0] for x in faults(one(X,F,(),True,[hit[0]/1.7] if k.startswith('played') else hit))],w) for k,(X,w) in planted(M).items()]
def table(R):
    A={k:sorted(o[k][0] for _,o in R) for k in MAX}; q=lambda v,p:v[min(len(v)-1,int(p*len(v)))]; print(f'{"":9s}{"median":>8s}{"90 %":>8s}{"worst":>8s}{"allowed":>9s}'); [print(f'{k:9s}{q(v,.5):8.2f}{q(v,.9):8.2f}{v[-1]:8.2f}{MAX[k][0]:9g}  {MAX[k][1]}') for k,v in A.items()]
def tell(R):
    bad=[(n,faults(o)) for n,o in R]; bad=[x for x in bad if x[1]]; table(R); print(f'{len(R)-len(bad)} of {len(R)} pass'); [print(f'  {n}: '+'; '.join(f)) for n,f in bad]; return bad
if __name__=='__main__':
    av=sys.argv[1:]; ctx=mp.get_context('spawn')
    with ProcessPoolExecutor(10,mp_context=ctx) as P:
        if 'films' in av: tell([(f'{n} {"AB"[i]}',o) for n,m in P.map(films,sorted(WORK.glob('*/physics.json'))) for i,o in enumerate(m)])
        if 'moves' in av or 'chains' in av:
            m=json.load(open(FLOW/'page.json'))['moves']
            if 'moves' in av: L=[[i] for i in m if av==['moves'] or i in av]
            else:
                random.seed(5); L=[]
                for _ in range(int(next((a for a in av if a.isdigit()),200))):
                    c=[random.choice(list(m))]
                    while len(c)<5: c.append(random.choice([i for i in m if m[i]['from']==m[c[-1]]['to']]))
                    L.append(c)
            R=[x for y in P.map(play,[[dict(ids=i) for i in L[k:k+8]] for k in range(0,len(L),8)]) for x in y]; bad=tell(R)
            if av==['moves']: json.dump({n:dict(faults=faults(o),values=o) for n,o in R},open(FLOW/'verified.json','w'),indent=0)
        if 'plant' in av:
            m=json.load(open(FLOW/'page.json'))['moves']; L=[x for x in av if x in m] or [i for i in m if m[i]['kind'] in('cut','rise')][:12]; found={}
            for id,clean,R in P.map(plant,L):
                print(f'{id}: before, {len(clean)} faults')
                for k,got,want in R: a=found.setdefault(k,[0,0,{}]); a[1]+=1; a[0]+=bool(set(got)&set(want)); [a[2].__setitem__(x,a[2].get(x,0)+1) for x in got]
            for k,(a,b,c) in found.items(): print(f'{k:44s} found {a} of {b}  '+', '.join(f'{x} {y}' for x,y in sorted(c.items(),key=lambda x:-x[1])))
    for a in av:
        if a.endswith('.json'): x=json.load(open(a)); tell([(f'{x["name"]} {"AB"[i]}',o) for i,o in enumerate(film(x,x['name']))])
