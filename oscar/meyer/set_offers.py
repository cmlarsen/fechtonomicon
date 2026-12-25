"""Repaired versions of the two guards the user posed by hand, offered beside them. The user's own stay in edits/ and meyer2; nothing here replaces them until they say so.
Schrankhut_r: the user's pose takes the place of the plate (landmarks, sword and edge are read off it), so that only what a body cannot do is changed.
Schluessel_r: after plate D again. The left hand lies open along the hilt, as drawn: with a closed fist on the pommel no wrist lets the blade rest on the left arm, which Meyer asks for."""
import copy, json, os, numpy as np, set_meyer2 as M
H=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(H+'/sets/meyer2/poses.json')); G={}
r=P['Schrankhut']; g=copy.deepcopy(M.G['Schrankhut']); s=r['s']*np.exp(r['cam'][0]); e=np.radians(10); q=lambda k:(r['cam'][1]+r[k][0],-(r['cam'][2]+r[k][2]*np.cos(e)+r[k][1]*np.sin(e)))
g['px']={k:tuple(float(x*s) for x in q(k)) for k in g['px']}; g.update(tipy=r['tip'][1],tw=10,hy=r['cross'][1],hyw=10,edge=np.array(r['Rs'])[:,0].tolist(),ew=8)
for k in('ground','cross','aw','hw','lean','elhi'): g.pop(k,None)
G['Schrankhut_r']=g; g=copy.deepcopy(M.G['Schluessel']); g['px']['elR']=(223,291); G['Schluessel_r']=dict(g,hands=('handshake','loose'),near='L',hy=-.12,hyw=6,tipy=-.25,tw=6,ew=12)
