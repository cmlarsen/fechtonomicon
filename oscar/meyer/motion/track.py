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
def _dp_unflip(K,part,flip_pen=22.):
    idx=[x for p in part for x in p]; T=len(K); K=K.copy()
    for i in range(K.shape[1]):
        S=[K[:,i],np.array([swap(q,part) for q in K[:,i]])]
        C=np.zeros((T,2)); B=np.zeros((T,2),int)
        for t in range(T):
            w=K[t,i,idx,2].mean()
            for a in(0,1):
                u=(0. if a==0 else flip_pen*w)
                if t==0: C[t,a]=u; continue
                tr=[C[t-1,b]+np.minimum(np.linalg.norm(S[a][t][idx,:2]-S[b][t-1][idx,:2],axis=1),120).mean() for b in(0,1)]
                B[t,a]=int(np.argmin(tr)); C[t,a]=min(tr)+u
        a=int(np.argmin(C[-1])); seq=[]
        for t in range(T-1,-1,-1): seq.append(a); a=B[t,a]
        for t,a in enumerate(seq[::-1]): K[t,i]=S[a][t]
    return K
def unflip(K):
    """Keep each side on its own limb: whole legs/arms first, then distal forearms and wrists where crossed arms swap."""
    K=_dp_unflip(K,PAIRS[3:],22.)        # legs
    K=_dp_unflip(K,PAIRS[:3],22.)        # whole arms (sh, el, wr)
    K=_dp_unflip(K,PAIRS[1:3],32.)       # distal arms (el, wr)
    K=_dp_unflip(K,PAIRS[2:3],38.)       # wrists only
    return K

def _patch_flow(g0,g1,pt,lk):
    offs=np.array([(dx,dy) for dy in(-6,0,6) for dx in(-6,0,6)],np.float32)
    p0=(pt[None,:]+offs).reshape(-1,1,2)
    p1,st1,_=cv2.calcOpticalFlowPyrLK(g0,g1,p0,None,**lk)
    if p1 is None or st1 is None: return None
    pb,st0,_=cv2.calcOpticalFlowPyrLK(g1,g0,p1,None,**lk)
    if pb is None or st0 is None: return None
    ok=(st1[:,0]==1)&(st0[:,0]==1)&(np.linalg.norm(pb[:,0]-p0[:,0],axis=1)<4.5)
    if ok.sum()<3: return None
    return pt+np.median(p1[ok,0]-p0[ok,0],axis=0)

