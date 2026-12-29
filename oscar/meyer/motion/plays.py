"""plays.py ends | b | a | meet | save | restore [PLAY ...] : plays for two fencers after Ringeck, Danzig and Lew, solved without a film. ends: the pose of both men when the point lands. b: the attacker's way there. a: the other man's way against the moving blade. meet: both in one room, the swords as solid steel (physics.py). Results: work/plays/, and work/NAME/ as for a filmed exchange, kept in solved/plays.jsonl, so anim.py and the Cuts tab take them as they are.
Text for each: ../../liechtenauer/research/rdl/PLAYS.md. Beige is A, on the left, and wins. Times, distances and the place on the blade are ours; the glosses give none."""
import os,sys,time
from duel import *
import duel
import flow as F
OUT=duel.OUT=WORK/'plays'; R_=json.load(open(WORK/'flow_rdl'/'stations.json')); S=duel.S={**{k:duel.S[k] for k in('Ochs','Ochs_other')},**{k:v['pose'] for k,v in R_.items()}}
PLAYS=dict(
 absetzen=dict(a='PflugRDL',b='PflugRDL',room=1.48,other=dict(A=dict(at=(-.06,.0,-.03),edge=(.15,-.90,-.40),short=-1,mid=None,spin=(0,1),free=.03),B=dict(goal=(.14,.03,1.16),way=(.90,.42,-.02),press=5.),room=1.44),
  A=dict(up='PflugRDL_other',low='PflugRDL_other',free=.03,cross=(.45,.27,1.05),at=(-.03,.0,-.03),edge=(-.20,-.95,.15),T=.82,start=.10,foot=(.16,.70),mid=(.45,[.44,.0,-.30],(.93,-.02,.37),(.15,-.85,-.45))),
  B=dict(up='LangortRDL_other',low='LangortRDL_other',on=(.17,.34),way=(.86,-.50,-.02),press=2.2,edge=(.2,.3,-.93),goal=(.10,-.07,1.16),T=.92,foot=(.16,.70),touch=.66,line=.34)),
 absetzen_cut=dict(a='PflugRDL',b='TagShoulder',room=1.48,other=dict(A=dict(up='Ochs',edge=(.08,-.83,.56),short=-1,like=None,spin=(1,),place=(.33,.42)),B=dict(on=(.12,.40),way=(.85,.25,.46),edge=(.45,-.75,-.48),press=4.),room=1.42),
  A=dict(up='OchsRDL_other',low='OchsRDL_other',like='PflugRDL-OchsRDL_other',free=.03,cross=(.45,.24,1.52),at=(-.03,.0,-.03),edge=(-.12,-.87,.49),T=.82,start=.28,foot=(.16,.70),place=(.33,.45)),
  B=dict(up='LangortRDL_other',low='LangortRDL_other',lib='TagShoulder-AlberRDL',on=(.14,.44),way=(.85,-.25,.46),press=6.,edge=(.45,.75,-.48),land=.10,after=.47)),
 zorn=dict(a='TagShoulder',b='TagShoulder',room=1.54,
  A=dict(up='LangortRDL_other',low='LangortRDL_other',blow='zornhau',skip=.42,free=.02,cross=(.40,.10,1.20),at=(-.26,.0,-.04),edge=(.35,.55,-.76),short=-1,lead=.5,T=1.05,start=.0,ease=(.35,.42),foot=(.16,.70),place=(.36,.48)),
  B=dict(up='LangortRDL_other',low='LangortRDL_other',lib='TagShoulder-AlberRDL',on=(.33,.44),way=(.85,-.25,.46),press=4.,edge=(.45,.75,-.48),land=.10,after=.45)))
