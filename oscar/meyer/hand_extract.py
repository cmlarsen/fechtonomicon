"""Cuts the left hand out of the MakeHuman base mesh (CC0, see vendor/makehuman_hand_src/LICENSE.ASSETS.md), turns and scales it into Oscar's hand space and writes hand_source.json.
python -I hand_extract.py       Only data is read. Hand space: x radial (thumb side), y distal, z dorsal, wrist at 0, metres."""
import json,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/vendor/makehuman_hand_src/'
KNUCKLE=.0930        # wrist to middle knuckle on Oscar
V=[];F=[];grp=None;CUBE={}
for l in open(S+'base.obj'):
    t=l.split()
    if not t: continue
    if t[0]=='v': V.append([float(a) for a in t[1:4]])
    elif t[0]=='g': grp=t[1]
    elif t[0]=='f':
        f=[int(a.split('/')[0])-1 for a in t[1:]]
        if grp=='body': F.append(f)
        else: CUBE.setdefault(grp,set()).update(f)
V=np.array(V)*.1; V=np.c_[V[:,0],-V[:,2],V[:,1]]
B=json.load(open(S+'rig.default.json')); B=B.get('bones',B); W=json.load(open(S+'weights.default.json'))['weights']
def pos(e): return V[sorted(CUBE[e['cube_name']])].mean(0) if e['strategy']=='CUBE' else V[e['vertex_indices']].mean(0) if e['strategy']=='MEAN' else V[e['vertex_index']]
NAME={'wrist.L':'hand','lowerarm02.L':'arm','lowerarm01.L':'arm'}; FN=('thumb','index','middle','ring','little')
for i in range(1,5): NAME[f'metacarpal{i}.L']='palm.'+FN[i]
for i in range(5):
    for j in range(3): NAME[f'finger{i+1}-{j+1}.L']=f'{FN[i]}.{j+1}'
J={n:(pos(B[b]['head']),pos(B[b]['tail'])) for b,n in NAME.items() if n!='arm'}
w=np.zeros((len(V),len(set(NAME.values())))); names=sorted(set(NAME.values())); tot=np.zeros(len(V))
for b,l in W.items():
    for i,a in l: tot[i]+=a
    if b in NAME:
        for i,a in l: w[i,names.index(NAME[b])]+=a
o=J['hand'][0]; y=J['middle.1'][0]-o; s=KNUCKLE/np.linalg.norm(y); y/=np.linalg.norm(y); x=J['index.1'][0]-J['little.1'][0]; x-=y*(x@y); x/=np.linalg.norm(x); R=np.c_[x,y,np.cross(x,y)].T
P=(V-o)@R.T*s; keep=[f for f in F if all(P[i,1]>-.040 and np.linalg.norm(P[i])<.3 and P[i,1]<.3 and abs(P[i,0])<.12 and abs(P[i,2])<.12 for i in f)]
ix=sorted({i for f in keep for i in f}); m={i:k for k,i in enumerate(ix)}; ww=w[ix]; ww[ww.sum(1)<1e-6,names.index("arm")]=1; ww/=ww.sum(1)[:,None]
J={n:[((a-o)@R.T*s).round(6).tolist(),((b-o)@R.T*s).round(6).tolist()] for n,(a,b) in J.items()}
json.dump(dict(source='MakeHuman base mesh hm08, rig default (CC0 1.0), mpfb2 commit 232321450cb8f1090efb30dd70465c6749dc94d6',V=P[ix].round(6).tolist(),F=[[m[i] for i in f] for f in keep],bones=names,W=ww.round(5).tolist(),J=J),open(H+'/hand_source.json','w'))
print('scale',s,'verts',len(ix),'faces',len(keep),'thumb side det',np.linalg.det(R)); [print(n,np.round(a,4),np.round(b,4),'%.4f'%np.linalg.norm(np.subtract(a,b))) for n,(a,b) in J.items()]
