import json,os,subprocess,sys
from pathlib import Path
import cv2
import numpy as np

HERE=Path(__file__).resolve().parent; WORK=Path(os.environ.get('OSCAR_WORK',Path.home()/'Library/Caches/oscar-motion/work'))
CLIPS=Path(os.environ.get('MEYER_CLIPS',Path.home()/'Desktop/Meyer Class clips'))
FPS=30
NTH=180

def spec(name): return json.loads((HERE/'specs'/f'{name}.json').read_text())

def frames(name,sp):
    d=WORK/name/'frames'; src=CLIPS/sp['clip']
    stamp=WORK/name/'src.txt'; key=f"{sp['clip']} {sp.get('from',0)} {sp.get('to','')}"
    if not (stamp.exists() and stamp.read_text()==key):
        d.mkdir(parents=True,exist_ok=True)
        for f in d.glob('*.jpg'): f.unlink()
        t=['-t',str(sp['to']-sp.get('from',0))] if 'to' in sp else []
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sp.get('from',0)),'-i',str(src),*t,'-vf',f'fps={FPS}','-q:v','2','-start_number','0',str(d/'%04d.jpg')],check=True)
        stamp.write_text(key)
    return sorted(d.glob('*.jpg'))

def people(fs,sp):
    import onnxruntime as ort
    from rtmlib import BodyWithFeet
    make=ort.InferenceSession
    def session(path_or_bytes,**k):
        o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('OSCAR_THREADS',5)); o.add_session_config_entry('session.intra_op.allow_spinning','0')
        return make(path_or_bytes,sess_options=o,providers=[('CoreMLExecutionProvider',{'ModelFormat':'MLProgram','MLComputeUnits':'ALL'}),'CPUExecutionProvider'] if sys.platform=='darwin' else ['CPUExecutionProvider'])
    ort.InferenceSession=session
    net=BodyWithFeet(mode='performance',backend='onnxruntime',device='cpu')
    n=1 if sp.get('solo') else 2; out=np.zeros((len(fs),n,26,3)); last=None
    for t,f in enumerate(fs):
        im=cv2.imread(str(f))
        try: k,s=net(im)
        except Exception as e:
            if t%10==0: print('nobody found in frame',t,type(e).__name__)
            k,s=[],[]
        c=[np.c_[a,b] for a,b in zip(k,s)]
        size=lambda q: np.ptp(q[:,1])*q[:,2].mean()
        c=sorted(c,key=size,reverse=True)[:n+1]
        uniq=[]
        for q in c:
            if all(np.linalg.norm(q[:,:2]-u[:,:2],axis=1).mean()>40 for u in uniq): uniq.append(q)
        c=uniq[:n]
        if last is None:
            if len(c)<n: continue
            c=sorted(c,key=lambda q:q[19,0]); c=c[::-1] if sp.get('side','left')=='right' else c
            out[:t+1]=np.array(c)
        else:
            cost=lambda q,i:np.linalg.norm(q[:,:2]-last[i][:,:2],axis=1).mean()
            got={}
            if len(c)==2 and n==2:
                got={0:c[0],1:c[1]} if cost(c[0],0)+cost(c[1],1)<=cost(c[1],0)+cost(c[0],1) else {0:c[1],1:c[0]}
            elif c: i=min(range(n),key=lambda i:cost(c[0],i)); got={i:c[0]}
            for i in range(n):
                out[t,i]=got.get(i,last[i]*[1,1,.2])
        last=out[t]
    return out

PAIRS=[(5,6),(7,8),(9,10),(11,12),(13,14),(15,16),(20,21),(22,23),(24,25)]
def swap(q,pairs):
    q=q.copy()
    for a,b in pairs: q[[a,b]]=q[[b,a]]
    return q
def unflip(K):
    """Keep each side on its own limb: exchange left and right where that makes the motion continuous."""
    legs,arms=PAIRS[3:],PAIRS[:3]; K=K.copy()
    for i in range(K.shape[1]):
        for part in(legs,arms):
            idx=[x for p in part for x in p]; T=len(K); S=[K[:,i],np.array([swap(q,part) for q in K[:,i]])]
            C=np.zeros((T,2)); B=np.zeros((T,2),int)
            for t in range(T):
                w=K[t,i,idx,2].mean()
                for a in(0,1):
                    u=(.0 if a==0 else 22*w)
                    if t==0: C[t,a]=u; continue
                    tr=[C[t-1,b]+np.minimum(np.linalg.norm(S[a][t][idx,:2]-S[b][t-1][idx,:2],axis=1),120).mean() for b in(0,1)]
                    B[t,a]=int(np.argmin(tr)); C[t,a]=min(tr)+u
            a=int(np.argmin(C[-1])); seq=[]
            for t in range(T-1,-1,-1): seq.append(a); a=B[t,a]
            for t,a in enumerate(seq[::-1]): K[t,i]=S[a][t]
    return K

