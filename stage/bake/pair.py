"""pair.py WORK NAME ... : an exchange of two men from the model that anim.py makes of it (WORK/NAME/NAME.glb, `anim.py -- NAME glb`) and its impacts (physics.json) as bake/in/NAME.json, 30 poses a second."""
import json,struct,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro,Slerp
HERE=Path(__file__).resolve().parent; FPS=30; WIDE=dict(SCALAR=1,VEC3=3,VEC4=4)
def pair(work,name):
    b=(work/name/f'{name}.glb').read_bytes(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); data=b[28+n:]
    def read(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k=WIDE[a['type']]; return np.frombuffer(data,'<f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).astype(float)
    nodes=j['nodes']; under=lambda i:[i,*(y for c in nodes[i].get('children',[]) for y in under(c))]; anim=j['animations'][0]; tracks={}
    for c in anim['channels']: s=anim['samplers'][c['sampler']]; tracks[c['target']['node'],c['target']['path']]=(read(s['input'])[:,0],read(s['output']))
    t0=min(t[0] for t,_ in tracks.values()); length=max(t[-1] for t,_ in tracks.values())-t0; frames=round(length*FPS)+1; at=t0+np.arange(frames)/FPS; men=[]
    for rig in j['scenes'][0]['nodes']:
        bones={}
        for i in under(rig):
            m=nodes[i]
            if (i,'rotation') not in tracks or m['name'][:5] in('pole_','ctrl_'): continue
            t,q=tracks[i,'rotation']; u,p=tracks[i,'translation']; x=at.clip(t[0],t[-1]); q=q[:1] if np.ptp(q,0).max()<1e-6 else Slerp(t,Ro.from_quat(q))(x).as_quat(); p=p[:1] if np.ptp(p,0).max()<1e-6 else np.stack([np.interp(at,u,p[:,k]) for k in range(3)],1); bones[m['name']]=dict(q=np.round(q,5).ravel().tolist(),p=np.round(p,5).ravel().tolist())
        men.append(dict(bones=bones,root=np.eye(4).ravel().tolist()))
    hits=[dict(t=e['t'],kind=e['kind'],n=round(e['impulse'],2),at=e['at'],parts=e['parts']) for e in json.load(open(work/name/'physics.json'))['impacts']]; json.dump(dict(id=name,fps=FPS,frames=frames,length=round(length,4),impacts=hits,men=men),open(OUT/f'{name}.json','w')); print(name,frames,'frames',[(e['t'],e['kind']) for e in hits])
OUT=HERE/'in'
if __name__=='__main__': [pair(Path(sys.argv[1]),x) for x in sys.argv[2:]]
