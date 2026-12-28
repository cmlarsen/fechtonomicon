"""flow_rdl.py flow|page|joins|store ARGS, mend A-B ... : flow.py, flow_page.py, flow_joins.py and flow_store.py for the guards after Ringeck, Danzig and Lew (set `rdl`), in a folder of their own, work/flow_rdl and solved/flow_rdl.jsonl.
The text of flow.py is part of the stamp of every stored move, so it stays as it is; here only its lists are changed, in the main process and in every worker. `flow stage` means every guard to every other guard."""
import json,os,sys,textwrap,time
import numpy as np
import flow
MEYER=dict(TagShoulder='Tag',TagRDL='Tag',OchsRDL='Ochs',PflugRDL='Pflug',AlberRDL='Alber',LangortRDL='Langort',SchrankhutRDL='Schrankhut')
NAMES=['TagShoulder','TagShoulder_other','TagRDL','TagRDL_other','OchsRDL','OchsRDL_other','PflugRDL','PflugRDL_other','AlberRDL','AlberRDL_other','LangortRDL','LangortRDL_other','SchrankhutRDL','SchrankhutRDL_other']
TURNED=('TagShoulder_other','TagRDL_other','PflugRDL','OchsRDL_other','SchrankhutRDL_other','AlberRDL','LangortRDL'); swap=lambda n:n[:-6] if n.endswith('_other') else n+'_other'
flow.SETS.clear(); flow.SETS.update({n:'rdl' for n in NAMES})
flow.plain_=lambda n:MEYER.get(n.split('_')[0],n.split('_')[0]); flow.flip=lambda n:-1. if n in TURNED else 1.
flow.LINES.clear(); flow.LINES.update({(a,b):'LangortRDL' for a in('TagShoulder','TagRDL') for b in NAMES if b[:5] in('Pflug','Alber') or b=='SchrankhutRDL_other'}); flow.LINES.update({(swap(a),b):'LangortRDL_other' for a,b_ in list(flow.LINES) for b in[b_] if b_[:5] in('Pflug','Alber')})
flow.POINT=tuple(n for n in NAMES if n[:3] in('Och','Pfl','Alb','Lan')); flow.OVER=('TagRDL','TagRDL_other'); flow.FLOW=flow.WORK/'flow_rdl'
flow.FREE['LangortRDL_other']=dict(starts=((0,0),(20,0),(-20,0),(0,-20)),sword=.03)
flow.stage_ids=lambda:[f'{a}-{b}' for a in NAMES for b in NAMES if a!=b]; flow.ids=flow.stage_ids
kind=flow.kind; flow.kind=lambda a,b:'change' if a[:3]=='Tag' and b[:5]=='Schra' and (a,b) not in flow.LINES else kind(a,b)
from grip import free; flow.possible=free(flow.possible)
import flow_page,flow_joins,flow_store
SOURCE=dict(TagShoulder='Ringeck 34v, Danzig 26r',TagRDL='Ringeck 34v, Danzig 26r',OchsRDL='Danzig 25v',PflugRDL='Danzig 25v',AlberRDL='Ringeck 34r, Danzig 26r',LangortRDL='Danzig 36r',SchrankhutRDL='Danzig 17r')
flow_page.source_of=lambda n:SOURCE[n.split('_')[0]]; flow_store.STORE=flow.HERE/'solved'/'flow_rdl.jsonl'
def longer(P,k):
    """the same way in k times the time"""
    from scipy.interpolate import CubicSpline
    from scipy.spatial.transform import Rotation as Ro,Slerp
    n=len(P); t=np.arange(n); u=np.linspace(0,n-1,round((n-1)*k)+1); o={}
    for z in P[0]:
        x=np.stack([np.asarray(p[z],float) for p in P]); y=Slerp(t,Ro.from_matrix(x))(u).as_matrix() if x.shape[1:]==(3,3) else CubicSpline(t,x)(u); o[z]=flow.T_(y).float()
    return o,len(u)
def mend(id):
    """a move with one or two small faults: solved again from where it is, with 1, 1.2, 1.4 and 1.7 times the time. The first without a fault is kept, and what looks better after it"""
    f=flow.FLOW/f'{id}.json'; t0=time.time(); a,b=id.split('-'); S=flow.stations(); A,B=S[a],S[b]
    if not f.exists() or (x:=json.load(open(f)))['key']!=flow.stamp(A,B) or not x['faults_text']: return id,None,0
    best=None; P=[flow.pull(p) for p in x['men'][0]]
    for k in(1.,1.2,1.4,1.7):
        base,n=longer(P,k); m={**x['plan'],'mend':k}; T=(n-1)/flow.FPS; r=T/m['T']; m.update(T=T,n=n,foot=[v*r for v in m['foot']],**{z:m[z]*r for z in('hit','line') if z in m},**({'sweep':[v*r for v in m['sweep']]} if 'sweep' in m else {}))
        m,M,E=flow.move(a,b,A,B,m,base,flow.torch.arange(n)/flow.FPS,None,600); F=flow.test(dict(name=id,trim=[0,n-1],fps=flow.FPS,men=[M]),deep=9)[0]; F=F or flow.played(id,m,M); c=len(F)*1000+.4*sum(E.values())+flow.ugly(a,b,M)
        if best is None or c<best[0]: best=(c,m,M,E,F)
        if best[0]<1000 and not F and c>best[0]: break
    c,m,M,E,F=best; was=len(x['faults_text'])*1000+.4*sum(x['cost'].values())+flow.ugly(a,b,x['men'][0])
    if c<was: json.dump({**x,'judged':not F,'plan':m,'cost':{k_:round(v,1) for k_,v in E.items()},'looks':{k_:round(v,2) for k_,v in dict(flow.flaws(M),wound=flow.wound(M),score=c).items()},'faults_text':F,'trim':[0,len(M)-1],'men':[M]},open(f,'w'))
    return id,F if c<was else x['faults_text'],time.time()-t0,m['mend'],round(was),round(c)
if __name__=='__main__' and sys.argv[1]=='mend':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(int(os.environ.get('POOL',10)),mp_context=flow.mp.get_context('spawn')) as P: [print(*r,flush=True) for r in P.map(mend,sys.argv[2:])]
elif __name__=='__main__':
    m=dict(flow=flow,page=flow_page,joins=flow_joins,store=flow_store)[sys.argv[1]]; sys.argv=sys.argv[1:]
    exec(textwrap.dedent(open(m.__file__).read().split("if __name__=='__main__':\n")[1]),m.__dict__)
