"""arms.py NAME [fit frames from trim]: arms.jpg. A row per man and frame: the video, then Oscar from the camera, from its left, its right, from behind and from above."""
import json,sys
import cv2,numpy as np
from track import WORK
name=sys.argv[1]; W=WORK/name; lo=json.load(open(W/'motion.json'))['trim'][0]; z=np.load(W/'track.npz'); K,sc=z['K'],z['scale']; f2=np.load(W/'fit2d.npz'); rows=[]
for f in sorted({p.name[:6] for p in (W/'arms').glob('*_0.jpg')}):
    t,i=int(f[:4]),int(f[5]); im=cv2.imread(str(W/'frames'/f'{t+lo:04d}.jpg')); c=.6*f2['neck'][t+lo,i]+.2*f2['wrR'][t+lo,i]+.2*f2['wrL'][t+lo,i]+[0,.05*sc[i]]; h=int(.75*sc[i]); p=cv2.copyMakeBorder(im,h,h,h,h,cv2.BORDER_REPLICATE); x,y=int(c[0]),int(c[1]); v=cv2.resize(p[y:y+2*h,x:x+2*h],(360,360),interpolation=cv2.INTER_CUBIC)
    r=np.hstack([v]+[cv2.imread(str(W/'arms'/f'{f}_{k}.jpg')) for k in range(5)]); cv2.putText(r,f"{'AB'[i]} {t}",(8,30),0,1,(0,255,255),2); rows.append((i,r))
rows=[r for _,r in sorted(rows,key=lambda q:q[0])]; cv2.imwrite(str(W/'arms.jpg'),np.vstack(rows))
