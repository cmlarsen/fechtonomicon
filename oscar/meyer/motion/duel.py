"""duel.py positions [NAME ...] | moves [NAME ...] : one exchange of two men, solved with the tools of flow.py.
B waits in Alber. A falls on his blade with the long edge and bars him with crossed hands (Meyer 1570, I.22v.1 Sperren), or cuts at once, or goes into Longpoint against the change through (I.55r.3).
positions: the new positions, each with its sword where the other man's sword or head is (work/duel/positions.json). moves: the ways between them (work/duel/NAME.json), in one room: A stands at 0 and looks along +X, B stands at GAP and looks back at him."""
import sys
from flow import *
import flow as F
OUT=WORK/'duel'; GAP=2.5; ROUND=np.diag([-1.,-1,1]); TOUCH=.021; SIDE=-.15; BACK=-.12; DIRS=('en','ft','kp'); STORE=Path(__file__).parent/'solved'/'duel.jsonl'
HILT=dict(R=(-.30,-.13),L=(-.07,.60))
def beside(q,at,over=.004):
    """how far the handle and the blade are inside the forearm of the hand that does not hold that end, m; possible() leaves the handle out"""
    o=[]
    for s,(lo,hi) in HILT.items():
        z=q['Rs'][...,2]; H=seg(q['cross']+z*lo,q['cross']+z*hi,24); F=seg(q['el'+s],q['wr'+s],12); r=torch.linspace(.047,.037,12)+.017+over; h=[(H,F)]
        if at and len(H)>1: h.append(((H[1:]+H[:-1])/2,(F[1:]+F[:-1])/2))
        o+=[pos(r-(a[...,:,None,:]-b[...,None,:,:]).norm(dim=-1)).flatten(-2).amax(-1) for a,b in h]
    return o
possible_=F.possible
def possible(q,add,quick=False,arm=''):
    a=possible_(q,add,quick,arm)
    if not quick:
        for v in beside(q,len(q['pel'])>1): add('through',(v/.006)**2+v/.006,1.5)
    return a
def held(M):
    q={k:torch.tensor(np.array([p[k] for p in M],float)).float() for k in('cross','Rs','elR','wrR','elL','wrL')}; v=max(float(x.max()) for x in beside(q,True,0.)); return [f'HANDLE in a forearm: {v*1000:.0f} mm'] if v>.005 else []
F.possible=possible
def across(p,x=GAP):
    """the same man on the other side of the room, looking back"""
    o={}
    for k in TENSORS: v=np_(p[k]); o[k]=(v if k=='lf' else ROUND@v if v.shape==(3,3) or k[:2] in DIRS else ROUND@v+[x,0,0]).tolist()
    o['Rsp']=[(ROUND@np_(v)).tolist() for v in p['Rsp']]; o['Jsp']=[(ROUND@np_(v)+[x,0,0]).tolist() for v in p['Jsp']]; o.update({k:p[k] for k in p if k not in o}); return o
def moved(p,x,y=0.):
    o=dict(p)
    for k in TENSORS:
        v=np_(p[k])
        if v.shape==(3,) and k[:2] not in DIRS: o[k]=(v+[x,y,0]).tolist()
    o['Jsp']=[(np_(v)+[x,y,0]).tolist() for v in p['Jsp']]; return o
def on(p,s): return np_(p['cross'])+np_(p['Rs'])[:,2]*s
def sword(at,s,z,edge):
    """the sword whose blade runs along z and has the point s metres from the crossguard at `at`; edge: where the long edge looks"""
    R=turned(z,edge).numpy().astype(float); return np_(at)-R[:,2]*s,R
def blend(up,low,sw,x=0.,pel=(0,0,0),y=0.):
    """a first guess: trunk and grip of one guard, legs of another, the sword where it is wanted"""
    b,l=pull(up),pull(low)
    for k in('yaw','Rp','pel','lf',*[a+s for a in('ball','air','fy','kth') for s in 'RL']): b[k]=l[k]
    for s in 'RL': b['ball'+s]=b['ball'+s]+T_([x,y])
    b['pel']=b['pel']+T_([x+pel[0],y+pel[1],pel[2]]); b['cross'],b['Rs']=sw; return {k:T_(v).float()[None] for k,v in b.items()}
