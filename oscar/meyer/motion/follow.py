"""follow.py ends | b | a | meet | save | restore [PLAY ...] : what follows the Zornhau out of its bind (`zorn` in plays.py), after Ringeck, Danzig and Lew. Same steps and same working folder as plays.py; the bind has to be solved first.
Text: ../../liechtenauer/research/rdl/PLAYS.md 3.1 to 3.3. Said: he is soft and gets the point in the face (zornhau); he presses the sword aside and A wrenches it up and off, and cuts on the other side to the head (abnehmen); he is strong and A winds with the hilt before the head, short edge on his blade, and thrusts from above (winden); the left version winds to the right with the long edge, as all three write for that side in the eight windings (3.6). Times, distances and feet are ours."""
from plays import *
import plays as Y
FOLLOW=dict(
 zornhau=dict(after='zorn',B=dict(cross=(1.08,-.02,1.09),way=(-.80,.33,.50),edge=(-.45,-.80,-.40),T=.45),
  A=dict(up='LangortRDL_other',cross=(.60,.09,1.26),at=(-.03,.0,-.03),edge=(.30,.60,-.74),short=-1,lead=.5,T=.45,bind=(-1.,9.),free=.0),press=3.),
 abnehmen=dict(after='zorn',other=dict(A=dict(keys=[(.42,[.20,-.02,.30],(-.35,.08,.93),(.93,-.05,.35))])),B=dict(cross=(1.09,-.10,1.14),way=(-.86,-.12,.50),edge=(-.45,-.80,-.40),T=.62),
  A=dict(up='LangortRDL_other',cross=(.62,.17,1.36),at=(.02,.03,.02),far=.92,edge=(.20,-.30,-.93),short=-1,lead=.3,T=.95,bind=(-1.,.16),leaves=1,hit=.86,keys=[(.42,[.32,-.03,.33],(-.30,-.08,.95),(.94,.05,.30))]),press=3.),
 winden=dict(after='zorn',other=dict(A=dict(cross=(.46,-.20,1.52),at=(.0,-.06,.03),edge=(.13,-.93,.33),short=-1,back=.06,keys=[]),B=dict(way=(-.80,-.42,.50))),B=dict(cross=(1.08,-.01,1.21),way=(-.80,.27,.55),edge=(-.45,-.80,-.40),T=.50),
  A=dict(up='OchsRDL_other',cross=(.46,.10,1.51),at=(.0,.0,.02),edge=(-.10,-.88,.46),short=1,lead=.4,T=1.0,bind=(-1.,9.),turns=.50,aims=0.,threat=1.,wait=(.62,.24),arms='LangortRDL_other-OchsRDL_other',back=.13,early=(.30,.36,.42,.5),keys=[(.60,[.37,.09,.19],(.98,-.16,.02),(-.10,-.85,.50))]),press=4.),
 mutieren=dict(after='zorn',other=dict(A=dict(up='LangortRDL',aim=1,cross=(.60,.0,1.40),at=(-.10,-.10,.30),edge=(-.4,-.4,-.8),short=-1,arms=None,turns=None,bow=None,keys=[(.70,[.42,-.02,.22],(.92,-.20,-.10),(.05,-.30,-.95))]),B=dict(cross=(1.10,.04,1.09),way=(-.84,-.32,.56))),B=dict(cross=(1.10,-.04,1.05),way=(-.86,.32,.46),edge=(-.45,-.80,-.40),T=.55),
  A=dict(up='OchsRDL_other',part='pel',low=1,over=1,cross=(.62,.07,1.35),at=(-.10,.08,.16),far=.93,edge=(.35,-.55,.75),short=1,lead=.3,T=1.25,bind=(-1.,9.),free=.03,turns=.5,aims=.8,arms='LangortRDL_other-OchsRDL_other',back=.10,bow=(24,24,.10,.80),early=(.3,.4)),press=1.,square=1),
 duplieren=dict(after='zorn',other=dict(A=dict(up='OchsRDL_other',at=(.0,.060,.04),under=None,swing=None,edge=(.0,.95,-.20),lead=-1.)),B=dict(cross=(1.08,-.06,1.18),way=(-.68,-.39,.65),edge=(-.45,-.80,-.40),T=.62),
  A=dict(up='OchsRDL',under=(.07,.0),aim=1,swing=-1,cross=(.70,-.28,1.47),at=(.0,-.020,.110),far=.88,edge=(.0,.90,-.45),short=-1,lead=.3,T=1.0,bind=(-1.,9.),free=.0),press=5.,square=1))
