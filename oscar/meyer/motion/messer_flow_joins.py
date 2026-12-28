"""messer_flow_joins.py : tests every pair of Langes Messer moves meeting in a guard at 60 fps (guards/run.js + human.py + verify.py).
Writes ~/Library/Caches/oscar-motion/work/messer_flow/tight.json.
messer_flow_joins.py chains [N] : tests N random 4-move Messer sequences."""
import json, random, subprocess, sys, verify
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from messer_flow import *

STEPS = (.3, .25, .2, .15, .1, .05, 0.); NEAR = (22, 10)

def play(jobs, fps):
    r = subprocess.run(['node', str(HERE / 'guards' / 'run.js'), str(FLOW / 'page.json'), str(fps)],
                       input=json.dumps(jobs), capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return map(json.loads, r.stdout.splitlines())

def run(ids_, over, fps=60):
    o = {}; key = {'>'.join(i): i for i in ids_}; tight = lambda i: {'>'.join(i): over}
    for m in play([dict(ids=i, join=True, tight=tight(i)) for i in ids_], fps):
        o[m['name']] = [f"SKIPS   the guard by {m['near'][0]} degrees and {m['near'][1]} cm"] if m['near'][0] > NEAR[0] or m['near'][1] > NEAR[1] else test(dict(name=m['name'], trim=[0, len(m['men'][0]) - 1], fps=fps, men=m['men']), deep=12)[0]
    for m in play([dict(ids=key[n], tight=tight(key[n])) for n, f in o.items() if not f], fps):
        o[m['name']] = ['FORCES  ' + x for x in verify.faults(verify.one(m['men'][0], fps, (), True, []))]
    return list(o.items())

def settle(ids_):
    out = {}; left = ids_; first = {}
    for over in STEPS:
        bad = []
        for (n, f), i in zip(run(left, over), left):
            if f: bad.append(i); first.setdefault(n, f)
            else: out[n] = over
        left = bad
        if not left: break
    return out, first, ['>'.join(i) for i in left]

def whole(L):
    return [(m['name'], test(dict(name='chain', trim=[0, len(m['men'][0]) - 1], fps=60, men=m['men']), deep=12)[0] or
             ['FORCES  ' + x for x in verify.faults(verify.one(m['men'][0], 60, (), True, []))])
            for m in play([dict(ids=i) for i in L], 60)]

def chains(N):
    random.seed(7); m = json.load(open(FLOW / 'page.json'))['moves']; L = []
    while len(L) < N:
        w = [random.choice(list(m))]
        while len(w) < 4:
            nxt = [k for k in m if m[k]['from'] == m[w[-1]]['to']]
            if not nxt: break
            w.append(random.choice(nxt))
        if len(w) == 4: L.append(w)
    with ProcessPoolExecutor(8, mp_context=mp.get_context('spawn')) as P:
        R = [x for y in P.map(whole, [L[i:i + 5] for i in range(0, len(L), 5)]) for x in y]
    print(sum(not f for _, f in R), 'of', len(R), 'chains without a fault,', len({x for w in L for x in w}), 'different moves')
    [print('  ', n, f[:2]) for n, f in R if f]

if __name__ == '__main__':
    if sys.argv[1:2] == ['chains']:
        chains(int(sys.argv[2]) if len(sys.argv) > 2 else 100); sys.exit()
    m = json.load(open(FLOW / 'page.json'))['moves']
    L = [[a, b] for a in m for b in m if m[a]['to'] == m[b]['from']]
    parts = [L[i:i + 12] for i in range(0, len(L), 12)]; tight = {}; first = {}; no = []
    with ProcessPoolExecutor(8, mp_context=mp.get_context('spawn')) as P:
        for i, (o, f, x) in enumerate(P.map(settle, parts)):
            tight.update(o); first.update(f); no += x
            if i % 10 == 0: print(i, 'of', len(parts), flush=True)
    json.dump({**{k: v for k, v in tight.items() if v < STEPS[0]}, **{k: 0. for k in no}}, open(FLOW / 'tight.json', 'w'), indent=0, sort_keys=True)
    print(len(L), 'joins:', {s: sum(v == s for v in tight.values()) for s in STEPS}, '; faults even without overlap:', len(no))
