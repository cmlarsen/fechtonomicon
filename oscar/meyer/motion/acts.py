"""acts.py cuts | steps | NAME ... [tries] | list | save | restore : strokes and footwork of one man that flow.py does not know, solved with its tools.
cuts: Mittelhau, Unterhau, Zwerchhau, Schielhau, Krumphau, each from guard to guard, begun from the filmed strike (work/NAME/limbs.json) or from keys that the sword passes. steps: the ways to move the feet while a guard is held. Results: work/acts/NAME.json, 30 poses a second; save and restore keep them in solved/acts.jsonl."""
import sys
from flow import *
import flow as F
OUT=WORK/'acts'; STORE=HERE/'solved'/'acts.jsonl'; FILM=Path(os.environ.get('OSCAR_FILMS',os.path.expanduser('~/Library/Caches/oscar-motion/work'))); DIRS=('en','ft','kp'); MIRROR=np.diag([1.,-1,1])
rotvec=lambda R:T_(Ro.from_matrix(R.numpy().astype(float)).as_rotvec()).float(); other=lambda n:n[:-6] if n.endswith('_other') else n+'_other'; flat=lambda x,y:torch.tensor([x,y],dtype=D).float()
num=lambda p:{k:T_(v).float() for k,v in pull(p).items()}
STILL=lambda n:{x:torch.zeros(n,y) for x,y in VEC.items()}
ANGLES=lambda k:k=='yaw' or k[:2]=='fy' or k[:3] in('kth','eth')
def turned_man(p,R,o=0.):
    q={}
    for k in TENSORS: v=np_(p[k]); q[k]=(v if k=='lf' else R@v if v.shape==(3,3) or k[:2] in DIRS else R@(v-o)).tolist()
    q['Rsp']=[(R@np_(v)).tolist() for v in p['Rsp']]; q['Jsp']=[(R@(np_(v)-o)).tolist() for v in p['Jsp']]; q.update({k:p[k] for k in p if k not in q}); return q
def shot(film,i0,i1):
    """the attacker of a film, turned so that the other man stands at +X, as numbers"""
    x=json.load(open(FILM/film/'limbs.json'))['men']; A,B=x; y=np_(B[i0]['pel'])-np_(A[i0]['pel']); y=math.atan2(y[1],y[0]); R=np.array([[math.cos(y),math.sin(y),0],[-math.sin(y),math.cos(y),0],[0,0,1.]]); Q=[pull(turned_man(p,R)) for p in A[i0:i1+1]]; return {k:np.stack([np_(q[k]) for q in Q]) for k in Q[0]}
def mirrored(X,edge):
    """a stroke seen in the mirror, but held by a right-handed man: body and sword change sides, the grip does not. edge -1: the other edge leads"""
    M=MIRROR; m=lambda R:M@R@M; o={}
    for k,v in X.items():
        if k in('Rp','S0','S1','S2','Rhead'): o[k]=m(v)
        elif k in('pel','cross'): o[k]=v@M
        elif k=='yaw': o[k]=-v
        elif k=='lf': o[k]=v[:,::-1].copy()
        elif k[:-1] in('ball','air','fy','kth'): o[k]=v
    for a in('ball','air','fy','kth'): o[a+'R'],o[a+'L']=o[a+'L'],o[a+'R']
    for s in 'RL': o['ball'+s]=o['ball'+s]*[1,-1]; o['fy'+s]=-o['fy'+s]; o['kth'+s]=-o['kth'+s]
    x,z=edge*X['Rs'][:,:,0]@M,X['Rs'][:,:,2]@M; o['Rs']=np.stack([x,np.cross(z,x),z],-1); return o
def pace_(X,slow):
    n0=len(X['pel']); n=round((n0-1)*slow)+1; u=np.linspace(0,n0-1,n); i=np.minimum(u.astype(int),n0-2); f=u-i; o={}
    for k,v in X.items():
        if v.shape[1:]==(3,3): r=Ro.from_matrix(v[i]); o[k]=T_((r*Ro.from_rotvec((r.inv()*Ro.from_matrix(v[i+1])).as_rotvec()*f[:,None])).as_matrix()).float()
        else: v=np.unwrap(v,axis=0) if ANGLES(k) else v; g=f.reshape((-1,)+(1,)*(v.ndim-1)); o[k]=T_(v[i]*(1-g)+v[i+1]*g).float()
    return o,n
