import json,numpy as np,sys
import torch,fit
"""wr.py NAME ... : wrist angles over time, and how fast the blade rolls"""
for n in sys.argv[1:]:
  for i,M in enumerate(json.load(open(fit.WORK/n/'motion.json'))['men']):
    r={k:torch.tensor(np.array([f[k] for f in M]),dtype=torch.float32) for k in('wrR','elR','shR','RhR','enR','wrL','elL','shL','RhL','enL')}; R=np.array([f['Rs'] for f in M]); d=np.degrees(np.arccos(np.clip((np.einsum('tij,tij->t',R[1:],R[:-1])-1)/2,-1,1)))
    print(n,'AB'[i],'sword turn deg/frame max',d.max().round(),'at',d.argmax())
    for s,sg in(('R',-1),('L',1)): print('  ',s,np.stack([np.degrees(x.numpy()) for x in fit.wrist(r,s,sg)[:3]],1)[::8].round().astype(int).tolist())