def blades(fs,K):
    I=[cv2.imread(str(f)) for f in fs]; lum=np.array([im[::8,::8].mean() for im in I]); ok=lum>.8*np.median(lum)
    use=[I[i] for i in np.where(ok)[0]][::max(1,int(ok.sum()/45))]; bg=np.median(np.stack(use),0).astype(np.uint8)
    T,n=K.shape[:2]; H,W=bg.shape[:2]; ang=np.arange(NTH)*2*np.pi/NTH; ux=np.stack([np.cos(ang),np.sin(ang)],1); pv=np.stack([-np.sin(ang),np.cos(ang)],1)
    head=np.linalg.norm(K[:,:,17,:2]-K[:,:,[15,16],:2].mean(2),axis=2); scale=np.percentile(head,85,axis=0)/1.72
    score=np.zeros((T,n,NTH)); length=np.zeros((T,n,NTH)); start=np.zeros((T,n,NTH,2)); prev=None
    for t in range(T):
        if not ok[t]: continue
        d=cv2.absdiff(I[t],bg).max(2).astype(np.float32); d=np.minimum(cv2.GaussianBlur(d,(0,0),1),70)
        for i in range(n):
            m=scale[i]; wr=K[t,i,10,:2]; wl=K[t,i,9,:2]; r=np.arange(.10*m,1.12*m,3.); best=None
            for o in(-.05,-.025,0,.025,.05):
                P=wr+pv[:,None]*o*m+ux[:,None]*r[None,:,None]
                smp=lambda Q:cv2.remap(d,Q[...,0].astype(np.float32),Q[...,1].astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
                mid=smp(P); side=np.maximum(smp(P+pv[:,None]*11),smp(P-pv[:,None]*11)); g=np.clip(mid-side,-25,45)-7
                cs=np.cumsum(g,1); j=cs.argmax(1); v=cs.max(1)*(1-abs(o)*3)
                if best is None: best=v.copy(); L=r[j].copy(); O=np.full(NTH,o)
                else: u=v>best; best[u]=v[u]; L[u]=r[j][u]; O[u]=o
            h=wr-wl; sep=np.linalg.norm(h)/m
            if sep>.05: best+=min(sep,.16)/.16*160*(ux@(h/np.linalg.norm(h))-1)*.8
            score[t,i]=best; length[t,i]=L; start[t,i]=wr+pv*O[:,None]*m
    out=np.zeros((T,n,5)); k=np.arange(NTH); dd=np.abs(k[:,None]-k[None]); dd=np.minimum(dd,NTH-dd); pen=np.minimum(dd**2*.6,900.)
    for i in range(n):
        C=score[0,i].copy(); B=np.zeros((T,NTH),int)
        for t in range(1,T): m_=C[:,None]-pen; B[t]=m_.argmax(0); C=m_.max(0)+score[t,i]
        a=int(C.argmax())
        for t in range(T-1,-1,-1):
            s=start[t,i,a]; e=s+ux[a]*length[t,i,a]; out[t,i]=[*s,*e,np.clip(score[t,i,a]/600,0,1)]; a=B[t,a]
    return out,scale,ok,bg

if __name__=='__main__':
    for name in sys.argv[1:]:
        sp=spec(name); fs=frames(name,sp); f=WORK/name/'people.npy'; st=WORK/name/'people.txt'; key=(WORK/name/'src.txt').read_text()+str(sp.get('side','left'))
        if f.exists() and st.exists() and st.read_text()==key: K=np.load(f)
        else: K=people(fs,sp); np.save(f,K); st.write_text(key)
        K=unflip(K); B,scale,ok,bg=blades(fs,K); cv2.imwrite(str(WORK/name/'bg.jpg'),bg)
        np.savez(WORK/name/'track.npz',K=K,blade=B,scale=scale,ok=ok)
        print(name,len(fs),'frames, px per metre',scale.round(),'blade seen',(B[:,:,4]>.3).mean(0).round(2))
