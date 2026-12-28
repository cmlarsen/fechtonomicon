"""live.py FILE ... [SECONDS] : the poses that Stage's Spar tab showed (written by stage/spar/test/dump.gd) as men for human.py and sheet.py, checked piece by piece with human.test. FILE is without .bin"""
import json,sys,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import human
from body import *
UP=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); HEADC=.742; HEADJ=.635
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def men(path):
    a=json.load(open(path+'.json')); n=a['names']; x=np.fromfile(path+'.bin',np.float32).reshape(-1,2,len(n),12).astype(float); return [[man({k:(x[t,i,j,:9].reshape(3,3),x[t,i,j,9:]) for j,k in enumerate(n)}) for t in range(len(x))] for i in range(2)],a
def man(B):
    R=lambda k:B[k][0]; p=lambda k:B[k][1]; r=dict(Rpel=R('hips')@UP.T,pel=p('hips'),neck=p('neck'),headj=p('head'),Rhead=R('head')@UP.T,Rs=R('feder'),cross=p('feder')); r['Rsp']=[R(k)@UP.T for k in('waist','ribs','chest')]; r['Jsp']=[p(k) for k in('waist','ribs','chest')]; r['Rch']=r['Rsp'][2]
    r['head']=r['headj']+r['Rhead'][:,2]*(HEADC-HEADJ); r['tip']=r['cross']+r['Rs'][:,2]*.96; r['pommel']=r['cross']-r['Rs'][:,2]*.325; r['lf']=[]
    for s,sg in(('R',-1),('L',1)):
        d=unit((np.array(SHO)-np.array(CLAV))*[sg,1,1]); x=unit(np.cross(d,[0,0,1.])); F=np.stack([x,d,np.cross(x,d)],1); r['Rcl'+s]=R('clavicle.'+s)@F.T; r['cl'+s]=p('clavicle.'+s); r['sh'+s]=p('upper_arm.'+s); r['el'+s]=p('forearm.'+s); r['wr'+s]=p('hand.'+s); r['Rh'+s]=R('hand.'+s); r['ha'+s]=r['wr'+s]+r['Rh'+s][:,1]*.085
        L=R('upper_arm.'+s); r['en'+s]=np.cross(L[:,0],L[:,1]); r['hi'+s]=p('thigh.'+s); r['kn'+s]=p('shin.'+s); r['an'+s]=p('foot.'+s); L=R('thigh.'+s); r['kp'+s]=-np.cross(L[:,0],L[:,1])
        f=np.cross([0,0,1.],R('foot.'+s)[:,0]); f[2]=0; f=unit(f); r['ft'+s]=f; r['fx'+s]=R('foot.'+s)[:,0]; r['lf'].append(math.atan2(-R('foot.'+s)[2,1],R('foot.'+s)[2,2])); r['to'+s]=p('toes.'+s)+f*(.15-.118)+[0,0,-(.05-.0535)]
    return {k:([np.array(a).tolist() for a in v] if isinstance(v,list) else v.tolist()) for k,v in r.items()}
if __name__=='__main__':
    long=float(next((a for a in sys.argv[1:] if a.replace('.','').isdigit()),4))
    for f in [a for a in sys.argv[1:] if not a.replace('.','').isdigit()]:
        M,a=men(f); n=int(long*60)
        for t in range(0,len(M[0])-30,n):
            o,_=human.test(dict(men=[m[t:t+n+2] for m in M],fps=60,trim=[0,0])); w=a['words'][t:t+n]
            for x in o: print(f'{Path(f).name} {t/60:5.1f}s {x}')
        print(f'{Path(f).name} {len(M[0])/60:.0f} s checked')