def feet(o,t,PA,PB,shift,stay,go,foot,follow):
    """the passing foot steps, the other one stands until he has landed and then follows by as much as the guard has moved"""
    T=float(t[-1]); ends={x:(PA['ball'+x].float(),(PB['ball'+x]+shift).float()) for x in 'RL'}; slide=float((ends[stay][1]-ends[stay][0]).norm()); w2=(foot[1]+.02,min(T-.04,foot[1]+.02+max(.34,.2+.4*slide)))
    for x,w,up in((go,foot,.055),(stay,w2,min(.045,.25*slide) if slide>.02 else 0.)):
        a,b=ends[x]; u=ramp(t,*w); o['ball'+x]=a+(b-a)*u[:,None]; arc=ramp(t,w[0]-.05,w[0]+.13)*(1-ramp(t,w[1]-.13,w[1]+.05)); o['air'+x]=PA['air'+x].float()+(PB['air'+x]-PA['air'+x]).float()*u+arc*up; round_=wrap(float(PB['yaw']-PA['yaw'])); d=wrap(float(PB['fy'+x]-PA['fy'+x])-round_)+round_; o['fy'+x]=PA['fy'+x].float()+d*(u if x==go else ramp(t,foot[0],max(foot[1],w2[1] if slide>.02 else 0)))
        j='RL'.index(x); o.setdefault('_lf',{})[x]=PA['lf'][j].float()+(PB['lf'][j]-PA['lf'][j]).float()*u+torch.sin(math.pi*u)*(1-u)*rad(34)*min(1,float((b-a).norm())/.6)
    q=o.pop('_lf'); o['lf']=torch.stack([q['R'],q['L']],-1)
def carry_him(o,n):
    q=push(o,STILL(n)); g,left=carried(q,[o['airR'],o['airL']]); g=torch.cat([g,0*g[:,:1]],-1); o['pel']=o['pel']+g; o['cross']=o['cross']+g; return float(left.max())
def about(m,PA,PB,go,off):
    stay='RL'[go=='R']; shift=(PA['ball'+stay]-PB['ball'+stay]).float()+flat(*off); m.update(stay=stay,go=go,shift=shift.tolist()+[0.],step='pass' if m['lead'][0]!=m['lead'][1] else 'gather'); return stay,shift
