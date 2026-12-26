from clash import *
import time,collections
G=[g for g in J['acts']['thrust']]; ACT=[a for a in J['acts'] if a!='back']
att={(g,a):row(J['acts'][a][g]) for g in G for a in ACT}
hold={}
for g in G:
    n=next(n for n in M if M[n]['from']==g); hold[g]=np.repeat(clip(n)[0][:1],T,0).astype('f4')
keys=[(g,a,h) for g in G for a in ACT for h in G]; none=torch.zeros(1000,T,dtype=torch.bool)
A=torch.tensor(np.stack([att[g,a]['p'] for g,a,h in keys])); B=torch.tensor(np.stack([hold[h] for g,a,h in keys])); S=torch.tensor(np.stack([att[g,a]['strike'] for g,a,h in keys]))
yaws=[-40,-30,-20,-10,0,10,20,30,40]; gaps=[1.8,2.1,2.4,2.7,3.0]; out=np.full((len(keys),len(yaws),len(gaps)),-1,np.int8); t0=time.time()
for iy,y in enumerate(yaws):
    c,s=np.cos(np.radians(y)),np.sin(np.radians(y)); Y=torch.stack([A[...,0]*c+A[...,2]*s,A[...,1],-A[...,0]*s+A[...,2]*c],-1)
    for ig,gap in enumerate(gaps):
        for k in range(0,len(keys),1000):
            n=len(keys[k:k+1000]); r=clash(Y[k:k+1000],B[k:k+1000],S[k:k+1000],none[:n],torch.full((n,),gap),torch.zeros(n,dtype=torch.long)); o=torch.where(r['a']<T,r['pa'],torch.where(r['raw_a']<T,-2,-1)); out[k:k+1000,iy,ig]=o.numpy()
np.save(D+'reach.npy',out); print(time.time()-t0,'s')
K=np.array([(G.index(g),ACT.index(a),G.index(h)) for g,a,h in keys])
print('share that lands at the best yaw; rows gap', gaps)
for i,a in enumerate(ACT):
    o=out[K[:,1]==i]>=0; print('%-10s'%a,(o.any(1)).mean(0).round(2),' best single yaw per gap',[yaws[j] for j in o.mean(0).argmax(0)],' head:',np.isin(out[K[:,1]==i],[PARTS.index('head')]).any(1).mean(0).round(2))
print('openings: share of the 8 strokes (best yaw) that reach each waiting guard at 2.4, and share that the sword stops')
for j,h in enumerate(G[:13]):
    o=out[K[:,2]==j][:,:,2]; print('%-16s %.2f'%(h,(o>=0).any(1).mean()),{a:round(float((out[(K[:,2]==j)&(K[:,1]==i)][:,:,2]>=0).any(1).mean()),2) for i,a in enumerate(ACT)})