def begin(a):
    """the body that can hold the sword there, from one start of the elbows; like: the guard whose elbows it keeps, within `free` m. look: the point he looks at; aim: (metres from the crossguard, where that point of the blade must be); hips, feet: how far they may move, m"""
    b,like,e,o=a; o=dict(dict(firm=.006,turn=3,iters=450,hips=.06,feet=.02,look=None,lean=1.,free=.07,aim=None),**o)
    def cost(q,d,add):
        a=possible(q,add); add('sword',(d['sw']/o['firm'])**2); add('sword',(d['sr']/rad(o['turn']))**2)
        for k,w in(('pel',o['hips']),('foot',o['feet']),('fy',rad(10)),('lf',rad(10)),('air',.003),('roll',rad(20)),('tiltR',rad(6)),('tiltL',rad(12)),('clR',rad(8)),('clL',rad(8)),('pt',rad(12)*o['lean']),('s0',rad(8)*o['lean']),('s1',rad(8)*o['lean']),('s2',rad(8)*o['lean']),('hd',rad(12)),('kth',rad(15)),('eth',rad(40))): add('like',(d[k]/w)**2,.5)
        for s in 'RL': add('ease',(pos(14-a['elbow.'+s])/4)**2); add('ease',.5*(pos(torch.nan_to_num(a['forearm_turn.'+s],nan=0.).abs()-60)/12)**2); add('ease',.5*(a['shoulder_turn.'+s]/6)**2)
        add('balance',(pos(sway(q)-.03)/.02)**2)
        if o['look'] is not None: add('look',(pos(.94-(-(q['Rhead'][...,1])*unit(T_(o['look'])-q['head'])).sum(-1))/.05)**2)
        if o['aim'] is not None: add('aim',((q['cross']+unit(q['tip']-q['cross'])*o['aim'][0]-T_(o['aim'][1]).float()).norm(dim=-1)/.008)**2)
        for s in 'RL': add('elbows',rho(pos(((q['el'+s]-q['sh'+s])[...,None,:]@q['Rch']-out[s]).norm(dim=-1)-o['free'])/.03),1.5)
    out={s:(T_(like['el'+s])-T_(like['sh'+s]))@T_(like['Rch']) for s in 'RL'}
    d0={k:torch.zeros(1,m) for k,m in VEC.items()}; d0['eth'][0]=T_([rad(e[0]),rad(e[1])]); q,d,E=descend(b,cost,1,o['iters'],d0); return sum(E.values()),e,poses(q,like)[0],{k:round(v,1) for k,v in E.items() if v>.5}
STARTS=((0,0),(50,0),(-50,0),(0,50),(0,-50),(50,50),(-50,50),(50,-50),(0,100))
whole=lambda p:test(dict(name='p',trim=[0,8],fps=30,men=[[p]*9]),deep=6,slack=.5)[0]+held([p]*2)
def settle(P,name,b,like,**o):
    R=[(len(whole(x[2]))*1000+x[0],*x[1:]) for x in P.map(begin,[(b,like,x,o) for x in STARTS])]; R.sort(key=lambda x:x[0]); c,e,p,E=R[0]; seen=[]
    for r in R:
        if r[0]<c+90 and all(max(np.linalg.norm(np_(r[2][k])-np_(x[2][k])) for k in('elR','elL'))>.04 for x in seen): seen.append(r); print(f"{name:8s} {r[0]:7.1f} from {r[1]} elbows {np.round(r[2]['elR'],2)} {np.round(r[2]['elL'],2)}")
    json.dump([r[2] for r in seen],open(OUT/f'choice_{name}.json','w')); f=whole(p)
    print(f'{name:8s} start {e} {len(f)} faults {E}'+''.join('\n     '+x for x in f)+f"\n     cross {np.round(p['cross'],2)} tip {np.round(p['tip'],2)} pel {np.round(p['pel'],2)} head {np.round(p['head'],2)} edge {np.round(np_(p['Rs'])[:,0],2)}",flush=True); return p
