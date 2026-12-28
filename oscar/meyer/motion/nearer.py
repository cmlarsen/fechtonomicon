"""nearer.py : puts the blades in the order the film shows. Spec key `nearer`: [[f0,f1,"A"],...], clip frames: this man's blade is nearer the camera where the two cross.
The swords tilt and shift in depth only, half each, so the view from the camera stays the same. In a bind they come to rest on each other."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import PchipInterpolator
from clash import *
import weapon as wp
from ground import smooth as soft,spread,BODY
from body import UARM,FARM
PRESS=.009
def crossing(a,b):
    """where the two swords cross as the camera sees them: place on A and B in metres from the cross, and how much nearer A is there"""
    p,r=np.array(a['cross']),np.array(b['cross']); u,v=np.array(a['Rs'])[:,2],np.array(b['Rs'])[:,2]; m=np.array([[u[0],-v[0]],[u[2],-v[2]]]); d=np.linalg.det(m)
    if abs(d)<.12: return None
    x,y=np.linalg.solve(m,(r-p)[[0,2]]); return x,y,(r+v*y)[1]-(p+u*x)[1]
def half(m,s,w=None):
    """how far a sword reaches toward the camera at s metres from its cross"""
    w=w or wp.get(None); R=np.abs(np.array(m['Rs'])[1]); 
    if s<-.02: return .05
    if s<.03: return .012+w['cross_half']*R[0]
    z,wd,t=np.array(w['rows']).T; return np.interp(s,z,wd)*R[0]+np.interp(s,z,t)*R[1]
def shifts(men,spec,lo,lies=None):
    """the depth each frame needs at the crossing, in metres, + brings A nearer"""
    w=wp.get(spec); bl,pm=w['blade'],w['pommel']; T=len(men[0]); d=np.zeros(T); at=[None]*T; bind=np.zeros(T,bool); on=np.zeros(T,bool)
    for a,b in spec.get('bind',[]) or []: bind[max(0,a-lo):max(0,b-lo+1)]=True
    for a,b,who in spec.get('nearer',[]):
        g=1 if who=='A' else -1
        for t in range(max(0,a-lo),min(T,b-lo+1)):
            c=crossing(men[0][t],men[1][t])
            if c is None or not(-pm<c[0]<bl*1.03 and -pm<c[1]<bl*1.03): continue
            x,y,dy=c; at[t]=(x,y); on[t]=True; need=half(men[0][t],x,w)+half(men[1][t],y,w)
            d[t]=g*(need-PRESS*(1-.7*(lies[t] if lies is not None else 0)))-dy if bind[t] else g*max(0,need+.006-g*dy)
    return d,at,on,bind
def rate(d,on,bind,k=3):
    """the same shifts, brought in and out over a few frames"""
    s=np.sign(d[np.abs(d).argmax()]) if np.abs(d).max()>0 else 1; o=d.copy(); T=len(d)
    for t in range(T):
        if not bind[t]:
            w=[(1-abs(j)/(k+1))*d[t+j] for j in range(-k,k+1) if 0<=t+j<T]; o[t]=max(w,key=abs)
    q=soft(o,5); hard=on&~bind; return np.where(hard&(np.abs(q)<np.abs(d)),d,q)
def tilt(r,x,dy):
    """moves the sword so that the point x metres from its cross comes dy nearer the camera (toward -y)"""
    R=np.array(r['Rs'],float); P=np.array(r['cross'],float); z=R[:,2]; arm=max(x,0)*np.hypot(z[0],z[2]); share=np.clip((x-.10)/.25,0,1)*.8 if arm>.08 else 0; ax=np.cross(z,[0,-1.,0]); n=np.linalg.norm(ax)
    if share and n>.2: a=np.arctan2(dy*share,x*n); R=Ro.from_rotvec(ax/n*a).as_matrix()@R
    q=P+R[:,2]*x; P=P+np.array([0,-dy,0])+np.array(r['cross'])+z*x-q; return P,R
def carry(r,P,R,w=None):
    """puts a sword at P, R with the gripping hand(s) on it as they were"""
    w=w or wp.get(None); R0=np.array(r['Rs'],float); P0=np.array(r['cross'],float); r['cross'],r['Rs']=P,R; r['tip']=P+R[:,2]*w['blade']; r['pommel']=P-R[:,2]*w['pommel']
    for h in (('R',) if r.get('hL')=='free' else 'RL'): r['Rh'+h]=R@R0.T@np.array(r['Rh'+h]); r['wr'+h]=P+R@R0.T@(np.array(r['wr'+h])-P0); r['ha'+h]=P+R@R0.T@(np.array(r['ha'+h])-P0)
def guide(men,spec,lo):
    """spec key `guide`: {"A":[[frame,dx,dy,dz(,hx,hy,hz)],...]}: moves the point by so many metres (x right, y away from the camera, z up) while the sword turns about its cross; hx,hy,hz move the whole sword as well"""
    w=wp.get(spec); bl=w['blade']; out=[[dict(r) for r in m] for m in men]
    for who,L in spec.get('guide',{}).items():
        L=np.array([[*q,*[0]*(7-len(q))] for q in sorted(L)],float); m=out['AB'.index(who)]; t=np.arange(len(m))+lo; d=PchipInterpolator(L[:,0],L[:,1:],extrapolate=False)(t)
        for r,x in zip(m,d):
            if np.isnan(x).any() or not x.any(): continue
            P=np.array(r['cross'],float); R=np.array(r['Rs'],float); a=R[:,2]; b=a*bl+x[:3]; b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); Q=Ro.from_rotvec(v/s*np.arctan2(s,a@b)).as_matrix() if s>1e-6 else np.eye(3); carry(r,P+x[3:],Q@R,w)
    return out
def calm(men,spec,lo):
    """spec key `calm`: {"A":[[f0,f1,width],...]}: evens out the path of the sword in these frames; width in frames (about 1 for a swing, 3 for a hold)"""
    wk=wp.get(spec)
    for who,L in spec.get('calm',{}).items():
        m=men['AB'.index(who)]; t=np.arange(len(m))+lo
        for a,b,w in L:
            P=np.array([r['cross'] for r in m],float); R=Ro.from_matrix([r['Rs'] for r in m])
            for k in np.flatnonzero((t>=a)&(t<=b)):
                s=w*min(1,(t[k]-a+1)/(w+1),(b-t[k]+1)/(w+1)) if t[k]>lo and t[k]<t[-1] else 0
                if s<.2: continue
                g=np.exp(-.5*((t-t[k])/s)**2); carry(m[k],(P*g[:,None]).sum(0)/g.sum(),R[g>1e-3].mean(g[g>1e-3]).as_matrix(),wk)
    return men
def still(men,spec,lo):
    """spec key `still`: {"B":[F0,F1,F2]}: a man who holds his stance must not glide over his feet because the fit drifts. From F1 on his head stays where it is on average in F1-F2 and the body comes along, left-right and in depth, blended in from F0; a fourth number moves him that many metres deeper (minus: nearer to the camera), for a blow that falls short; feet, sword and height stay as they are"""
    for who,(a,b,c,*by) in spec.get('still',{}).items():
        m=men['AB'.index(who)]; t=np.arange(len(m))+lo; y=np.array([r['head'] for r in m],float); x=np.clip((t-a)/(b-a),0,1); d=(y[(t>=b)&(t<=c)].mean(0)+[0,sum(by),0]-y)*[1,1,0]*(x*x*(3-2*x))[:,None]
        for r,q in zip(m,d):
            for k in BODY+['elR','elL']+(['wrL','haL'] if r.get('hL')=='free' else []): r[k]=np.array(r[k],float)+q
            r['Jsp']=[(np.array(j,float)+q).tolist() for j in r['Jsp']]
    return men
def stop(men,spec,lo):
    """spec key `stop`: {"B":[F0,F1]}: this man's blow is stopped. From F0 to F1 his sword comes to rest: it keeps the direction it has at F0 and goes along with his body"""
    wk=wp.get(spec)
    for who,(a,b) in spec.get('stop',{}).items():
        m=men['AB'.index(who)]; k=a-lo; P0,N0=np.array(m[k]['cross'],float),np.array(m[k]['neck'],float); R0=Ro.from_matrix(m[k]['Rs'])
        for j in range(k+1,len(m)):
            x=min(1,(j-k)/(b-a)); w=x*x*(3-2*x); R=Ro.from_matrix(m[j]['Rs']); carry(m[j],np.array(m[j]['cross'],float)*(1-w)+(P0+np.array(m[j]['neck'],float)-N0)*w,(R*Ro.from_rotvec((R.inv()*R0).as_rotvec()*w)).as_matrix(),wk)
    return men
