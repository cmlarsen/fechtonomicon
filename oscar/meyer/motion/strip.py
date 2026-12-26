"""strip.py NAME f,f,... [r=.5] [out]: the video alone, close on the crossing of the blades, clip frames"""
import sys,cv2,numpy as np
from track import WORK as W
n=sys.argv[1]; r=float(next((a[2:] for a in sys.argv if a.startswith('r=')),.5)); d=W/n; z=np.load(d/'fit2d.npz'); s=float(np.mean(np.load(d/'track.npz')['scale'])); h=int(s*r); o=[]
for c in map(int,sys.argv[2].split(',')):
    im=cv2.copyMakeBorder(cv2.imread(str(d/'frames'/f'{c:04d}.jpg')),900,900,900,900,cv2.BORDER_CONSTANT); a,b=(np.linspace(z['cross'][c,i],z['tip'][c,i],60) for i in(0,1)); q=np.linalg.norm(a[:,None]-b[None],axis=-1); j,k=np.unravel_index(q.argmin(),q.shape); x,y=((a[j]+b[k])/2+900).astype(int); v=cv2.resize(im[y-h:y+h,x-h:x+h],(470,470),interpolation=cv2.INTER_CUBIC); cv2.putText(v,str(c),(8,40),0,1.2,(0,255,255),3); o.append(v)
while len(o)%4: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[-1] if sys.argv[-1].endswith('.jpg') else str(d/'strip.jpg'),np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]),[1,92])
