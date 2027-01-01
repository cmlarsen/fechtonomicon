"""strike.py cuts | thrusts | all | NAME ... [fresh] : the strokes and thrusts of the stage with the timing of a real one. The sword leaves the guard first and runs into the hit, hips and foot follow on a clock of their own and the foot lands with the hit or just after (lead.py checks it, research/STRIKING.md says why). Solved at the pace the stage shows (PACE in acts_joins.py). A NAME keeps its old result if that is better; `fresh` forgets it. STARTS=8 in the environment: how many beginnings are solved for each.
strike.py list | save | restore : what there is; the ones without a fault into solved/strikes.jsonl; and back from there, checked again. A stroke from before the blade led is restored too, and named.
Input: a solved move of flow.py (NAME is A-B) or a stroke of acts.py. Output: work/strikes/NAME.json, 60 poses a second."""
import sys
from acts import *
import lead,verify
STRIKES=WORK/'strikes'; KEPT=HERE/'solved'/'strikes.jsonl'; FAST=60; FPS_=30; F.FPS=FAST
BODY_=('S0','S1','S2','RclR','RclL','GR','GL','offR','offL','haR','haL','ethR','ethL'); FEET=('yaw','Rp','pel','ballR','ballL','airR','airL','fyR','fyL','kthR','kthL','lf','Rhead')
def source(name): f=FLOW/f'{name}.json'; return json.load(open(f if f.exists() else OUT/f'{name}.json'))
def at(v,u,angle=False):
    from scipy.interpolate import CubicSpline
    n=len(v); i=np.arange(n)
    if v.shape[1:]==(3,3): return RotationSpline(i,Ro.from_matrix(v))(np.clip(u,0,n-1)).as_matrix()
    return CubicSpline(i,np.unwrap(v,axis=0) if angle else v)(np.clip(u,0,n-1))
bump=lambda t,a,b:np.where((t>a)&(t<b),np.sin(np.pi*np.clip((t-a)/(b-a),0,1))**2,0.)
def law(t,hit,T,before,after,top,run,brake):
    """the speed of the point: a slow raise, a rise to the top at the hit, a short brake, a slow settling. Returns the way made at every t"""
    go=min(before,run); rise=min(2*go/top,.92*hit); go=top*rise/2; stop=min(after,brake); fall=2*stop/top; v=np.where((t>hit-rise)&(t<=hit),np.sin(np.pi/2*np.clip((t-hit+rise)/rise,0,1))**2*top,0.)+np.where((t>hit)&(t<hit+fall),np.cos(np.pi/2*np.clip((t-hit)/max(fall,1e-6),0,1))**2*top,0.)
    w=hit-rise*.55; v=v+bump(t,0,w)*2*max(0,before-go)/w; e=min(T,hit+.75); v=v+bump(t,hit+.3*fall,e)*2*max(0,after-stop)/(e-hit-.3*fall); return v
def slower(u,sd,lead):
    """the same way of the clock, but gentler and a little earlier: the trunk starts before the arms and never snaps"""
    i=np.arange(-int(4*sd),int(4*sd)+1); k=np.exp(-.5*(i/sd)**2); k/=k.sum(); p=len(i)//2; x=np.convolve(np.pad(u,p,mode='edge'),k,'valid'); return np.interp(np.arange(len(u))+lead,np.arange(len(u)),x)
def along(tip,P):
    """where on the path P each place of the tip belongs, never going back: a thrust stays on its straight way, whatever the hips do meanwhile"""
    C=((tip[:,None]-P[None])**2).sum(-1); n,m=C.shape; D=C.copy(); D[0,1:]=1e9; B=np.zeros((n,m),int)
    for i in range(1,n): b=np.maximum.accumulate(np.where(D[i-1]<=np.minimum.accumulate(D[i-1]),np.arange(m),0)); B[i]=b; D[i]=C[i]+D[i-1][b]
    j=m-1; r=[j]
    for i in range(n-1,0,-1): j=B[i,j]; r.append(j)
    r=slower(np.array(r[::-1],float),1.5,0); r[0],r[-1]=0,m-1; return r
def palms(X):
    """guards/pose.js puts the palm straight ahead of the wrist, the guards have it where the hand holds: a stroke begun from the page jumps by 3 cm at both ends. Put the palm where the hand of the guard has it, and the hand where it holds the hilt"""
    for s in 'RL':
        h=np.einsum('tji,tj->ti',X['G'+s],X['ha'+s]-X['off'+s])
        if np.linalg.norm(h[1]-h[0])>.01: u=ramp(torch.linspace(0,1,len(h)),0,1).numpy()[:,None]; v=X['off'+s]+np.einsum('tij,tj->ti',X['G'+s],h[:1]+(h[-1:]-h[:1])*u); X['ha'+s]=v[:1]+(v[-1:]-v[:1])*u; X['off'+s]=X['off'+s]+X['ha'+s]-v
    return X
