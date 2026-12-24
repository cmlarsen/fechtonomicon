"""Variations of a pose, made in the pose editor: other interpretations, the mirror image (a left-handed fencer), or the same guard on the other side (hands as before).
One file per variation: variants/ID.json. It is the authority; sets/variants/*.json are written from it, so that build.py and the review page treat a variation like any other pose (set:variants).
    base       the pose it comes from          mirrored   the body is the mirror image of the base
    lefty      the hands have changed places   men, pair  the numbers now        start   the numbers it was made with"""
import copy, datetime, glob, json, os, re
import numpy as np, gripuse as gu
H=os.path.dirname(os.path.abspath(__file__)); D_=H+'/variants'; SD=H+'/sets/variants'
SW={'R':'L','L':'R'}; other=lambda n:n[:-1]+SW[n[-1]] if n[-1] in SW else n
def load(): return {os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(D_+'/*.json'))}
def put(path,data): t=path+'.tmp'; json.dump(data,open(t,'w'),ensure_ascii=False); os.replace(t,path)
def bases():
    """every pose that is not a variation: name -> (its fields, its set)"""
    import importlib; o={}
    for f in [H+'/guards.py']+sorted(glob.glob(H+'/set_*.py')):
        m=os.path.basename(f)[:-3]
        if m!='set_variants': o.update({n:(g,m[4:] if m!='guards' else '') for n,g in importlib.import_module(m).G.items()})
    return o
def names(id,men): return [id] if len(men)==1 else [id+'_A',id+'_B']
def entry(n0,g,s,v,flip):
    """the fields of one man of a variation, from those of the man he comes from"""
    M,L=v['mirrored'],v['lefty']; hands=('thumb' if n0 in gu.THUMB else 'handshake','blade' if g.get('Lz') else 'pommel'); x=-1 if M else 1
    o={k:copy.deepcopy(g[k]) for k in('k','s','lead','text','hy','tipy','Lz','over','behind','front','ground','textonly') if k in g}
    o['img']=g['img'] if isinstance(g['img'],str) else (f'sets/{s}/' if s else '')+f"refs/{g['img']}.jpg"
    o['px']={(other(a) if M else a):(x*u,w) for a,(u,w) in g['px'].items() if M==L or a[:2] not in('el','wr')}      # with the hands unchanged on the other side the drawn arms say nothing
    o.update(opp=x*g['opp'],yaw=tuple(x*a for a in g['yaw']),hands=hands[::-1] if L else hands,kn=(0,0),ext=.995 if s in('','meyer2') else .985,flip=flip,mirrored=M,mesh=(n0,L),variant=v['id'],show='--')
    if M and 'lead' in g: o['lead']=SW[g['lead']]
    return o
def build(V=None):
    """G of set_variants.py"""
    B=bases(); G={}
    for id,v in (load() if V is None else V).items():
        for (n,m),n0 in zip(v['men'].items(),names(v['base'],v['men'])):
            if n0 in B: G[n]=entry(n0,*B[n0],v,m.get('flip',False)); G[n].update(air=dict(zip('RL',m['air'])),bend=m['bend'],headturn=m['headturn'])
    return G
def files(poses):
    """write the set files from all variations; poses: name -> solved pose, kept for the others"""
    os.makedirs(SD,exist_ok=True); V=load(); f=SD+'/poses.json'; P=json.load(open(f)) if os.path.exists(f) else {}; P.update(poses); al=[n for v in V.values() for n in v['men']]
    put(SD+'/params.json',{n:m['p'] for v in V.values() for n,m in v['men'].items()}); put(f,{n:P[n] for n in al}); put(SD+'/pairs.json',{i:v['pair'] for i,v in V.items() if v['pair']}); put(SD+'/flips.json',{n:m.get('flip',False) for v in V.values() for n,m in v['men'].items()})
def new_id(base):
    used=set(load())|{os.path.basename(f)[:-5].split('.')[0] for f in glob.glob(D_+'/deleted/*.json')}; i=1
    while f'{base}_v{i}' in used: i+=1
    return f'{base}_v{i}'