def from_film(name,a,b,film,hit,edge=1,slow=1.,before=36,after=18,off=(0.,0.),mirror=0,hold=0,grip=False,**_):
    """the filmed strike, bent so that it begins and ends in a guard"""
    S=stations(); PA,PB=num(S[a]),num(S[b]); s=json.load(open(HERE/'specs'/f'{film}.json')); hit=hit-s['trim'][0]; last=s['trim'][1]-s['trim'][0]; i0,i1=max(0,hit-before),min(last,hit+after); X=shot(film,i0,i1); X={k:np.concatenate([v,np.repeat(v[-1:],hold,0)]) for k,v in X.items()}; X=mirrored(X,mirror) if mirror else X; X={k:v for k,v in X.items() if k!='Rhead' and k[:3]!='kth' and not(grip and k[:3]=='off')}; X,n=pace_(X,slow); t=torch.arange(n)/FPS; T=(n-1)/FPS; h=(hit-i0)*slow/FPS; la,lb=lead(S[a]),lead(S[b]); go='RL'[la=='R'] if la!=lb else la; m=dict(kind='cut' if edge>0 else 'rise',**{'from':a,'to':b},through=None,lead=[la,lb],hit=h,sweep=[max(.05,h-.35),h+.05],T=T,n=n,turn=0,slow=slow,film=film); stay,shift=about(m,PA,PB,go,off); s3=torch.cat([shift,torch.zeros(1)]); start=1-ramp(t,0.,.75*h); end=ramp(t,h,T-.05); o={}
    d=torch.cat([PA['ball'+stay].float()-X['ball'+stay][0],torch.zeros(1)]); X['pel'],X['cross']=X['pel']+d,X['cross']+d
    for k in PA:
        x,z=T_(PA[k]).float(),T_(PB[k]).float()
        if k[:4]=='ball' or k[:3]=='air' or k[:2]=='fy' or k=='lf': continue
        if k not in X: w=ramp(t,.1,T-.1); o[k]=slerp(x,z,w).float() if x.shape==(3,3) else x+(wrap(float(z-x)) if ANGLES(k) else z-x)*(w[:,None] if x.dim() else w); continue
        v=X[k]; z=z+s3 if k in('pel','cross') else z
        if v.shape[1:]==(3,3): o[k]=v@rv(rotvec(v[0].T@x)*start[:,None])@rv(rotvec(v[-1].T@z)*end[:,None])
        elif ANGLES(k): o[k]=v+wrap(float(x-v[0]))*start+wrap(float(z-v[-1]))*end
        else: q=lambda w:w[:,None] if v.dim()>1 else w; o[k]=v+(x-v[0])*q(start)+(z-v[-1])*q(end)
    w=(X['ball'+go]-X['ball'+go][0]).norm(dim=-1); w=w/w.max().clamp_min(1e-6); on=((w>.04)&(torch.cummax(w,0)[0]<.97)).nonzero()[:,0]; f0,f1=(float(on[0])/FPS,float(on[-1])/FPS) if len(on) else (h-.6,h); far=float((PB['ball'+go]+shift-PA['ball'+go]).norm()); air=max(f1-f0,.2+.3*far); c=(f0+f1)/2; f0=max(.12,c-air/2); m['foot']=[f0,f0+air]; feet(o,t,PA,PB,shift,stay,go,m['foot'],0); return S[a],S[b],m,{k:v.float() for k,v in o.items()},t