def body_clock(t,foot,T,hit,late,fly,rest):
    """the clock of hips and feet: they wait in the guard, the foot is in the air for `fly` seconds and lands `late` seconds after the hit, whatever the time of the solved move was"""
    from scipy.interpolate import PchipInterpolator
    down=hit+late; up=max(.06,down-fly); end=max(t[-1],down+.3); k=[(0.,0.),(up,foot[0]*rest),(down,foot[1]),(end,T)]; return PchipInterpolator(*map(np.array,zip(*k)))(t)
def levered(u,ahead,k):
    """where the hilt is on its way while the blade is at u: it runs `ahead` seconds before the hit and the blade has caught up 0.12 s after it. So the hands go first with the blade held back, and then the sword pivots between them: the cross slows down, the pommel stops or is pulled back, the point whips over"""
    t=np.arange(len(u),dtype=float); g=ramp(T_(t),.0,max(k-.16*FAST,2)).numpy()*(1-ramp(T_(t),k-.14*FAST,k+.12*FAST).numpy()); return np.maximum.accumulate(np.interp(t+ahead*FAST*g,t,u))
def in_the_room(u,way,k,w,X,sword,hilt,turn,y0,lag=0.):
    """the law of speed is for the point in the room. Hips that turn and travel on a clock of their own add to it or take away, so the sword is moved along its way until the sum is right"""
    pel=at(X['pel'],w); Q=rz(T_(turn*(np.unwrap(at(X['yaw'],w,True))-y0)).double()).numpy(); t=np.arange(len(u),dtype=float)
    for _ in range(6):
        tip=pel+np.einsum('tij,tj->ti',Q,at(hilt,levered(u,lag,k))+at(sword,u)[:,:,2]*BLADE); S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(tip,axis=0),axis=1))]+t*1e-7; want=np.r_[way[:k+1]/way[k]*S[k],S[k]+(way[k+1:]-way[k])/max(way[-1]-way[k],1e-9)*(S[-1]-S[k])]; u=np.maximum.accumulate(.3*u+.7*np.interp(np.interp(want,S,t),t,u))
    return u
def flattened(Rs,cross,hit,sg):
    """a cut from above in one plane: seen by the man it is aimed at, the point comes down in a straight line from where the swing begins to where it ends, and the hands go across with it, never out to one side and back. The way ahead and the height stay as they were. The edge is turned into the cut. The hands and the blade are smoothed first, because the clocks of hips and sword together make them drop in steps"""
    n=len(Rs); t=np.arange(n)/FAST; soft=lambda x,sd:blur(T_(x).float(),sd).numpy().astype(float); ends=ramp(torch.minimum(T_(t),T_(t[-1]-t)),0,.12).numpy()[:,None]; cross=cross*(1-ends)+soft(cross,2.5)*ends; z=Rs[:,:,2]*(1-ends)+soft(Rs[:,:,2],1.8)*ends; z/=np.linalg.norm(z,axis=1)[:,None]; tip=cross+z*BLADE; a=max(0,round((hit-.34)*FAST)); h=round(hit*FAST); i=a+int(np.argmax(tip[a:h+1,2])); e=min(n-1,h+round(.15*FAST)); on=ramp(T_(t),hit-.36,hit-.18).numpy(); off=ramp(T_(t),hit+.15,max(hit+.5,t[-1]-.1)).numpy(); w=on*(1-off)
    done=np.clip((tip[i,2]-tip[:,2])/max(tip[i,2]-tip[e,2],1e-6),0,1); done[:i]=0; done[e:]=1; done=np.maximum.accumulate(done); done=soft(done,1.5)
    y=tip[a,1]+(tip[-1,1]-tip[a,1])*done; c=cross.copy(); c[:,1]=cross[:,1]*(1-w)+w*(cross[a,1]+(cross[-1,1]-cross[a,1])*done); g=tip.copy(); g[:,1]=tip[:,1]*(1-w)+w*y; z=g-c; z/=np.linalg.norm(z,axis=1)[:,None]; k=np.cross(Rs[:,:,2],z); s=np.linalg.norm(k,axis=1); q=np.arctan2(s,(Rs[:,:,2]*z).sum(1)); R=Ro.from_rotvec(k/np.maximum(s,1e-9)[:,None]*q[:,None]).as_matrix()@Rs
    if sg:
        v=np.gradient(soft(c+R[:,:,2]*BLADE*.8,1.),axis=0)*FAST; v=v-R[:,:,2]*(v*R[:,:,2]).sum(1)[:,None]; f=np.linalg.norm(v,axis=1); ang=np.arctan2((v*R[:,:,1]).sum(1),(v*R[:,:,0]).sum(1)*1.) if sg>0 else np.arctan2(-(v*R[:,:,1]).sum(1),-(v*R[:,:,0]).sum(1)); near=ramp(T_(t),hit-.28,hit-.14).numpy()*(1-ramp(T_(t),hit+.04,hit+.22).numpy()); R=R@Ro.from_rotvec(np.outer(soft(ang*near*(f>2.),1.5),[0,0,1.])).as_matrix()
    return R,c
