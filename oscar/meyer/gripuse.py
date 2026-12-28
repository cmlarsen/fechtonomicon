"""The fitted grips (grip_hands.json, gripfit.py) for the solver and for Blender: where the hand sits on the sword at any tilt.
Right hand: 'handshake' (default), 'thumb', 'hammer'. Left hand: 'pommel' (default), 'blade' (half-sword), 'loose' (the pommel grip, able to open and lie back along the hilt below 11 degrees; motions only). Which pose uses which: GRIP below."""
import json,os,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); _L=json.load(open(HD+'/grip_hands.json')); unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
THUMB=('Wechsel','MA_Schielhauw_A','MA_ZwerchCircle_A')      # thumb over the cross on the flat of the blade: only where the plate clearly shows it (user, 15 December 2026)
RANGE=dict(handshake=(31,20,45),thumb=(30,17,42),hammer=(10,2,18),pommel=(28,11,45),blade=(10,2,24),loose=(28,-41,45))      # tilt: wanted, least, most
_T={}
for _g,_d in _L.items():
    if _g=='loose': _d={**{k:x for k,x in _L['pommel'].items() if int(k)>10},**_d}
    k=sorted(_d,key=int); _T[_g]=(np.array([float(x) for x in k]),np.array([np.r_[_d[x]['C'],_d[x]['ax'],_d[x]['edge'],_d[x]['cross']] for x in k]),[_d[x]['pose'] for x in k])
def _at(g,tau):
    K,X,P=_T[g]; t=min(max(np.degrees(tau),K[0]),K[-1]); i=min(max(int(np.searchsorted(K,t))-1,0),len(K)-2); return i,(t-K[i])/(K[i+1]-K[i]),X,P
def place(g,tau,side):
    """Handle centre, axis toward the point (blade: toward the thumb), true edge in this hand's space, and the hand's place on the sword (metres from the cross; blade: 0)."""
    i,f,X,_=_at(g,tau); x=X[i]*(1-f)+X[i+1]*f; m=np.array([-1. if side=='R' else 1,1,1]); C=x[:3]*m; a=unit(x[3:6])*m; e=x[6:9]*m; e=unit(e-a*(e@a)); return C,a,e,(x[9] if g in('pommel','loose') else 0. if g=='blade' else -x[9])
FREE_HAND=dict(index=[0.28,0.35,0.20,0.06],middle=[0.32,0.40,0.22,0.0],ring=[0.36,0.44,0.24,-0.04],little=[0.40,0.48,0.26,-0.08],thumb=[-0.25,0.20,0.35,0.12,0.15,0.15],cup=[0.05,0.08],swell=[0.0,0.0])
def fingers(g,tau):
    if g=='free': return {k:list(v) for k,v in FREE_HAND.items()}
    i,f,_,P=_at(g,tau); return {k:(np.array(P[i][k])*(1-f)+np.array(P[i+1][k])*f).tolist() for k in P[i]}
def on_sword(g,tau,phi,side,flip=False):
    """Rotation hand -> sword and wrist position in the sword's frame (origin at the cross, +X true edge, +Z point), without the place of a 'blade' hand. phi: the hand turned round the handle from its fitted roll."""
    C,a,e,z=place(g,tau,side); c,s=np.cos(phi),np.sin(phi); Q=np.array([[c,-s,0],[s,c,0],[0,0,1.]]) if not flip else np.array([[c,-s,0],[-s,-c,0],[0,0,-1.]]); R=Q@np.c_[e,np.cross(a,e),a].T; return R,np.array([0,0,z])-R@C
def assign(G):
    for n,g in G.items(): g['hR'],g['hL']=g.get('hands') or ('thumb' if n in THUMB else 'handshake','blade' if g.get('Lz') else 'pommel'); g.setdefault('kn',(3,0)); g.setdefault('wst',dict(R=1.2,L=1.))