def from_keys(name,a,b,keys,T,foot,hit,edge=1,off=(0.,0.),spin=0,out=0.,slow=1.,sweep=None,kind=None,**_):
    """a stroke given by the places its sword passes: (time, crossguard as seen from the shoulders, direction or whole turn)"""
    S=stations(); A,B=S[a],S[b]; PA,PB=num(A),num(B); T,hit,foot=T*slow,hit*slow,[x*slow for x in foot]; n=round(T*FPS)+1; T=(n-1)/FPS; t=torch.arange(n)/FPS; tn=t.numpy().astype(float); la,lb=lead(A),lead(B); go='RL'[la=='R'] if la!=lb else la; m=dict(kind=kind or ('cut' if edge>0 else 'rise'),**{'from':a,'to':b},through=None,lead=[la,lb],hit=hit,sweep=[x*slow for x in sweep] if sweep else [hit-.3,hit+.05],T=T,n=n,slow=slow,foot=foot); m.update(line=hit-.3) if kind=='thrust' else None; stay,shift=about(m,PA,PB,go,off); s3=torch.cat([shift,torch.zeros(1)]); s=ramp(t,0.,T-.05); early=ramp(t,0.,max(.2,hit)); lin=lambda x,y,w:x+(y-x)*(w[:,None] if x.dim() else w); o={}
    o['yaw']=PA['yaw']+(PB['yaw']-PA['yaw'])*early
    for x in('Rp','S0','S1','S2','RclR','RclL','GR','GL'): o[x]=slerp(PA[x],PB[x],early if x[0] in 'SR' and x[:3]!='Rcl' else s)
    o['Rhead']=slerp(PA['Rhead'],PB['Rhead'],s); o['pel']=lin(PA['pel'],PB['pel']+s3,ramp(t,.1,min(T-.05,foot[1]+.25)))
    if la!=lb: x=((t-max(0,foot[0]-.30))/(min(T,foot[1]+.25)-max(0,foot[0]-.30))).clamp(0,1); o['pel']=o['pel']+Z*(.5*(1-torch.cos(2*math.pi*x))*max(0,.72-float(PA['pel'][2]+PB['pel'][2])/2)*.85)[:,None]
    R=rz(o['yaw']+math.pi/2)@o['Rp']; mid=o['pel']; prev=0
    for j,z in enumerate(J): mid=mid+R[...,2]*(z-prev); prev=z; R=R@o[f'S{j}']
    mid=(mid+R[...,2]*(SHO[2]-J[2])).numpy().astype(float); ks=sorted([(0.,PA['cross'].numpy()-mid[0],PA['Rs'].numpy()),*[(x*slow,None if c is None else np_(c),np_(r)) for x,c,r in keys],(T,(PB['cross']+s3).numpy()-mid[-1],PB['Rs'].numpy())],key=lambda x:x[0]); tt=soft(tn,T,min(.26,T/3)); Rs_,turn=blade(ks,tt,spin); o['Rs']=Rs_; m['turn']=turn; ks=[x for x in ks if x[1] is not None]; rel=np.array([x[1] for x in ks]); ln=np.linalg.norm(rel,axis=1); tk=np.array([x[0] for x in ks]); u=nrm(PchipInterpolator(tk,rel/ln[:,None])(tt)); l=PchipInterpolator(tk,ln)(tt); x=np.clip(tn/T,0,1); o['cross']=T_(mid+u*(l+out*(16*(x*(1-x))**2))[:,None])
    for x in 'RL':
        for y in('off','ha'): o[y+x]=lin(PA[y+x],PB[y+x],s)
        o['kth'+x]=PA['kth'+x]+wrap(float(PB['kth'+x]-PA['kth'+x]))*s; o['eth'+x]=0*t
    feet(o,t,PA,PB,shift,stay,go,foot,0); o={k:v.float() for k,v in o.items()}; q=push(o,STILL(n))
    for x in 'RL':
        loc=lambda v:(v[...,None,:]@q['Rch'])[...,0,:]; u=loc(unit(q['wr'+x]-q['sh'+x])).double()
        def ends(P): C,S_=T_(P['Rch']),T_(P['sh'+x]); v=unit(T_(P['wr'+x])-S_); h=unit(T_(P['el'+x])-S_); h=h-v*(h*v).sum(); return unit((unit(h) if h.norm()>.02 else T_(P['en'+x]))@C).double()
        N=[ends(A)]
        for i in range(1,n): k=torch.linalg.cross(u[i-1],u[i]); c=(u[i-1]*u[i]).sum(); v=N[-1]; v=v+torch.linalg.cross(k,v)+torch.linalg.cross(k,torch.linalg.cross(k,v))/(1+c); v=v-u[i]*(v*u[i]).sum(); N.append(v/v.norm())
        z=ends(B); d=math.atan2(float((z*torch.linalg.cross(u[-1],N[-1])).sum()),float((z*N[-1]).sum())); o['ref'+x]=torch.stack(N).float(); o['eth'+x]=(d*s).float()
    return A,B,m,o,t
def from_route(name,route,over,hit_of,edge=1,**_):
    """clean moves of flow.py, or strokes of this file, that run into each other, taken as the start of one stroke"""
    import subprocess,tempfile; from flow_page import moves,pack
    S=stations(); two=[json.load(open((FLOW if '-' in x else OUT)/f'{x}.json')) for x in route]; mv={x:{'from':y['plan']['from'],'to':y['plan']['to'],'length':y['plan']['T'],'shift':y['plan']['shift'],'data':pack(y['men'][0])} for x,y in zip(route,two)}
    with tempfile.NamedTemporaryFile('w',suffix='.json') as f:
        json.dump(dict(fps=FPS,guards={k:dict(data=pack([p,p])) for k,p in S.items()},moves=mv,tight={}),f); f.flush(); r=subprocess.run(['node',str(HERE/'guards'/'run.js'),f.name,str(FPS)],input=json.dumps([dict(ids=route,tight={f'{x}>{y}':o for x,y,o in zip(route,route[1:],over)})]),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-500:])
    j=json.loads(r.stdout); L=[mv[x]['length'] for x in route]; n=round((sum(L)-sum(over))*FPS)+1; i=round(j['start']*FPS); M=j['men'][0][i:i+n]; t=torch.arange(n)/FPS; a,b=mv[route[0]]['from'],mv[route[-1]]['to']; A,B=S[a],S[b]; shift=sum(np_(y['plan']['shift'])[:2] for y in two); P=[pull(p) for p in M]; P[0]=pull(A); e=pull(B)
    for z in('pel','cross'): e[z]=e[z]+T_([*shift,0])
    for s in 'RL': e['ball'+s]=e['ball'+s]+T_(shift)
    P[-1]=e; o={z:torch.stack([T_(p[z]) for p in P]).float() for z in P[0]}; late=sum(L[:hit_of])-sum(over[:hit_of]); q=two[hit_of]['plan']; h=q['hit']+late; m=dict(kind='cut' if edge>0 else 'rise',**{'from':a,'to':b},through=None,lead=[lead(A),lead(B)],hit=h,sweep=[h-.35,h+.05],T=(n-1)/FPS,n=n,foot=[x+late for x in q['foot']],stay=q['stay'],go=q['go'],step=q['step'],shift=[*shift.tolist(),0.],turn=0,route=route); return A,B,m,o,t
