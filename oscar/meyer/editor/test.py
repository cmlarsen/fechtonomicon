"""Does the editor's JavaScript agree with the solver? All figures, plus the same figures with random turns of spine and head and lifted feet. Needs node.   test.py"""
import sys,os; E=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,E)
import server as V, numpy as np, json, subprocess, copy
sys.path.insert(0,V.H+'/tools'); import balance as B
from frames import frames, BONES
rng=np.random.default_rng(0); cases=[]
for g in V.info():
    for it in g['items']:
        for m in V.figure(it['id'])['men']:
            cases.append(m); m=copy.deepcopy(m); m['air']=[.02,0]; m['bend']=rng.normal(0,.15,(3,3)).tolist(); m['headturn']=rng.normal(0,.2,3).tolist(); o_=dict(zip(V.S.N,np.cumsum([0,*V.S.N.values()]))); d=rng.normal(0,.02,len(m['p'])); d[o_['phi']:o_['tau']+2]=0; m['p']=(np.array(m['p'])+d).tolist(); m['p'][-1]=.4; cases.append(m)
js="const K=require('%s/kin.js'),c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(m=>{const r=K.fk(m),f=K.frames(r),b=K.balance(m,r);delete r.C;return{r,f,com:b.com,margin:b.margin,w:['R','L'].map(s=>K.wrist(r,s)),px:K.project(m,r.elR)}})))"%E
out=json.loads(subprocess.run(['node','-e',js],input=json.dumps(cases),capture_output=True,text=True,check=True).stdout); w={}
def up(k,v,n): w[k]=max(w.get(k,(0,'')),(float(v),n))
for m,o in zip(cases,out):
    n=m['name']; r=V.solved(n,m)
    for k in o['r']:
        if k in r and k not in('lf',): up('joints',np.abs(np.array(o['r'][k],float)-np.array(r[k],float)).max(),n+' '+k)
    F=frames(r)
    for b in BONES: up('bones',max(np.abs(np.array(o['f'][b]['R'])-F[b][:3,:3]).max(),np.abs(np.array(o['f'][b]['p'])-F[b][:3,3]).max()),n+' '+b)
    g=V.G[n]; up('mass',np.abs(np.array(o['com'])-B.com(r)).max(),n)
    if not any(m['air']): up('margin',abs(o['margin']-B.margin(r,g['air0'])[0]),n)
    q=V.S.split(np.array(m['p'])); up('picture',np.abs(V.S.proj(g,q,np.array(r['elR']))*[1,-1]/g['k']-o['px']).max(),n)
    for s,sg,i in(('R',-1,0),('L',1,1)): a=np.degrees(V.S.wristangles({k:np.array(x) for k,x in r.items() if k[:2] in('wr','el','en','sh','Rh')},s,sg)[:3]); up('wrist',np.abs(a-[o['w'][i][k] for k in('flex','side','turn')]).max(),n+s)
print(len(cases),'figures'); [print(f'{k:8s} worst {v:.2e} ({n})') for k,(v,n) in w.items()]; sys.exit(any(v>1e-3 for v,_ in w.values()))