def roll(men,spec,lo):
    """spec key `roll`: {"A":[[frame,degrees],...]}: the sword turns in the hands about its own length (thumb grip), so that the right edge arrives; the hands stay"""
    for who,L in spec.get('roll',{}).items():
        L=np.array(sorted(L),float); m=men['AB'.index(who)]; t=np.arange(len(m))+lo; a=PchipInterpolator(L[:,0],L[:,1])(np.clip(t,L[0,0],L[-1,0]))
        for r,x in zip(m,a): r['Rs']=np.array(r['Rs'],float)@Ro.from_euler('z',x,degrees=True).as_matrix()
    return men
SKULL=np.array([.075,.095,.125])
def flesh(o,on):
    """middle, axes and half lengths of what is hit, over time: head, armR, armL (upper arm), foreR, foreL"""
    if on=='head': return np.array([r['head'] for r in o],float),np.array([r['Rhead'] for r in o],float),SKULL
    s=on[-1]; a,b=(('sh','el') if on[:3]=='arm' else ('el','wr')); A,B,n=(np.array([r[k+s] for r in o],float) for k in(a,b,'en')); z=B-A; L=np.linalg.norm(z,axis=1,keepdims=True); z=z/L; x=np.cross(n,z); x=x/np.linalg.norm(x,axis=1,keepdims=True); return (A+B)/2,np.stack([x,np.cross(z,x),z],2),np.array([.042,.042,L.mean()*.62])