def flow_repair(fs,K,scale,onehand=False):
    """Gate teleports and one-handed wrist-collapses, then bridge gaps with patch PyrLK optical flow."""
    K=K.copy(); T,n=K.shape[:2]; G=[cv2.cvtColor(cv2.imread(str(f)),cv2.COLOR_BGR2GRAY) for f in fs]
    lk=dict(winSize=(21,21),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,20,0.03))
    fixed=[]
    for i in range(n):
        m=float(scale[i]); bad=np.zeros((T,26),bool)
        for j in(7,8,9,10):
            xy=K[:,i,j,:2]; sc=K[:,i,j,2]
            for t in range(T):
                nb=[xy[k] for k in(t-2,t-1,t+1,t+2) if 0<=k<T and sc[k]>.60]
                if len(nb)>=2 and np.linalg.norm(xy[t]-np.median(nb,0))>.28*m and sc[t]<.72: bad[t,j]=True
        if onehand:
            # Find contiguous runs where left and right wrists collapse together; flag the wrist that jumped in/out
            d=np.linalg.norm(K[:,i,9,:2]-K[:,i,10,:2],axis=1)
            col=d<.08*m
            for t in range(1,T-1):
                if not col[t] and col[t-1] and col[t+1]: col[t]=True
            ix=np.flatnonzero(col)
            if len(ix):
                for g in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1):
                    a,b=int(g[0]),int(g[-1])
                    jp={}
                    for j in(9,10):
                        v=0.
                        if a>0: v+=float(np.linalg.norm(K[a,i,j,:2]-K[a-1,i,j,:2]))
                        if b+1<T: v+=float(np.linalg.norm(K[b+1,i,j,:2]-K[b,i,j,:2]))
                        jp[j]=v
                    sc9,sc10=float(K[a:b+1,i,9,2].mean()),float(K[a:b+1,i,10,2].mean())
                    if jp[10]>jp[9]+.12*m or (jp[10]>jp[9] and sc10<sc9-.04): bad[a:b+1,10]=True
                    elif jp[9]>jp[10]+.12*m or (jp[9]>jp[10] and sc9<sc10-.04): bad[a:b+1,9]=True
                    elif sc10<sc9-.08 and sc10<.72: bad[a:b+1,10]=True
                    elif sc9<sc10-.08 and sc9<.72: bad[a:b+1,9]=True
        for j in(7,8,9,10):
            sc=K[:,i,j,2]; good=(sc>=.68)&(~bad[:,j])
            if not good.any(): continue
            fwd=np.full((T,2),np.nan); bwd=np.full((T,2),np.nan); fage=np.full(T,999); bage=np.full(T,999)
            pt=None; age=999
            for t in range(T):
                if good[t]: pt=K[t,i,j,:2].astype(np.float32); age=0; fwd[t]=pt; fage[t]=0
                elif pt is not None and age<16:
                    nx=_patch_flow(G[t-1],G[t],pt,lk)
                    if nx is not None: pt=nx.astype(np.float32); age+=1; fwd[t]=pt; fage[t]=age
                    else: pt=None; age=999
            pt=None; age=999
            for t in range(T-1,-1,-1):
                if good[t]: pt=K[t,i,j,:2].astype(np.float32); age=0; bwd[t]=pt; bage[t]=0
                elif pt is not None and age<16:
                    nx=_patch_flow(G[t+1],G[t],pt,lk)
                    if nx is not None: pt=nx.astype(np.float32); age+=1; bwd[t]=pt; bage[t]=age
                    else: pt=None; age=999
            gix=np.flatnonzero(good); rep=[]
            for t in range(T):
                if good[t]: continue
                has_f,has_b=not np.isnan(fwd[t,0]),not np.isnan(bwd[t,0])
                # nearest good anchors for bounded bridge fallback when occluded over uniform mask/jacket
                pos=int(np.searchsorted(gix,t))
                t0=int(gix[pos-1]) if pos>0 else -1; t1=int(gix[pos]) if pos<len(gix) else -1
                lin=None
                if t0>=0 and t1>=0 and (t1-t0)<=18:
                    u=(t-t0)/(t1-t0); lin=(1-u)*K[t0,i,j,:2]+u*K[t1,i,j,:2]
                if has_f and has_b:
                    wf,wb=1./(fage[t]+.5),1./(bage[t]+.5); est=(fwd[t]*wf+bwd[t]*wb)/(wf+wb); conf=.58
                elif has_f or has_b:
                    fl=fwd[t] if has_f else bwd[t]; ag=fage[t] if has_f else bage[t]
                    est=(.65*fl+.35*lin) if (lin is not None and ag>2) else fl; conf=.48 if lin is not None else .42
                elif bad[t,j] and lin is not None:
                    est=lin; conf=.38
                else:
                    if bad[t,j]: K[t,i,j,2]*=.1; rep.append(t)
                    continue
                if bad[t,j] or (sc[t]<.62 and np.linalg.norm(K[t,i,j,:2]-est)>.12*m):
                    K[t,i,j,:2]=est; K[t,i,j,2]=conf; rep.append(t)
            if rep: fixed.append(f"{'AB'[i]}.{['elL','elR','wrL','wrR'][j-7]}:{rep[0]}-{rep[-1]}({len(rep)})")
    if fixed: print('  flow_repair:',', '.join(fixed))
    return K