def from_two(name,first,second,fade,edge=1,**_):
    """a stroke that begins like one solved stroke and ends like another: the second gives legs, times and hit, the arms fade from the first to the second"""
    S=stations(); X,Y=[json.load(open(f if '/' in f else OUT/f'{f}.json')) for f in(first,second)]; m=dict(Y['plan']); m['shift']=list(m['shift']); L=lambda x:{k:np.stack([np_(q[k]) for q in Q]) for Q in [[pull(p) for p in x['men'][0]]] for k in Q[0]}; x,y=L(X),L(Y); x,_n=pace_(x,m['hit']/X['plan']['hit']); y,n=pace_(y,1.); i=torch.arange(n).clamp(max=_n-1); x={k:v[i] for k,v in x.items()}; t=torch.arange(n)/FPS; w=ramp(t,*fade); x['cross']=x['cross']-x['pel']+y['pel']; o={}
    for k,v in y.items():
        if k in('pel','lf') or k[:4]=='ball' or k[:3]=='air' or k[:2]=='fy' or k[:3]=='kth': o[k]=v; continue
        if v.shape[1:]==(3,3): o[k]=x[k]@rv(torch.stack([rotvec(a.T@b) for a,b in zip(x[k],v)])*w[:,None]); continue
        d=v-x[k]; d=(d+math.pi)%(2*math.pi)-math.pi if ANGLES(k) else d; o[k]=x[k]+d*(w[:,None] if v.dim()>1 else w)
    return S[m['from']],S[m['to']],m,{k:v.float() for k,v in o.items()},t
def settle(P,near):
    """a stance that is no guard: the guard's body above other feet, moved as little as makes it possible"""
    b={k:T_(v).float()[None] for k,v in P.items()}; q0=push(b,{k:torch.zeros(1,m) for k,m in VEC.items()})
    def cost(q,d,add):
        a=possible(q,add); add('sword',(d['sw']/.03)**2); add('sword',(d['sr']/rad(4))**2)
        for k,w in(('pel',.10),('foot',.02),('fy',rad(14)),('lf',rad(12)),('air',.003),('roll',rad(12)),('tiltR',rad(6)),('tiltL',rad(12)),('clR',rad(6)),('clL',rad(6)),('pt',rad(12)),('s0',rad(8)),('s1',rad(8)),('s2',rad(8)),('hd',rad(8)),('kth',rad(20)),('eth',rad(25))): add('like',(d[k]/w)**2,.5)
        add('balance',(pos(sway(q)-.03)/.02)**2)
    q,d,E=descend(b,cost,1,500); return poses(q,near)[0]