S=stations(); B0=across(S['Alber']); HEAD=np_(B0['head'])
def positions(P,want):
    f=OUT/'positions.json'; o=json.load(open(f)) if f.exists() else {}; zb=np_(B0['Rs'])[:,2]; need=lambda n:not want or n in want
    def lay(u,s,z,edge):
        z=nrm(np.array(z,float)); n=np.cross(zb,z); n=nrm(n*np.sign(n[2])); return sword(on(B0,u)+n*TOUCH,s,z,edge)
    def keep(n,*a,**k): o[n]=settle(P,n,*a,**k); json.dump(o,open(f,'w'))
    if need('Fall'): keep('Fall',blend(S['Alber'],S['Pflug'],lay(.42,.60,(.70,.44,-.56),(-.45,-.20,-.85)),BACK,(.08,0,0.),SIDE),S['Alber'],look=HEAD,firm=.003,turn=1.5)
    if need('Bar'): keep('Bar',blend(S['Schrankhut'],o['Fall'],lay(.34,.50,(.54,.55,-.64),(.83,-.49,.28)),.20-BACK,(.0,-.02,-.03),-.03),S['Schrankhut'],look=HEAD,hips=.08,firm=.003,turn=2)
    if need('Flick'): keep('Flick',blend(o['Bar'],o['Bar'],sword(HEAD+[-.02,.05,.02],.86,(.95,.06,.24),(0,-1,0)),.0,(.03,0,.05)),o['Bar'],look=HEAD,turn=12,firm=.02,hips=.12,free=.18,aim=(.86,HEAD+[-.02,.05,.02]))
    if need('Cut'):
        z=nrm(np.array([.96,.04,.22])); at=HEAD+[-.02,-.02,.05]; keep('Cut',blend(S['Langort'],o['Fall'],sword(at,.86,z,(.10,.0,-.98)),.28-BACK,(.08,0,.02)),S['Langort'],look=HEAD,turn=12,firm=.02,hips=.12,free=.12,aim=(.86,at))
    if need('Long'):
        aim=HEAD+[-.06,.0,-.04]; z=nrm(np.array([.95,.13,.16])); keep('Long',blend(S['Langort'],o['Fall'],sword(aim,.94,z,(.2,-.35,-.9)),.28-BACK,(-.04,0,-.02)),S['Langort'],look=HEAD,turn=8,firm=.012,hips=.10)
    def at_him(n,him,part,low,slope,b0,**k):
        """a thrust of B at the place where A is in one frame of a move, him=(move, frame); seen from B"""
        q=json.load(open(OUT/f'{him[0]}.json'))['men'][0][him[1]]
        a=ROUND@(np_(q[part])+low-[GAP,0,0]); z=nrm(np.array(slope,float)); keep(n,blend(S['Langort'],S['Alber'],sword(a,.95,z,(.2,.3,-.9)),b0,(.06,0,0.)),S['Langort'],look=ROUND@(np_(q['head'])-[GAP,0,0]),**dict(dict(turn=10,firm=.02,hips=.12,free=.12,aim=(.95,a)),**k))
    if need('Through'): at_him('Through',('Fall',-1),'neck',[.02,-.04,-.12],[.95,-.16,.10],.28)
    if need('ThroughBar'): at_him('ThroughBar',('Flick',3),'neck',[.02,.0,-.12],[.95,-.16,.10],.28)
    if need('ThroughCut'): at_him('ThroughCut',('Cut',27),'neck',[.02,.0,-.12],[.95,-.10,.10],.24)
    if need('Rise'): at_him('Rise',('Thrown',-1),'head',[.0,.0,.0],[.95,-.05,.22],.28)
    if need('RiseCut'): at_him('RiseCut',('Cut',25),'neck',[.02,.0,-.10],[.95,.0,.14],.20)
    for n,him in(('CutThrough','ThroughCut'),('CutRise','RiseCut')):
        if not need(n): continue
        h=np_(across(o[him])['head']); z=nrm(np.array([.96,.04,.16])); at=h+[-.02,-.02,.05]; keep(n,blend(o['Cut'],o['Cut'],sword(at,.86,z,(.10,.0,-.98)),-.04,(-.02,0,-.04)),o['Cut'],look=h,turn=12,firm=.02,hips=.14,free=.12,aim=(.86,at))
    if want and 'Thrown' in want: o['Thrown']=json.load(open(OUT/'Cut.json'))['men'][0][12]; json.dump(o,open(f,'w'))
    return o
