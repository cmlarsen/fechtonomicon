import sys
import cv2,numpy as np
from track import WORK
"""zoom.py NAME A|B frames(a,b,c | a-b/step) [fit] [r=1.25] : one man, video above and difference to the background below, with a ruler in the clip's own pixels"""
name,man=sys.argv[1:3]; w=sys.argv[3]; d=WORK/name; z=np.load(d/'track.npz'); K,B=z['K'],z['blade']; i='AB'.index(man); m=float(z['scale'][i]); bg=cv2.imread(str(d/'bg.jpg'))
ts=[int(x) for x in w.split(',')] if '-' not in w else list(range(int(w.split('-')[0]),int(w.split('-')[1].split('/')[0])+1,int(w.split('/')[1]) if '/' in w else 1))
ts=[t for t in ts if t<len(K)]; fit=np.load(d/'fit2d.npz') if 'fit' in sys.argv else None; r=float(next((a[2:] for a in sys.argv if a.startswith('r=')),1.25)); R=int(r*m); cells=[]
for t in ts:
    c=K[t,i,[9,10,18],:2].mean(0); x0,y0=int(c[0]-R),int(c[1]-.8*R); out=[]
    im=cv2.imread(str(d/'frames'/f'{t:04d}.jpg')); df=cv2.cvtColor(cv2.convertScaleAbs(cv2.absdiff(im,bg).max(2),alpha=2.6),cv2.COLOR_GRAY2BGR)
    for n,a in enumerate((im,df)):
        if n==1 or fit is not None:
            if fit is not None: F={k:tuple(int(v) for v in fit[k][t,i]) for k in fit.files}; cv2.line(a,F['pommel'],F['tip'],(0,165,255),1,cv2.LINE_AA); cv2.line(a,F['cross'],F['edge'],(0,0,255),2)
            elif n==1 and B[t,i,4]>.05: b=B[t,i]; cv2.circle(a,(int(b[2]),int(b[3])),7,(0,165,255) if b[4]>.3 else (0,0,255),2)
        p=cv2.copyMakeBorder(a,R*2,R*2,R*2,R*2,cv2.BORDER_CONSTANT)[y0+2*R:y0+int(1.6*R)+2*R,x0+2*R:x0+4*R]; f=640/p.shape[1]; p=cv2.resize(p,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        for X in range((x0//50+1)*50,x0+2*R,50): cv2.line(p,(int((X-x0)*f),0),(int((X-x0)*f),12 if X%100 else 18),(0,255,255),1); X%100 or cv2.putText(p,str(X),(int((X-x0)*f)-16,34),0,.5,(0,255,255),1)
        for Y in range((y0//50+1)*50,y0+int(1.6*R),50): cv2.line(p,(0,int((Y-y0)*f)),(12 if Y%100 else 18,int((Y-y0)*f)),(0,255,255),1); Y%100 or cv2.putText(p,str(Y),(20,int((Y-y0)*f)+5),0,.5,(0,255,255),1)
        out.append(p)
    cv2.putText(out[0],f'{t}',(560,60),0,1.2,(0,0,255),3); cells.append(np.vstack(out))
c=min(3,len(cells)); cells+=[np.zeros_like(cells[0])]*(-len(cells)%c); S=np.vstack([np.hstack(cells[j:j+c]) for j in range(0,len(cells),c)]); cv2.imwrite(str(d/'zoom.jpg'),S,[1,88]); print(d/'zoom.jpg',S.shape)
