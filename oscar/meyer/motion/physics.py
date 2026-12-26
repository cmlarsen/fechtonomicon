"""physics.py NAME ... : the swords as solid, springy steel. Reads work/NAME/motion.json (the fit), lets two simulated swords follow it in hands that give, and writes work/NAME/physics.json: 120 poses a second, the bend of the blades and every impact."""
import json,math,os,sys,time
import numpy as np, mujoco as mj
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation as Ro,RotationSpline,Slerp
from clash import *
import weapon as wp
from nearer import apply
from limbs import solve
WORK=Path(os.environ.get('OSCAR_WORK',CACHE/'work')); DT=1/9600; SLOW=10; FPS=30; OUT=120
KP,KD,KR,KRD=3500.,150.,170.,7.5; FIRM=3.
STEEL=7850.; YOUNG=3.9e11
ROT=['Rpel','Rch','Rhead','Rs','RclR','RclL','RhR','RhL']; UNIT=['enR','enL','ftR','ftL','kpR','kpL']
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def section(a,b,w=None):
    w=w or wp.get(None); z,wd,t=np.array(w['rows']).T; k=np.linspace(a,b,9); wd,t=np.interp(k,z,wd).mean(),np.interp(k,z,t).mean(); return 2*wd,2*t*.87
def limb(S,W,a,b,n):
    v=W-S; d=np.linalg.norm(v,axis=-1,keepdims=True); u=v/d; e=np.minimum(d,(a+b)*.9995); c=np.clip((a*a+e*e-b*b)/(2*a*e),-1,1); n=unit(n-u*(n*u).sum(-1,keepdims=True)); return S+a*(c*u+np.sqrt(1-c*c)*n),n
class Dense:
    """the fitted motion of one man at any time (seconds)"""
    def __init__(s,M):
        t=np.arange(len(M))/FPS; s.end=t[-1]; M=[spine(r) for r in M]; g=lambda k:np.array([r[k] for r in M],float); s.M=M
        feet={'anR','anL','toR','toL','tau','phi','lf'}; s.p={k:(PchipInterpolator if k in feet else CubicSpline)(t,g(k)) for k in M[0] if k not in ROT and k not in('Rsp','Jsp','hR','hL')}
        s.R={k:RotationSpline(t,Ro.from_matrix(g(k))) for k in ROT}; J=np.array([r['Rsp'] for r in M]); s.J=[RotationSpline(t,Ro.from_matrix(J[:,i])) for i in range(3)]; s.Jp=CubicSpline(t,np.array([r['Jsp'] for r in M]))
    def __call__(s,t):
        t=np.clip(t,0,s.end); o={k:f(t) for k,f in s.p.items()}; o.update({k:f(t).as_matrix() for k,f in s.R.items()}); o['Rsp']=np.stack([f(t).as_matrix() for f in s.J],1); o['Jsp']=s.Jp(t)
        for k in UNIT: o[k]=unit(o[k])
        for a in 'RL':
            o['kn'+a],o['kp'+a]=limb(o['hi'+a],o['an'+a],THIGH,SHIN,o['kp'+a]); o['rel'+a]=np.einsum('tji,tjk->tik',o['Rs'],o['Rh'+a]); o['off'+a]=np.einsum('tji,tj->ti',o['Rs'],o['wr'+a]-o['cross']); o['zz'+a]=np.einsum('tji,tj->ti',o['Rs'],o['ha'+a]-o['cross'])
        return o
def sword(o,P,Rs,c=None,w=None):
    """puts the sword of one man at P, Rs and lets the gripping arm(s) follow"""
    w=w or wp.get(None); c=o['cross'] if c is None else c
    o['cross'],o['Rs']=P,Rs; z=Rs[...,2]; o['tip']=P+z*w['blade']; o['pommel']=P-z*w['pommel']
    for a in (('R',) if w['onehand'] else 'RL'): o['Rh'+a]=Rs@o['rel'+a]; o['wr'+a]=P+np.einsum('tij,tj->ti',Rs,o['off'+a]); o['ha'+a]=P+np.einsum('tij,tj->ti',Rs,o['zz'+a]); o['el'+a],o['en'+a]=limb(o['sh'+a],o['wr'+a],UARM,FARM,o['en'+a])
    return o
