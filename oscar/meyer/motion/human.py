"""human.py NAME or FILE.json ... [all] : can a human body do this? Every joint of both men in every pose: range and speed of hips, knees, ankles, toes, spine, neck, collarbones, shoulders, elbows, forearms and wrists, the length of every bone, feet and floor, how fast an elbow swings round its arm (also while the arm is straight), and limbs that go through each other, through the trunk or through the other man (solid shapes, also between poses). `all` prints the range every joint uses as well."""
import json,math,os,sys
from pathlib import Path
import numpy as np, torch, mujoco as mj
from clash import Track,model,put
from body import *
from fit import wrist,shoulder,overarm,unit,cross
from lean import PARTS
torch.set_num_threads(1); WORK=Path(os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work')))
LIMIT=dict(hip_bend=(-32,125),hip_out=(-32,60),hip_turn=(-45,58),knee=(0,150),shin_turn=(-35,45),ankle_bend=(-55,46),ankle_side=(-38,38),toes=(-2,68),waist_turn=(-50,50),waist_side=(-36,36),waist_bend=(-30,70),spine=(0,26),lean=(0,50),neck_turn=(-82,82),neck_bend=(-55,60),neck_side=(-45,45),collar_up=(-14,45),collar_fore=(-28,40),shoulder_back=(0,10),shoulder_across=(0,10),shoulder_turn=(0,14),elbow=(0,150),wrist_bend=(-75,75),wrist_side=(-28,45),forearm_turn=(-92,92))
SPEED=dict(hip_bend=18,hip_out=16,hip_turn=18,knee=24,shin_turn=16,ankle_bend=24,ankle_side=16,toes=20,waist_turn=13,waist_side=9,waist_bend=9,pelvis=22,chest=28,foot=28,neck_turn=20,neck_bend=12,neck_side=12,collar_up=12,collar_fore=12,elbow=34,elbow_swing=30,wrist_bend=32,wrist_side=24,forearm_turn=36)
UNIT=dict(shoulder_back='cm behind the reach of the elbow',shoulder_across='cm across the reach of the elbow'); BONE=dict(thigh=('hi','kn',THIGH),shin=('kn','an',SHIN),upper_arm=('sh','el',UARM),forearm=('el','wr',FARM))
NEXT={frozenset(x) for x in(('thigh','pelvis'),('thigh','waist'),('knee','thigh'),('knee','shin'),('foot','shin'),('shoulder','chest'),('shoulder','ribs'),('shoulder','yoke'),('yoke','chest'),('yoke','ribs'),('yoke','neck'),('yoke','upper arm'),('yoke','head'),('shoulder','upper arm'),('shoulder','neck'),('upper arm','chest'),('upper arm','ribs'),('upper arm','elbow'),('elbow','forearm'),('forearm','hand'),('pelvis','waist'),('waist','ribs'),('ribs','chest'),('chest','neck'),('neck','head'),('pelvis','ribs'),('waist','chest'),('yoke','yoke'),('chest','head'),('hand','hand'),('ribs','neck'),('shoulder','head'),('thigh','shin'),('upper arm','forearm'))}
acos=lambda x:torch.acos(x.clamp(-.9999,.9999)); asin=lambda x:torch.asin(x.clamp(-.9999,.9999)); deg=torch.rad2deg; dot=lambda a,b:(a*b).sum(-1); at2=lambda y,x:torch.atan2(y,x+1e-9); UPW=torch.tensor([0,0,1.])
def twist(axis,a,b): a=a-axis*dot(a,axis)[...,None]; b=b-axis*dot(b,axis)[...,None]; return deg(at2(dot(cross(a,b),axis),dot(a,b)))
def bend(R): z=R[...,2]; return deg(at2(R[...,1,0]-R[...,0,1],R[...,0,0]+R[...,1,1])),deg(asin(z[...,0])),deg(at2(-z[...,1],z[...,2]))
def swung(u,n):
    """how far the elbow n has gone round the line from shoulder to wrist u since the first pose; carried along with the line, so it also counts while the arm is straight"""
    u=unit(u); n=unit(n-u*dot(n,u)[...,None]); a,b,v=u[:-1],u[1:],n[:-1]; k=cross(a,b); v=v+cross(k,v)+cross(k,cross(k,v))/(1+dot(a,b)).clamp(.05)[:,None]; d=deg(at2(dot(cross(v,n[1:]),b),dot(v,n[1:]))); return torch.cat([d[:1]*0,d.cumsum(0)]) if len(d) else torch.zeros(len(u))
def angles(r):
    """every joint of one man over time (r: tensors by name), in degrees (two shoulder values in cm); + is forward, outward or up, for the trunk and the neck to his left"""
    P,C,Hd=r['Rpel'],r['Rch'],r['Rhead']; o={}; loc=lambda R,v:(v[...,None,:]@R)[...,0,:]; to=lambda R,Q:R.transpose(-1,-2)@Q; T=len(P)
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        H,K,A=r['hi'+s],r['kn'+s],r['an'+s]; d=unit(K-H); u=unit(A-K); q=loc(P,d); o['hip_bend.'+s]=deg(at2(-q[:,1],-q[:,2])); o['hip_out.'+s]=deg(asin(sg*q[:,0]))
        dn=-UPW.expand(T,3); f=torch.tensor([0,-1.,0]).expand(T,3); k=cross(dn,q); f=f+cross(k,f)+cross(k,cross(k,f))/(1+dot(dn,q)).clamp(.05)[:,None]; kn=dot(d,u); side=cross(d,u).norm(dim=1)
        kp=unit(r['kp'+s]); bent=(side>.12)[:,None]; ht=torch.where(bent,unit(d*kn[:,None]-u),kp); fw=torch.where(bent,unit(d-u*kn[:,None]),kp); o['hip_turn.'+s]=-sg*twist(q,f,loc(P,ht)); o['knee.'+s]=deg(acos(kn))*torch.where(bent[:,0]&(dot(ht,kp)<-.2),-1.,1.); ft=unit(r['ft'+s]); o['foot.'+s]=deg(at2(ft[:,1],ft[:,0]))
        a=r['lf'][:,j]; c,n=a.cos()[:,None],a.sin()[:,None]; sole=c*UPW+n*ft; toe=c*ft-n*UPW; o['shin_turn.'+s]=-sg*twist(u,fw,toe); o['ankle_bend.'+s]=deg(at2(dot(-u,toe),dot(-u,sole))); o['ankle_side.'+s]=sg*deg(asin(dot(-u,unit(r['fx'+s]) if 'fx'+s in r else cross(ft,sole)))); o['toes.'+s]=deg(a.clamp(0))
        c=loc(C,unit(r['sh'+s]-r['cl'+s])); c0=(SHO-CLAV)*[sg,1,1]; c0=c0/np.linalg.norm(c0); o['collar_up.'+s]=deg(asin(c[:,2])-math.asin(c0[2])); o['collar_fore.'+s]=deg(at2(-c[:,1],sg*c[:,0])-math.atan2(-c0[1],sg*c0[0]))
        U,h,el,si,fo=shoulder(r,s,sg); v=overarm(U,h,el,si,fo); o['shoulder_back.'+s],o['shoulder_across.'+s]=(x*UARM*100 for x in v[:2]); o['shoulder_turn.'+s]=deg(v[2]); o['elbow.'+s]=180-deg(el); o['elbow_swing.'+s]=swung(loc(C,r['wr'+s]-r['sh'+s]),loc(C,r['en'+s])); fl,dv,pr,_=wrist(r,s,sg); o['wrist_bend.'+s],o['wrist_side.'+s]=deg(fl),deg(dv); o['forearm_turn.'+s]=torch.where(si>.25,deg(pr),torch.nan)
    o['waist_turn'],o['waist_side'],o['waist_bend']=bend(to(P,C)); o['neck_turn'],o['neck_side'],o['neck_bend']=bend(to(C,Hd)); L=[P,*r['Rsp']]; o['spine']=torch.stack([deg(acos((to(a,b).diagonal(dim1=-2,dim2=-1).sum(-1)-1)/2)) for a,b in zip(L,L[1:])]).amax(0)
    for n,R in(('pelvis',P),('chest',C)): o[n]=deg(at2(R[:,1,0],R[:,0,0]))
    o['lean']=deg(acos(P[:,2,2])); return o
TENSORS=['Rpel','pel','neck','Rch','Rhead','headj','head','Rs','cross','tip','pommel','lf']+[a+s for s in 'RL' for a in('Rcl','cl','sh','Rh','wr','ha','el','en','hi','an','ft','to','kn','kp')]
def tensors(M): r={k:torch.tensor(np.array([x[k] for x in M],float),dtype=torch.float32) for k in TENSORS+[k for k in('fxR','fxL') if k in M[0]]}; r['Rsp']=[torch.tensor(np.array([x['Rsp'][j] for x in M],float),dtype=torch.float32) for j in range(3)]; return r
def joints(M):
    with torch.no_grad(): o={k:v.numpy().astype(float) for k,v in angles(tensors(M)).items()}
    for k in('pelvis','chest','foot.R','foot.L'): o[k]=np.degrees(np.unwrap(np.radians(o[k])))
    return o
def sway(r):
    """how far the weight of the body lies outside the line between the feet, in m"""
    com=sum(w*(r[a]+r[b])/2 for a,b,w in PARTS)[...,:2]/sum(w for *_,w in PARTS); A,B=[(r['an'+s]*.45+r['to'+s]*.55)[...,:2] for s in 'RL']; u=B-A; t=((com-A)*u).sum(-1)/(u*u).sum(-1).clamp(1e-3); return (com-A-u*t.clamp(0,1)[...,None]).pow(2).sum(-1).add(1e-8).sqrt()
def through(men,sub):
    """how deep limbs stand in each other, in mm: {pair: {time: depth}}"""
    import weapon as wp
    w=wp.get(dict(men=men)); X=model(len(men),w); D=mj.MjData(X); T=Track(men,w); ts=np.arange(0,(T.T-1)*sub+1)/sub; q=T.at(ts); g=[X.geom(i).name for i in range(X.ngeom)]; fl=[(i,x) for i,x in enumerate(g) if x[1]=='.']; P=[]; part=lambda x:x[2:].rsplit('.',1)[0] if x[-2:] in('.R','.L') else x[2:]
    for n,(i,a) in enumerate(fl):
        for j,b in fl[n+1:]:
            if a[0]!=b[0] or not(frozenset((part(a),part(b))) in NEXT and (a[-2:]==b[-2:] or a[-2:] not in('.R','.L') or b[-2:] not in('.R','.L') or part(a)==part(b)=='yoke' or part(a)==part(b)=='hand')): P.append((i,j))
    P=np.array(P); rad=X.geom_rbound; ft=np.zeros(6); o={}
    for k,t in enumerate(ts):
        put(X,D,q,k); mj.mj_kinematics(X,D); x=D.geom_xpos
        for i,j in P[np.linalg.norm(x[P[:,0]]-x[P[:,1]],axis=1)<rad[P[:,0]]+rad[P[:,1]]]:
            d=mj.mj_geomDistance(X,D,int(i),int(j),.01,ft)
            if d<-.004: o.setdefault((g[i],g[j]),{})[t]=-d*1000
    return o
def spans(t,lo,fps,gap=2):
    t=np.sort(t); c=np.split(t,np.flatnonzero(np.diff(t)>gap*fps/30)+1); return ', '.join(f'{x[0]/fps*30+lo:.0f}-{x[-1]/fps*30+lo:.0f}' for x in c)
def test(m,deep=15,slack=1.5):
    lo,fps=m['trim'][0],m['fps']; o=[]; v={}; st=fps//30; at=lambda j:f'clip {j/fps*30+lo:.0f}'
    for (a,b),d in through(m['men'],max(1,120//fps)).items():
        w=max(d.values())
        if w>deep: o.append((w/8,f'THROUGH {a} and {b}: {w:.0f} mm at {at(max(d,key=d.get))} ({spans(np.array(list(d)),lo,fps)})'))
    for i,M in enumerate(m['men']):
        who='AB'[i]; g=lambda k:np.array([r[k] for r in M],float)
        for n,(a,b,l) in BONE.items():
            for s in 'RL':
                e=np.abs(np.linalg.norm(g(b+s)-g(a+s),axis=1)-l)*1000
                if e.max()>4: o.append((e.max()/4,f'BONE    {who}.{n}.{s} {e.max():.0f} mm too long or short at {at(e.argmax())}'))
        for j,s in enumerate('RL'):
            low=np.minimum(g('an'+s)[:,2]-ANKLE_Z,g('to'+s)[:,2]-(ANKLE_Z-.05))*-1000; a=g('an'+s); e=np.linalg.norm(np.diff(a[::st],axis=0),axis=1)*100
            if e.max()>24: o.append((e.max()/24,f'FAST    {who}.foot.{s} moves {e.max():.0f} cm in a frame at {at(e.argmax()*st)}'))
        e=sway(tensors(M)).numpy()*100; v[who+'.sway']=(e.min(),e.max()); k=6*st; f=np.array([g('an'+s) for s in 'RL']); quiet=(np.linalg.norm(np.gradient(f,axis=1),axis=-1).max(0)*st<.012)&(np.linalg.norm(np.gradient(g('pel'),axis=0),axis=1)*st<.02); e=np.where(quiet,e,0); e=np.array([e[t:t+k].min() for t in range(max(1,len(e)-k+1))])
        if e.max()>11: o.append((e.max()/11,f'FALLS   {who} stands with his weight {e.max():.0f} cm beside his feet at {at(e.argmax())} ({spans(np.flatnonzero(e>11),lo,fps)})'))
        for n,x in joints(M).items():
            k=n.split('.')[0]; w=f'{who}.{n}'; v[w]=(np.nanmin(x),np.nanmax(x)); u=UNIT.get(k,'degrees')
            if k in LIMIT:
                a,b=LIMIT[k]; e=np.nan_to_num(np.maximum(x-b,a-x),nan=-1); j=e.argmax()
                if e[j]>(slack if u=='degrees' else .5): o.append((e[j]/8,f'RANGE   {w} {x[j]:.0f} {u} at {at(j)}, possible {a} to {b} ({spans(np.flatnonzero(e>0),lo,fps)})'))
            if k in SPEED:
                y=np.nan_to_num(np.abs((x[st:]-x[:-st]+180)%360-180)); j=y.argmax()
                if y[j]>SPEED[k]: o.append((y[j]/SPEED[k],f'FAST    {w} turns {y[j]:.0f} degrees in a frame at {at(j)}, possible {SPEED[k]} ({spans(np.flatnonzero(y>SPEED[k]),lo,fps)})'))
    from grip import held; o+=[(9,f'{x} ({chr(65+i)})') for i,M in enumerate(m['men']) for x in held(M)]
    return [x for _,x in sorted(o,reverse=True)],v
if __name__=='__main__':
    for a in [a for a in sys.argv[1:] if a!='all']:
        f=Path(a) if a.endswith('.json') else WORK/a/'physics.json'; f=f if f.exists() else f.with_name('motion.json'); m=json.load(open(f)); o,v=test(m); print(f"{m['name']}: "+('body possible' if not o else f'{len(o)} faults')); print(''.join(f'   {x}\n' for x in o),end='')
        if 'all' in sys.argv: print('   '+', '.join(f'{k} {a:.0f}..{b:.0f}' for k,(a,b) in v.items()))
