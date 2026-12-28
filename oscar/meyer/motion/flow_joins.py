"""flow_joins.py : tests every pair of moves that meet in a guard, played the way the page plays them (guards/run.js), with human.py and by the outside judge (verify.py).
The end of the first move overlaps the beginning of the second by 0.3 s; where a body cannot do that, or where the sword would never reach the guard (NEAR), the overlap is made shorter. Result: work/flow/tight.json (only the pairs that need less than 0.3 s).
flow_joins.py chains [N]: N random chains of four moves, played as a whole with the overlaps of the page (build the page data first)."""
import random,subprocess,verify
from flow import *
STEPS=(.3,.25,.2,.15,.1,.05,0.); NEAR=(20,9)     # blade within degrees and hilt within cm of the guard, at the moment it is passed
def play(jobs,fps):
    r=subprocess.run(['node',str(HERE/'guards'/'run.js'),str(FLOW/'page.json'),str(fps)],input=json.dumps(jobs),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return map(json.loads,r.stdout.splitlines())
def run(ids,over,fps=60):
    """human.py looks at the join alone, the judge at both moves as a whole, since a man brakes and pushes off long before and after the guard"""
    o={}; key={'>'.join(i):i for i in ids}; tight=lambda i:{'>'.join(i):over}
    for m in play([dict(ids=i,join=True,tight=tight(i)) for i in ids],fps): o[m['name']]=[f"SKIPS   the guard by {m['near'][0]} degrees and {m['near'][1]} cm"] if m['near'][0]>NEAR[0] or m['near'][1]>NEAR[1] else test(dict(name=m['name'],trim=[0,len(m['men'][0])-1],fps=fps,men=m['men']),deep=12)[0]
    for m in play([dict(ids=key[n],tight=tight(key[n])) for n,f in o.items() if not f],fps): o[m['name']]=['FORCES  '+x for x in verify.faults(verify.one(m['men'][0],fps,(),True,[]))]
    return list(o.items())
def settle(ids):
    out={}; left=ids; first={}
    for over in STEPS:
        bad=[]
        for (n,f),i in zip(run(left,over),left):
            if f: bad.append(i); first.setdefault(n,f)
            else: out[n]=over
        left=bad
        if not left: break
    return out,first,['>'.join(i) for i in left]
def whole(L):
    return [(m['name'],test(dict(name='chain',trim=[0,len(m['men'][0])-1],fps=60,men=m['men']),deep=12)[0] or ['FORCES  '+x for x in verify.faults(verify.one(m['men'][0],60,(),True,[]))]) for m in play([dict(ids=i) for i in L],60)]
def chains(N):
    random.seed(7); m=json.load(open(FLOW/'page.json'))['moves']; L=[]
    while len(L)<N:
        w=[random.choice(list(m))]
        while len(w)<4: w.append(random.choice([k for k in m if m[k]['from']==m[w[-1]]['to']]))
        L.append(w)
    with ProcessPoolExecutor(int(os.environ.get("POOL",10)),mp_context=mp.get_context('spawn')) as P: R=[x for y in P.map(whole,[L[i:i+5] for i in range(0,N,5)]) for x in y]
    print(sum(not f for _,f in R),'of',N,'chains without a fault',len({x for w in L for x in w}),'different moves in them'); [print('  ',n,f[:2]) for n,f in R if f]
if __name__=='__main__':
    if sys.argv[1:2]==['chains']: chains(int(sys.argv[2]) if len(sys.argv)>2 else 150); sys.exit()
    m=json.load(open(FLOW/'page.json'))['moves']; L=[[a,b] for a in m for b in m if m[a]['to']==m[b]['from']]; av=sys.argv[1:]
    if av: L=[x for x in L if any(a in '>'.join(x) for a in av)]
    parts=[L[i:i+12] for i in range(0,len(L),12)]; tight={}; first={}; no=[]
    with ProcessPoolExecutor(int(os.environ.get("POOL",10)),mp_context=mp.get_context('spawn')) as P:
        for i,(o,f,x) in enumerate(P.map(settle,parts)): tight.update(o); first.update(f); no+=x; i%25 or print(i,'of',len(parts),flush=True)
    f=FLOW/'tight.json'; old=json.load(open(f)) if av and f.exists() else {}; old={k:v for k,v in old.items() if k not in tight}
    json.dump({**old,**{k:v for k,v in tight.items() if v<STEPS[0]},**{k:0. for k in no}},open(f,'w'),indent=0,sort_keys=True)
    print(len(L),'joins:',{s:sum(v==s for v in tight.values()) for s in STEPS},'; faults even without overlap:',no); json.dump(first,open(FLOW/'joins.json','w'),indent=0)
    k={}; [k.setdefault(' '.join(x.split()[:2 if x[0]!='T' else 4]).strip(),[]).append(n) for n,f_ in first.items() for x in f_]; print('\n'.join(f'{len(v):5d} {a}  e.g. {v[0]}' for a,v in sorted(k.items(),key=lambda x:-len(x[1]))[:25]))