def rows(o,M):
    n=len(o['cross']); keep=[k for k in M[0] if k not in('hR','hL')]; return [{**{k:np.round(o[k][i],5).tolist() for k in keep},'hR':M[0]['hR'],'hL':M[0]['hL']} for i in range(n)]
def xml(wk=None):
    wk=wk or wp.get(None); oh=wk['onehand']; jts=wk['joints']; bl=wk['blade']; grip_sides=('R',) if oh else 'RL'
    bit=dict(steelA=(1,2|16|32|4|64),steelB=(2,1|4|8|16|64),fleshA=(4,0),armA=(8,0),fleshB=(16,0),armB=(32,0)); d=''.join(f'<default class="{k}"><geom contype="{c}" conaffinity="{a}" {"solref=\'.0006 .55\' solimp=\'.95 .99 .0004\' friction=\'.22 .002 .0001\' priority=\'0\'" if "steel" in k else "solref=\'.004 1.2\' solimp=\'.9 .98 .002\' friction=\'.45 .005 .0001\' priority=\'1\'"}/></default>' for k,(c,a) in bit.items())
    w='<geom name="floor" type="plane" size="0 0 1" contype="64" conaffinity="0" solref=".004 1"/>'; act=''
    for m in 'AB':
        body=body_xml(m)
        for x in 'RL':
            for part in('elbow','forearm'): body=body.replace(f'name="{m}.{part}.{x}" type="mesh" mesh="{part}.{x}" class="flesh{m}"',f'name="{m}.{part}.{x}" type="mesh" mesh="{part}.{x}" class="arm{m}"')
            if x in grip_sides:
                a=body.index(f'<body name="{m}.hand.{x}"'); b=body.index('</body>',a)+7; body=body[:a]+body[b:]
            else:
                body=body.replace(f'name="{m}.hand.{x}" type="mesh" mesh="hand.{x}" class="flesh{m}"',f'name="{m}.hand.{x}" type="mesh" mesh="hand.{x}" class="arm{m}"')
        hands=''.join(f'<body name="{m}.hand.{x}"><inertial pos="0 .05 0" mass=".9" diaginertia=".0012 .0012 .0012"/><geom name="{m}.hand.{x}" type="mesh" mesh="hand.{x}" class="arm{m}"/></body>' for x in grip_sides)
        edge=[0.,*jts,bl]; chain=''; close=''
        for k,(a,b) in enumerate(zip(edge,edge[1:])):
            w_,t_=section(a,b,wk); mass=STEEL*w_*t_*(b-a); boxes=''
            for j,x in enumerate(blade_boxes(wk)):
                if a-1e-6<=x[0]<b-1e-6: boxes+=blade_xml(m,f'{k}_{j}',*x,a)
            L=b-a; I=(mass*(L*L+t_*t_)/12,mass*(L*L+w_*w_)/12,mass*(w_*w_+t_*t_)/12); inert=f'<inertial pos="0 0 {L/2:.5f}" mass="{mass:.5f}" diaginertia="{I[0]:.3e} {I[1]:.3e} {I[2]:.3e}"/>'
            if k==0: strong=(mass,boxes); continue
            wj,tj=section(max(a-.06,0),a+.06,wk); EI=YOUNG*wj*tj**3/12; stiff=EI/((edge[k+1]-edge[k-1])/2)
            chain+=f'<body name="{m}.b{k}" pos="0 0 {a-(edge[k-1] if k>1 else 0):.5f}">{inert}<joint name="{m}.j{k}" type="hinge" axis="1 0 0" stiffness="{stiff:.2f}" damping="{stiff*.0011:.4f}"/>{boxes}'; close+='</body>'
        hilt=wk['hilt_mass']; body+=f'<body name="{m}.feder"><freejoint name="{m}.free"/><inertial pos="0 0 -.08" mass="{hilt+strong[0]:.4f}" diaginertia=".0060 .0070 .0018"/>{hilt_xml(m,wk)}{strong[1]}{hands}{chain}{close}</body>'; w+=body
    return f'<mujoco><option timestep="{DT}" gravity="0 0 0" integrator="implicitfast" cone="elliptic" impratio="3" iterations="30"/><size njmax="800" nconmax="200"/><default>{d}</default><asset>{assets()}</asset><worldbody>{w}</worldbody></mujoco>'