def other(p):
    """the same from the other side, as in plays.py"""
    f=lambda v:(v[0],-v[1],v[2]); sw=lambda g:g[:-6] if g.endswith('_other') else g+'_other'; o={**p,'after':sw(p['after'])}
    for w in 'AB': m=p[w]; o[w]={**m,**{k:f(m[k]) for k in('cross','way','at','edge') if k in m},**({'up':sw(m['up'])} if 'up' in m else {}),**({'arms':'-'.join(map(sw,m['arms'].split('-')))} if m.get('arms') else {}),**({'keys':[(t,*map(f,v)) for t,*v in m['keys']]} if m.get('keys') else {}),**({'bow':(-m['bow'][0],*m['bow'][1:])} if m.get('bow') else {}),'side':-1}
    t=p.get('other',{}); [o[w].update(t.get(w,{})) for w in 'AB']; return o
FOLLOW.update({n+'_other':other(p) for n,p in list(FOLLOW.items())})
def ends(P,want):
    f=Y.OUT/'positions.json'; o=json.load(open(f))
    for n in want:
        p=FOLLOW[n]; X=PLAYS[p['after']]['room']; A0,B0=o[p['after']+'.A'],o[p['after']+'.B']; b=p.get('B'); a=p['A']; o[n+'.B']=B0
        if b: o[n+'.B']=settle(P,n+'.B',blend(B0,B0,sword(ROUND@(np.array(b['cross'],float)-[X,0,0]),0,ROUND@nrm(np.array(b['way'],float)),ROUND@np.array(b['edge'],float))),B0,look=ROUND@(np_(A0['head'])-[X,0,0]),firm=.01,turn=5,hips=.08,feet=.004,free=.15)
        h=np_(across(o[n+'.B'],X)['head']); at=np_(across(o[n+'.B'],X)[a.get('part','head')])+a['at']; far_=a.get('far',BLADE); up=S.get(a['up']) or o[a['up']]; z=nrm(at-np.array(a['cross'],float)); o[n+'.A']=settle(P,n+'.A',blend(up,A0,sword(at-z*far_,0,z,a['edge'])),up,look=h,firm=.006,turn=6,hips=.14,feet=.004,free=.28,**({'aim':(far_,at)} if a.get('aim') else {}),under=a.get('under')); json.dump(o,open(f,'w'))
        q,r=o[n+'.A'],across(o[n+'.B'],X); d=far(q,r); i=np.unravel_index(d.argmin(),d.shape); print(n,'cross',np.round(q['cross'],2),'way',np.round(np_(q['Rs'])[:,2],2),'| blades',round(float(d.min())*100,1),'cm apart, at',round(i[0]/199*BLADE,2),'of his and',round(i[1]/199*BLADE,2),'of the other; point to his face',round(float(np.linalg.norm(np_(q['tip'])-h))*100,1),'; his point to the head of A',round(float(np.linalg.norm(np_(r['tip'])-np_(q['head'])))*100))
def b(P,want):
    o=json.load(open(Y.OUT/'positions.json')); J={}
    for n in want:
        p=FOLLOW[n]; w=p.get('B')
        if w: J[n]=[P.submit(one,(n+'.B',dict(a=p['after']+'.B',b=n+'.B',kind='change',T=w['T'],go=lead(o[n+'.B']),foot=None,keys=[],hit=w['T'],clear=None),o[p['after']+'.B'],o[n+'.B'],None,k,u)) for k in(0,1) for u in(0.,.04)]
    for n,L in J.items(): take(P,n+'.B',L)
def his(p,n,N):
    X=PLAYS[p['after']]['room']; M=json.load(open(Y.OUT/f'{n}.B.json'))['men'][0] if p.get('B') else [json.load(open(Y.OUT/'positions.json'))[n+'.B']]; return [across(M[min(i,len(M)-1)],X) for i in range(N)]
