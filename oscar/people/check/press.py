"""press.py DUMP PERSON.glb : how deep hands, forearms and sword go into clothes, mask and skin, over every pose of poses.gd."""
import json,struct,sys,numpy as np
from scipy.spatial import cKDTree
D,glb=sys.argv[1:3]; info=json.load(open(D+'/poses.json')); names=info['names']; NB=len(names); at={n:i for i,n in enumerate(names)}
def mats(a): a=np.asarray(a,np.float32).reshape(-1,4,3); return np.concatenate([a[:,:3].transpose(0,2,1),a[:,3][:,:,None]],2)     # n,3,4
rest=mats(info['rest']); poses=mats(np.fromfile(D+'/poses.bin',np.float32)).reshape(-1,NB,3,4); labels=info['labels']
def sq(m): return np.concatenate([m,np.broadcast_to(np.array([[[0,0,0,1]]],m.dtype),(len(m),1,4))],1)
undo=np.linalg.inv(sq(rest))
raw=open(glb,'rb').read(); n=struct.unpack('<I',raw[12:16])[0]; G=json.loads(raw[20:20+n]); blob=raw[28+n:]
KIND={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; WIDE={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(i):
    a=G['accessors'][i]; v=G['bufferViews'][a['bufferView']]; w=WIDE[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(blob,'<'+KIND[a['componentType']],a['count']*w,o).reshape(-1,w)
PART={}; MAT=G['materials']
for nd in G['nodes']:
    if 'mesh' in nd and 'skin' in nd:
        J=np.array([at[G['nodes'][j]['name']] for j in G['skins'][nd['skin']]['joints']]); P,N,B,W=[],[],[],[]
        for pr in G['meshes'][nd['mesh']]['primitives']:
            a=pr['attributes']; P.append(read(a['POSITION'])); N.append(read(a['NORMAL'])); B.append(J[read(a['JOINTS_0'])]); w=read(a['WEIGHTS_0']).astype(float); W.append(w/w.sum(1,keepdims=True))
        for pr,x in zip(G['meshes'][nd['mesh']]['primitives'],zip(P,N,B,W)): PART[nd['name']+':'+MAT[pr['material']]['name']]=list(x)
        PART[nd['name']]=[np.concatenate(x) for x in(P,N,B,W)]
def join(*k): return [np.concatenate([PART[i][j] for i in k]) for j in range(4)]
def posed(part,pose):
    P,N,B,W=part; M=np.einsum('bij,bjk->bik',pose,undo)[:,:3]; T=np.einsum('vk,vkij->vij',W,M[B]); n=np.einsum('vij,vj->vi',T[:,:,:3],N); return np.einsum('vij,vj->vi',T[:,:,:3],P)+T[:,:,3],n/np.linalg.norm(n,axis=1,keepdims=True)
caps=[(c[0],at[c[1]],np.array(c[2:5]),np.array(c[5:8]),c[8]) for c in info['shell'] if 'hand' in c[0] or 'forearm' in c[0]]
f=at['feder']; caps+=[('blade',f,np.array([0,0,0.]),np.array([0,0,1.]),.012),('cross',f,np.array([-.122,0,0]),np.array([.122,0,0]),.009),('grip',f,np.array([0,0,-.29]),np.array([0,0,0.]),.016)]
LIMB=[(at[a+q],at[b+q],r) for q in('.R','.L') for a,b,r in(('forearm','hand',.055),('hand','middle.1',.044),('middle.1','middle.2',.03))]
def give(V,n,pose,slack,own):      # the same sum as stage/outfit/wear.gdshader
    f=at['feder']; T=pose[f]; ends=[(pose[a,:,3],pose[b,:,3],r) for a,b,r in LIMB]+[(T[:,:3]@np.array(a)+T[:,3],T[:,:3]@np.array(b)+T[:,3],r) for a,b,r in(((0,0,-.31),(0,0,.96),.016),((.122,0,0),(-.122,0,0),.012))]; deep=np.zeros(len(V))
    for a,b,r in ends:
        e=b-a; r=r+slack; d=V-a-np.clip((V-a)@e/(e@e),0,1)[:,None]*e; o=np.einsum('ij,ij->i',d,n); w=np.linalg.norm(d-n*o[:,None],axis=1); k=np.clip((o-.09)/.04,0,1); m=np.clip((w-1.3*r)/.05,0,1); deep=np.maximum(deep,(o+np.where(w<.7071*r,np.sqrt(np.maximum(r*r-w*w,0)),1.4142*r-w))*(1-k*k*(3-2*k))*(1-m*m*(3-2*m)))
    return V-n*(deep*(1-own))[:,None]
SLACK={'trousers':.006,'jacket':0.,'shirt':.010,'tunic':0.,'pants':.008,'bib':0.} if 'yield' in sys.argv else {}
def spots(pose):
    X,R,K=[],[],[]
    for k,b,a,c,r in caps:
        u=np.linspace(0,1,max(2,int(np.linalg.norm(c-a)/.012)+1))[:,None]; X.append((a+(c-a)*u)@pose[b,:,:3].T+pose[b,:,3]); R+= [r]*len(u); K+=[k]*len(u)
    return np.concatenate(X),np.array(R),K
SET={'trousers':join('plunder','band'),'jacket':PART['jacket'],'shirt':PART['shirt'],'tunic':PART['tunic'],'pants':PART['pants'],'bib':PART['mask:sewn bib'],'cage':join(*[k for k in PART if k.startswith('mask:') and k!='mask:sewn bib']),'hair':PART['hair'],'skin':PART['body'],'oscar':None}
arms={at[n] for n in names if n.split('.')[0] in('upper_arm','forearm','wrist','hand','clavicle') or n.startswith(('index','middle','ring','little','thumb','palm'))}
for k in('shirt','tunic','skin'):
    P,N,B,W=SET[k]; keep=(W*np.isin(B,list(arms))).sum(1)<.05; SET[k]=[a[keep] for a in SET[k]]
trunk=[(at[c[1]],np.array(c[2:5]),np.array(c[5:8]),c[8]) for c in info['shell'] if c[0] in('chest','body','head','neck') or 'leg' in c[0] and 'thigh' in c[1]]
def oscar(X,R,pose):
    best=np.full(len(X),-1.)
    for b,a,c,r in trunk:
        a=pose[b,:,:3]@a+pose[b,:,3]; c=pose[b,:,:3]@c+pose[b,:,3]; e=c-a; u=np.clip((X-a)@e/max(e@e,1e-9),0,1)[:,None]; best=np.maximum(best,R+r-np.linalg.norm(X-a-e*u,axis=1))
    return best
def one(i):
    pose=poses[i]; X,R,K=spots(pose); K=np.array(K); out={}
    for k,part in SET.items():
        if part is None: ds=oscar(X,R,pose); out[k]={w:float(ds[K==w].max()) for w in WHAT}; continue
        V,n=posed(part,pose)
        if k in SLACK: V=give(V,n,pose,SLACK[k],0.)
        d,j=cKDTree(V).query(X,distance_upper_bound=.35); ok=np.isfinite(d); ds=np.full(len(X),-1.); v=X[ok]-V[j[ok]]; side=np.einsum('ij,ij->i',v,n[j[ok]]); off=np.sqrt(np.maximum(0,d[ok]**2-side**2)); ds[ok]=np.where(off<.05,R[ok]-side,-1.)
        out[k]={w:float(ds[K==w].max()) for w in WHAT}
    return out
WHAT=[]; [WHAT.append(c[0]) for c in caps if c[0] not in WHAT]
if __name__=='__main__':
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as pool: got=pool.map(one,range(len(poses)),chunksize=64)
    print(glb.split('/')[-1],len(got),'poses')
    for k in SET:
        for w in WHAT:
            v=np.array([g[k][w] for g in got]); seen=[]
            if v.max()<.005: continue
            for q in np.argsort(-v):
                if labels[q][0] not in [s[0] for s in seen]: seen.append((labels[q][0],labels[q][1],round(v[q]*1000)))
                if len(seen)==3: break
            print(f"{k:9s}{w:14s} >5mm {100*(v>.005).mean():5.1f}%  >20mm {100*(v>.02).mean():5.1f}%  >40mm {100*(v>.04).mean():5.1f}%  worst",*seen)
    for k in('cage','hair'):
        bad={}
        for g,(m,f) in zip(got,labels):
            v=max(g[k].values())
            if v>.02: bad[m]=max(bad.get(m,0),round(v*1000))
        print('MOVES',k,'more than 20 mm deep:',len(bad),'of',len({m for m,_ in labels}),sorted(bad.items(),key=lambda a:-a[1])[:30])
