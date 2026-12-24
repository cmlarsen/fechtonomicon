import sys
from pathlib import Path
import cv2
import numpy as np
from track import WORK,spec
"""sheet.py NAME [frames 0,5,10 | step] [track|diff|fit] [out.jpg] : the tracked or fitted lines over the video"""
BONES=[(5,7),(7,9),(6,8),(8,10),(11,13),(13,15),(12,14),(14,16),(15,20),(16,21),(5,6),(11,12),(18,19),(18,17)]
GREEN,BLUE,WHITE,ORANGE=(60,220,60),(255,120,30),(240,240,240),(0,165,255)
def col(a): return WHITE if a in(5,11,18) else BLUE if a%2 else GREEN
def run(name,which='8',mode='track',out=None,crop=True):
    d=WORK/name; fs=sorted((d/'frames').glob('*.jpg')); z=np.load(d/'track.npz'); K,B=z['K'],z['blade']; T=len(fs)
    ix=[int(x) for x in which.split(',')] if ',' in which else list(range(0,T,max(1,int(which))))
    F=np.load(d/'fit2d.npz') if mode=='fit' else None; bg=cv2.imread(str(d/'bg.jpg'))
    q=K[:,:,:,:2].reshape(-1,2); m=float(z['scale'].max()); x0,x1=q[:,0].min()-.5*m,q[:,0].max()+.5*m; y0,y1=q[:,1].min()-.75*m,q[:,1].max()+.12*m
    im0=cv2.imread(str(fs[0])); H,W=im0.shape[:2]; x0,y0,x1,y1=(int(v) for v in(max(0,x0),max(0,y0),min(W,x1),min(H,y1))); cells=[]
    for t in ix:
        im=cv2.imread(str(fs[t]))
        if mode=='diff': dd=cv2.absdiff(im,bg).max(2); im=cv2.cvtColor(cv2.convertScaleAbs(dd,alpha=2.2),cv2.COLOR_GRAY2BGR)
        for i in range(K.shape[1]):
            if mode=='fit':
                P={k:F[k][t,i] for k in F.files}; ln=lambda a,b,c,w=3:cv2.line(im,tuple(int(v) for v in P[a]),tuple(int(v) for v in P[b]),c,w,cv2.LINE_AA)
                for s,c in(('R',GREEN),('L',BLUE)):
                    for a,b in(('sh','el'),('el','wr'),('hi','kn'),('kn','an'),('an','to')): ln(a+s,b+s,c)
                ln('pel','neck',WHITE); ln('neck','head',WHITE); ln('shR','shL',WHITE); ln('pommel','tip',ORANGE,2); ln('cross','edge',(0,0,255),3)
            else:
                k=K[t,i]
                for a,b in BONES: cv2.line(im,tuple(int(v) for v in k[a,:2]),tuple(int(v) for v in k[b,:2]),col(a if a not in(5,11) or b not in(6,12) else 5) if (a,b) not in((5,7),(11,13)) else BLUE,2,cv2.LINE_AA)
                b=B[t,i]; cv2.line(im,(int(b[0]),int(b[1])),(int(b[2]),int(b[3])),ORANGE if b[4]>.3 else (0,0,255),2,cv2.LINE_AA)
        im=im[y0:y1,x0:x1].copy(); cv2.putText(im,str(t),(6,44),0,1.5,(0,0,0),7); cv2.putText(im,str(t),(6,44),0,1.5,(0,255,255),3); cells.append(im)
    h,w=cells[0].shape[:2]; cols=min(len(cells),3 if len(cells)<=9 else 4); cells+=[np.zeros_like(cells[0])]*(-len(cells)%cols); S=np.vstack([np.hstack(cells[i:i+cols]) for i in range(0,len(cells),cols)])
    f=min(1,1950/max(S.shape[:2])); out=out or str(d/f'{mode}.jpg'); cv2.imwrite(out,cv2.resize(S,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,88]); print(out,f'crop origin {x0},{y0}; 1 sheet px = {1/f:.2f} px')
if __name__=='__main__': run(*sys.argv[1:])