def footwork(name,a,moves,T,turn=0.,end=None,slow=1.,**_):
    """a guard that is held while the feet move. moves: (foot, from, to, x, y, turn) with the place as a change from where that foot stood at first; turn: how far the whole man turns; end: extra room of the last stance, if it is no guard"""
    S=stations(); A=S[a]; P=num(A); T*=slow; n=round(T*FPS)+1; T=(n-1)/FPS; t=torch.arange(n)/FPS; o={}; at={x:P['ball'+x].float() for x in 'RL'}; first=dict(at); fy={x:float(P['fy'+x]) for x in 'RL'}
    for x in 'RL': o['ball'+x]=at[x].expand(n,2).clone(); o['fy'+x]=P['fy'+x].float().expand(n).clone(); o['air'+x]=P['air'+x].float().expand(n).clone(); o['lf'+x]=P['lf']['RL'.index(x)].float().expand(n).clone()
    for x,f0,f1,dx,dy,dr in moves:
        f0,f1=f0*slow,f1*slow; to=first[x]+flat(dx,dy); u=ramp(t,f0,f1); far=float((to-at[x]).norm()); o['ball'+x]=o['ball'+x]+(to-at[x])*u[:,None]; o['fy'+x]=o['fy'+x]+(rad(dr)+float(P['fy'+x])-fy[x])*u; fy[x]=rad(dr)+float(P['fy'+x]); up=min(.15,(f1-f0)/2-.01); o['air'+x]=o['air'+x]+ramp(t,f0-.04,f0-.04+up)*(1-ramp(t,f1+.04-up,f1+.04))*min(.055,.2*far); o['lf'+x]=o['lf'+x]+torch.sin(math.pi*u)*(1-u)*rad(30)*min(1,far/.6); at[x]=to
    o['lf']=torch.stack([o.pop('lfR'),o.pop('lfL')],-1); go={x:o['ball'+x]-first[x] for x in 'RL'}; mean=(go['R']+go['L'])/2; K=torch.exp(-.5*((t[:,None]-t[None])/.12)**2); K=K/K.sum(1,True); ends=ramp(t,0,.2)*(1-ramp(t,T-.2,T)); mean=mean*(1-ends[:,None])+(K@mean)*ends[:,None]; gap=(o['ballR']-o['ballL']).norm(dim=-1); wide=gap[0]; rise=((1-(gap/wide).clamp(max=1))*.13); rise=rise*(1-ends)+(K@rise)*ends; s=ramp(t,min(m[1] for m in moves)*slow,max(m[2] for m in moves)*slow)*rad(turn); mid=(first['R']+first['L'])/2; R=rz(s); m3=torch.cat([mean,rise[:,None]],-1); c0=torch.cat([mid,torch.zeros(1)]); place_=lambda k:mv(R,(P[k].float()-c0).expand(n,3))+c0+m3
    if turn: last=(at['R']+at['L'])/2-mid; m3[:,:2]=mean
    o['pel'],o['cross']=place_('pel'),place_('cross'); o['yaw']=P['yaw'].float()+s; o['Rhead']=R@P['Rhead'].float(); o['Rs']=R@P['Rs'].float()
    for k in P:
        if k not in o: v=P[k].float(); o[k]=v.expand(n,*v.shape).clone()
    B=A
    if end is not None:
        Q={k:o[k][-1] for k in P}; Q['pel']=Q['pel']+T_([*end,0]).float() if len(end)==2 else Q['pel']+T_(end).float(); B=settle(Q,A); PB=num(B); w=ramp(t,min(m[1] for m in moves)*slow,T-.05)
        for k in P:
            v=o[k]; z=T_(PB[k]).float()
            if v.shape[1:]==(3,3): o[k]=v@rv(rotvec(v[-1].T@z)*w[:,None])
            elif ANGLES(k): o[k]=v+wrap(float(z-v[-1]))*w
            elif k[:4]!='ball': o[k]=v+(z-v[-1])*(w[:,None] if v.dim()>1 else w)
            else: far=(v-v[0]).norm(dim=-1); far=far/far[-1].clamp_min(1e-6) if far[-1]>.02 else w; o[k]=v+(z-v[-1])*far.clamp(0,1)[:,None]
    d=(at['R']+at['L'])/2-mid; m=dict(kind='change',**{'from':a,'to':a},through=None,step=name,lead=[lead(A)]*2,stay=moves[0][0],go=moves[0][0],foot=[moves[0][1]*slow,moves[-1][2]*slow],T=T,n=n,turn=turn,slow=slow,shift=d.tolist()+[0.],moves=[[x,f0*slow,f1*slow,*(first[x]+flat(dx,dy)).tolist(),math.degrees(float(P['fy'+x]))+dr] for x,f0,f1,dx,dy,dr in moves],start={x:[*first[x].tolist(),math.degrees(float(P['fy'+x]))] for x in 'RL'}); return A,B,m,{k:v.float() for k,v in o.items()},t