def timed(name,top=11.,run=4.5,brake=1.4,trunk=5.,lead_=0.,late=.05,fly=.5,wait=0.,rest=1.,pace=1.2,hips=0,land=0.,turn=0,lever=0.,flat=0):
    x=source(name); m=dict(x['plan']); P=[pull(p) for p in x['men'][0]]; X={k:np.stack([np_(p[k]) for p in P]) for k in P[0]}; n=len(P); X=palms(X); y0=float(X['yaw'][-1]); R=rz(T_(turn*(np.unwrap(X['yaw'])-y0)).double()).numpy(); back=lambda v:np.einsum('tji,tj->ti',R,v); straight=m['kind']=='thrust' and not turn
    sword=np.einsum('tji,tjk->tik',R,X['Rs']); hilt=back(X['cross']-X['pel']); fine=np.linspace(0,n-1,(n-1)*20+1); tip=at(X['cross'],fine)+at(X['Rs'],fine)[:,:,2]*BLADE if straight else at(hilt,fine)+at(sword,fine)[:,:,2]*BLADE; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(tip,axis=0),axis=1))]
    h=float(np.interp((m['hit']-land)*FPS_,fine,s)); go=min(h,run); hit=2*go/top/.92+(h-go)/3.5+wait; hit=round(hit*FAST)/FAST; T=hit+(m['T']-m['hit'])/pace; N=round(T*FAST)+1; t=np.arange(N)/FAST; tt=np.arange((N-1)*20+1)/FAST/20; v=law(tt,hit,T,h,s[-1]-h,top,run,brake); way=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)]; k=np.searchsorted(tt,hit); way=np.where(tt<=tt[k],way/way[k]*h,h+(way-way[k])/max(way[-1]-way[k],1e-9)*(s[-1]-h)); u=np.interp(way[::20],s+np.arange(len(s))*1e-9,fine); w=body_clock(t,m['foot'],m['T'],hit,late,fly,rest)*FPS_; o={}; u=u if straight else in_the_room(u,way[::20],round(hit*FAST),w,X,sword,hilt,turn,y0,lever); uh=u if straight else levered(u,lever,round(hit*FAST)); g=(1-ramp(T_(t),0,.15)+ramp(T_(t),T-.15,T)).numpy(); mild=lambda sd,l:slower(u,sd,l)*(1-g)+u*g; soft_,arms=mild(trunk,lead_),mild(trunk/2.5,lead_/3)
    for k in FEET: o[k]=at(X[k],soft_ if hips and k in('yaw','Rp') else w,ANGLES(k))
    for k in BODY_: o[k]=at(X[k],soft_ if k[0]=='S' else arms if k[:3]=='Rcl' else uh,ANGLES(k))
    y1=np.unwrap(o['yaw']); y1=y1-round((y1[-1]-y0)/2/np.pi)*2*np.pi; Q=rz(T_(turn*(y1-y0)).double()).numpy(); o['Rs']=Q@at(sword,u); o['cross']=o['pel']+np.einsum('tij,tj->ti',Q,at(hilt,uh))
    if straight: o['Rs'],o['cross']=at(X['Rs'],u),at(X['cross'],u)
    elif m['kind']=='thrust': g_=np.linspace(0,n-1,(n-1)*6+1); r=along(o['cross']+o['Rs'][:,:,2]*BLADE,at(X['cross'],g_)+at(X['Rs'],g_)[:,:,2]*BLADE)/6; o['Rs'],o['cross']=at(X['Rs'],r),at(X['cross'],r)
    if flat: o['Rs'],o['cross']=flattened(o['Rs'],o['cross'],hit,leads(x['men'][0],m['hit'])); m['flat']=1
    m.update(T=(N-1)/FAST,n=N,fps=FAST,hit=hit,foot=[max(.06,hit+late-fly),hit+late],sweep=[hit-.25,hit+.05]); return x,m,{k:T_(v).float() for k,v in o.items()},torch.tensor(t).float()
def blur(x,sd):
    i=torch.arange(len(x))[:,None]; K=torch.exp(-.5*((i-i.T)/sd)**2); K=K/K.sum(1,True); return (K@x.reshape(len(x),-1)).reshape(x.shape)
