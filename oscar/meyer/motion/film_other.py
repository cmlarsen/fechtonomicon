"""film_other.py NAME ... : a filmed exchange (work/NAME, after physics.py) from the other side: both men and their swords in the mirror, but both still right-handed, so the arms are solved anew (limbs.py) and the swords meet anew (physics.py). Results: work/NAME_other/limbs.json and physics.json.
EDGE: -1 where the other edge of the sword leads from this side.
TRY: what each one needed (prellhau2 has no way without a fault yet).
NAME try=ELBOWS,RIGHT,LEFT[,B's ...[,EDGE of A,EDGE of B[,FROM,TO]]]: other beginnings for a man whose arms go wrong: ELBOWS 0 as the film has them in the mirror, 1 hanging, and the hands turned by RIGHT and LEFT degrees about the hilt. Between the frames FROM and TO beige goes over to the elbows of the film. The result goes to work/NAME_other-try and is kept as NAME_other only by hand (`keep`)."""
import json,shutil,sys
import numpy as np
import physics as P
from scipy.spatial.transform import Rotation as Ro
from human import test
EDGE={'zwerch-a':(-1,1)}
TRY={'oberhau-a':'1,0,0,0,0,0,1,1','schielhau-a':'0,0,0,1,-30,0,-1,-1','krumphau-a':'1,-30,0,0,0,0,-1,1','gluetzhau-a':'0,0,0,0,0,0,-1,1','kronhau-a':'1,-30,0,0,0,0,-1,1,44,56','kurzhau-a':'1,30,0,0,0,0,1,1'}
M=np.diag([1.,-1,1]); SIDE=np.diag([-1.,1,1]); SWAP={'R':'L','L':'R'}
unit=lambda v:v/(np.linalg.norm(v)+1e-9)
def seen(r,edge=1,hang=0,turn=(0,0),w=1.):
    """one pose in the mirror. The hands keep their hold on the sword, but for `turn`; w: how much of `hang` and `turn` is left in this frame"""
    o={}
    for k,v in r.items():
        if isinstance(v,str) or k in('tau','phi'): o[k]=v; continue
        if k=='lf': o[k]=v[::-1]; continue
        v=np.array(v,float)
        if k in('Rsp','Jsp'): o[k]=(M@v@SIDE if k=='Rsp' else v@M).tolist(); continue
        n=k[:-1]+SWAP[k[-1]] if k[-1] in SWAP and k not in('Rs',) else k; o[n]=M@v@SIDE if v.shape==(3,3) else v@M
    R0,c0=np.array(r['Rs'],float),np.array(r['cross'],float); x,z=edge*M@R0[:,0],M@R0[:,2]; Rs=np.stack([x,np.cross(z,x),z],1); c=M@c0; o['Rs'],o['cross'],o['tip'],o['pommel']=Rs,c,c+Rs[:,2]*P.BLADE,c-Rs[:,2]*P.POMMEL
    for h,a in zip('RL',turn):
        Q=Rs@Ro.from_euler('z',a*w,degrees=True).as_matrix()@R0.T; o['Rh'+h]=Q@np.array(r['Rh'+h],float); o['wr'+h]=c+Q@(np.array(r['wr'+h],float)-c0); o['ha'+h]=c+Q@(np.array(r['ha'+h],float)-c0)
        if hang: sg=-1 if h=='R' else 1; S,W=np.array(o['sh'+h]),o['wr'+h]; el,n=P.limb(S[None],W[None],P.UARM,P.FARM,(w*(np.array(o['Rch'])@[sg*.5,.45,-.75])+(1-w)*unit(o['el'+h]-(S+W)/2))[None]); o['el'+h],o['en'+h]=el[0],n[0]
    return {k:v.tolist() if hasattr(v,'tolist') else v for k,v in o.items()}
def throat(men,fps,near=.105):
    """arms whose bones come nearer to the middle of the neck than an arm is thick: human.py does not see an upper arm flat across the throat"""
    def far(p,a,b): d=b-a; t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1)[:,None]; return np.linalg.norm(a+t*d-p,axis=1)
    o=[]
    for who,F in zip('AB',men):
        g=lambda k:np.array([r[k] for r in F],float); neck=(g('shR')+g('shL'))/2+g('Rch')[:,:,2]*.09
        for h in 'RL':
            d=np.minimum(far(neck,g('sh'+h)*.6+g('el'+h)*.4,g('el'+h)),far(neck,g('el'+h),g('wr'+h)))
            if d.min()<near: o.append(f'THROAT {who}.arm.{h}: {d.min()*100:.1f} cm from the middle of the neck at {d.argmin()/fps:.2f} s')
    return o
def told(spec):
    swap=lambda x:x[:-1]+SWAP[x[-1]] if x[-1] in SWAP else x; s={k:spec[k] for k in('land','hit') if k in spec}
    if 'land' in s: s['land']={**s['land'],'on':swap(s['land'].get('on','head'))}
    if 'hit' in s: s['hit']=[{**h,'on':swap(h['on'])} for h in s['hit']]
    for m in 'AB': s[m]={k:{f:-a for f,a in spec[m][k].items()} for k in('turn','chest') if k in spec.get(m,{})}
    return s
def run(name,how=''):
    m=json.load(open(P.WORK/name/'motion.json')); men=json.load(open(P.WORK/name/'limbs.json'))['men']; new=name+'_other'+how.replace('try=','-').replace(',','_'); at=P.WORK/new; (at/'specs').mkdir(parents=True,exist_ok=True); e=EDGE.get(name,(1,1)); h=[float(x) for x in how[4:].split(',')] if how else [0,0,0]; e=tuple(int(x) for x in h[6:8]) or e; a,b=h[8:] or (1e6,2e6); h=h if len(h)>3 else h*2
    men=[[seen(r,s,k[0],k[1:],float(np.clip((b-i)/(b-a),0,1)) if x is men[0] else 1.) for i,r in enumerate(x)] for x,s,k in zip(men,e,(h[:3],h[3:6]))]; json.dump({**m,'name':new,'men':men},open(at/'motion.json','w')); json.dump(told(json.load(open(P.HERE/'specs'/f'{name}.json'))),open(at/'specs'/f'{new}.json','w'))
    P.apply=lambda men,spec,lo:men; here=P.HERE; P.HERE=at; P.run(new); P.HERE=here; men=json.load(open(at/'limbs.json'))['men']; f=test({**m,'name':new,'men':men})[0]+throat(men,m['fps']); print(new,len(f),'faults'); [print('   ',x) for x in f[:30]]
def keep(new):
    """a try becomes the result"""
    to=P.WORK/(new.split('_other')[0]+'_other'); shutil.rmtree(to,ignore_errors=True); shutil.copytree(P.WORK/new,to)
    for f in('limbs.json','physics.json','motion.json'):
        x=json.load(open(to/f)); x['name']=to.name; json.dump(x,open(to/f,'w'))
    for f in(to/'specs').glob('*.json'): f.rename(to/'specs'/f'{to.name}.json')
if __name__=='__main__':
    L=[x for x in sys.argv[1:] if not x.startswith('try=')]; how=''.join(x for x in sys.argv[1:] if x.startswith('try='))
    [keep(n) for n in L[1:]] if L[0]=='keep' else [run(n,how) for n in L]
