import sys,cv2,json,numpy as np
from track import WORK as W
"""close.py NAME : the crossing of the blades close up: the video, then Oscar from the camera, his two sides, behind and above"""
d=W/sys.argv[1]; lo=json.load(open(d/'motion.json'))['trim'][0]; z=np.load(d/'fit2d.npz'); K=np.load(d/'track.npz'); rows=[]; ppm=float(np.mean(K['scale'])); h=int(ppm*.45)
for t in sorted({f.name[:4] for f in (d/'close').glob('*.jpg')}):
    c=int(t)+lo; im=cv2.imread(str(d/'frames'/f'{c:04d}.jpg')); im=cv2.copyMakeBorder(im,900,900,900,900,cv2.BORDER_CONSTANT); a,b=(np.linspace(z['cross'][c,i],z['tip'][c,i],60) for i in(0,1)); q=np.linalg.norm(a[:,None]-b[None],axis=-1); j,k=np.unravel_index(q.argmin(),q.shape); x,y=((a[j]+b[k])/2+900).astype(int); v=cv2.resize(im[y-h:y+h,x-h:x+h],(400,400)); cv2.putText(v,str(c),(8,36),0,1.1,(0,255,255),3); rows.append(np.hstack([v]+[cv2.imread(str(d/'close'/f'{t}_{k}.jpg')) for k in range(5)]))
S=np.vstack(rows); f=min(1,1900/max(S.shape)); cv2.imwrite(str(d/'close.jpg'),cv2.resize(S,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,90]); print(d/'close.jpg')