def held(x,k=3): return torch.cat([x[:1]]*k+[x]+[x[-1:]]*k)
def acc(x): y=held(x,1); return (y[2:]-2*y[1:-1]+y[:-2])*FAST**2
LOAD=dict(wrist=25,elbow=105,shoulder=150,back=420,hands=420)
def effort(q):
    """what wrists, elbows, shoulders and back have to give, by Newton's laws as verify.py reckons them, but so that it can be made smaller"""
    up=torch.tensor([0,0,9.81]); cr=torch.linalg.cross; L=verify.LIMB; J={k+s:blur(q[k+s],1.) for k in('sh','el','wr','ha') for s in 'RL'}; z=unit(blur(q['Rs'][...,2],.7)); c=blur(q['cross'],.7); com=c+z*.07; f=1.45*(acc(com)+up); M=.135*cr(z,acc(z))+cr(com-c,f); o={}; r=[q['ha'+s]-c for s in 'RL']; n=len(f); A=torch.zeros(n,6,12)
    for j in(0,1): A[:,:3,6*j:6*j+3]=torch.eye(3); a=r[j]; O=torch.zeros(n); A[:,3:,6*j:6*j+3]=torch.stack([O,-a[:,2],a[:,1],a[:,2],O,-a[:,0],-a[:,1],a[:,0],O],-1).reshape(n,3,3); A[:,3:,6*j+3:6*j+6]=torch.eye(3)*.045
    x=(A.transpose(1,2)@torch.linalg.solve(A@A.transpose(1,2),torch.cat([f,M],1)[...,None]))[...,0]; total=f; big=[]
    for j,s in enumerate('RL'):
        F_,W=x[:,6*j:6*j+3],x[:,6*j+3:6*j+6]*.045; o['hands'+s]=F_.norm(dim=-1); part=[]
        for k,a,b in(('hand','wr','ha'),('forearm','el','wr'),('upperarm','sh','el')):
            m,cm,rg=L[k][2]*80,L[k][3],L[k][4]; p,e=J[a+s],J[b+s]; u=unit(e-p); g=p+(e-p)*cm; part.append((m*(acc(g)+up),g,m*(rg*float((e-p).norm(dim=-1).median()))**2*cr(u,acc(u))))
        for i,(k,a) in enumerate((('wrist','wr'),('elbow','el'),('shoulder','sh'))): P=J[a+s]; o[k+s]=(W+cr(q['ha'+s]-P,F_)+sum(cr(g-P,f_)+h for f_,g,h in part[:i+1])).add(1e-5).norm(dim=-1)
        total=total+sum(p[0] for p in part); big.append((part,F_,W,s))
    pel,neck,chest=blur(q['pel'],1.),blur(q['neck'],1.),blur(q['Rch'],1.); top=neck-pel; base=pel+top*.08; T_c=0
    for m,k in((.1633*80,.38),(.1596*80,.76)): g=pel+top*k; f_=m*(acc(g)+up); T_c=T_c+cr(g-base,f_); total=total+f_
    g=blur(q['head'],1.); f_=.0694*80*(acc(g)+up); T_c=T_c+cr(g-base,f_); total=total+f_; total=total+.1117*80*(acc(pel)+up)
    x_,y_=chest[...,0],chest[...,1]; T_c=T_c+(12.8*.117**2+13.1*.10**2)*(cr(x_,acc(x_))+cr(y_,acc(y_)))*.6+cr(c-base,f)+M
    for part,*_ in big: T_c=T_c+sum(cr(g-base,f_)+h for f_,g,h in part)
    o['back']=T_c.add(1e-5).norm(dim=-1); w=total/80/9.81; o['shake']=(blur((w-blur(w,2.8)).pow(2).sum(-1),6.)+1e-6).sqrt(); return o
def spin(R): z=R[...,2]; return ((z[1:]-z[:-1])*FAST).add(1e-6).norm(dim=-1)
def pommel(R,cross):
    """speed of the pommel along the swing of the blade, below zero where it is pulled against the blow"""
    z=R[...,2]; d=z[1:]-z[:-1]; p=cross-z*.27; return ((p[1:]-p[:-1])*FAST*d/d.norm(dim=-1,keepdim=True).clamp(min=.02)).sum(-1)
