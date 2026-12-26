import sys; sys.argv=sys.argv[:1]+['set:lefty','warm']
import json, numpy as np, solve as S, variants as V, set_lefty as Y
H=S.H; D={}; P={}; worst=(0,'')
for n in Y.NAMES:
    g,p,r,_,_=Y.source(n); k=n+'_lefty'; air=[g.get('air',{}).get(x,0) for x in 'RL']
    D[k]=V.mirror(S,dict(p=list(p),air=air,bend=[[0,0,0]]*3,headturn=[0,0,0]))['p']; P[k]=S.dump(k,*S.report(k,np.array(D[k])))
    for a in('pel','neck','head','shR','shL','elR','elL','wrR','wrL','haR','haL','knR','knL','anR','anL','toR','toL','cross','tip','pommel'):
        worst=max(worst,(float(np.linalg.norm(np.array(P[k][Y.other(a)])*[-1,1,1]-np.array(r[a]))*1000),k+' '+a))
    worst=max(worst,(float(np.linalg.norm(np.array(P[k]['Rs'])[:,0]*[-1,1,1]-np.array(r['Rs'])[:,0])*113),k+' edge'))
for f,x in(('params',D),('poses',P),('flips',{n:False for n in Y.G})): json.dump(x,open(f'{H}/{f}.json','w'))
print(len(D),'left-handed poses; largest difference from the exact mirror image, mm:',round(worst[0],3),worst[1])
