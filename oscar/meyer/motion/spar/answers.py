import sys; from clash import *
import time; torch.set_num_threads(3); late,gap=float(sys.argv[1]),float(sys.argv[2])
G=[g for g in J['acts']['thrust']]; ACT=[a for a in J['acts'] if a!='back']; yaws=[-40,-30,-20,-10,0,10,20,30,40]; reach=np.load(D+'reach.npy')[:,:,[1.8,2.1,2.4,2.7,3.0].index(gap)].reshape(26,len(ACT),26,9)
def turn(p,y):
    c,s=np.cos(np.radians(y)),np.sin(np.radians(y)); return np.stack([p[...,0]*c+p[...,2]*s,p[...,1],-p[...,0]*s+p[...,2]*c],-1).astype('f4')
def best(o):
    ok=np.where(o>=0)[0]; return yaws[min(ok,key=lambda i:abs(yaws[i]))] if len(ok) else None
def answers(h):
    out={('stand',):[]}
    for a in ACT+['back']: out[(a,)]=J['acts'][a][h]
    for n,m in M.items():
        if m['from']==h and m['to']!=h and not n.endswith('-back'): out[('to',m['to'])]=[n]
    return out
rows={}
def get(names,h=None):
    k=tuple(names) or h
    if k not in rows:
        if names: rows[k]=row(names)
        else: rows[k]=dict(p=np.repeat(clip(next(n for n in M if M[n]['from']==h))[0][:1],T,0).astype('f4'),strike=np.zeros(T,bool))
    return rows[k]
t0=time.time(); jobs=[]
for ig,g in enumerate(G):
    for ih,h in enumerate(G[:13]):
        for ia,a in enumerate(ACT):
            y=best(reach[ig,ia,ih])
            if y is None: continue
            for r,names in answers(h).items(): jobs.append((g,a,y,h,r,names))
import random; random.seed(1)
if len(jobs)>24000:
    pairs=sorted({(j[0],j[3]) for j in jobs}); keep=set(random.sample(pairs,int(len(pairs)*24000/len(jobs)))); jobs=[j for j in jobs if (j[0],j[3]) in keep]
res=[]; F=int(round(late*FPS))
for k in range(0,len(jobs),600):
    z=jobs[k:k+600]; n=len(z); A=[get(J['acts'][j[1]][j[0]]) for j in z]; B=[get(j[5],j[3]) for j in z]
    x=clash(torch.tensor(np.stack([turn(a['p'],j[2]) for a,j in zip(A,z)])),torch.tensor(np.stack([b['p'] for b in B])),torch.tensor(np.stack([a['strike'] for a in A])),torch.tensor(np.stack([b['strike'] for b in B])),torch.full((n,),gap),torch.full((n,),F))
    end=torch.minimum(torch.minimum(x['a'],x['b']),torch.full((n,),T-1)); i=torch.arange(T)[None]; close=torch.where(i<=end[:,None],x['near'],9.).amin(1); res.append(torch.stack([x['a'],x['b'],x['pa'],x['pb'],x['meet'],(close*1000).long(),x['weak']],1))
res=torch.cat(res).numpy(); import pickle; pickle.dump(([j[:5] for j in jobs],res),open(D+f'duel-{late}-{gap}.pkl','wb')); print(late,gap,len(jobs),round(time.time()-t0),'s')
