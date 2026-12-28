"""film_poses.py FILM.mp4 OUT.npz FROM TO PART PARTS : body joints of the two nearest people in a film, 15 pictures a second. The film and OUT stay outside git."""
import sys,numpy as np,cv2,onnxruntime as ort
film,out=sys.argv[1:3]; a,b,part,parts=float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); FPS=15
a,b=a+(b-a)*part/parts,a+(b-a)*(part+1)/parts; first=ort.InferenceSession
def session(path_or_bytes,**k):
    o=ort.SessionOptions(); o.intra_op_num_threads=2; o.add_session_config_entry('session.intra_op.allow_spinning','0')
    return first(path_or_bytes,sess_options=o,providers=[('CoreMLExecutionProvider',{'ModelFormat':'MLProgram','MLComputeUnits':'ALL'}),'CPUExecutionProvider'])
ort.InferenceSession=session
from rtmlib import BodyWithFeet
net=BodyWithFeet(mode='balanced',backend='onnxruntime',device='cpu'); c=cv2.VideoCapture(film); rate=c.get(cv2.CAP_PROP_FPS); c.set(cv2.CAP_PROP_POS_MSEC,a*1000); T=[]; K=[]; k=0; due=a
while True:
    ok=c.grab(); t=a+k/rate; k+=1
    if not ok or t>=b: break
    if t<due-1e-6: continue
    due+=1/FPS; im=c.retrieve()[1]; q=np.zeros((3,26,3)); box=np.array(sorted(net.det_model(im),key=lambda x:-(x[3]-x[1]))[:3])
    if len(box):
        xy,s=net.pose_model(im,bboxes=box)
        for j in range(len(xy)): q[j]=np.c_[xy[j],s[j]]
    T.append(t); K.append(q)
    if len(T)%150==0: print(part,len(T),int((b-a)*FPS),flush=True)
np.savez(f'{out}.{part}.npz',t=np.array(T),k=np.array(K),wide=c.get(3))
