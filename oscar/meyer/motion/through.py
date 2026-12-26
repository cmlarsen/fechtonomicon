"""through.py FILE.json ... : where an arm or a blade passes straight through another arm or blade between two frames."""
import json,sys,numpy as np
PARTS=(('upperarmR','shR','elR'),('forearmR','elR','wrR'),('upperarmL','shL','elL'),('forearmL','elL','wrL'),('handR','wrR','knR_'),('handL','wrL','knL_'),('blade','cross','tip'))
HAND=1.5
KEYS=('shR','elR','wrR','haR','shL','elL','wrL','haL','cross','tip')
def knuckles(m): return {**m,**{'kn'+s+'_':np.asarray(m['wr'+s])+HAND*(np.asarray(m['ha'+s])-np.asarray(m['wr'+s])) for s in 'RL'}}
def nearest(p,q,r,s):
    a,b,w=q-p,s-r,p-r; dot=lambda x,y:(x*y).sum(-1); aa,bb,ab,bw,aw=dot(a,a)+1e-9,dot(b,b)+1e-9,dot(a,b),dot(b,w),dot(a,w)
    u=np.clip((ab*bw-aw*bb)/np.maximum(aa*bb-ab*ab,1e-9),0,1); v=np.clip((ab*u+bw)/bb,0,1); u=np.clip((ab*v-aw)/aa,0,1)
    return np.linalg.norm(w+a*u[...,None]-b*v[...,None],axis=-1),u,v
def through(men,steps=20):
    x=np.linspace(0,1,steps+1)[None,:,None]; L={}; out=[]
    for i,m in enumerate(map(knuckles,men)):
        q={k:np.asarray(m[k])[:-1,None]*(1-x)+np.asarray(m[k])[1:,None]*x for k in m if k in KEYS or k.endswith('_')}
        L.update({('AB'[i],n):(q[a],q[b]) for n,a,b in PARTS})
    K=list(L)
    for i,a in enumerate(K):
        for b in K[i+1:]:
            blade='blade' in(a[1],b[1])
            if not blade and (a[0]!=b[0] or a[1][-1]==b[1][-1] or a[1][:4]==b[1][:4]=='hand'): continue
            if blade and a[0]==b[0] and 'hand' in a[1]+b[1]: continue
            (p,q),(r,s)=L[a],L[b]; d,u,v=nearest(p,q,r,s); d=np.where((u>.02)&(u<.98)&(v>.02)&(v<.98),d,9); side=((p-r)*np.cross(q-p,s-r)).sum(-1); far=np.linalg.norm(side[...,None],axis=-1)/(np.linalg.norm(np.cross(q-p,s-r),axis=-1)+1e-9)
            hit=(d.min(1)<.02)&(side[:,0]*side[:,-1]<0)
            if blade and a[1]!=b[1]: hit&=np.minimum(far[:,0],far[:,-1])>.015
            if a[1]==b[1]=='blade':
                g=np.sign(side)*far; n=len(g); past=[max((g[k,0]*np.sign(g[t,0]) for k in range(max(0,t-2),t+1)),default=0) for t in range(n)]; then=[max((g[k,-1]*np.sign(g[t,-1]) for k in range(t,min(n,t+3))),default=0) for t in range(n)]
                hit&=np.minimum(past,then)>.025
            for t in np.flatnonzero(hit): j=d[t].argmin(); out.append((int(t),'.'.join(a),'.'.join(b),float(u[t,j]),float(v[t,j]),float(far[t,0]),float(far[t,-1])))
    return sorted(out)
if __name__=='__main__':
    for f in sys.argv[1:]:
        J=json.load(open(f)); men=[knuckles({k:[x[k] for x in m] for k in KEYS}) for m in J['men']]; o=through(men); print(f.split('/')[-1],'' if o else 'ok')
        for t,a,b,u,v,p,q in o: ya,yb=(np.array([(1-w)*np.array(men['AB'.index(n[0])][[z for z in PARTS if z[0]==n[2:]][0][1]][k])+w*np.array(men['AB'.index(n[0])][[z for z in PARTS if z[0]==n[2:]][0][2]][k]) for k in(t,t+1)])[:,1] for n,w in((a,u),(b,v))); print(f"   frames {t}-{t+1} (clip {t+J['trim'][0]}-{t+1+J['trim'][0]}) {a} at {u:.2f} through {b} at {v:.2f}, {p*100:.0f} cm before, {q*100:.0f} after; nearer the camera: {a if ya[0]<yb[0] else b}, then {a if ya[1]<yb[1] else b}")