def drive(m,base,t,like,iters=420,tight=0,whip=1.,faster=1.,pull_=0.):
    """the timed stroke made possible: joints, floor and muscles as in verify.py, while the point keeps its speed"""
    n=m['n']; k=torch.minimum(t*FAST,(n-1)-t*FAST); mask=ramp(k,0,9)[:,None]; q0=push(base,STILL(n)); planted={}; thrust=m['kind']=='thrust'; tip0=q0['tip']; w0=spin(q0['Rs']); v0=((tip0[1:]-tip0[:-1])*FAST).norm(dim=-1); near=torch.exp(-((t[1:]-m['hit']+.08)/.13)**2); sharp=torch.exp(-((t[1:]-m['hit']+.04)/.09)**2); w0=w0*(1+(whip-1)*sharp); v0=v0*(1+(faster-1)*near); early=torch.exp(-((t[1:]-m['hit']+.14)/.08)**2); p0=blur(pommel(q0['Rs'],q0['cross']),1.)-pull_*early; aim=ramp(t,m['hit']-.35,m['hit']-.2)*(t<m['hit']+.02); far0=min(.68,m['far']+.03)
    for s in 'RL': p=base['ball'+s]; planted[s]=((torch.cat([p[1:]-p[:-1],p[-1:]*0]).norm(dim=-1)<.001)&(base['air'+s]<.006)).float()
    def cost(q,d,add):
        possible(q,add); dd=lambda x:(x:=held(x))[2:]-2*x[1:-1]+x[:-2]; d3=lambda x:(x:=held(x))[3:]-3*x[2:-1]+3*x[1:-2]-x[:-3]
        add('smooth',(dd(q['pel'])/.0012)**2,.5); add('smooth',(d3(q['pel'])/.0004)**2,.25); add('smooth',rho(dd(q['neck'])/.0015),.6); add('smooth',rho(d3(q['cross'])/.0025),.3); add('smooth',rho(d3(q['tip'])/.006),.3)
        for x,w in(('elR',.005),('elL',.005),('knR',.0025),('knL',.0025),('anR',.0035),('anL',.0035)): add('smooth',rho(dd(q[x])/w),.4)
        for x,w in(('roll',.008),('tiltR',.005),('tiltL',.008),('eth',.018),('kth',.01),('clR',.005),('clL',.005),('fy',.01),('lf',.01),('hd',.004),('pt',.003),('s0',.003),('s1',.003),('s2',.003)): add('smooth',(dd(d[x])/w)**2,.25)
        for x,w in(('pel',.05),('pt',rad(10)),('s0',rad(9)),('s1',rad(9)),('s2',rad(9)),('hd',rad(9)),('clR',rad(9)),('clL',rad(9)),('roll',rad(40)),('tiltR',rad(5)),('tiltL',rad(16)),('eth',rad(40)),('kth',rad(18)),('fy',rad(14)),('lf',rad(12)),('air',.02),('foot',.08)): add('like',(d[x]/w)**2,.2)
        add('sword',rho(d['sw']/(.04 if thrust else .10)),1. if thrust else .5); add('sword',rho(d['sr']/rad(8 if thrust else 20)),.8 if thrust else .4)
        for x,w in(('tip',1.),('cross',.35)): back,side=bends(q[x],.003,12.); add('wave',back,(300. if thrust else 120.)*w); add('wave',side,14.*w)
        v=((q['tip'][1:]-q['tip'][:-1])*FAST).add(1e-6).norm(dim=-1); add('pace',(pos(.95*v0-v)/(.08*v0.max()))**2*near,3.); add('pace',(pos(v-1.15*v0-.6)/(.08*v0.max()))**2,.5)
        if m.get('flat'): add('plane',(pos((q['tip'][:,1]-tip0[:,1]).abs()-.03)/.03)**2*torch.exp(-(pos((t-m['hit']+.02).abs()-.14)/.05)**2),1.5); end=tip0[-1,2]; add('plane',(pos(end-.08-q['tip'][:,2])/.03)**2*(end>.9)*(t>m['hit']-.1),1.)
        if not thrust: w=spin(q['Rs']); add('lever',(pos(.97*w0-w)/(.08*w0.max()))**2*near,3.); add('lever',(pos(blur(pommel(q['Rs'],q['cross']),1.)-p0-.2)/.6)**2*early,3.)
        out=(q['cross']-(q['shR']+q['shL'])/2).norm(dim=-1); add('out',(pos(far0-out)/.03)**2*torch.exp(-((t-m['hit'])/.05)**2),1.)
        E=effort(q); [add('force',(pos(E[k+s]/LOAD[k]-.82+.08*tight)/.06)**2) for k in('wrist','elbow','shoulder','hands') for s in 'RL']; add('force',(pos(E['back']/LOAD['back']-.8+.08*tight)/.06)**2); add('force',(pos(E['shake']-.17+.02*tight)/.02)**2)
        for j,s in enumerate('RL'): z=planted[s][:,None]; add('stand',(d['foot'][:,2*j:2*j+2]/.002)**2*z,1.); add('stand',(d['air'][:,j]/.002)**2*z[:,0],.5); add('stand',(pos(-(base['air'+s]+d['air'][:,j]))/.002)**2,.5); add('lift',(pos(base['air'+s].clamp(max=.030)-base['air'+s]-d['air'][:,j])/.004)**2*(base['air'+s]>.012),.5)
        both=planted['R']*planted['L']; add('balance',(pos(sway(q)-.03+.012*tight)/.025)**2*(.01+.3*both)*(1+2*tight)); P,on=standing(q,[base['air'+s]+d['air'][:,j].detach() for j,s in enumerate('RL')]); z=blur(floor_point(q),1.5); add('carried',rho((z-under(P,z.detach())).norm(dim=-1)/.02)*on,.6); A=[base['air'+s]+d['air'][:,j].detach()<.008 for j,s in enumerate('RL')]
        for j,s in enumerate('RL'): one=A[j]&~A[1-j]; add('load',(pos((q['kn'+s][...,:2]-z).norm(dim=-1)-.30)/.03)**2*one,.5)
        c=q['cross']+q['Rs'][...,2]*.7; c=(c[1:]-c[:-1])*FAST; e=(q['Rs'][1:]+q['Rs'][:-1])/2; sp=(c*c).sum(-1).add(1e-4).sqrt()
        if thrust: tv=(q['tip'][1:]-q['tip'][:-1])*FAST; ts=(tv*tv).sum(-1).add(1e-3).sqrt(); add('line',(pos(.965-(tv*e[...,2]).sum(-1)/ts)/.05)**2*aim[1:]*(ts.detach()/1.).clamp(0,1),.6); off=torch.rad2deg(torch.arccos(q['Rs'][:,0,2].clamp(-.9999,.9999))); add('line',(pos(off-torch.maximum(off[0],off[-1]).detach()-18)/6)**2,.5)
        elif m.get('leads'): sg=m['leads']; w=ramp(t[1:],m['hit']-.3,m['hit']-.2)*(sp.detach()/5).clamp(0,1); add('edge',(pos(.90-sg*(c*e[...,0]).sum(-1)/sp)/.12)**2*w,1.)
    old=dict(SPEED)
    try:
        for k_ in SPEED: SPEED[k_]=old[k_]*FPS_/FAST*((.9-.12*tight)/.72)
        q,d,E=descend(base,cost,n,iters,None,mask)
    finally: SPEED.update(old)
    return poses(q,like),E
