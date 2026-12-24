import sys,cv2,numpy as np,glob,os
from pathlib import Path
from track import WORK as W
"""looks.py NAME [out] : video frame with the renders of the same moment from four sides, one row per frame"""
import json
name=sys.argv[1]; d=W/name; lo=json.load(open(d/'motion.json'))['trim'][0]; ts=sorted({f.name[:4] for f in (d/'look').glob('*.jpg')}); K=np.load(d/'track.npz')['K']; q=K[...,:2].reshape(-1,2); cx=(q[:,0].min()+q[:,0].max())/2; hh=np.ptp(q[:,1])*1.45; ww=max(hh*1.5,np.ptp(q[:,0])*1.15); hh=ww/1.5; y1=q[:,1].max()+.08*hh; rows=[]
for t in ts:
    im=cv2.imread(str(d/'frames'/f'{int(t)+lo:04d}.jpg')); im=cv2.copyMakeBorder(im,900,900,900,900,cv2.BORDER_CONSTANT); a=im[int(y1-hh)+900:int(y1)+900,int(cx-ww/2)+900:int(cx+ww/2)+900]; a=cv2.resize(a,(600,400)); cv2.putText(a,str(int(t)+lo),(8,36),0,1.1,(0,255,255),3)
    rows.append(np.hstack([a]+[cv2.imread(str(d/'look'/f'{t}_{k}.jpg')) for k in('front','left','back','end')]))
S=np.vstack(rows); f=min(1,2000/S.shape[1]); cv2.imwrite(sys.argv[2] if len(sys.argv)>2 else str(d/'look.jpg'),cv2.resize(S,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,90])