def land(men,spec,lo):
    """spec key `land`: {"by":"A","from":F0,"at":F1,"like":[a,b],"place":.90,"speed":.02,"press":.006,"slide":.04}: the blow lands once and stays. From F0 on the sword leaves the fit, comes down on the other man's head from outside, `speed` metres a frame, never nearer than that times the frames left, and meets it at F1. It lies there as it does in the fit in frames a-b, or on `spot` (metres from the middle of the head: left, back, up; `place`: metres from the cross to where it touches), and stays on that spot of the head; the hilt rests where it is on average in frames a-b (`hilt`: moved by x,y,z metres, to close the line better); if the head still moves, the blade slides along itself by at most `slide`; `press` is how deep the hands aim below the surface. `on`: head, or armR, armL (upper arm), foreR, foreL. `follow`: 1 = the hilt goes on along its path in the fit (moved by `hilt`) and the blade slides over the spot, for a blow that lands while the man is still stepping. `to`: [F2,F3] = the blow is over at F2 and the sword is back on its path in the fit at F3"""
    L=spec.get('land')
    if not L: return men,np.zeros(len(men[0]))
    turn=lambda a,b: (lambda v:Ro.from_rotvec(v/max(np.linalg.norm(v),1e-9)*np.arctan2(np.linalg.norm(v),a@b)))(np.cross(a,b)); one=lambda v:v/np.linalg.norm(v); ease=lambda x:x*x*(3-2*x)
    wk=wp.get(spec); bl=wk['blade']; i='AB'.index(L['by']); m,o=men[i],men[1-i]; F0,F1=L['from'],L['at']; t=np.arange(len(m))+lo; a,b=L['like']; ref=np.flatnonzero((t>=a)&(t<=b)); P=np.array([r['cross'] for r in m],float); R=Ro.from_matrix([r['Rs'] for r in m]); H,Q,SIZE=flesh(o,L.get('on','head'))
    k0=ref[len(ref)//2]; R0=R[ref].mean(); z=R0.apply([0,0,1.]); c0=H[k0]+(P[ref]-H[ref]).mean(0); u=np.linspace(.5,.985,400)*bl; q=(c0+z*u[:,None]-H[k0])@Q[k0]; g=np.linalg.norm(q/SIZE,axis=1); k=g.argmin(); place=L.get('place',u[k]); n=one(q[k]/SIZE**2); spot=q[k]/g[k]+n*(.012-L.get('press',.006)); hilt=c0+z*(u[k]-place)-P[ref].mean(0)
    if 'spot' in L: q=np.array(L['spot'],float); q=q/np.linalg.norm(q/SIZE); n=one(q/SIZE**2); spot=q+n*(.012-L.get('press',.006)); hilt=np.zeros(3)
    rest=np.repeat((P[ref].mean(0)+hilt+L.get('hilt',[0,0,0]))[None],len(m),0); E=H+np.einsum('tij,j->ti',Q,spot); j0,j1=F0-lo,F1-lo; T=j1-j0; free=L.get('follow'); j2,j3=(x-lo for x in L.get('to',[t[-1]+9,t[-1]+10]))
    if free: rest=np.array([P[max(min(j,j1),j-2):j+3].mean(0) for j in range(len(m))])+L.get('hilt',[0,0,0])
    slide=L.get('slide',.04); span=lambda j:min(np.linalg.norm(E[j]-rest[j]),bl-.02) if free else place+slide*np.tanh((np.linalg.norm(E[j]-rest[j])-place)/slide); s1=span(j1); f=P+R.apply([0,0,1.])*s1-H; v0=(f[j0+1]-f[j0-1])/2*T; v1=-(Q[j1]@n)*L.get('speed',.02)*T; e1=E[j1]-H[j1]
    need=np.zeros(len(m)); N=np.einsum('tij,j->ti',Q,n)+[0,0,1]; N=N/np.linalg.norm(N,axis=1,keepdims=True); v=L.get('speed',.02); u=np.linspace(.5,.985,120)*bl
    def pose(j,up=0.):
        x=min((j-j0)/T,1.); w=ease(x)
        if x<1: y_=(2*x**3-3*x*x+1)*f[j0]+(x**3-2*x*x+x)*v0+(3*x*x-2*x**3)*e1+(x**3-x*x)*v1+H[j]
        else: y_=E[j]
        y_=y_+N[j]*up; h=P[j]+(rest[j]-P[j])*w; y=one(y_-h); d=np.linalg.norm(y_-h)*(1-w)+s1*w if x<1 else span(j); A=turn(R[j].apply([0,0,1.]),y)*R[j]; B=turn(z,y)*R0; return y_-y*d,(Ro.from_rotvec((B*A.inv()).as_rotvec()*w)*A).as_matrix()
    def hold(j):
        c,M=pose(j,need[j]); r=m[j]; R1=np.array(r['Rs'],float)
        for _ in range(6):
            for h in (('R',) if r.get('hL')=='free' else 'RL'): d=c+M@R1.T@(np.array(r['wr'+h],float)-P[j])-np.array(r['sh'+h],float); l=np.linalg.norm(d); far=max(0,l-(UARM+FARM)*.99); c=c-(d/l*far if j<j1 else M[:,2]*far/max(.5,M[:,2]@d/l))
        return c,M
    for j in range(j0+1,j1):
        for _ in range(12):
            c,M=pose(j,need[j]); q=(c+M[:,2]*u[:,None]-H[j])@Q[j]; gap=((np.linalg.norm(q/SIZE,axis=1)-1)*np.linalg.norm(q,axis=1)/np.linalg.norm(q/SIZE,axis=1)).min(); need[j]+=max(0,v*(j1-j)+.012-gap)
    need=np.maximum(need,0); need=np.where((np.arange(len(m))>j0)&(np.arange(len(m))<j1),soft(need,5),0)
    back=1-ease(np.clip((np.arange(len(m))-j2)/(j3-j2),0,1))
    for j in range(j0+1,min(len(m),j3)):
        c,M=hold(j)
        if back[j]<1: A=Ro.from_matrix(M); c=P[j]+(c-P[j])*back[j]; M=(R[j]*Ro.from_rotvec((R[j].inv()*A).as_rotvec()*back[j])).as_matrix()
        carry(m[j],c,M,wk)
    return men,ease(np.clip((t-F0)/T,0,1))*back
def apply(men,spec,lo,log=print):
    return roll(order(men,spec,lo,log),spec,lo)
def order(men,spec,lo,log=print):
    wk=wp.get(spec); men,lies=land(stop(calm(still(guide(men,spec,lo),spec,lo),spec,lo),spec,lo),spec,lo); by=(spec.get('land') or {}).get('by','A')
    if not spec.get('nearer'): return men
    d,at,on,bind=shifts(men,spec,lo,lies); T=len(d); s=rate(d,on,bind); share=soft(lies,3)/2; X=np.array([a if a else (np.nan,np.nan) for a in at],float)
    if not on.any(): return men
    for j in(0,1): X[:,j]=np.interp(np.arange(T),np.flatnonzero(on),X[on,j])
    out=[[dict(r) for r in m] for m in men]
    for t in np.flatnonzero(np.abs(s)>1e-4):
        for i,g in((0,1),(1,-1)):
            carry(out[i][t],*tilt(out[i][t],X[t,i],g*s[t]*(.5-share[t] if 'AB'[i]==by else .5+share[t])),wk)
    k=np.abs(s).argmax(); log(f'   order as in the film: {np.abs(s)[on].mean()*100:.1f} cm between the blades on average, most {s[k]*100:+.1f} at clip {k+lo}; over 12 cm in clip frames {(np.flatnonzero(np.abs(s)>.12)+lo).tolist()}'); return out
if __name__=='__main__':
    for n in sys.argv[1:]: J=json.load(open(CACHE/'work'/n/'motion.json')); print(n); apply(J['men'],json.load(open(HERE/'specs'/f'{n}.json')),J['trim'][0])
