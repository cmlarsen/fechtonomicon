"""depth.py NAME ... : how far each joint is from the camera, from a second pose model (RTMW3D). Writes depth.npz: K3 (frame, man, joint, x y px / z m / score), COCO joints 0-16."""
import sys
import cv2,numpy as np,onnxruntime as ort
from track import WORK
import rtmlib.tools.base as base
from rtmlib.tools.pose_estimation.rtmpose3d import RTMPose3d
from rtmlib.tools.file import download_checkpoint
URL='https://huggingface.co/Soykaf/RTMW3D-x/resolve/main/onnx/rtmw3d-x_8xb64_cocktail14-384x288-b0a0eab7_20240626.onnx'
def run(names):
    make=ort.InferenceSession
    def session(path_or_bytes,**k):
        o=ort.SessionOptions(); o.log_severity_level=3; return make(path_or_bytes,sess_options=o,providers=[('CoreMLExecutionProvider',{'ModelFormat':'MLProgram','MLComputeUnits':'ALL'}),'CPUExecutionProvider'] if sys.platform=='darwin' else ['CPUExecutionProvider'])
    ort.InferenceSession=session; m=RTMPose3d(URL)
    for name in names:
        K=np.load(WORK/name/'track.npz')['K']; T,n=K.shape[:2]; out=np.zeros((T,n,17,4),np.float32)
        for t in range(T):
            im=cv2.imread(str(WORK/name/'frames'/f'{t:04d}.jpg')); bx=[]
            for i in range(n): q=K[t,i,:,:2]; lo,hi=np.nanmin(q,0),np.nanmax(q,0); bx.append([*(lo-15),*(hi+15)])
            k3,s,_,k2=m(im,bx); out[t]=np.concatenate([k2[:,:17],k3[:,:17,2:3],s[:,:17,None]],-1)
        np.savez(WORK/name/'depth.npz',K3=out); d=np.linalg.norm(out[...,:2]-K[:,:,:17,:2],axis=-1); print(name,T,'frames; distance to the first tracker, px, median',np.median(d).round(1),flush=True)
if __name__=='__main__': run(sys.argv[1:])
