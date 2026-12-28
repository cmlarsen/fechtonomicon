"""blender -b --factory-startup -P guards/man.py -- man glb : the figure for the guard page. Reads work/flow/stations.json, writes work/flow/man/man.glb (standing in the first guard) and work/flow/man/fingers.json: how the fingers lie in every guard, seen from the hand."""
import json,os,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); MOT=os.path.dirname(HERE); W=os.environ.get('OSCAR_FLOW_WORK',os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work'))+'/flow'); S={k:v['pose'] for k,v in json.load(open(W+'/stations.json')).items()}; first=next(iter(S)); os.makedirs(W+'/man',exist_ok=True)
wk='messer' if S[first].get('hL')=='free' else 'feder'
json.dump(dict(name='man',weapon=wk,fps=30,trim=[0,1],men=[[S[first]]*2]),open(W+'/man/motion.json','w')); os.environ['OSCAR_WORK']=W; __file__=MOT+'/anim.py'; exec(compile(open(__file__).read(),__file__,'exec'))
o={}
for k,p in S.items():
    T=g['target'](p); o[k]={}
    for s in 'RL':
        inv=np.linalg.inv(T['hand.'+s])
        for n,m in T.items():
            if n.endswith('.'+s) and n.split('.')[0] in(*g['FING'],'thumb','palm'): o[k][n]=np.round(inv@m,6)[:3].tolist()
json.dump(o,open(W+'/fingers.json','w')); print('FINGERS',first,len(o[first]),sorted(o[first])[:8])
