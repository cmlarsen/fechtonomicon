"""Cut the light meshes of the review page (qa/3d, written by build.py with the option mesh3d) into parts that follow the bones, for the pose editor.
make_rig.py      writes editor/rig.json. Run it again after a mesh3d run in which a grip or a body part changed; moved joints alone do not need it.
Nothing is modelled again: for every part it looks for the bone against which the part never moves, over all figures, and reports what is left over."""
import base64, glob, json, os, sys
import numpy as np
E=os.path.dirname(os.path.abspath(__file__)); H=os.path.dirname(E); sys.path.insert(0,H); sys.dont_write_bytecode=True
from body import *
from frames import frames, BONES, unit
raw=lambda s,t:np.frombuffer(base64.b64decode(s),t); b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
m=json.load(open(H+'/qa/3d/model.json')); n=m['n']; tri=raw(m['i'],'<u2').reshape(-1,3).astype(int); PO={}; OFF={}
for p in [H+'/poses.json']+glob.glob(H+'/sets/*/poses.json'): PO.update(json.load(open(p)))
for p in glob.glob(H+'/sets/*/pairs.json'): OFF.update(json.load(open(p)))
V={}
for f in sorted(glob.glob(H+'/qa/3d/*.json')):
    k=os.path.basename(f)[:-5]
    if k=='model': continue
    d=json.load(open(f)); men=[raw(x,'<i2').reshape(-1,3)/1e4 for x in d['men']]
    if len(men)==1: V[k]=men[0]
    else:
        x,y,a=OFF[k]; c,s=np.cos(a),np.sin(a); V[k+'_A']=men[0]; V[k+'_B']=(men[1]-[x,y,0])@np.array([[c,-s,0],[s,c,0],[0,0,1]])      # B back into his own space
names=[k for k in V if k in PO]; P=np.array([V[k] for k in names]); FR=[frames(PO[k]) for k in names]
L=np.array([[(P[i]-FR[i][b][:3,3])@FR[i][b][:3,:3] for b in BONES] for i in range(len(names))])      # figure, bone, vertex, xyz
med=np.median(L,0); err=np.sqrt(np.median(((L-med)**2).sum(-1),0))       # bone, vertex: how far it wanders against each bone
# parts: connected triangles, with points in the same place joined
up=np.arange(n)
def root(x):
    while up[x]!=x: up[x]=up[up[x]]; x=up[x]
    return x
key={}
for i,v in enumerate(map(tuple,np.round(P[0],4))): up[root(i)]=root(key.setdefault(v,i))
for a,b,c in tri: up[root(b)]=root(a); up[root(c)]=root(a)
part=np.array([root(i) for i in range(n)]); bone=np.zeros(n,int); w2=np.zeros(n); bone2=np.zeros(n,int); loc=np.zeros((n,3)); soft=[]
bi=BONES.index; left=0
for r in np.unique(part):
    k=np.where(part==r)[0]; e=err[:,k].mean(1); b=int(e.argmin()); bone[k]=bone2[k]=b; loc[k]=med[b][k]; name=BONES[b]; res=np.sqrt(((L[:,b][:,k]-med[b][k])**2).sum(-1)).max()
    if name[:4] in('hand','foot','toes') and res>2e-3:
        s=name[-1]
        if name[:4]=='hand': soft.append((s,k)); continue
        # foot: one skin over two bones, the share of each from the figures with the heel up
        f,t='foot.'+s,'toes.'+s; i_='RL'.index(s); flat=[i for i,q in enumerate(names) if abs(PO[q]['lf'][i_])<.02]; bent=[i for i,q in enumerate(names) if PO[q]['lf'][i_]>.2]
        q=np.median(L[flat][:,bi(f)][:,k],0); A=[];B=[]
        for i in bent:
            a=q@FR[i][f][:3,:3].T+FR[i][f][:3,3]; c=(q-[0,TOE_Y,TOE_Z])@FR[i][t][:3,:3].T+FR[i][t][:3,3]; A.append(c-a); B.append(P[i][k]-a)
        A,B=np.array(A),np.array(B); w=np.clip((A*B).sum((0,2))/np.maximum((A*A).sum((0,2)),1e-9),0,1); near=np.linalg.norm(A,axis=2).max(0)<1e-3; w[near]=0; bone[k]=bi(f); bone2[k]=bi(t); w2[k]=w; loc[k]=q; res=np.linalg.norm(A*w[None,:,None]-B,axis=2).max(); name='foot+toes.'+s
    left=max(left,res); print(f'{name:14s} {len(k):5d} points, at most {res*1000:.1f} mm off')
# hands: their own shape in every figure (the skin is pressed against the sword); only the stub behind the wrist follows the forearm
hands={}; stub={q:[(FR[i]['hand.'+s][:3,:3].T@unit(FR[i]['forearm.'+s][:3,3]-FR[i]['hand.'+s][:3,3])).round(5).tolist() for s in 'RL'] for i,q in enumerate(names)}; ORD=[]      # stub: where the forearm lay, seen from the hand, when the mesh was made
for s in 'RL': ks=[k for q,k in soft if q==s]; ORD.append(np.concatenate(ks) if ks else np.array([],int))
for s,k in zip('RL',ORD):
    b=bi('hand.'+s); bone[k]=bone2[k]=b; y=np.median(L[:,b][:,k,1],0); t=np.clip((.014-y)/.026,0,1); w2[k]=t*t*(3-2*t)
    for i,q in enumerate(names): hands.setdefault(q,[]).append(b64(np.round(L[i,b][k]*2e4),'<i2'))
json.dump(dict(n=n,i=m['i'],k=m['k'],f=m['f'],bones=BONES,bone=b64(bone,'u1'),bone2=b64(bone2,'u1'),w2=b64(np.round(w2*255),'u1'),loc=b64(loc,'<f4'),hands=[k.tolist() for k in ORD],hand=hands,stub=stub),open(E+'/rig.json','w'))
print(len(names),'figures,',n,'points; hands',[len(k) for k in ORD],'| rigid parts at most %.1f mm off'%(left*1000),'|',os.path.getsize(E+'/rig.json')//1024,'kB')