# ---- the ways between them. foot: when the moving foot is in the air; keys: where the sword has to pass (time, crossguard, direction or whole turn, both seen from the shoulders); clear: the other man's position the sword must not go through
MOVES=dict(
 Fall=dict(like=('Tag-Pflug','Tag-Eisenport','Tag-Langort'),a='Tag',b='Fall',kind='cut',T=1.25,foot=(.42,1.0),go='R',keys=[(.80,[.58,-.06,.12],turned((.90,.02,.38),(.38,0,-.92)).numpy())],hit=1.0,sweep=[.58,.96],clear='Alber'),
 Bar=dict(a='Fall',b='Bar',kind='change',T=.86,foot=(.16,.54),go='R',keys=[],clear='Alber'),
 Flick=dict(a='Bar',b='Flick',kind='change',T=.66,foot=None,go='R',keys=[],out=(0.,.05,.10,.14),clear='Alber'),
 Cut=dict(a='Fall',b='Cut',kind='cut',T=1.2,foot=(.434,.80),go='R',keys=[(.22,[.46,-.02,-.25],[.85,.30,-.25]),(.46,[.54,.02,.24],[.30,-.25,.92])],hit=.983,sweep=[.594,.96],clear='Alber'),
 Long=dict(a='Fall',b='Long',kind='thrust',T=1.1,foot=(.167,.574),go='R',keys=[(.478,None,[.90,.10,.10])],hit=.813,line=.49,clear='Alber'),
 Through=dict(a='Alber',b='Through',kind='thrust',T=1.06,foot=(.30,.66),go='L',keys=[(.34,[.44,.10,-.42],[.80,.55,-.12])],hit=.84,line=.58,clear='Fall'),
 Thrown=dict(a='Fall',b='Thrown',kind='change',T=.55,foot=None,go='R',keys=[],clear='Alber'),
 Rise=dict(a='Alber',b='Rise',kind='thrust',T=1.06,foot=(.30,.66),go='L',keys=[(.32,[.52,-.10,-.42],[.97,.02,.10])],hit=.84,line=.58,clear=None))
MOVES.update({n+x:dict(MOVES[n],b=n+x) for n,x in(('Through','Bar'),('Through','Cut'),('Rise','Cut'),('Cut','Through'),('Cut','Rise'))})
MOVES['CutThrough']['like']=MOVES['CutRise']['like']=('../duel/Cut',); MOVES['Bar']['bind']=(.045,1.); MOVES['Long'].update(bind=(.04,.32),keep=(.90,.97)); MOVES['Thrown']['keep']=(.95,1.); MOVES['Flick'].update(keep=(.84,.92),wary=('Rise',(0,4,8)),keys=[(.33,[.44,.18,.18],[.55,.50,.66])])
def places(o):
    """every position in the frame of the man who takes it. A begins one step behind the place where he stands in Fall"""
    p={**{k:S[k] for k in('Alber','Tag')},**o}; a,b=pull(S['Tag']),pull(o['Fall']); d=(b['ballL']-a['ballL']).numpy(); p['Tag']=moved(S['Tag'],float(d[0]),float(d[1])); return p