def check(name,m,M):
    f=test(dict(name=name,trim=[0,len(M)-1],fps=FAST,men=[M]),deep=12)[0]; j=verify.one(M,FAST,(),True,[m['hit']] if m['kind'] in('cut','rise') else [],m['kind']=='thrust'); return f+['FORCES  '+y for y in verify.faults(j)]+pierced(M)+['ORDER  '+y for y in lead.faults(lead.order(M,FAST,m['hit']),m['kind'])]+(['LINE   '+y for y in lead.hooked(lead.line_of(M,FAST,m['hit']))] if m.get('flat') else []),j
def tips(M,fps=FAST): c=np.array([np_(p['cross'])+np_(p['Rs'])[:,2]*BLADE for p in M]); return np.linalg.norm(np.diff(c,axis=0),axis=1)*fps
def tell(name,m,M,f,note=''):
    v=tips(M); w=flaws(M); print(f"{name:26s} hit {m['hit']:.2f} top {v.max():.1f} m/s at {v.argmax()/FAST:.2f}, {len(f)} faults, wave {w['wave']:.0f}, {bent(m,M):.0f} in the strike {note}| "+' '.join(f'{z:.0f}' for z in v[::6]),flush=True); [print('      ',y) for y in f[:6]]
def far(M,hit):
    i=int(round(hit*FPS_)); return max(float(np.linalg.norm(np_(p['cross'])-(np_(p['shR'])+np_(p['shL']))/2)) for p in M[max(0,i-3):i+3])
def low(M,hit):
    """metres the hands are below the shoulders when the edge is at the head"""
    i=int(round(hit*FAST)); return -max(p['cross'][2]-(p['shR'][2]+p['shL'][2])/2 for p in M[max(0,i-2):i+2])
def leads(M,hit):
    """the edge that goes first in the solved move, just before the hit"""
    from flow_page import leads as L; g=lambda k:np.array([r[k] for r in M],float); c=g('cross')+g('Rs')[...,2]*.7; v=np.diff(c,axis=0); i=slice(max(0,int((hit-.35)*FPS_)),int(hit*FPS_)); q=(v*(g('Rs')[1:,:,0]+g('Rs')[:-1,:,0])/2).sum(1)/np.maximum(np.linalg.norm(v,axis=1),1e-4); q=q[i].mean(); return 0 if abs(q)<.6 else int(np.sign(q))
def back_in(M): P=[pull(p) for p in M]; o={a:torch.stack([T_(p[a]) for p in P]).float() for a in P[0]}; o.update({a:torch.tensor(np.unwrap(o[a].numpy())).float() for a in o if ANGLES(a)}); return o
def waves(m,M): return flaws(M)['wave'] if m['kind']=='thrust' else bent(m,M)
def look(job):
    name,k,iters=job; k={**k,'flat':k.get('flat',int(name.startswith('Tag') and '-' in name and source(name)['plan']['kind']=='cut'))}; t0=time.time(); x,m,o,t=timed(name,**k); p=x['plan']; m['leads']=0 if m['kind']=='thrust' else leads(x['men'][0],p['hit']); m['far']=far(x['men'][0],p['hit']); m['timing']=k; M,E=drive(m,o,t,x['men'][0][0],iters); f,j=check(name,m,M)
    for again in(1,1.6):
        if not 0<len(f)<=4: break
        N,E_=drive(m,back_in(M),t,x['men'][0][0],250,again); f_,j_=check(name,m,N)
        if len(f_)<len(f): M,E,f,j=N,E_,f_,j_
    return name,m,M,f,j,{a:round(b) for a,b in E.items() if b>=1},round(time.time()-t0)