def other(p):
    """the same play from the other side: guards, places and ways in the mirror; the hands keep their hold on the sword"""
    sw=lambda g:g[:-6] if g.endswith('_other') else g+'_other'; f=lambda v:(v[0],-v[1],v[2]); o={**p,'a':sw(p['a']),'b':sw(p['b'])}; c=lambda n:'-'.join(map(sw,n.split('-')))
    for w in 'AB': m=p[w]; o[w]={**m,'up':sw(m['up']),'low':sw(m['low']),**{k:f(m[k]) for k in('cross','at','edge','way','goal') if k in m},**({'mid':(m['mid'][0],*map(f,m['mid'][1:]))} if 'mid' in m else {}),**{k:c(m[k]) for k in('lib','like') if m.get(k)},**({'blow':m['blow'][:-6] if m['blow'].endswith('_other') else m['blow']+'_other'} if m.get('blow') else {}),'side':-1,'spin':(0,)}
    t=p.get('other',{}); o.update({k:v for k,v in t.items() if k not in 'AB'}); [o[w].update(t.get(w,{})) for w in 'AB']; return o
PLAYS.update({n+'_other':other(p) for n,p in list(PLAYS.items())})
for p in PLAYS.values():
    if 'lib' in p['B']: x=json.load(open(WORK/'strikes_rdl'/f"{p['B']['lib']}.json"))['plan']; p['B'].update(touch=x['hit'],T=x['hit']+p['B']['after'])
def far(p,q): return np.linalg.norm(np.linspace(on(p,0),on(p,BLADE),200)[:,None]-np.linspace(on(q,0),on(q,BLADE),200)[None],axis=-1)
def ends(P,want):
    f=OUT/'positions.json'; o=json.load(open(f)) if f.exists() else {}
    for n in want:
        p=PLAYS[n]; a,b=p['A'],p['B']; X=p['room']; head=np_(S[b['up']]['head'])
        face=ROUND@head+[X,0,0]; at=face+a['at']; z=nrm(at-np.array(a['cross'],float)); c=at-z*BLADE; zb=ROUND@nrm(np.array(b['way'],float)); k=c+z*b['on'][0]; m=np.cross(z,zb); m=nrm(m*np.sign(m[1])*b.get('side',1)); kb=k+m*TOUCH; o[n+'.B']=settle(P,n+'.B',blend(S[b['up']],S[b['low']],sword(ROUND@(kb-[X,0,0]),b['on'][1],ROUND@zb,b['edge']),0.,(.08,0,-.02)),S[b['up']],look=ROUND@(np_(S[a['up']]['head'])-[X,0,0]),firm=.004,turn=4,hips=.12,free=.20)
        q=across(o[n+'.B'],X); at=np_(q['head'])+a['at']; zb=np_(q['Rs'])[:,2]; kb=on(q,b['on'][1])
        for _ in range(4): z=nrm(at-kb if _==0 else at-k); m=np.cross(z,zb); m=nrm(m*np.sign(m[1])*b.get('side',1)); k=kb-m*TOUCH
        z=nrm(at-k); sa=sword(at-z*BLADE,0,z,a['edge']); print(n,'A cross',sa[0].round(2),'way',z.round(2),'| his point in the room',np.round(q['tip'],2))
        o[n+'.A']=settle(P,n+'.A',blend(S[a['up']],S[a['low']],sa,0.,(.06,0,-.02)),S[a['up']],look=np_(across(o[n+'.B'],X)['head']),firm=.003,turn=4,hips=.14,free=.28); json.dump(o,open(f,'w')); d=far(o[n+'.A'],across(o[n+'.B'],X)); print(n,'blades',round(float(d.min())*100,1),'cm apart; point to the middle of his head',round(float(np.linalg.norm(np_(o[n+'.A']['tip'])-np_(across(o[n+'.B'],X)['head'])))*100,1))