HOW=dict(two=from_two,route=from_route,film=from_film,keys=from_keys,feet=footwork)
def solve(j):
    name,how,arms,k=j; t0=time.time(); A,B,m,o,t=HOW[how](name,**k); m['name_']=name
    if k.get('edge',1)<0: F.EDGE[m['from']]=-1
    how in('route','two') or carry_him(o,m['n']); d0=search(o,m['n'],(-50,-25,0,25,50),(-50,0,50))[0] if arms else None; m,M,E=move(m['from'],m['to'],A,B,m,o,t,d0,420); f=test(dict(name=name,trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0]; f=f or played(name,m,M); w=flaws(M); return name,len(f)*1000+sum(E.values())+4*w['wave']+300*w['hitch']+w['corner'],m,M,f,{x:round(v) for x,v in E.items() if v>=1},{x:round(v,2) for x,v in w.items()},[how,arms,{x:v for x,v in k.items() if x not in('keys','moves')}],round(time.time()-t0)
def keep(r):
    name,c,m,M,f,*_=r; json.dump(dict(name=name,cost=c,plan={k:v.tolist() if hasattr(v,'tolist') else v for k,v in m.items()},how=r[7],faults_text=f,fps=FPS,trim=[0,len(M)-1],men=[M]),open(OUT/f'{name}.json','w'))
def run(J):
    best={}; OUT.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('POOL',10)),mp_context=mp.get_context('spawn')) as P:
        for x in as_completed([P.submit(solve,j) for j in J]):
            try: r=x.result()
            except Exception as e: print('ERR',repr(e)[:300],flush=True); continue
            print(f'{r[0]:14s} {r[1]:7.0f} {len(r[4])} faults {r[5]} {r[6]} {r[7]} {r[8]} s'+''.join('\n      '+y for y in r[4][:3]),flush=True)
            old=OUT/f'{r[0]}.json'; was=best.get(r[0],json.load(open(old))['cost'] if old.exists() and 'fresh' not in sys.argv else 1e9)
            if r[1]<was: best[r[0]]=r[1]; keep(r)
    print('kept',{k:round(v) for k,v in best.items()})
ROUGH=lambda x:round(x,6) if isinstance(x,float) else [ROUGH(y) for y in x] if isinstance(x,(list,tuple)) else {k:ROUGH(y) for k,y in x.items()} if isinstance(x,dict) else x
from acts_list import CUTS,STEPS
if __name__=='__main__':
    av=[x for x in sys.argv[1:] if x!='fresh']
    if av[0]=='list':
        for f in sorted(OUT.glob('*.json')): x=json.load(open(f)); print(f"{x['name']:16s} {len(x['faults_text'])} faults {x['plan']['from']} to {x['plan']['to']} {x['plan']['T']:.2f} s cost {x['cost']:.0f} {x['how'][0]} {x['how'][2]}")
    elif av[0]=='save':
        L=[json.load(open(f)) for f in sorted(OUT.glob('*.json')) if f.stem in {j[0] for j in CUTS+STEPS}]; L=[x for x in L if not x['faults_text']]; STORE.write_text(''.join(json.dumps(ROUGH(x),separators=(',',':'))+'\n' for x in L)); print(len(L),'saved',round(STORE.stat().st_size/1e6,1),'MB')
    elif av[0]=='restore':
        OUT.mkdir(parents=True,exist_ok=True)
        for y in open(STORE): x=json.loads(y); M=x['men'][0]; x['faults_text']=test(dict(name=x['name'],trim=[0,len(M)-1],fps=FPS,men=[M]),deep=9)[0] or played(x['name'],x['plan'],M); json.dump(x,open(OUT/f"{x['name']}.json",'w')); print(x['name'],len(x['faults_text']),'faults')
    else: run([j for j in CUTS+STEPS if j[0] in av or 'cuts' in av and j in CUTS or 'steps' in av and j in STEPS])