def facing(p,m): return across(p[m['clear']]) if m['clear'] else None
def route(m,PA,PB,spin=0,out=0.):
    """like plan() in flow.py, but with the keys and times given, and without moving the end"""
    T=m['T']; n=round(T*FPS)+1; T=(n-1)/FPS; t=torch.arange(n)/FPS; tn=t.numpy().astype(float); body=(0.,T-.03); s=ramp(t,*body); early=ramp(t,0.,max(.2,body[1]-.08)); foot=m['foot']; go=m['go']; stay='RL'[go=='R']; A,B=pull(PA),pull(PB); step=lead(PA)!=lead(PB)
    lin=lambda x,y,w:x+(y-x)*w[:,None] if x.dim() else x+(y-x)*w; o={}; o['yaw']=lin(T_(A['yaw']),T_(B['yaw']),s)
    for x in('Rp','S0','S1','S2','RclR','RclL','GR','GL'): o[x]=slerp(A[x],B[x],early if x[0]=='S' else s)
    o['Rhead']=slerp(A['Rhead'],B['Rhead'],s); o['pel']=lin(A['pel'],B['pel'],s)
    if step: x=((t-max(0,foot[0]-.30))/(min(T,foot[1]+.25)-max(0,foot[0]-.30))).clamp(0,1); o['pel']=o['pel']+Z*(.5*(1-torch.cos(2*math.pi*x))*max(0,.72-float(A['pel'][2]+B['pel'][2])/2)*.85)[:,None]
    R=rz(o['yaw']+math.pi/2)@o['Rp']; mid=o['pel']; prev=0
    for j,z in enumerate(J): mid=mid+R[...,2]*(z-prev); prev=z; R=R@o[f'S{j}']
    mid=(mid+R[...,2]*(SHO[2]-J[2])).numpy().astype(float)
    ks=sorted([(0.,A['cross'].numpy()-mid[0],A['Rs'].numpy()),*[(x,None if c is None else np_(c),np_(r)) for x,c,r in m['keys']],(T,B['cross'].numpy()-mid[-1],B['Rs'].numpy())],key=lambda x:x[0]); tt=soft(tn,T,min(.26,T/3)) if len(ks)>2 else tn
    Rs_,turn=blade(ks,tt,spin); o['Rs']=Rs_; ks=[x for x in ks if x[1] is not None]; rel=np.array([x[1] for x in ks]); ln=np.linalg.norm(rel,axis=1); dr=rel/ln[:,None]
    if len(ks)==2: g=ramp(t,0,T).numpy().astype(float); u=nrm(dr[0]+(dr[1]-dr[0])*g[:,None]); l=ln[0]+(ln[1]-ln[0])*g
    else: tk=np.array([x[0] for x in ks]); u=nrm(PchipInterpolator(tk,dr)(tt)); l=PchipInterpolator(tk,ln)(tt)
    x=np.clip(tn/T,0,1); o['cross']=T_(mid+u*(l+out*(16*(x*(1-x))**2))[:,None]); lf=[]
    for j,x in enumerate('RL'):
        for y in('off','ha'): o[y+x]=lin(A[y+x],B[y+x],s)
        o['kth'+x]=A['kth'+x]+wrap(float(B['kth'+x]-A['kth'+x]))*s; far=float((B['ball'+x]-A['ball'+x]).norm()); w=foot if foot and (step or x==go) else (foot[1]-.07,min(T-.02,2*foot[1]-foot[0]-.07)) if foot else (.05,T-.05); u=ramp(t,*w)
        o['fy'+x]=lin(A['fy'+x],B['fy'+x],u); o['ball'+x]=lin(A['ball'+x],B['ball'+x],u); up=min(.18,(w[1]-w[0])/2); arc=ramp(t,w[0]-.04,w[0]-.04+up)*(1-ramp(t,w[1]+.04-up,w[1]+.04)); o['air'+x]=lin(A['air'+x],B['air'+x],u)+arc*(min(.055,.2*far) if far>.04 else 0); lf.append(lin(A['lf'][j],B['lf'][j],u)+torch.sin(math.pi*u)*(1-u)*rad(34)*min(1,far/.6))
    o['lf']=torch.stack(lf,-1); o={k:v.float() for k,v in o.items()}; still={x:torch.zeros(n,y) for x,y in VEC.items()}; q=push({**o,'ethR':0*t,'ethL':0*t},still); g,left=carried(q,[o['airR'],o['airL']]); g=torch.cat([g,0*g[:,:1]],-1); o['pel']=o['pel']+g; o['cross']=o['cross']+g; q=push({**o,'ethR':0*t,'ethL':0*t},still)
    for x in 'RL':
        loc=lambda v:(v[...,None,:]@q['Rch'])[...,0,:]; u=loc(unit(q['wr'+x]-q['sh'+x])).double(); e=loc(q['en'+x]).double()
        def ends(P): C,S_=T_(P['Rch']),T_(P['sh'+x]); v=unit(T_(P['wr'+x])-S_); h=unit(T_(P['el'+x])-S_); h=h-v*(h*v).sum(); return unit((unit(h) if h.norm()>.02 else T_(P['en'+x]))@C).double()
        N=[ends(PA)]
        for i in range(1,n): k=torch.linalg.cross(u[i-1],u[i]); c=(u[i-1]*u[i]).sum(); v=N[-1]; v=v+torch.linalg.cross(k,v)+torch.linalg.cross(k,torch.linalg.cross(k,v))/(1+c); v=v-u[i]*(v*u[i]).sum(); N.append(v/v.norm())
        z=ends(PB); d=math.atan2(float((z*torch.linalg.cross(u[-1],N[-1])).sum()),float((z*N[-1]).sum())); o['ref'+x]=torch.stack(N).float(); o['eth'+x]=(d*s).float()
    m=dict(m,T=T,n=n,turn=turn,weight=[round(float(g.norm(dim=-1).max()),3),round(float(left.max()),3)],shift=[0.,0.,0.],step='pass' if step else 'gather' if foot else 'none',stay=stay,foot=list(foot or (0,0))); m['from'],m['to']=m['a'],m['b']; return m,o,t