def blades(fs,K,sp=None):
    import weapon as wp
    wk=wp.get(sp); onehand=wk['onehand']; blen=wk['blade']
    I=[cv2.imread(str(f)) for f in fs]; lum=np.array([im[::8,::8].mean() for im in I]); ok=lum>.8*np.median(lum)
    use=[I[i] for i in np.where(ok)[0]][::max(1,int(ok.sum()/45))]; bg=np.median(np.stack(use),0).astype(np.uint8)
    bg_gray=cv2.GaussianBlur(cv2.cvtColor(bg,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1)
    T,n=K.shape[:2]; H,W=bg.shape[:2]; ang=np.arange(NTH)*2*np.pi/NTH; ux=np.stack([np.cos(ang),np.sin(ang)],1); pv=np.stack([-np.sin(ang),np.cos(ang)],1)
    head=np.linalg.norm(K[:,:,17,:2]-K[:,:,[15,16],:2].mean(2),axis=2); scale=np.percentile(head,85,axis=0)/1.72
    score=np.zeros((T,n,NTH)); length=np.zeros((T,n,NTH)); start=np.zeros((T,n,NTH,2))
    for t in range(T):
        if not ok[t]: continue
        d=cv2.absdiff(I[t],bg).max(2).astype(np.float32); d=np.minimum(cv2.GaussianBlur(d,(0,0),1),70)
        gray=cv2.GaussianBlur(cv2.cvtColor(I[t],cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1)
        for i in range(n):
            m=scale[i]; wr=K[t,i,10,:2]; wl=K[t,i,9,:2]; el=K[t,i,8,:2]; fa=el-wr; fl=np.linalg.norm(fa)
            # For one-handed swords the crossguard sits at the knuckles (~6.5 cm past the wrist along the forearm)
            orig=wr-(fa/fl)*(.065*m) if (onehand and fl>.06*m and K[t,i,8,2]>.35) else wr
            offs=(-.075,-.05,-.025,0,.025,.05,.075) if onehand else (-.05,-.025,0,.025,.05)
            r=np.arange(.06*m if onehand else .08*m,(blen+.16)*m,3.); best=None
            for o in offs:
                P=orig+pv[:,None]*o*m+ux[:,None]*r[None,:,None]
                smp=lambda A,Q:cv2.remap(A,Q[...,0].astype(np.float32),Q[...,1].astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
                mid=smp(d,P); side=np.maximum(smp(d,P+pv[:,None]*11),smp(d,P-pv[:,None]*11)); g_bg=np.clip(mid-side,-25,45)-7
                # narrow bright foreground ridge (recovers blades crossing dark masks/jackets without firing on wide sleeves or dark stripes)
                lm=smp(gray,P); l1=smp(gray,P+pv[:,None]*6); l2=smp(gray,P-pv[:,None]*6)
                ridge=np.maximum(0.,np.minimum(lm-l1,lm-l2))
                bm=smp(bg_gray,P); b1=smp(bg_gray,P+pv[:,None]*6); b2=smp(bg_gray,P-pv[:,None]*6)
                bg_ridge=np.maximum(0.,np.minimum(bm-b1,bm-b2))
                fg_ridge=np.maximum(0.,ridge-bg_ridge)*(mid>12.)
                g=np.where(fg_ridge>10.,np.maximum(g_bg,np.clip(fg_ridge,0,36)*.65-6.),g_bg)
                cs=np.cumsum(g,1); j=cs.argmax(1); v=cs.max(1)*(1-abs(o)*2.5)
                if best is None: best=v.copy(); L=r[j].copy(); O=np.full(NTH,o)
                else: u=v>best; best[u]=v[u]; L[u]=r[j][u]; O[u]=o
            # penalize rays pointing straight back down the fencer's own forearm (wrR -> elR)
            if fl>.06*m and K[t,i,8,2]>.35: best-=240.*np.maximum(0.,(ux@(fa/fl)-.82)/.18)
            if not onehand:
                h=wr-wl; sep=np.linalg.norm(h)/m
                if sep>.05: best+=min(sep,.16)/.16*160*(ux@(h/np.linalg.norm(h))-1)*.8
            score[t,i]=best; length[t,i]=L; start[t,i]=orig+pv*O[:,None]*m
    out=np.zeros((T,n,5)); k=np.arange(NTH); dd=np.abs(k[:,None]-k[None]); dd=np.minimum(dd,NTH-dd); pen=np.minimum(dd**2*.6,900.)
    for i in range(n):
        C=score[0,i].copy(); B=np.zeros((T,NTH),int)
        for t in range(1,T): m_=C[:,None]-pen; B[t]=m_.argmax(0); C=m_.max(0)+score[t,i]
        a=int(C.argmax())
        for t in range(T-1,-1,-1):
            s=start[t,i,a]; e=s+ux[a]*length[t,i,a]; out[t,i]=[*s,*e,np.clip(score[t,i,a]/600,0,1)]; a=B[t,a]
    return out,scale,ok,bg

if __name__=='__main__':
    import weapon as wp
    for name in sys.argv[1:]:
        sp=spec(name); fs=frames(name,sp); f=WORK/name/'people.npy'; st=WORK/name/'people.txt'; key=(WORK/name/'src.txt').read_text()+str(sp.get('side','left'))
        if f.exists() and st.exists() and st.read_text()==key: K=np.load(f)
        else: K=people(fs,sp); np.save(f,K); st.write_text(key)
        K=unflip(K)
        head=np.linalg.norm(K[:,:,17,:2]-K[:,:,[15,16],:2].mean(2),axis=2); sc0=np.percentile(head,85,axis=0)/1.72
        K=flow_repair(fs,K,sc0,wp.get(sp)['onehand'])
        B,scale,ok,bg=blades(fs,K,sp); cv2.imwrite(str(WORK/name/'bg.jpg'),bg)
        np.savez(WORK/name/'track.npz',K=K,blade=B,scale=scale,ok=ok)
        print(name,len(fs),'frames, px per metre',scale.round(),'blade seen',(B[:,:,4]>.3).mean(0).round(2))
