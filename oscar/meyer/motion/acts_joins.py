"""acts_joins.py : how far a cut, a thrust or a step back may overlap with the move before and after it, tested as flow_joins.py does. Writes work/acts/page.json (guards, moves of flow.py and strokes of acts.py in one list), work/acts/plan.json (what a fencer can do from which guard, as ids) and work/acts/tight.json (seconds of overlap of every pair that the app can play).
acts_joins.py whole : the sequences of WHOLE as one piece, by human.py and the outside judge. acts_joins.py page : only page.json and plan.json again. acts_joins.py ID ... : only the pairs with these moves; acts_joins.py strikes : the pairs with a stroke of strike.py."""
import flow_joins,verify
from flow import *
from flow_page import moves,pack
ACTS=WORK/'acts'; STRIKES=WORK/'strikes'; PACE=1.2; flow_joins.FLOW=ACTS; played_=flow_joins.play; other=lambda n:n[:-6] if n.endswith('_other') else n+'_other'
GUARDS=['Zornhut','Tag','Ochs','Langort','Pflug','Alber','Einhorn','Schluessel','Hangetort','Eisenport','Schrankhut','Nebenhut','Wechsel']; DRAWN_LEFT={'Langort','Pflug','Hangetort','Eisenport','Wechsel'}
left=lambda n:(n.replace('_other','') in DRAWN_LEFT)!=n.endswith('_other'); on=lambda g,s:g if left(g)==s else other(g)
CUTS={'oberhau':('Tag','Alber'),'zornhau':('Zornhut','Wechsel'),'mittelhau':('Zornhut','Langort'),'unterhau':('Nebenhut','Ochs'),'zwerchhau':('Zornhut','Ochs'),'krumphau':('Zornhut','Eisenport'),'schielhau':('Tag','Ochs')}; FILES=dict(mittelhau='mittelhau',unterhau='unterhau',zwerchhau='zwerch',krumphau='krump',schielhau='schiel')
WIND=dict(Tag='Ochs',Zornhut='Ochs',Nebenhut='Pflug',Langort='Pflug',Wechsel='Pflug')
def play(jobs,fps):
    """strokes of strike.py are solved for the pace of the stage and judged at it; as soon as a move of flow.py is among them, all is judged at the pace that one was solved for"""
    fast={f.stem+('-strike' if '-' in f.stem else '') for f in STRIKES.glob('*.json')}; pace=[PACE if all(i in fast for i in j['ids']) else 1 for j in jobs]; out=[None]*len(jobs)
    for v in set(pace):
        some=[i for i,w in enumerate(pace) if w==v]
        for i,x in zip(some,played_([jobs[i] for i in some],fps/v)): out[i]=x
    return out
flow_joins.play=play
def new(ids,over=None):
    """a second hearing at the pace of the stage, for a row that fails at the slower one: only a fault that none of its moves has alone counts"""
    judge=lambda M:verify.faults(verify.one(M,60,(),True,[])); men=lambda job:next(iter(played_([job],60/PACE))); tight={} if over is None else {'>'.join(ids):over}; own={x.split()[0] for i in ids for x in judge(men(dict(ids=[i]))['men'][0])}
    m=men(dict(ids=ids,**({} if over is None else dict(join=True,tight=tight)))); f=[] if over is None or m['near'][0]<=flow_joins.NEAR[0] and m['near'][1]<=flow_joins.NEAR[1] else ['SKIPS   the guard']; f=f or test(dict(name='x',trim=[0,len(m['men'][0])-1],fps=60,men=m['men']),deep=12)[0]
    return f or ['FORCES  '+x for x in judge(m['men'][0] if over is None else men(dict(ids=ids,tight=tight))['men'][0]) if x.split()[0] not in own]
def later(ids): return '>'.join(ids),next((o for o in flow_joins.STEPS if not new(ids,o)),None)
def strokes():
    out={}
    for f in sorted(ACTS.glob('*.json')):
        x=json.load(open(f))
        if 'plan' not in x or x['faults_text'] or 'film' in f.stem: continue
        q=x['plan']; out[f.stem]={**{k:q[k] for k in('kind','step','from','to','shift')},'via':None,'length':q['T'],'hit':q.get('hit'),'foot':[q['foot']],'data':pack(x['men'][0]),**{k:q[k] for k in('moves','start','turn') if q.get(k)}}
    for f in sorted(STRIKES.glob('*.json')):
        x=json.load(open(f)); q=x['plan']
        if not x['faults_text']: out[f.stem+('-strike' if '-' in f.stem else '')]={**{k:q[k] for k in('kind','step','from','to','shift')},'via':None,'length':q['T']*PACE,'hit':q['hit']*PACE,'foot':[[z*PACE for z in q['foot']]],'fps':x['fps']/PACE,'data':pack(x['men'][0])}
    return out