def bend_to(m,PA,PB,lib):
    """a solved guard move with the same feet, bent so that it ends in PB: arms, grip and steps are already on a way that works"""
    x=json.load(open(FLOW/f'{lib}.json')); M=x['men'][0]; p=x['plan']; d=np_(PA['anL'])-np_(M[0]['anL']); L=[pull(moved(q,float(d[0]),float(d[1]))) for q in M]; n=len(L); t=torch.arange(n)/FPS; T=(n-1)/FPS; A,B=pull(PA),pull(PB); w=ramp(t,.15*T,min(T,p['hit']+.02)); o={}
    for k in L[0]:
        v=torch.stack([T_(q[k]).float() for q in L]); a,b=T_(A[k]).float(),T_(B[k]).float()
        if v.shape[1:]==(3,3): e=rotvec(v[-1].T@b); o[k]=v@rv(e*w[:,None])
        elif k=='yaw' or k[:2]=='fy' or k[:3] in('kth','eth'): v=T_(np.unwrap(v.numpy().astype(float))).float(); o[k]=v+wrap(float(b-v[-1]))*w
        elif k[:4]=='ball': go=(v-v[0]).norm(dim=-1); g=(go/go[-1].clamp_min(1e-6)).clamp(0,1) if go[-1]>.05 else 0*go+1; o[k]=v+(b-v[-1])*g[:,None]
        else: o[k]=v+(b-v[-1])*(w[:,None] if v.dim()>1 else w)
    m=dict(m,**{k:p[k] for k in('T','n','hit','sweep','foot','go','stay','step')},turn=p.get('turn',0),weight=[0,0],shift=[0.,0.,0.],lib=lib); m['from'],m['to']=m['a'],m['b']; return m,o,t
rotvec=lambda R:T_(Ro.from_matrix(R.numpy().astype(float)).as_rotvec()).float()
def clear(C,m={}):
    """adds to possible() that the sword and the arms keep off the other man's sword and off his arms, also between two poses"""
    if C is None: return possible
    own=possible; keep=m.get('keep',(.62,.75)); c0=T_(C['cross']).float(); V_=T_(C['tip']).float()-c0; bl=T_(np.linspace(on(C,-.2),on(C,BLADE),40)); arms=[(T_(np.linspace(np_(C[a+s]),np_(C[b+s]),8)),.05) for s in 'RL' for a,b in(('sh','el'),('el','wr'),('wr','ha'))]+[(T_(np.linspace(np_(C['cross'])-np_(C['Rs'])[:,0]*.11,np_(C['cross'])+np_(C['Rs'])[:,0]*.11,8)),.01)]
    wary=[]
    if m.get('wary'): W=json.load(open(OUT/f"{m['wary'][0]}.json"))['men'][0]; wary=[T_(np.linspace(on(c,0),on(c,BLADE),40)) for c in(across(W[i]) for i in m['wary'][1])]
    def f(q,add,quick=False,arm=''):
        a=own(q,add,quick,arm)
        if quick or len(q['pel'])<3: return a
        for u in(0.,.25,.5,.75):
            k=lambda n:q[n] if u==0 else q[n][:-1]*(1-u)+q[n][1:]*u
            a0,a1=k('cross'),k('tip'); U=a1-a0; W_=a0-c0; uu,uv,vv,uw,vw=dot(U,U),(U*V_).sum(-1),(V_*V_).sum(),dot(U,W_),(W_*V_).sum(-1); d=(uu*vv-uv*uv).clamp_min(1e-4); x=((uv*vw-vv*uw)/d).detach(); y=((uu*vw-uv*uw)/d).detach(); on_=((x>-.03)&(x<1.03)&(y>-.03)&(y<1.03)).float(); N=torch.linalg.cross(U,V_.expand(U.shape)); add('side',(pos(.019-dot(N,W_)/N.norm(dim=-1).clamp_min(.05))/.004)**2*on_,1.5)
        if m.get('bind'): add('bind',(pos((seg(q['cross'],q['tip'],60)[:,:,None]-bl).norm(dim=-1).flatten(1).amin(1)-m['bind'][0])/.012)**2*(torch.arange(len(q['cross']))<m['bind'][1]*len(q['cross'])),1.)
        for P in wary:
            for s in 'RL':
                for a_,b_ in(('sh','el'),('el','wr')): add('wary',(pos(.10-(seg(q[a_+s],q[b_+s],8)[:,:,None]-P).norm(dim=-1).flatten(1).amin(1))/.012)**2,1.)
        b=seg(q['pommel'],q['tip'],40); w=ramp(torch.arange(len(b)).float(),0,5)
        for u in(0.,.34,.67):
            x=b if u==0 else b[:-1]*(1-u)+b[1:]*u; g=w[:len(x)]
            add('apart',(pos(.018-(x[:,:,None]-bl).norm(dim=-1).flatten(1).amin(1))/.006)**2*g,2.)
            for P,r in arms: d=(x[:,:,None]-P).norm(dim=-1).flatten(1).amin(1); add('apart',(pos(d[0].detach().clamp(max=r+.02)-d)/.006)**2*(1-ramp(torch.arange(len(x)).float(),len(x)*keep[0],len(x)*keep[1])))
        return a
    return f
