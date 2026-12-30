"""flow_fiore.py flow|page|joins|store ARGS, mend A-B ... : flow_rdl.py for Fiore's twelve guards (set `fiore`, Getty 23v to 24v), in a folder of their own, work/flow_fiore and solved/flow_fiore.jsonl.
Every guard is kept on the side it is drawn on; the two Donnas are each other's other side. `flow stage` means every guard to every other guard."""
import os,sys,textwrap
import flow_rdl
from flow_rdl import flow,flow_page,flow_joins,flow_store,mend
LIKE=dict(DonnaDestra='Zornhut',DonnaSinistra='Zornhut',Finestra='Ochs',Longa='Langort',Breve='Pflug',Bicorno='Einhorn',Frontale='Hangetort',PortaDiFerro='Schrankhut',PortaMezana='Alber',Dente='Alber',DenteMezano='Alber',CodaLonga='Schrankhut')
NAMES=['F_'+n for n in LIKE]
flow.SETS.clear(); flow.SETS.update({n:'fiore' for n in NAMES})
flow.plain_=lambda n:LIKE[n[2:]]; flow.flip=lambda n:-1. if n=='F_DonnaSinistra' else 1.
flow.LINES.clear(); flow.LINES.update({(a,b):'F_Longa' for a in('F_DonnaDestra','F_DonnaSinistra') for b in('F_PortaDiFerro','F_PortaMezana','F_Dente','F_DenteMezano','F_CodaLonga')})
flow.POINT=('F_Finestra','F_Longa','F_Breve','F_Bicorno'); flow.OVER=(); flow.FLOW=flow.WORK/'flow_fiore'
flow.FREE['F_DonnaSinistra']=dict(starts=((0,0),(30,0),(-30,0),(60,0),(-60,0),(0,30),(30,30),(-30,-30)),sword=.05,elbow=.06)
flow.kind=flow_rdl.kind; flow_rdl.NAMES[:]=NAMES
for m in(flow_page,flow_joins,flow_store):
    for k in('FLOW','plain_','flip','kind','POINT','OVER'): setattr(m,k,getattr(flow,k))
FACE,TILT=dict(F_Finestra=42.),3.5; possible,ease_=flow.possible,flow.ease; easing=False; face=26.
def possible_(q,add,quick=False,arm=''):
    a=possible(q,add,quick,arm)
    for s in 'RL':      # flow.possible does not look at a forearm across the other shoulder, where both Donnas and the Finestra hold it
        if arm in('',s): v=flow.pos(.142-(flow.seg(q['el'+s],q['wr'+s],10)-q['sh'+'LR'[s=='L']][...,None,:]).norm(dim=-1)); add('through',(v/.006)**2+v/.006)
    c=q['cross']; g=flow.torch.linspace(.03,.95,24,dtype=c.dtype)[:,None]
    for s in 'RL':      # nor at the blade against his own upper arms
        if arm in('',s): x,y=q['sh'+s],q['el'+s]; b=c[...,None,:]+q['Rs'][...,2][...,None,:]*g; e=(y-x)[...,None,:]; h=(((b-x[...,None,:])*e).sum(-1)/(e*e).sum(-1)).clamp(0,1); v=flow.pos(.075-(b-x[...,None,:]-e*h[...,None]).norm(dim=-1)); add('through',(v/.006)**2+v/.006)
    if easing:
        f=-q['Rhead'][...,1]; add('face',(flow.pos(flow.torch.atan2(f[...,1],f[...,0]).abs()*57.2958-face)/1.6)**2); add('face',(flow.pos(flow.torch.asin(q['Rhead'][...,2,0].clamp(-.999,.999)).abs()*57.2958-TILT)/1.)**2)
        for t in('headj','head'): add('face',(flow.pos(.103-(flow.seg(q['cross'],q['cross']+q['Rs'][...,2]*1.,60)-q[t][...,None,:]).norm(dim=-1))/.002)**2)
        for s in 'RL': add('face',(flow.pos(.21-(q['wr'+s]-q['head']).norm(dim=-1))/.004)**2)
    return a
flow.possible=possible_
played=flow.played
def played_(id,m,M):
    f=played(id,m,M); c,u=(flow.np_([p[k] if k=='cross' else flow.np_(p['Rs'])[:,2] for p in M]) for k in('cross','u')); t=flow.np.linspace(.03,.95,60)[:,None]
    for s in 'RL':
        a,b=(flow.np_([p[k+s] for p in M]) for k in('sh','el')); d=[]
        for i in range(len(M)): x=c[i]+u[i]*t; e=b[i]-a[i]; h=flow.np.clip((x-a[i])@e/(e@e),0,1)[:,None]; d.append(float(flow.np.linalg.norm(x-a[i]-e*h,axis=1).min())-.045)
        if min(d)<0: f=f+[f'BLADE   goes {-1000*min(d):.0f} mm through the own upper arm.{s} at clip {int(flow.np.argmin(d))}']
    return f
flow.played=played_
def looking(n):
    """flow.ease, and he looks at the opponent with an upright head. Fiore draws the chest turned so far from him (Finestra, Donna la sinestra, Dente mezano) that no neck brings the face round: the trunk turns by what is missing, sword and feet stay"""
    global easing,face; easing,face=True,FACE.get(n,26.)
    try: return ease_(n)
    finally: easing=False
flow.ease=looking
FOLIO=dict(PortaDiFerro='23v',DonnaDestra='23v',Finestra='23v',DonnaSinistra='23v',Longa='24r',PortaMezana='24r',Breve='24r',Dente='24r',CodaLonga='24v',Bicorno='24v',Frontale='24v',DenteMezano='24v')
flow_page.side_name=lambda n:'left' if n=='F_DonnaSinistra' else 'right'; flow_page.source_of=lambda n:'Getty '+FOLIO[n[2:]]; flow_store.STORE=flow.HERE/'solved'/'flow_fiore.jsonl'
if __name__=='__main__' and sys.argv[1]=='mend':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(int(os.environ.get('POOL',10)),mp_context=flow.mp.get_context('spawn')) as P: [print(*r,flush=True) for r in P.map(mend,sys.argv[2:])]
elif __name__=='__main__':
    m=dict(flow=flow,page=flow_page,joins=flow_joins,store=flow_store)[sys.argv[1]]; sys.argv=sys.argv[1:]
    exec(textwrap.dedent(open(m.__file__).read().split("if __name__=='__main__':\n")[1]),m.__dict__)