now=lambda:datetime.datetime.now().isoformat(timespec='seconds')
# ---------------------------------------------------------------- the mirror image of a pose
def mirror(S,m):
    """man (p, air, bend, headturn) -> his mirror image: left and right change places, the hands too"""
    q=S.split(np.r_[m['p'],np.zeros(sum(S.N.values())-len(m['p']))]); q={k:v.copy() for k,v in q.items()}; F=np.array([-1.,1,1]); ax=lambda v:[float(v[0]),-float(v[1]),-float(v[2])]; o={k:v.copy() for k,v in q.items()}
    for k in('pel','sw','sd'): o[k]=q[k]*F
    o['py']=-q['py']; o['pt']=q['pt']*[1,-1]; o['sp']=np.array(ax(q['sp'])); o['cam']=q['cam']*[1,-1,1]
    for a,b in(('clR','clL'),('aR','aL')): o[a],o[b]=q[b].copy(),q[a].copy()
    for a in('aR','aL'): o[a][0]*=-1
    for k in('phi','eth','kth','fy'): o[k]=-q[k][::-1]
    for k in('tau','lf'): o[k]=q[k][::-1].copy()
    d=S.unit(q['sd']); e0=S.unit(np.cross(d,[.31,.87,.38])); e1=np.cross(d,e0); o['roll'][0]=roll(S,o['sd'],(np.cos(q['roll'][0])*e0+np.sin(q['roll'][0])*e1)*F)
    return dict(p=np.concatenate([o[k] for k in S.N]).tolist(),air=list(m['air'])[::-1],bend=[ax(b) for b in m['bend']],headturn=ax(m['headturn']),flip=m.get('flip',False))
def roll(S,sd,ex): d=S.unit(np.asarray(sd)); e0=S.unit(np.cross(d,[.31,.87,.38])); return float(np.arctan2(ex@np.cross(d,e0),ex@e0))
# ---------------------------------------------------------------- the same guard on the other side, hands as before
def arms_start(job):
    """One start of the arm solve. The hands go back to where they were on the sword (old); shoulders, elbows, the turn of the blade and a little of its place are solved again
    with the solver's own rules for wrists, elbows and clearances. pin: hold the sword where it is (plays, where it meets the other man)."""
    import solve as S; from scipy.optimize import least_squares
    g,m,old,pin,dr,et=job; S.gu.assign({'t':g}); g['name']='t'; S.EXT=g['ext']; ks=list(S.N); of={k:sum(S.N[j] for j in ks[:i]) for i,k in enumerate(ks)}; p0=np.array(m['p'],float); q=S.split(np.array(old['p'],float)); p0[of['tau']:of['tau']+2]=q['tau']; p0[of['phi']:of['phi']+2]=q['phi']
    ix=[of[k]+j for k in('clR','clL','sw','sd','roll','phi','eth') for j in range(S.N[k])]; r0,_=S.fk(np.array(m['p'],float),dict(g,hR=g['hL'],hL=g['hR'],flip=False)); ws,wt=(250,120) if pin else (22,9); g=dict(g,wst=dict(R=1.,L=1.))
    def f(x):
        p=p0.copy(); p[ix]=x; r,_=S.fk(p,g); reach=lambda s:np.linalg.norm(r['sh'+s]-r['wr'+s]); e=[(r['cross']-r0['cross'])*ws,(r['tip']-r0['tip'])*wt]+[(r['sh'+s]-r0['sh'+s])*8 for s in 'RL']+[[max(0,.13-reach(s))*60,max(0,reach(s)-(S.UARM+S.FARM)*S.EXT+.002)*400] for s in 'RL']
        return np.r_[S.resid(p,g),np.concatenate(e)]
    x0=p0.copy(); x0[of['roll']]+=dr; x0[of['eth']:of['eth']+2]=et
    try: s=least_squares(f,x0[ix],loss='soft_l1',f_scale=1.5,max_nfev=60)
    except Exception: return None
    p0[ix]=s.x; return s.cost,p0.tolist()
def arms(jobs):
    """jobs: one (fields, mirror image, man as he was, pin) per man -> the men with new arms"""
    from multiprocessing import Pool; ST=[(dr,et) for dr in(0,np.pi) for et in((0,0),(1.2,0),(-1.2,0),(0,1.2),(0,-1.2))]
    with Pool(8) as po: R=po.map(arms_start,[(*j,*st) for j in jobs for st in ST],chunksize=1)
    return [dict(j[1],p=min((r for r in R[i*len(ST):(i+1)*len(ST)] if r),key=lambda r:r[0])[1]) for i,j in enumerate(jobs)]
if __name__=='__main__':      # used by the editor: jobs in, men out
    import sys; d=json.load(sys.stdin); sys.argv=sys.argv[:1]; print(json.dumps(arms(d)))
