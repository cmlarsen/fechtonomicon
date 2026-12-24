"""lock.py NAME ... [from=F] [to=F] [step=5] : does the technique keep the other man from hitting back? From each of these clip frames on, B leaves the film and strikes at A by the shortest way, while A goes on with his technique. The swords are the simulated ones. Printed per target: `steel` A's sword stops the blow, `HIT` it lands, `far` B cannot reach. Without from/to: from .2 s before A's hit to the end."""
import json,os,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial.transform import Rotation as Ro
from physics import WORK,HERE,simulate,sword,BLADE,UARM,FARM,DT,FPS
from nearer import carry
TARGETS={'head':('head',),'chest':('shR','shL'),'handR':('wrR',),'handL':('wrL',)}
DRIVE,LAST,REACH,LEAST=.22,.34,.35,.12
unit=lambda v:v/np.linalg.norm(v)
def aim(r,T):
    """where the sword must be for its point-end third to go through T: the hilt comes forward as far as the arms reach, the blade turns the shortest way"""
    P,R=np.array(r['cross'],float),np.array(r['Rs'],float); z=R[:,2]; d=T-P; far=np.linalg.norm(d); step=np.clip(far-.72*BLADE,-.10,REACH); Q=P+unit(d)*step
    for _ in range(12):
        over=[np.linalg.norm(Q+np.array(r['wr'+a])-P-np.array(r['sh'+a]))-(UARM+FARM)*.985 for a in 'RL']
        if max(over)<=0: break
        Q=Q+(P-Q)*.2
    y=unit(T-Q); v=np.cross(z,y); s=np.linalg.norm(v); turn=v/s*np.arctan2(s,z@y) if s>1e-6 else np.zeros(3); return Q,turn,np.linalg.norm(T-Q)<BLADE*.99
def blow(job):
    name,A,B,target,f=job; T=np.mean([A[min(len(A)-1,4+int(DRIVE*FPS))][k] for k in TARGETS[target]],0); r0=B[4]; Q,turn,ok=aim(r0,T)
    if not ok: return f,target,'far',0,''
    P=np.array(r0['cross'],float); R=np.array(r0['Rs'],float); out=[]
    for j,r in enumerate(B):
        r=dict(r0) if j>=4 else dict(r)
        if j>4: x=(j-4)/FPS/DRIVE; e=(3*x*x-2*x**3)*1.0 if x<1 else 1+.12*(x-1); carry(r,P+(Q-P)*min(e,1.1),Ro.from_rotvec(turn*e).as_matrix()@R)
        out.append(r)
    _,touch,_=simulate([A,out],settle=.12); flesh=[x for x in touch if x[1]=='flesh' and x[0]>4/FPS and {x[4][:2],x[5][:2]}=={'B:','A.'}]; steel=[x for x in touch if x[1]=='steel' and x[0]>3/FPS and x[4][0]!=x[5][0]]
    J=0; when=None; part=''
    for x in flesh:
        J+=x[2]*DT
        if J>=LEAST and when is None: when=x[0]-4/FPS; part=next(p for p in x[4:6] if p[1]=='.')[2:]
    if when is not None: return f,target,'HIT',when,part
    if steel: w=max(steel,key=lambda x:x[2]); return f,target,'steel',steel[0][0]-4/FPS,next(p for p in w[4:6] if p[0]=='A')[2:].split('_')[0].rstrip('0123456789')
    return f,target,'miss',0,''
def jobs(name,a=None,b=None,step=5):
    J=json.load(open(WORK/name/'physics.json')); st=J['fps']//FPS; lo,hi=J['trim']; men=[[{k:v for k,v in r.items() if k!='bend'} for r in m[::st]] for m in J['men']]; hit=[h['f'][0] for h in json.load(open(HERE/'specs'/f'{name}.json')).get('hit') or [] if h['by']=='A']
    a=a or max(lo+4,(min(hit) if hit else hi-20)-6); b=b or hi; n=4+int(np.ceil(LAST*FPS)); out=[]
    for f in range(a,b+1,step):
        i=f-lo-4; g=lambda m:[m[min(len(m)-1,max(0,i+j))] for j in range(n+1)]
        for t in TARGETS: out.append((name,g(men[0]),g(men[1]),t,f))
    return out
def show(name,res):
    fr=sorted({r[0] for r in res}); D={(r[0],r[1]):r for r in res}; print(name); print('   clip     '+''.join(f'{t:>18}' for t in TARGETS))
    for f in fr:
        c=[]
        for t in TARGETS: _,_,k,w,p=D[f,t]; c.append(f"{k} {p} {w*1000:.0f}ms" if k in('HIT','steel') else k)
        print(f'   {f:<9}'+''.join(f'{x:>18}' for x in c))
    n=[r for r in res if r[2]!='far']; h=sum(r[2]=='HIT' for r in n); print(f"   {h} of {len(n)} blows land; stopped by A's sword {sum(r[2]=='steel' for r in n)}")
if __name__=='__main__':
    o={k:int(v) for k,v in (x.split('=') for x in sys.argv[1:] if '=' in x)}; names=[x for x in sys.argv[1:] if '=' not in x]; J=[j for n in names for j in jobs(n,o.get('from'),o.get('to'),o.get('step',5))]
    with ProcessPoolExecutor(9) as ex: R=list(ex.map(blow,J))
    for n in names: show(n,[r for r,j in zip(R,J) if j[0]==n])