def away(D,m,half=False):
    """adds to possible() that sword and arms keep off the other man's moving sword (D: his poses, one for every frame), on the side he is to be set aside to; bind: (from, to) in seconds, when the blades lie on each other"""
    own=possible; g=lambda f:T_(np.array([f(p) for p in D],float)).float(); c0,c1=g(lambda p:p['cross']),g(lambda p:p['tip']); pm=g(lambda p:p['pommel']); gu=[g(lambda p,e=e:np_(p['cross'])+np_(p['Rs'])[:,0]*e) for e in(-.11,.11)]; n=len(D); t=torch.arange(n)/FPS; b0,b1=m['bind']; on_=((t>=b0)&(t<=b1)).float(); near_=ramp(t,b0-.10,b0)*(1-ramp(t,b1,b1+.12) if m.get('leaves') else 1.)
    line_=ramp(t,m.get('aims',0.),m.get('aims',0.)+.12)
    pl=m.get('place'); mark=torch.exp(-((t-b0)/.035)**2)
    A_={(a+s):g(lambda p,k=a+s:p[k]) for a in('sh','el','wr','ha') for s in 'RL'}; hd=g(lambda p:p['head']); ch=g(lambda p:p['Jsp'][2]); pl_=g(lambda p:p['pel'])*.5+ch*.5
    def f(q,add,quick=False,arm=''):
        a=own(q,add,quick,arm)
        if quick or len(q['pel'])!=n: return a
        if pl: add('place',(((q['cross']+unit(q['tip']-q['cross'])*pl[0])-(c0+unit(c1-c0)*pl[1])).norm(dim=-1)/.03)**2*mark,1.)
        if m.get('wait'): add('wait',(pos(m['wait'][1]-(q['tip']-hd).norm(dim=-1))/.02)**2*(1-ramp(t,m['wait'][0],m['wait'][0]+.12)),1.)
        for u in(0.,.33,.67):
            k=(lambda x:x) if u==0 else (lambda x:x[:-1]*(1-u)+x[1:]*u); w=k(on_); wn=k(near_); p0,p1,q0,q1=k(q['cross']),k(q['tip']),k(c0),k(c1); A=seg(k(q['pommel']),p1,40); B=seg(k(pm),q1,40); d=(A[:,:,None]-B[:,None]).norm(dim=-1).flatten(1).amin(1)
            add('apart',(pos(.020+.05*(1-wn)-d)/.005)**2*(.1+.9*wn),2.); add('bind',(pos(d-.026)/.010)**2*w,1.)
            U,V_=p1-p0,q1-q0; N=torch.linalg.cross(U,V_); N=-N*m['side'] if m.get('over') else N*torch.sign(N[:,1:2]).detach()*m['side']; sd=((q0-p0)*N).sum(-1)/N.norm(dim=-1).clamp_min(.05); add('side',(pos(.018-sd)/.008)**2*wn,2.); nn=N/N.norm(dim=-1,keepdim=True).clamp_min(.05); add('edge',(pos(m.get('lead',.6)+m['short']*(k(q['Rs'][...,0])*nn).sum(-1))/.15)**2*wn*(k(ramp(t,m['turns']-.08,m['turns']+.08)) if m.get('turns') else 1.),2.)
            his=seg(q0,q1,30); at_=unit((k(pl_) if m.get('low') else k(hd)*.6+k(ch)*.4)-p0); add('threat',(pos(.966-(unit(U)*at_).sum(-1))/.02)**2*k(line_)*(1-k(ramp(t,b1-.05,b1+.05)) if m.get('leaves') else 1.)*m.get('threat',1.),1.)
            for s in 'RL':
                for a_,b_,r in(('sh','el',.075),('el','wr',.065),('wr','ha',.06)): add('arms',3.*(pos(r+m.get('free',0.)-(seg(k(q[a_+s]),k(q[b_+s]),7)[:,:,None]-his[:,None]).norm(dim=-1).flatten(1).amin(1))/.012)**2,1.)
                for a_,b_,r in(('sh','el',.065),('el','wr',.06),('wr','ha',.055)): add('arms',(pos(r-(seg(k(A_[a_+s]),k(A_[b_+s]),7)[:,:,None]-A[:,None]).norm(dim=-1).flatten(1).amin(1))/.012)**2,1.)
            for x,r in((k(q['head']),.15),(k(q['neck']),.10),((k(q['neck'])+k(q['pel']))/2,.20),(k(q['pel']),.20)): add('body',(pos(r-(his-x[:,None]).norm(dim=-1).amin(1))/.02)**2,1.)
        return a
    return f
