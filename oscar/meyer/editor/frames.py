"""World frame of every bone of a solved pose: the same as frames() in build.py, without Blender. kin.js has the same in JavaScript (test.py compares them)."""
import numpy as np
from body import *
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
X,Y,Z=np.eye(3); UP=np.c_[X,Z,-Y]
BONES=['hips','waist','ribs','chest','neck','head']+[f'{b}.{s}' for s in 'RL' for b in('clavicle','upper_arm','forearm','hand','thigh','shin','foot','toes')]+['feder']
def M(R,p): m=np.eye(4); m[:3,:3]=R; m[:3,3]=p; return m
def limb(d,n,kind): y=unit(d); f=np.asarray(n)*(1 if kind=='leg' else -1); x=unit(np.cross(f,y)); return np.c_[x,y,np.cross(x,y)]
def frames(r):
    a=lambda k:np.array(r[k],float); B={}
    B['hips']=M(a('Rpel')@UP,a('pel'))
    for i,n in enumerate(('waist','ribs','chest')): B[n]=M(np.array(r['Rsp'][i])@UP,np.array(r['Jsp'][i]))
    nd=unit(a('headj')-a('neck')); Rn=a('Rch'); hx=unit(a('Rhead')[:,0]*.5+Rn[:,0]*.5); hx=unit(hx-nd*(hx@nd)); B['neck']=M(np.c_[hx,nd,np.cross(hx,nd)],a('neck')); B['head']=M(a('Rhead')@UP,a('headj'))
    for i,s in enumerate('RL'):
        Rc=a('Rcl'+s); d=unit(a('sh'+s)-a('cl'+s)); x=unit(np.cross(d,Rc[:,2])); B['clavicle.'+s]=M(np.c_[x,d,np.cross(x,d)],a('cl'+s))
        S,E,W=a('sh'+s),a('el'+s),a('wr'+s); n=a('en'+s); B['upper_arm.'+s]=M(limb(E-S,n,'arm'),S); B['forearm.'+s]=M(limb(W-E,n,'arm'),E); B['hand.'+s]=M(a('Rh'+s),W)
        P,K,A=a('hi'+s),a('kn'+s),a('an'+s); n=a('kp'+s); B['thigh.'+s]=M(limb(K-P,n,'leg'),P); B['shin.'+s]=M(limb(A-K,n,'leg'),K)
        Rf,Rt=foot_lift(a('ft'+s),(r.get('lf') or [0,0])[i]); B['foot.'+s]=M(Rf,A); B['toes.'+s]=M(Rt,A+Rf@np.array([0,TOE_Y,TOE_Z]))
    B['feder']=M(a('Rs'),a('cross')); return B