def harder(job):
    """a clean cut taken further step by step: the blade turns faster and the point gets quicker, and the last step without a fault stays"""
    name,whip,faster,pull_,steps,iters=job; x=json.load(open(STRIKES/f'{name}.json')); m=x['plan']; M=x['men'][0]; t=torch.arange(m['n']).float()/FAST; f,j=check(name,m,M); best=(score(m,M,f,{}),M,f); trail=[round(best[0])]; miss=0
    for i in range(steps):
        N,E=drive(m,back_in(M),t,M[0],iters,1 if f else 0,whip,faster,pull_); f,j=check(name,m,N)
        if f: N,E=drive(m,back_in(N),t,M[0],iters,1.3); f,j=check(name,m,N)
        c=score(m,N,f,{}); trail.append(round(c)); M=N
        if c<best[0]: best=(c,N,f); miss=0
        else: miss+=1
        if miss>2: break
    return name,m,best,trail,(whip,faster,pull_,iters)
def push_on(L):
    with ProcessPoolExecutor(int(os.environ.get('POOL',13)),mp_context=mp.get_context('spawn')) as P:
        top={}
        for z in as_completed([P.submit(harder,(n,w,v,u,int(os.environ.get('STEPS',7)),i)) for n in L for w,v,u in((1.1,1.,.5),(1.1,1.04,1.),(1.2,1.,1.),(1.2,1.05,.5),(1.35,1.05,1.)) for i in(160,)]):
            name,m,(c,M,f),trail,how=z.result(); o=lead.lever(M,FAST,m['hit']); print(f"{name:26s} {c:6.0f} {len(f)} faults top {tips(M).max():.1f} turn {o['turn']:.0f} pommel {o['pommel']:+.1f} cocked {o['cocked']:.0f} {how} {trail} {f[:2]}",flush=True); g=STRIKES/f'{name}.json'
            if c<top.get(name,1e9): top[name]=c; json.dump(dict(name=name,cost=c,plan=m,faults_text=f,fps=FAST,trim=[0,len(M)-1],men=[M]),open(g,'w'))
def bent(m,M):
    """how far the way of the point bends to and fro while it is fast, in degrees"""
    h=int(m['hit']*FAST); return flaws(M[max(0,h-24):h+7])['wave']
def score(m,M,f,E):
    """less is better: faults, then a slow point at the hit, a hurried raise, waves, and what the solver could not smooth"""
    v=tips(M); i=int(m['hit']*FAST); top=v[max(0,i-12):i+3].max(); early=np.percentile(v[:max(1,i-24)],95); w=dict(wave=waves(m,M)); aim=5. if m['kind']=='thrust' else 13.; o=lead.lever(M,FAST,m['hit']); whip=0 if m['kind']=='thrust' else 300*max(0,1-o['turn']/650)+40*max(0,o['pommel']+1)+600*max(0,.55-far(M,m['hit']*FAST/FPS_))+600*max(0,low(M,m['hit'])-.08)*(m['from'][:3]=='Tag'); o=lead.line_of(M,FAST,m['hit']); whip+=(1500*max(0,o['hook']-.03)+600*max(0,o['bow']-.10))*(1 if m.get('flat') else 0); return whip+ len(f)*1000+lead.cost(lead.order(M,FAST,m['hit']),m['kind'])+60*max(0,1-top/aim)*10+40*max(0,early/top-.3)*10+1.5*min(w['wave'],200)+.05*sum(E.values())
def wanted():
    """the moves that the stage plays when a cut or a thrust is called for"""
    p=json.load(open(OUT/'plan.json')); return sorted({i[-1].removesuffix('-strike') for a,x in p.items() if a!='back' for i in x.values()})
from itertools import product
STEP=((.06,.52),(.10,.56),(.14,.56),(.14,.62)); CUTSTEP=((.10,.46),(.14,.47),(.14,.50),(.17,.48))
def grid(kind):
    if kind=='thrust': return [dict(top=a,run=r,brake=.5,late=l,fly=y,wait=w,turn=u,trunk=c) for (a,r),(l,y),w,u,c in product(((5.,1.2),(5.5,1.8),(6.5,2.4)),STEP,(0.,.08),(0.,1.),(4.,7.))]
    return [dict(top=a,late=l,fly=y,turn=u,trunk=c,lead_=e,land=d,wait=w,lever=z,rest=q) for a,(l,y),u,(c,e),d,w,z,q in product((11.5,12.5,13.),CUTSTEP,(0.,.5,1.),((5.,2.),(8.,3.)),(0.,.12),(0.,),(.06,.07,.08,.10),(.6,1.))]