def solve_one(a):
    name,m,PA,PB,C,spin,out=a; t0=time.time(); m,base,t=bend_to(m,PA,PB,spin) if isinstance(spin,str) else route(m,PA,PB,spin,out); d0=None if isinstance(spin,str) else search(base,m['n'],(-50,-25,0,25,50),(-50,0,50))[0]; own=F.possible; F.possible=clear(C,m)
    try: m,M,E=move(m['a'],m['b'],PA,PB,m,base,t,d0,380)
    finally: F.possible=own
    f=test(dict(name=name,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]; f=f+held(M) or played(name,m,M); near=0. if C is None else min(float(np.linalg.norm(np.linspace(on(p,-.2),on(p,BLADE),60)[:,None]-np.linspace(on(C,-.2),on(C,BLADE),60)[None],axis=-1).min()) for p in M[6:])
    return len(f)*1000+sum(E.values()),[spin,out],m,M,{k:round(v,1) for k,v in E.items() if v>=1},f,near,time.time()-t0
def through_choice(P,name,end,n=4):
    """the stroke is solved in full to each of the first n bodies found for its end; the best body and its stroke are kept"""
    o=json.load(open(OUT/'positions.json')); W=json.load(open(OUT/f'choice_{end}.json'))[:n]; m=MOVES[name]; J=[]
    for i,w in enumerate(W): p=places({**o,end:w}); J+=[(i,l,P.submit(solve_one,(name,dict(m),p[m['a']],p[m['b']],facing(p,m),l,u))) for l in m.get('like',(0,)) for u in((0.,) if 'like' in m else (0.,.08))]
    R=sorted(((x.result(),i,l) for i,l,x in J),key=lambda y:y[0][0]); print(name,[(round(r[0]),i,l) for r,i,l in R]); (c,way,mm,M,E,f,near,s),i,l=R[0]; o[end]=W[i]; json.dump(o,open(OUT/'positions.json','w')); keep_move(name,mm,f,M); print('took',i,l,E,f)
def polish_one(a):
    name,PA,PB,C,wide,slow=a; x=json.load(open(OUT/f'{name}.json')); m=x['plan']; m['keys']=[]; L=[pull(p) for p in x['men'][0]]; L[0],L[-1]=pull(PA),pull(PB); n=len(L); k=max(n,round((n-1)*slow)+1); u=np.linspace(0,n-1,k); base={}
    for z in L[0]:
        v=np.stack([np_(q[z]) for q in L]); i=np.minimum(u.astype(int),n-2); f=u-i
        if v.shape[1:]==(3,3): from_=Ro.from_matrix(v[i]); step=(from_.inv()*Ro.from_matrix(v[i+1])).as_rotvec(); w=(from_*Ro.from_rotvec(step*f[:,None])).as_matrix()
        else:
            if z=='yaw' or z[:2]=='fy' or z[:3] in('kth','eth'): v=np.unwrap(v,axis=0)
            g=f.reshape((-1,)+(1,)*(v.ndim-1)); w=v[i]*(1-g)+v[i+1]*g
        base[z]=T_(w).float()
    r=(k-1)/(n-1); m.update(n=k,T=(k-1)/FPS,foot=[z*r for z in m['foot']],**{z:m[z]*r for z in('hit','line') if m.get(z)},**({'sweep':[z*r for z in m['sweep']]} if m.get('sweep') else {})); t=torch.arange(k)/FPS; own=F.possible; F.possible=clear(C,m); size={z:v.clone() for z,v in RT.items()}; lim=dict(LIM)
    for z in RT: RT[z]=size[z]+wide*(.004 if z in('foot','shin') else .002)
    for z in('wrist_side','wrist_bend','shoulder_back','shoulder_across'): lo,hi=LIM[z]; LIM[z]=(lo+wide*(hi-lo)*.012 if lo<0 else lo,hi-wide*(hi-lo)*.012)
    try: m,M,E=move(m['a'],m['b'],PA,PB,m,base,t,None,460)
    finally: F.possible=own; RT.update(size); LIM.update(lim)
    f=test(dict(name=name,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]; f=f+held(M) or played(name,m,M); return len(f)*1000+sum(E.values()),(wide,slow),m,M,{k_:round(v,1) for k_,v in E.items() if v>=1},f
def polish(P,L):
    """a stroke that is almost possible, solved again from itself with the parts of the body kept further apart, at the same pace and slower"""
    p=places(json.load(open(OUT/'positions.json'))); J={n:[P.submit(polish_one,(n,p[MOVES[n]['a']],p[MOVES[n]['b']],facing(p,MOVES[n]),w,s)) for w in(1,3,5) for s in(1.,1.08,1.16)] for n in L}
    for n,X in J.items():
        R=sorted((x.result() for x in X),key=lambda x:x[0]); c,way,m,M,E,f=R[0]; keep_move(n,m,f,M); print(f'{n:8s} polished {way} {len(f)} faults {E}; others {[(x[1],round(x[0])) for x in R[1:]]}'+''.join('\n     '+x for x in f),flush=True)
def keep_move(n,m,f,M): json.dump(dict(name=n,plan={k:(v.tolist() if hasattr(v,'tolist') else [[k0,None if c0 is None else list(map(float,c0)),np_(r0).tolist()] for k0,c0,r0 in v] if k=='keys' else v) for k,v in m.items()},faults_text=f,fps=FPS,trim=[0,len(M)-1],men=[M]),open(OUT/f'{n}.json','w'))
def moves_(P,want):
    o=json.load(open(OUT/'positions.json')); p=places(o); J={}
    for n in want or MOVES:
        m=dict(MOVES[n]); C=facing(p,m)
        for spin in m.get('like',(0,1)):
            for out in((0.,) if isinstance(spin,str) else m.get('out',(0.,.10))): J.setdefault(n,[]).append(P.submit(solve_one,(n,m,p[m['a']],p[m['b']],C,spin,out)))
    for n,L in J.items():
        R=sorted((x.result() for x in L),key=lambda x:x[0]); c,way,m,M,E,f,near,s=R[0]; keep_move(n,m,f,M)
        print(f'{n:8s} way {way} {len(f)} faults, nearest to his blade {near*100:.1f} cm, weight {m["weight"]}, {E}, {s:.0f} s; others {[(x[1],round(x[0])) for x in R[1:]]}'+''.join('\n     '+x for x in f),flush=True)
ROUGH=lambda x:round(x,6) if isinstance(x,float) else [ROUGH(y) for y in x] if isinstance(x,list) else {k:ROUGH(y) for k,y in x.items()} if isinstance(x,dict) else x
def save():
    """the end positions and the strokes as they are now, one per line, into solved/duel.jsonl (in git)"""
    L=[dict(positions=json.load(open(OUT/'positions.json')))]+[json.load(open(OUT/f'{n}.json')) for n in MOVES]; bad=[x['name'] for x in L[1:] if x['faults_text']]; assert not bad,bad
    STORE.write_text(''.join(json.dumps(ROUGH(x),separators=(',',':'))+'\n' for x in L)); print(len(L)-1,'strokes',round(STORE.stat().st_size/1e6,1),'MB')
def restore():
    """solved/duel.jsonl back into the working folder, every stroke judged again"""
    L=[json.loads(x) for x in open(STORE)]; json.dump(L[0]['positions'],open(OUT/'positions.json','w'))
    for x in L[1:]: M=x['men'][0]; f=test(dict(name=x['name'],trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]+held(M) or played(x['name'],x['plan'],M); x['faults_text']=f; json.dump(x,open(OUT/f"{x['name']}.json",'w')); print(x['name'],len(f),'faults',*f)
if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True); av=sys.argv[1:]
    if av[0] in('save','restore'): (save if av[0]=='save' else restore)(); sys.exit()
    with ProcessPoolExecutor(5,mp_context=mp.get_context('spawn')) as P:
        if av[0]=='positions': positions(P,av[1:])
        if av[0]=='choice': through_choice(P,av[1],av[2],int(av[3]))
        if av[0]=='polish': polish(P,av[1:])
        if av[0]=='moves': moves_(P,av[1:])