def between(p,q,f):
    o={}
    for k in p:
        if isinstance(p[k],str): o[k]=p[k]; continue
        a,b=np_(p[k]),np_(q[k]); v=a+(b-a)*f
        if k[0]=='R': U,_,W=np.linalg.svd(v); v=U@W
        o[k]=v.tolist()
    return o
def sped(n,m,early):
    """a solved change of guard in the time of the play; early: the part of the time by which half of it is done"""
    x=json.load(open(WORK/'flow_rdl'/f"{m['lib']}.json")); M=x['men'][0]; N=round(m['T']*FPS)+1; t=np.arange(N)/(N-1); u=(t**(math.log(.5)/math.log(early)))*(len(M)-1); f=OUT/f'lib_{n}_{early}_{os.getpid()}.json'; json.dump(dict(plan={**x['plan'],'n':N,'T':(N-1)/FPS,'hit':m['hit'],'foot':list(m['foot']),'sweep':None},men=[[between(M[min(int(k),len(M)-2)],M[min(int(k),len(M)-2)+1],k-min(int(k),len(M)-2)) for k in u]]),open(f,'w')); return str(f)[:-5]
def struck(n,m,stop):
    """a solved blow as far as the touch, at its own speed; after it the way still to go is `stop` seconds long and runs out"""
    x=json.load(open(WORK/'strikes_rdl'/f"{m['lib']}.json")); h=m['hit']; t=np.arange(round(m['T']*FPS)+1)/FPS; u=np.where(t<h,t,h+stop*(1-np.exp(-(t-h).clip(0)/stop))); M=x['men'][0]; f=OUT/f'lib_{n}_{stop}_{os.getpid()}.json'; json.dump(dict(plan={**x['plan'],'n':len(t),'T':float(t[-1])},men=[[M[min(len(M)-1,round(k*x['fps']))] for k in u]]),open(f,'w')); return str(f)[:-5]
def begun_late(n,m,ease):
    """a solved blow without its slow beginning: he goes from the guard into the blow in `ease` seconds, where the first `skip` seconds are over, and then on at its own speed"""
    x=json.load(open(WORK/'strikes_rdl'/f"{m['lib']}.json")); q=x['plan']; d=q['hit']-m['hit']; t=np.arange(round(m['T']*FPS)+1)/FPS; M=x['men'][0]; at=lambda u:M[int(np.clip(round(u*x['fps']),0,len(M)-1))]; s=np.clip(t/ease,0,1); s=s*s*(3-2*s); f=OUT/f'lib_{n}_{ease}_{os.getpid()}.json'; json.dump(dict(plan={**q,'n':len(t),'T':float(t[-1]),'hit':m['hit'],'foot':[y-d for y in q['foot']],'sweep':[y-d for y in q['sweep']]},men=[[between(M[0],at(k+d),float(w)) for k,w in zip(t,s)]]),open(f,'w')); return str(f)[:-5]