def rough(jobs):
    """how far the timed stroke is from a possible one before any solving, so that only the best starts are solved"""
    out=[]; old=dict(SPEED)
    try:
        for k_ in SPEED: SPEED[k_]=old[k_]*FPS_/FAST*(.9/.72)
        for name,k in jobs:
            x,m,o,t=timed(name,**k); E={}
            with torch.no_grad():
                q=push(o,STILL(m['n'])); possible(q,lambda a,v,w=1.:E.__setitem__(a,E.get(a,0)+float((v.clamp(max=60)*w).sum()))); f=effort(q); E['force']=sum(float((pos(f[a+s]/LOAD[a]-.9).clamp(max=2)*20).sum()) for a in('wrist','elbow','shoulder') for s in 'RL')+float((pos(f['back']/LOAD['back']-.9).clamp(max=2)*20).sum())+float(pos(f['shake']-.2).sum()*80)
            M=[dict(zip(('cross','Rs','tip','pel','Rch','anR','anL','shR','shL'),z)) for z in zip(*(q[a].tolist() for a in('cross','Rs','tip','pel','Rch','anR','anL','shR','shL')))]; v=tips(M); i=int(m['hit']*FAST); out.append((sum(E[a] for a in('limit','speed','through','reach','sides','force') if a in E)+8*min(bent(m,M),200)+12*lead.cost(lead.order(M,FAST,m['hit']),m['kind'])+150*max(0,(5. if m['kind']=='thrust' else 11.5)-v[max(0,i-12):i+3].max()),name,k))
    finally: SPEED.update(old)
    return out
def run(L,iters=300,most=int(os.environ.get('STARTS',8))):
    best={}; STRIKES.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('POOL',13)),mp_context=mp.get_context('spawn')) as P:
        G=[(n,k) for n in L for k in grid(source(n)['plan']['kind'])]; R={}; [R.setdefault(y[1],[]).append((y[0],y[2])) for x in P.map(rough,[G[i::len(L)*6] for i in range(len(L)*6)]) for y in x]; J=[]
        for n,x in R.items():
            taken={}; pick=[]
            for c,k in sorted(x,key=lambda y:y[0]):
                g=(k['late'],k['turn'],k.get('rest',1),k.get('lever',0)); tied=('turn',k['turn'])
                if taken.get(g,0)<2 and taken.get(tied,0)<(most/2 if source(n)['plan']['kind']=='thrust' else most) and len(pick)<most: taken[g]=taken.get(g,0)+1; taken[tied]=taken.get(tied,0)+1; pick.append((n,k,iters)); taken.setdefault('c',[]).append(round(c))
            print(n,'starts',taken['c'],flush=True); J+=pick
        for z in as_completed([P.submit(look,j) for j in J]):
            try: name,m,M,f,j,E,s=z.result()
            except Exception as e: print('ERR',repr(e)[:300],flush=True); continue
            c=score(m,M,f,E); g=STRIKES/f'{name}.json'; print(f"{name:26s} {c:6.0f} {len(f)} faults wave {bent(m,M):.0f} {flaws(M)['wave']:.0f} top {tips(M).max():.1f} {list(m['timing'].values())} {f[:2]}",flush=True)
            if c<best.get(name,json.load(open(g))['cost'] if g.exists() and 'fresh' not in sys.argv else 1e9): best[name]=c; json.dump(dict(name=name,cost=c,plan=m,faults_text=f,fps=FAST,trim=[0,len(M)-1],men=[M]),open(g,'w'))
if __name__=='__main__':
    L=[x for x in sys.argv[1:] if x!='fresh']
    if L==['list']: [tell(x['name'],x['plan'],x['men'][0],x['faults_text'],f"cost {x['cost']:.0f} {x['plan']['timing']} ") for x in(json.load(open(f)) for f in sorted(STRIKES.glob('*.json')))]
    elif L==['save']: X=[json.load(open(STRIKES/f'{n}.json')) for n in wanted() if (STRIKES/f'{n}.json').exists()]; X=[x for x in X if not x['faults_text']]; KEPT.write_text(''.join(json.dumps(ROUGH(x),separators=(',',':'))+'\n' for x in X)); print(len(X),'saved',round(KEPT.stat().st_size/1e6,1),'MB')
    elif L[0]=='harder': push_on(L[1:])
    elif L==['restore']:
        STRIKES.mkdir(parents=True,exist_ok=True)
        for y in open(KEPT): x=json.loads(y); f=check(x['name'],x['plan'],x['men'][0])[0]; x['faults_text']=[y for y in f if y[:5]!='ORDER']; json.dump(x,open(STRIKES/f"{x['name']}.json",'w')); print(x['name'],len(x['faults_text']),'faults'+(', led by the body: solve it again' if len(f)>len(x['faults_text']) else ''))
    else: run([n for n in wanted() if L==['all'] or n in L or 'cuts' in L and source(n)['plan']['kind']!='thrust' or 'thrusts' in L and source(n)['plan']['kind']=='thrust'])