def standing(n,lib,P0,T,early,back=0.,bow=None):
    """the arms and the sword of a solved change of guard on feet that stay where they are; bow=(degrees to the left, degrees up, from, to): between those seconds the point goes round that way"""
    x=json.load(open(WORK/'flow_rdl'/f'{lib}.json')); M=x['men'][0]; N=round(T*FPS)+1; t=np.arange(N)/(N-1); u=(t**(math.log(.5)/math.log(early)))*(len(M)-1); L=[]; turn=lambda j:Ro.from_euler('zy',[bow[0]*(h:=math.sin(math.pi*float(np.clip((j/FPS-bow[2])/(bow[3]-bow[2]),0,1)))**2),-bow[1]*h],degrees=True).as_matrix() if bow else np.eye(3)
    for j,k in enumerate(u): i=min(int(k),len(M)-2); q=between(M[i],M[i+1],k-i); L.append(blend(q,P0,(np_(q['cross'])-np_(q['pel'])+np_(P0['pel'])-[back*math.sin(math.pi*min(1,(k-u[0])/(u[-1]-u[0]))),0,0],turn(j)@np_(q['Rs']))))
    b={k:torch.cat([y[k] for y in L]) for k in L[0]}; f=Y.OUT/f'arms_{n}_{early}_{os.getpid()}.json'; json.dump(dict(plan=dict(x['plan'],n=N,T=(N-1)/FPS,hit=T*.9,foot=[0,0],sweep=None,step='none',go=lead(P0),stay='RL'[lead(P0)=='R']),men=[[between(P0,q,float(w)) for q,w in zip(poses(push(b,{y:torch.zeros(N,z) for y,z in VEC.items()}),P0),ramp(torch.tensor(t).float(),0,.35))]]),open(f,'w')); return str(f)[:-5]
def a(P,want):
    o=json.load(open(Y.OUT/'positions.json')); J={}
    for n in want:
        p=FOLLOW[n]; w=p['A']; N=round(w['T']*FPS)+1; m=dict(a=p['after']+'.A',b=n+'.A',kind='change',T=w['T'],go=lead(o[n+'.A']),foot=None,keys=[(t,c,turned(z,e).numpy()) for t,c,z,e in w.get('keys',[])],hit=w.get('hit',w['T']-.04),start=0.,side=w.get('side',1),over=w.get('over'),low=w.get('low'),short=w['short'],lead=w['lead'],free=w.get('free',0.),bind=w['bind'],leaves=w.get('leaves'),clear=None,threat=w.get('threat',.4),aims=w.get('aims',w['T']*.4),turns=w.get('turns'),wait=w.get('wait'),swing=w.get('swing'))
        if w.get('arms'): J[n]=[P.submit(one,(n+'.A',dict(m,lib=standing(n,w['arms'],o[p['after']+'.A'],w['T'],e,w.get('back',0.),w.get('bow')),ready=1),o[p['after']+'.A'],o[n+'.A'],his(p,n,N),k,0.)) for e in w.get('early',(.4,.5,.6)) for k in(0,1)]
        J.setdefault(n,[]).extend(P.submit(one,(n+'.A',m,o[p['after']+'.A'],o[n+'.A'],his(p,n,N),k,u)) for k in(0,1) for u in(0.,.05,.10))
    for n,L in J.items(): take(P,n+'.A',L)
def together(n):
    p=FOLLOW[n]; q=PLAYS[p['after']]; X=q['room']; g=lambda f:json.load(open(Y.OUT/f'{f}.json'))['men'][0]; A1,B1=g(p['after']+'.A'),[across(x,X) for x in g(p['after']+'.B')]; A2=g(n+'.A'); s=q['A']['start']; go=LEAD+max(s+(len(A1)-1)/FPS,(len(B1)-1)/FPS)+p.get('feel',.0); B2=his(p,n,len(A2)); T=go+(len(A2)-1)/FPS+HOLD; k=np.arange(round(T*FPS)+1); at=lambda M,u:[M[int(i)] for i in np.clip(k-round(u*FPS),0,len(M)-1)]; j=round(go*FPS)
    return at(A1,LEAD+s)[:j]+at(A2,go)[j:],at(B1,LEAD)[:j]+at(B2,go)[j:],LEAD+q['B']['touch']+q['B'].get('land',0.),go+p['A'].get('hit',p['A']['T']-.04)
def leaves(n):
    """the second at which his blade comes free, None if it stays on the other one"""
    p=FOLLOW[n]; q=PLAYS[p['after']]; g=lambda w:len(json.load(open(Y.OUT/f"{p['after']}.{w}.json"))['men'][0])-1; return LEAD+max(q['A']['start']+g('A')/FPS,g('B')/FPS)+p.get('feel',.0)+p['A']['bind'][1] if p['A'].get('leaves') else None
Y.PLAYS.update({n:dict(room=PLAYS[p['after']]['room'],B=dict(press=p['press'],square=p.get('square'))) for n,p in FOLLOW.items()})
if __name__=='__main__':
    [FOLLOW[n][k[0]].update({k[2:]:eval(v)}) for n,k,v in(x.split(':') for x in os.environ.get('TRYF','').split())]
    how,*want=sys.argv[1:]; want=want or list(FOLLOW); Y.together,Y.leaves=together,leaves
    if how in('save','restore'): getattr(Y,how)(want); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get('POOL',9)),mp_context=mp.get_context('spawn')) as P: dict(ends=ends,b=b,a=a,meet=Y.meet)[how](P,want)