def one(a):
    n,m,PA,PB,D,spin,out=a; t0=time.time(); m,base,t=bend_to(dict(m),PA,PB,m['lib'] if m.get('ready') else (begun_late if 'skip' in m else sped if D is not None else struck)(n,m,out)) if 'lib' in m else route(dict(m),PA,PB,spin,out)
    if D is not None: k=m['n']; i=np.clip(np.arange(k)+round(m['start']*FPS),0,len(D)-1); D=[D[j] for j in i]
    d0=None if ('lib' in m or m.get('swing')) and not spin else search(base,m['n'],(-50,-25,0,25,50),(-50,0,50))[0]; own=F.possible
    if D is not None: F.possible=away(D,m)
    try: m,M,E=move(m['a'],m['b'],PA,PB,m,base,t,d0,380)
    finally: F.possible=own
    f=test(dict(name=n,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]+held(M); import verify; v=verify.judge([M],FPS,[])[0]['slip']; f+=[f'SLIP a foot that carries him slides {v[0]:.0f} cm at {v[1]:.2f} s'] if v[0]>verify.MAX['slip'][0] else []; return len(f)*1000+sum(E.values()),(spin,out),m,M,{k:round(v,1) for k,v in E.items() if v>=1},f,time.time()-t0
def take(P,n,J):
    R=sorted((x.result() for x in J),key=lambda x:x[0]); c,way,m,M,E,f,s=R[0]; keep_move(n,m,f,M); json.dump([dict(way=x[1],cost=x[0],faults=x[5],men=[x[3]]) for x in R],open(OUT/f'all_{n}.json','w')); print(f'{n:12s} way {way} {len(f)} faults {E} {s:.0f} s; others {[(x[1],round(x[0])) for x in R[1:]]}'+''.join('\n     '+x for x in f),flush=True); [print('     other',x[1],x[5][:3]) for x in R[1:4] if x[5] and not f]; e=np.array([np_(p['Rs'])[:,0] for p in M]); z=np.array([np_(p['Rs'])[:,2] for p in M]); r=np.cross(e[:-1],e[1:]); print('     the sword rolls',round(float(np.degrees(np.arcsin(np.clip((r*z[1:]).sum(1),-1,1)).sum()))),'degrees'); return M
def begun(p,o,w,n):
    """where he stands before: the foot that stays is where it is at the end"""
    G=S[p[w.lower()]]; E=o[f'{n}.{w}']; go=lead(E); st='RL'[go=='R']; d=pull(E)['ball'+st]-pull(G)['ball'+st]; return moved(G,float(d[0]),float(d[1])),E,go
def b(P,want):
    o=json.load(open(OUT/'positions.json')); J={}
    for n in want:
        p=PLAYS[n]; w=p['B']; A,B,go=begun(p,o,'B',n); tb=w['touch']
        if 'lib' in w: J[n]=[P.submit(one,(n+'.B',dict(a=p['b'],b=n+'.B',kind='cut',T=w['T'],hit=tb,lib=w['lib'],clear=None),A,B,None,k,stop)) for k in(0,1) for stop in(.03,.06,.09)]; continue
        g=np.array(w['goal'],float); sh=np_(B['neck'])*[1,1,0]+[0,0,np_(B['shR'])[2]]; goal=ROUND@g+[p['room'],0,0]
        for dy in(0.,.04):
            for ahead in(.62,.70):
                c=np.array([.46,(-.03+dy)*w.get('side',1),-.20]); tip=c+sh-[.08,0,0]; z=nrm(goal-tip); m=dict(a=p['b'],b=n+'.B',kind='thrust',T=w['T'],go=go,foot=w['foot'],keys=[(tb-.02,c,z)],hit=tb,line=w['line'],clear=None)
                for spin in(0,): J.setdefault(n,[]).append(P.submit(one,(n+'.B',m,A,B,None,spin,0. if ahead<.65 else .05)))
    for n,L in J.items():
        M=take(P,n+'.B',L); i=round(PLAYS[n]['B']['touch']*FPS); q=across(M[i],PLAYS[n]['room']); print('   at the touch: his point in the room',np.round(q['tip'],2),'cross',np.round(q['cross'],2))
def a(P,want):
    o=json.load(open(OUT/'positions.json')); J={}
    for n in want:
        p=PLAYS[n]; w=p['A']; A,B,go=begun(p,o,'A',n); D=[across(q,p['room']) for q in json.load(open(OUT/f'{n}.B.json'))['men'][0]]; T=w['T']; s=w['start']; m=dict(a=p['a'],b=n+'.A',kind='change',T=T,go=go,foot=w['foot'],keys=[],hit=T-.06,start=s,side=w.get('side',1),short=w.get('short',1),free=w.get('free',0.),bind=(p['B']['touch']+p['B'].get('land',0.)-s,T),clear=None,place=w.get('place'),lead=w.get('lead',.6),threat=w.get('threat',1.))
        if w.get('blow'): J[n]=[P.submit(one,(n+'.A',dict(m,kind='cut',aims=m['bind'][0]+.06,lib=w['blow'],skip=w['skip'],hit=p['B']['touch']+p['B'].get('land',0.)-s),A,B,D,k,ease)) for ease in w.get('ease',(.15,.25,.35)) for k in(0,1)]; continue
        if w.get('like'): J.setdefault(n,[]).extend(P.submit(one,(n+'.A',dict(m,lib=w['like']),A,B,D,k,early)) for early in w.get('early',(.35,.42,.5)) for k in(0,1))
        for keys in([],[(T*w['mid'][0],w['mid'][1],turned(*w['mid'][2:]).numpy())] if w.get('mid') else None):
            if keys is None: continue
            for spin in w.get('spin',(1,)):
                for out in(0.,.06): J.setdefault(n,[]).append(P.submit(one,(n+'.A',dict(m,keys=keys),A,B,D,spin,out)))
    for n,L in J.items(): take(P,n+'.A',L)
LEAD=.5; HOLD=.9; STORE=HERE/'solved'/'plays.jsonl'
def save(want):
    """the poses at the end and the ways of both men, without a fault, one play a line"""
    old={x['name']:x for x in map(json.loads,open(STORE))} if STORE.exists() else {}; pos=json.load(open(OUT/'positions.json'))
    for n in want: J={w:json.load(open(OUT/f'{n}.{w}.json')) for w in 'AB'}; bad=[x for w in J for x in J[w]['faults_text']]; assert not bad,(n,bad); old[n]=dict(name=n,ends={w:pos[f'{n}.{w}'] for w in 'AB'},**J)
    STORE.write_text(''.join(json.dumps(ROUGH(old[n]),separators=(',',':'),default=float)+'\n' for n in [*(k for k in PLAYS if k in old),*(k for k in old if k not in PLAYS)])); print(len(old),'plays',round(STORE.stat().st_size/1e6,1),'MB')
def restore(want):
    """solved/plays.jsonl back into the working folder; run meet after it"""
    f=OUT/'positions.json'; pos=json.load(open(f)) if f.exists() else {}
    for x in map(json.loads,open(STORE)):
        if x['name'] in want: pos.update({f"{x['name']}.{w}":x['ends'][w] for w in 'AB'}); [json.dump(x[w],open(OUT/f"{x['name']}.{w}.json",'w')) for w in 'AB']; print('restored',x['name'])
    json.dump(pos,open(f,'w'))
def together(n):
    """both men on one clock, 30 poses a second; seconds of the first touch and of the hit"""
    p=PLAYS[n]; A,B=(json.load(open(OUT/f'{n}.{w}.json'))['men'][0] for w in 'AB'); B=[across(q,p['room']) for q in B]; s=p['A']['start']; T=LEAD+max(s+p['A']['T'],p['B']['T'])+HOLD; k=np.arange(round(T*FPS)+1); at=lambda M,u:[M[int(i)] for i in np.clip(k-round(u*FPS),0,len(M)-1)]; return at(A,LEAD+s),at(B,LEAD),LEAD+p['B']['touch']+p['B'].get('land',0.),LEAD+s+p['A']['T']-.06
def pressing(B,A,touch,deg,until=None,square=False):
    """the man who is set aside does not give way by himself: from the touch on his hands turn the sword against the blade that turns it away, and only the steel holds it off; square: straight against that blade, on the side where the two met"""
    o=[]; own=None
    for i,(p,q) in enumerate(zip(B,A)):
        w=float(ramp(torch.tensor(i/FPS),touch-.10,touch+.02)); w*=1. if until is None else 1-float(ramp(torch.tensor(i/FPS),until-.06,until+.06)); a,b=np_(p['cross']),np_(p['Rs'])[:,2]; c,z=np_(q['cross']),np_(q['Rs'])[:,2]; k=np.cross(b,z); k=k/np.linalg.norm(k); d=np.dot(np.cross(z,b),a-c); k=-k*np.sign(np.dot(np.cross(k,b),np.cross(z,b))*d);
        if square:
            N=np.cross(z,b); d=float(N@(a-c)); own=np.sign(d) if own is None and i/FPS>=touch-.10 else own; k=-(own or 0)*np.cross(b,N)
        r=Ro.from_rotvec(k*np.radians(deg)*w).as_matrix(); g=lambda v:(a+r@(np_(v)-a)).tolist(); x=dict(p,Rs=(r@np_(p['Rs'])).tolist(),tip=g(p['tip']),pommel=g(p['pommel']))
        for s in 'RL': x['wr'+s],x['ha'+s]=g(p['wr'+s]),g(p['ha'+s]); x['Rh'+s]=(r@np_(p['Rh'+s])).tolist()
        o.append(x)
    return o
leaves=None
def meet(P,want):
    import contextlib,physics as H,film_other as O; from human import test as judge_
    for n in want:
        A,B,touch,hit=together(n); at=(WORK if OUT==WORK/'plays' else OUT)/n; at.mkdir(exist_ok=True); J=dict(name=n,trim=[0,len(A)-1],fps=FPS,men=[A,B]); json.dump(J,open(at/'motion.json','w'))
        B=pressing(B,A,touch,PLAYS[n]['B'].get('press',3.),leaves(n) if leaves else None,PLAYS[n]['B'].get('square')); rec,tch,src=H.simulate([A,B],firm=(0,hit)); t=np.arange(len(rec[0]))/H.OUT; out=[]
        for i in(0,1):
            q=src[i](t); c0,t0_=q['cross'].copy(),q['tip'].copy(); q=H.sword(q,rec[i][:,:3],Ro.from_quat(rec[i][:,[4,5,6,3]]).as_matrix()); d=np.linalg.norm(q['cross']-c0,axis=1)*100; e=np.linalg.norm(q['tip']-t0_,axis=1)*100; print(f"{n} {'AB'[i]}: hilt moved at most {d.max():.1f} cm at {t[d.argmax()]:.2f} s, point {e.max():.1f} at {t[e.argmax()]:.2f}"); r=H.rows(q,[A,B][i]); [x.update(bend=np.round(b_,5).tolist()) for x,b_ in zip(r,rec[i][:,7:])]; out.append(r)
        ev=H.impacts(tch,least=.05); [print(f"   {e['kind']} at {e['t']:.2f} s: {e['parts'][0]} on {e['parts'][1]}, {e['impulse']:.2f} N s, at {np.round(e['at'],2)}") for e in ev]; [print('   SNAP',x) for x in H.snaps(out,0)]
        json.dump(dict(J,men=out,fps=H.OUT,impacts=ev,joints=H.JOINTS),open(at/'physics.json','w')); slow=[m[::H.OUT//FPS] for m in out]; json.dump(dict(J,men=slow),open(at/'limbs.json','w')); f=judge_(dict(J,men=slow))[0]+O.throat(slow,FPS); print(n,f'touch planned {touch:.2f}, hit {hit:.2f};',len(f),'faults'); [print('   ',x) for x in f[:20]]
[(PLAYS[n][k[0]] if k[1:2]=='.' else PLAYS[n]).update({k.split('.')[-1]:eval(v)}) for n,k,v in(x.split(':') for x in os.environ.get('TRY','').split())]
OUT=duel.OUT=Path(os.environ.get('PLAYS_OUT',OUT))
if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True); how,*want=sys.argv[1:]; want=want or list(PLAYS)
    if how in('save','restore'): (save if how=='save' else restore)(want); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get('POOL',9)),mp_context=mp.get_context('spawn')) as P: dict(ends=ends,b=b,a=a,meet=meet)[how](P,want)
