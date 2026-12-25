"""The joint limits of motion/human.py for the solvers of still poses: the same angles on one pose, in numpy, without torch.
limits.py        compares both on every stored pose"""
import numpy as np, math
from body import *
LIMIT=dict(hip_bend=(-32,125),hip_out=(-32,60),hip_turn=(-45,58),knee=(0,150),shin_turn=(-35,45),ankle_bend=(-55,46),ankle_side=(-38,38),toes=(-2,68),waist_turn=(-50,50),waist_side=(-36,36),waist_bend=(-30,70),spine=(0,26),lean=(0,50),neck_turn=(-82,82),neck_bend=(-55,60),neck_side=(-45,45),collar_up=(-14,45),collar_fore=(-28,40),shoulder_back=(0,10),shoulder_across=(0,10),shoulder_turn=(0,14),elbow=(0,150),wrist_bend=(-75,75),wrist_side=(-28,45),forearm_turn=(-92,92))
UP=np.array([0,0,1.]); deg=math.degrees; at2=lambda y,x:math.atan2(y,x+1e-9); ac=lambda x:math.acos(min(.9999,max(-.9999,x))); as_=lambda x:math.asin(min(.9999,max(-.9999,x)))
def unit(v): return v/(math.sqrt(v@v)+1e-9)
def cr(a,b): return np.array([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
def twist(axis,a,b): a=a-axis*(a@axis); b=b-axis*(b@axis); return deg(at2(cr(a,b)@axis,a@b))
def bend(R): z=R[:,2]; return deg(at2(R[1,0]-R[0,1],R[0,0]+R[1,1])),deg(as_(z[0])),deg(at2(-z[1],z[2]))
def carry(a,b,v,least): k=cr(a,b); return v+cr(k,v)+cr(k,cr(k,v))/max(least,1+a@b)
def angles(r):
    v=lambda k:np.asarray(r[k],float); P,C,Hd=v('Rpel'),v('Rch'),v('Rhead'); o={}; pos=lambda x:max(0.,x)
    for j,(s,sg) in enumerate((('R',-1),('L',1))):
        H,K,A=v('hi'+s),v('kn'+s),v('an'+s); d,u=unit(K-H),unit(A-K); q=d@P; o['hip_bend.'+s]=deg(at2(-q[1],-q[2])); o['hip_out.'+s]=deg(as_(sg*q[0]))
        f=carry(-UP,q,np.array([0,-1.,0]),.05); kn=d@u; kp=unit(v('kp'+s)); bent=np.linalg.norm(cr(d,u))>.12; ht=unit(d*kn-u) if bent else kp; fw=unit(d-u*kn) if bent else kp
        o['hip_turn.'+s]=-sg*twist(q,f,ht@P); o['knee.'+s]=deg(ac(kn))*(-1 if bent and ht@kp<-.2 else 1); ft=unit(v('ft'+s)); a=float(r['lf'][j]); sole=math.cos(a)*UP+math.sin(a)*ft; toe=math.cos(a)*ft-math.sin(a)*UP
        o['shin_turn.'+s]=-sg*twist(u,fw,toe); o['ankle_bend.'+s]=deg(at2(-u@toe,-u@sole)); o['ankle_side.'+s]=sg*deg(as_(-u@cr(ft,sole))); o['toes.'+s]=deg(pos(a))
        c=unit(v('sh'+s)-v('cl'+s))@C; c0=unit((SHO-CLAV)*np.array([sg,1,1])); o['collar_up.'+s]=deg(as_(c[2])-math.asin(c0[2])); o['collar_fore.'+s]=deg(at2(-c[1],sg*c[0])-math.atan2(-c0[1],sg*c0[0]))
        m=np.array([sg,-1,1]); S_,E,W=v('sh'+s),v('el'+s),v('wr'+s); ua,fa=unit(E-S_),unit(W-E); U,F=unit((ua@C)*m),unit((fa@C)*m); u0=unit(np.array([.5,.6,-.6])); f0=np.array([0,.7,.7]); f0=unit(f0-u0*(f0@u0)); n=carry(u0,U,f0,.02); f=F-U*(F@U); si=np.linalg.norm(f)
        h=math.atan2(cr(n,f)@U,n@f+1e-6); el=ac(-(U@F)); t=np.array([0,1.,0]); t=t-U*(t@U); fo=math.atan2(f@t,f@cr(U,t)+1e-6); e=U[2]; up=pos(fo-math.radians(90)+math.radians(65)*min(1,pos((e-.35)/.6)))*min(1,pos((e-.35)/.2))
        o['shoulder_back.'+s]=pos(-U[1]-(.38-.18*U[2]))*UARM*100; o['shoulder_across.'+s]=pos(-U[0]-.12-.95*pos(U[1]))*UARM*100; o['shoulder_turn.'+s]=deg((pos(h-math.radians(75))+pos(-math.radians(112)-h)+up)*min(.5,si)*2); o['elbow.'+s]=180-deg(el)
        Rh=v('Rh'+s); fx=fa@Rh; h=cr(ua,fa); h=unit(h+1e-3*v('en'+s)); do=unit(Rh[:,2]-fa*(Rh[:,2]@fa)); n0=-sg*h; o['wrist_bend.'+s]=deg(math.atan2(fx[2],fx[1])); o['wrist_side.'+s]=deg(math.atan2(sg*fx[0],math.sqrt(fx[1]**2+fx[2]**2+1e-6)))
        if si>.25: o['forearm_turn.'+s]=deg(math.atan2(-sg*(cr(n0,do)@fa),n0@do))
    o['waist_turn'],o['waist_side'],o['waist_bend']=bend(P.T@C); o['neck_turn'],o['neck_side'],o['neck_bend']=bend(C.T@Hd); L=[P,*(np.asarray(x,float) for x in r['Rsp'])]; o['spine']=max(deg(ac((np.trace(a.T@b)-1)/2)) for a,b in zip(L,L[1:])); o['lean']=deg(ac(P[2,2])); return o
def beyond(r,room=2.):
    """how far each joint is past its limit less `room` degrees, in radians (the two shoulder distances: metres times 5)"""
    out=[]; J=angles(r); [J.setdefault('forearm_turn.'+s,0.) for s in 'RL']
    for k,x in sorted(J.items()):
        lo,hi=LIMIT[k.split('.')[0]]; one=lo==0 and k[:8]=='shoulder'; g=min(room,2.) if not one else hi*.5; e=max(0,x-hi+g)+(0 if one else max(0,lo+(0 if lo==0 else g)-x)); out.append(e*(.05 if k[:10] in('shoulder_b','shoulder_a') else math.radians(1)))
    return out
if __name__=='__main__':
    import sys,json,glob,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/motion']; import human; assert human.LIMIT==LIMIT; w={}; n=0
    for f in [H+'/poses.json']+sorted(glob.glob(H+'/sets/*/poses.json')):
        for k,p in json.load(open(f)).items():
            J=human.joints([p,p]); n+=1
            for a,x in angles(p).items():
                y=J[a][0]
                if y==y and a[:7]!='pelvis': w[a]=max(w.get(a,(0,'')),(abs(x-y),k))
    print(n,'poses, largest difference between the two:',max(w.values()),{a:(round(d,2),k) for a,(d,k) in w.items() if d>.3})
