"""over.py NAME f,f,... [r=.7] [out] : the simulated swords and arms drawn over the film, clip frames; right the difference to the empty background. A orange, B cyan; right hand green, left hand blue. The men stand up to 3 cm lower than in the film, see ground.py"""
import sys,cv2,json,torch,numpy as np
from track import WORK as W
from fit import Camera
a=[x for x in sys.argv[1:] if '=' not in x]; r=float(next((x[2:] for x in sys.argv if x.startswith('r=')),.7)); d=W/a[0]; J=json.load(open(d/('physics.json' if (d/'physics.json').exists() else 'motion.json'))); lo,hi=J['trim']; st=J['fps']//30; C=J['camera']; bg=cv2.imread(str(d/'bg.jpg')); out=[]
cm=Camera(*C['size'],C['F']/C['d']); cm.F,cm.d=C['F'],C['d']; cm.p=torch.tensor(C['p'],dtype=torch.get_default_dtype())
def pt(m,k,i):
    b=np.array([m['pel'][0],m['pel'][1],0]); x=b+(np.array(m[k],float)-b)*C['rel'][i]
    with torch.no_grad(): return cm(torch.tensor(x,dtype=cm.p.dtype)).numpy()
for f in map(int,a[1].split(',')):
    v=cv2.imread(str(d/'frames'/f'{f:04d}.jpg')); h,w=v.shape[:2]; k=w/C['size'][0]; b=bg if bg.shape==v.shape else cv2.resize(bg,(w,h)); q=np.clip(np.abs(v.astype(int)-b).max(2)*3,0,255).astype(np.uint8); q=cv2.cvtColor(q,cv2.COLOR_GRAY2BGR); men=[m[(f-lo)*st] for m in J['men']]; o=v.copy()
    c=np.mean([pt(m,'cross',i) for i,m in enumerate(men)],0)*k; R=C['F']/C['d']*r*k
    for i,m in enumerate(men):
        L=lambda a_,b_,col,t: cv2.line(o,tuple(map(int,pt(m,a_,i)*k)),tuple(map(int,pt(m,b_,i)*k)),col,t,cv2.LINE_AA); col=((0,140,255),(255,220,0))[i]
        for s,g in(('R',(60,200,60)),('L',(255,90,40))): L('sh'+s,'el'+s,g,2); L('el'+s,'wr'+s,g,2); cv2.circle(o,tuple(map(int,pt(m,'ha'+s,i)*k)),6,g,2)
        L('pommel','tip',col,2)
    x0,y0=int(max(0,c[0]-R)),int(max(0,c[1]-R)); y1,x1=int(min(h,c[1]+R)),int(min(w,c[0]+R)); p=[cv2.resize(x[y0:y1,x0:x1],(420,420)) for x in(v,o,q)]; p=np.hstack(p); cv2.putText(p,str(f),(8,34),0,1,(0,255,255),2); out.append(p)
if len(out)%2: out.append(out[-1]*0)
cv2.imwrite(a[2] if len(a)>2 else str(d/'over.jpg'),np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out),2)]))
