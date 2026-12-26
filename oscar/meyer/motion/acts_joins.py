"""acts_joins.py : how far a cut, a thrust or a step back may overlap with the move before and after it, tested as flow_joins.py does. Writes work/acts/page.json (guards, moves of flow.py and strokes of acts.py in one list), work/acts/plan.json (what a fencer can do from which guard, as ids) and work/acts/tight.json (seconds of overlap of every pair that the app can play).
acts_joins.py whole : the sequences of WHOLE as one piece, by human.py and the outside judge. acts_joins.py page : only page.json and plan.json again. acts_joins.py ID ... : only the pairs with these moves."""
import flow_joins
from flow import *
from flow_page import moves,pack
ACTS=WORK/'acts'; flow_joins.FLOW=ACTS; other=lambda n:n[:-6] if n.endswith('_other') else n+'_other'
GUARDS=['Zornhut','Tag','Ochs','Langort','Pflug','Alber','Einhorn','Schluessel','Hangetort','Eisenport','Schrankhut','Nebenhut','Wechsel']; DRAWN_LEFT={'Langort','Pflug','Hangetort','Eisenport','Wechsel'}
left=lambda n:(n.replace('_other','') in DRAWN_LEFT)!=n.endswith('_other'); on=lambda g,s:g if left(g)==s else other(g)
CUTS={'oberhau':('Tag','Pflug'),'zornhau':('Zornhut','Wechsel'),'mittelhau':('Zornhut','Langort'),'unterhau':('Nebenhut','Ochs'),'zwerchhau':('Zornhut','Ochs'),'krumphau':('Zornhut','Eisenport'),'schielhau':('Tag','Ochs')}; FILES=dict(mittelhau='mittelhau',unterhau='unterhau',zwerchhau='zwerch',krumphau='krump',schielhau='schiel')
WIND=dict(Tag='Ochs',Zornhut='Ochs',Nebenhut='Pflug',Langort='Pflug')
def strokes():
    out={}
    for f in sorted(ACTS.glob('*.json')):
        x=json.load(open(f))
        if 'plan' not in x or x['faults_text'] or 'film' in f.stem: continue
        q=x['plan']; out[f.stem]={**{k:q[k] for k in('kind','step','from','to','shift')},'via':None,'length':q['T'],'hit':q.get('hit'),'foot':[q['foot']],'data':pack(x['men'][0]),**{k:q[k] for k in('moves','start','turn') if q.get(k)}}
    return out
def plan(m):
    """{action: {guard: ids}}: what is played when the action is called for in a guard; the first id may be the change into the guard it begins in"""
    same=lambda a,b:next((k for k in(f'{a}-{b}',f'{a}-{b}-back') if k in m),None); out={}
    for s in(False,True):
        for c,(a,b) in CUTS.items():
            a,b=on(a,s),on(b,not s); hit=FILES[c]+('_other' if s else '') if c in FILES else f'{a}-{b}'; assert m[hit]['from']==a and m[hit]['to']==b,(c,hit)
            for g in GUARDS: g=on(g,s); out.setdefault(c,{})[g]=[hit] if g==a else [same(g,a),hit]
        for g in GUARDS:
            u=on(g,s); point=on('Langort',not s); w=WIND.get(g); out.setdefault('thrust',{})[u]=[same(u,on(w,s)),f"{on(w,s)}-{point}"] if w else [f'{u}-{point}']
            to=on('Pflug' if g=='Langort' else g,not s); out.setdefault('back',{})[u]=[next(k for k in(f'{u}-{to}-back',f'{u}-{to}') if k in m and m[k]['shift'][0]<0)]
    bad=[(c,g) for c,x in out.items() for g,i in x.items() if None in i or any(k not in m for k in i)]; assert not bad,bad; return out
def pairs(m,p):
    real={x[-1] for c in p.values() for x in c.values()}; plain={k for a in GUARDS for b in GUARDS for s in(False,True) if a!=b for k in [next((k for k in(f'{on(a,s)}-{on(b,s)}',f'{on(a,s)}-{on(b,s)}-back') if k in m),None)] if k}
    return [[a,b] for a in sorted(real|plain) for b in sorted(real|plain) if m[a]['to']==m[b]['from'] and (a in real or b in real)]
WHOLE=[('oberhau','thrust','back'),('zornhau','thrust','back'),('schielhau','thrust','back'),('zwerchhau','thrust','back'),('krumphau','thrust','back'),('mittelhau','back','oberhau'),('unterhau','thrust','back'),('oberhau','unterhau','zwerchhau'),('zornhau','zornhau','back'),('thrust','back','thrust'),('zwerchhau','zwerchhau','back'),('schielhau','oberhau','mittelhau')]
def chain(m,p,g,acts):
    ids=[]
    for a in acts: i=p[a][g]; ids+=i; g=m[i[-1]]['to']
    return ids
if __name__=='__main__':
    m={**moves(),**strokes()}; S=stations(); p=plan(m); page=dict(fps=FPS,guards={k:dict(data=pack([q,q])) for k,q in S.items()},moves=m)
    json.dump({**page,'tight':{}},open(ACTS/'page.json','w')); json.dump(p,open(ACTS/'plan.json','w'),indent=0)
    if sys.argv[1:] not in(['whole'],['page']):
        L=pairs(m,p); only=[a for a in sys.argv[1:] if a in m]; L=[x for x in L if not only or set(x)&set(only)]; print(len(L),'joins of',len({x for y in L for x in y}),'moves',flush=True); parts=[L[i:i+10] for i in range(0,len(L),10)]; tight={}; no=[]
        with ProcessPoolExecutor(int(os.environ.get('POOL',12)),mp_context=mp.get_context('spawn')) as P:
            for o,f,x in P.map(flow_joins.settle,parts): tight.update(o); no+=x
        old=json.load(open(ACTS/'tight.json')) if only else {}; json.dump({**old,**tight,**{k:0. for k in no}},open(ACTS/'tight.json','w'),indent=0,sort_keys=True); print({s:sum(v==s for v in tight.values()) for s in flow_joins.STEPS},'faults even without overlap:',no)
    json.dump({**page,'tight':json.load(open(ACTS/'tight.json'))},open(ACTS/'page.json','w')); L=[] if sys.argv[1:]==['page'] else [chain(m,p,g,a) for a in WHOLE for g in('Tag','Tag_other','Pflug_other','Pflug','Ochs','Alber_other')]
    with ProcessPoolExecutor(12,mp_context=mp.get_context('spawn')) as P: R=[x for y in P.map(flow_joins.whole,[L[i:i+4] for i in range(0,len(L),4)]) for x in y]
    print(sum(not f for _,f in R),'of',len(R),'sequences without a fault'); [print('  ',n,f[:2]) for n,f in R if f]