def plan(m):
    """{action: {guard: ids}}: what is played when the action is called for in a guard; the first id may be the change into the guard it begins in"""
    same=lambda a,b:next((k for k in(f'{a}-{b}',f'{a}-{b}-back') if k in m),None); out={}; struck=lambda k:f'{k}-strike' if f'{k}-strike' in m else k
    for s in(False,True):
        for c,(a,b) in CUTS.items():
            a,b=on(a,s),on(b,not s); hit=FILES[c]+('_other' if s else '') if c in FILES else struck(f'{a}-{b}'); assert m[hit]['from']==a and m[hit]['to']==b,(c,hit)
            for g in GUARDS: g=on(g,s); out.setdefault(c,{})[g]=[hit] if g==a else [same(g,a),hit]
        for g in GUARDS:
            u=on(g,s); point=on('Langort',not s); w=WIND.get(g); out.setdefault('thrust',{})[u]=[same(u,on(w,s)),struck(f"{on(w,s)}-{point}")] if w else [struck(f'{u}-{point}')]
            to=on('Pflug' if g=='Langort' else g,not s); out.setdefault('back',{})[u]=[next(k for k in(f'{u}-{to}-back',f'{u}-{to}') if k in m and m[k]['shift'][0]<0)]
    bad=[(c,g) for c,x in out.items() for g,i in x.items() if None in i or any(k not in m for k in i)]; assert not bad,bad; return out
def quick(m):
    """{guard: [[action, id], ...]}: the short strokes of quick.py, without a passing step"""
    out={}
    for k,x in m.items():
        if 'fps' in x and x['step']=='gather': out.setdefault(x['from'],[]).append([dict(thrust='thrust',rise='unterhau').get(x['kind']) or ('zornhau' if k.startswith('Zornhut') else 'oberhau'),k])
    return out
def pairs(m,p):
    real={x[-1] for c in p.values() for x in c.values()}|{k for x in quick(m).values() for _,k in x}; plain={k for a in GUARDS for b in GUARDS for s in(False,True) if a!=b for k in [next((k for k in(f'{on(a,s)}-{on(b,s)}',f'{on(a,s)}-{on(b,s)}-back') if k in m),None)] if k}
    return [[a,b] for a in sorted(real|plain) for b in sorted(real|plain) if m[a]['to']==m[b]['from'] and (a in real or b in real)]
WHOLE=[('oberhau','thrust','back'),('zornhau','thrust','back'),('schielhau','thrust','back'),('zwerchhau','thrust','back'),('krumphau','thrust','back'),('mittelhau','back','oberhau'),('unterhau','thrust','back'),('oberhau','unterhau','zwerchhau'),('zornhau','zornhau','back'),('thrust','back','thrust'),('zwerchhau','zwerchhau','back'),('schielhau','oberhau','mittelhau')]
def chain(m,p,g,acts):
    ids=[]
    for a in acts: i=p[a][g]; ids+=i; g=m[i[-1]]['to']
    return ids
if __name__=='__main__':
    m={**moves(),**strokes()}; S=stations(); p=plan(m); page=dict(fps=FPS,guards={k:dict(data=pack([q,q])) for k,q in S.items()},moves=m)
    json.dump({**page,'tight':{}},open(ACTS/'page.json','w')); json.dump(p,open(ACTS/'plan.json','w'),indent=0); json.dump(quick(m),open(ACTS/'quick.json','w'),indent=0)
    if sys.argv[1:] not in(['whole'],['page']):
        L=pairs(m,p); only=[a for a in m if a in sys.argv[1:] or 'fps' in m[a] and 'strikes' in sys.argv]; L=[x for x in L if not only or set(x)&set(only)]; print(len(L),'joins of',len({x for y in L for x in y}),'moves',flush=True); parts=[L[i:i+10] for i in range(0,len(L),10)]; tight={}; no=[]
        with ProcessPoolExecutor(int(os.environ.get('POOL',12)),mp_context=mp.get_context('spawn')) as P:
            for o,f,x in P.map(flow_joins.settle,parts): tight.update(o); no+=x
            for n,o in P.map(later,[x.split('>') for x in no]): (tight.__setitem__(n,o),no.remove(n)) if o is not None else None
        old=json.load(open(ACTS/'tight.json')) if only else {}; json.dump({**old,**tight,**{k:0. for k in no}},open(ACTS/'tight.json','w'),indent=0,sort_keys=True); print({s:sum(v==s for v in tight.values()) for s in flow_joins.STEPS},'faults even without overlap:',no)
    json.dump({**page,'tight':json.load(open(ACTS/'tight.json'))},open(ACTS/'page.json','w')); L=[] if sys.argv[1:]==['page'] else [chain(m,p,g,a) for a in WHOLE for g in('Tag','Tag_other','Pflug_other','Pflug','Ochs','Alber_other')]
    with ProcessPoolExecutor(12,mp_context=mp.get_context('spawn')) as P: R=[x for y in P.map(flow_joins.whole,[L[i:i+4] for i in range(0,len(L),4)]) for x in y]; bad=[n for n,f in R if f]; again=dict(zip(bad,P.map(new,[n.split('>') for n in bad]))); R=[(n,again.get(n,f)) for n,f in R]
    print(sum(not f for _,f in R),'of',len(R),'sequences without a fault'); [print('  ',n,f[:2]) for n,f in R if f]