def simulate(men,settle=.5,log=None,hold=None,firm=None,wk=None):
    """firm: (0 or 1, seconds): from then on this man's hands let the sword come to rest instead of springing back"""
    wk=wk or wp.get(dict(men=men)); oh=wk['onehand']; jts=wk['joints']; grip_sides=('R',) if oh else 'RL'
    M=mj.MjModel.from_xml_string(xml(wk)); D=mj.MjData(M); src=[Dense(m) for m in men]; end=src[0].end; N=int(round((end+settle)/DT)); coarse=np.arange(0,N//SLOW+2)*SLOW*DT-settle; Q=[s(coarse) for s in src]; base=[{k:v.copy() for k,v in q.items()} for q in Q]
    fine=np.arange(N+1)*DT-settle; tc=np.clip(fine,0,end); ref=[]
    for s in src:
        P,V,A=(s.p['cross'](tc,k) for k in(0,1,2)); R=s.R['Rs'](tc); q=R.as_matrix(); W,AL=(np.einsum('tij,tj->ti',q,s.R['Rs'](tc,k)) for k in(1,2)); on=((fine>0)&(fine<end))[:,None]; ref.append((P,V*on,A*on,q,W*on,AL*on))
    ids=[]
    for i,m in enumerate('AB'):
        b=M.body(m+'.feder').id; j=M.joint(m+'.free'); ids.append((b,j.qposadr[0],j.dofadr[0],[M.body(f'{m}.hand.{x}').id for x in grip_sides],[M.joint(f'{m}.j{k}').qposadr[0] for k in range(1,len(jts)+1)])); D.qpos[j.qposadr[0]:j.qposadr[0]+3]=ref[i][0][0]; D.qpos[j.qposadr[0]+3:j.qposadr[0]+7]=quat(ref[i][3][0])
    names=[M.geom(k).name for k in range(M.ngeom)]; steel=np.array([1 if ':' in n and n[0]=='A' else 2 if ':' in n else 0 for n in names]); bodies=[(i,b,M.body(f"{'AB'[i]}.{b}").mocapid[0]) for i in(0,1) for b in BONES if not (b in tuple(f'hand.{x}' for x in grip_sides))]
    first=[frames_all(q) for q in Q]; rec=[[],[]]; every=int(round(1/OUT/DT)); pre=int(round(settle/DT)); cf=np.zeros(6); F=np.zeros(N//SLOW+2); touch=[]
    tree=[[b for b in range(M.nbody) if M.body(b).name.startswith(m+'.') and M.body_mocapid[b]<0] for m in 'AB']; mass=[M.body_mass[t].sum() for t in tree]
    for k in range(N+1):
        if k%SLOW==0:
            c=k//SLOW
            for i in(0,1):
                b,q,v,hd,_=ids[i]
                for h,x in zip(hd,grip_sides): M.body_pos[h]=Q[i]['off'+x][c]; M.body_quat[h]=quat(Q[i]['rel'+x][c])
                Pn=D.qpos[q:q+3].copy(); Rn=Ro.from_quat(D.qpos[q+3:q+7][[1,2,3,0]]).as_matrix()
                for x in grip_sides:
                    S=base[i]['sh'+x][c]; W=Pn+Rn@Q[i]['off'+x][c]; E,n=limb(S,W,UARM,FARM,base[i]['en'+x][c]); fr=first[i]; fr['upper_arm.'+x][c]=mat(E-S,n,S); fr['forearm.'+x][c]=mat(W-E,n,E)
            for i,b,j in bodies: m_=first[i][b][c]; D.mocap_pos[j]=m_[:3,3]; D.mocap_quat[j]=quat(m_[:3,:3])
        mj.mj_step1(M,D)
        for i in(0,1):
            b,q,v,_,_=ids[i]; P,V,A,R,W,AL=(x[k] for x in ref[i]); p=D.qpos[q:q+3]; Rn=D.xmat[b].reshape(3,3); vel=D.qvel[v:v+3]; w=Rn@D.qvel[v+3:v+6]
            e=.5*(np.cross(Rn[:,0],R[:,0])+np.cross(Rn[:,1],R[:,1])+np.cross(Rn[:,2],R[:,2]))
            com=D.subtree_com[b]; r=com-p; f=mass[i]*(A+np.cross(AL,r)+np.cross(W,np.cross(W,r))); I=inertia(M,D,tree[i],com)
            force=f+KP*(P-p)+KD*(V-vel); tq=I@AL+np.cross(W,I@W)+np.cross(r,f)+KR*e+KRD*(FIRM if firm and firm[0]==i and k*DT-settle>=firm[1] else 1)*(W-w)
            D.xfrc_applied[b,:3]=force; D.xfrc_applied[b,3:]=tq+np.cross(p-D.xipos[b],force)
        mj.mj_step2(M,D); tot={}
        for j in range(D.ncon):
            c=D.contact[j]; a,b=names[c.geom1],names[c.geom2]
            mj.mj_contactForce(M,D,j,cf)
            if cf[0]>.5: key='steel' if ':' in a and ':' in b else 'flesh' if 'floor' not in a+b else 'floor'; tot.setdefault(key,[]).append((cf[0],c.pos.copy(),a,b))
        if k>=pre:
            for key,L in tot.items(): w=np.array([x[0] for x in L]); s=w.sum(); top=L[w.argmax()]; touch.append((k*DT-settle,key,float(s),(w[:,None]*np.array([x[1] for x in L])).sum(0)/s,top[2],top[3]))
        if (k-pre)%every==0 and k>=pre:
            for i in(0,1): b,q,v,_,jj=ids[i]; rec[i].append(np.r_[D.qpos[q:q+7],D.qpos[jj]])
    return [np.array(r) for r in rec],touch,src
def inertia(M,D,tree,com):
    I=np.zeros((3,3))
    for b in tree: R=D.ximat[b].reshape(3,3); d=D.xipos[b]-com; I+=R@np.diag(M.body_inertia[b])@R.T+M.body_mass[b]*(d@d*np.eye(3)-np.outer(d,d))
    return I
def mat(y,n,p):
    y=unit(y); x=unit(np.cross(-n,y)); m=np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=x,y,np.cross(x,y),p; return m
def frames_all(q):
    T=len(q['cross']); keys=[k for k in q if k[:3] not in('rel','off')and k[:2]!='zz']; F=[frames({k:list(q[k][t]) if k=='lf' else q[k][t] for k in keys}) for t in range(T)]; return {b:np.array([f[b] for f in F]) for b in BONES}
def impacts(touch,quiet=.1,window=.012,least=.15):
    """an impact starts where a contact begins after a pause; its strength is the impulse of the first hundredth of a second"""
    out=[]
    own=lambda x:x[4][0]==x[5][0]
    for key in('steel','flesh'):
        L=[x for x in touch if x[1]==key and not own(x)]; last=-9.; k=0
        while k<len(L):
            t=L[k][0]
            if t-last>quiet and t>quiet:
                W=[x for x in L[k:k+int(window/DT)+5] if x[0]<t+window]; J=sum(x[2] for x in W)*DT; top=max(W,key=lambda x:x[2]); pos=sum(x[2]*x[3] for x in W)/sum(x[2] for x in W); out.append(dict(t=round(t,4),kind=key,impulse=round(J,3),peak=round(top[2]),at=np.round(pos,4).tolist(),parts=[top[4].split('blade')[0]+('blade' if 'blade' in top[4] else ''),top[5].split('blade')[0]+('blade' if 'blade' in top[5] else '')]))
            last=L[k][0]; k+=1
    return sorted([e for e in out if e['impulse']>=least],key=lambda e:e['t'])
def snaps(men,lo):
    """points that change their step by more than a man can within a thirtieth of a second: cm and clip frame"""
    n=OUT//FPS; o=[]
    for i,m in enumerate(men):
        for a,most in(('tip',.36),('elR',.10),('elL',.10),('wrR',.13),('wrL',.13)):
            x=np.array([r[a] for r in m]); q=np.linalg.norm(x[2*n:]-2*x[n:-n]+x[:-2*n],axis=1); k=q.argmax()
            if q[k]>most: o.append(f"{'AB'[i]}.{a} {q[k]*100:.0f} cm at clip {(k+n)/n+lo:.1f}")
    return o
def run(name):
    t0=time.time(); J=json.load(open(WORK/name/'motion.json')); lo=J['trim'][0]; men=J['men']
    spec=json.load(open(HERE/'specs'/f'{name}.json')); wk=wp.get(spec); men=solve(name,apply(men,spec,lo),spec,lo)
    if len(men)<2: json.dump(dict(J,men=[rows(Dense(m)(np.arange((len(m)-1)*OUT//FPS+1)/OUT),m) for m in men],fps=OUT),open(WORK/name/'physics.json','w')); return print(name,'one man, nothing to simulate')
    firm=spec.get('land'); rec,touch,src=simulate(men,firm=firm and ('AB'.index(firm['by']),(firm['at']-lo-1)/FPS),wk=wk); t=np.arange(len(rec[0]))/OUT; out=[]; print(f'{name}: {len(t)} poses, {time.time()-t0:.0f}s')
    for i in(0,1):
        o=src[i](t); P=rec[i][:,:3]; R=Ro.from_quat(rec[i][:,[4,5,6,3]]).as_matrix(); c0,t0_=o['cross'].copy(),o['tip'].copy(); o=sword(o,P,R,w=wk); d=np.linalg.norm(P-c0,axis=1)*100; e=np.linalg.norm(o['tip']-t0_,axis=1)*100; bend=np.cumsum(rec[i][:,7:],1); over=max(float((np.linalg.norm(o['wr'+a]-o['sh'+a],axis=1)-(UARM+FARM)*.9995).max()) for a in 'RL')
        k=e.argmax(); print(f"   {'AB'[i]}: hilt moved {d.mean():.1f} cm, most {d.max():.1f} at clip {t[d.argmax()]*FPS+lo:.0f}; point {e.mean():.1f}, most {e.max():.1f} at clip {t[k]*FPS+lo:.0f}; blade bends up to {np.degrees(np.abs(bend[:,-1]).max()):.0f} deg; arm short by {max(over,0)*1000:.0f} mm")
        r=rows(o,men[i])
        for x,b in zip(r,rec[i][:,7:]): x['bend']=np.round(b,5).tolist()
        out.append(r)
    for x in snaps(out,lo): print('   SNAP',x)
    ev=impacts(touch)
    for e in ev: print(f"   {e['kind']} impact at clip {e['t']*FPS+lo:.1f}: {e['parts'][0]} on {e['parts'][1]}, {e['impulse']:.2f} N s, peak {e['peak']} N")
    first=min((e['t'] for e in ev if e['kind']=='flesh' and {p[:2] for p in e['parts']}=={'A:','B.'}),default=None)
    for e in ev:
        if first is not None and e['t']>=first and {p[:2] for p in e['parts']}=={'B:','A.'}: print(f"   DOUBLE at clip {e['t']*FPS+lo:.1f}: after A's hit B's sword reaches {next(p for p in e['parts'] if p[1]=='.')}")
    extra=dict(weapon=wk['name']) if wk['name']!='feder' else {}
    json.dump(dict(J,men=out,fps=OUT,impacts=ev,joints=wk['joints'],**extra),open(WORK/name/'physics.json','w'))
if __name__=='__main__':
    for n in sys.argv[1:]: run(n)
