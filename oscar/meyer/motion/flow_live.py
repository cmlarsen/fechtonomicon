"""flow_live.py [N] : a step toward the live engine (ENGINE.md, step E). A man in the middle of a random move is told to go to a random guard, at once.
Every stored move that ends in that guard is tried: guards/live.js leaves the running move with its pose and speed and lets the difference die away in 0.3 s. No solver runs. human.py judges at 60 poses a second. Prints how many of the N situations have a way without a fault."""
import random,subprocess
from flow import *
HARD=('Schrankhut','Nebenhut','Nebenhut2','Schluessel')
def go(J):
    r=subprocess.run(['node',str(HERE/'guards'/'run.js'),str(FLOW/'page.json'),'60'],input=json.dumps(J),capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return [(j,test(dict(name=j['ids'][0],trim=[0,48],fps=60,men=json.loads(l)['men']),deep=12)[0]) for j,l in zip(J,r.stdout.splitlines())]
if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 48; random.seed(2); m=json.load(open(FLOW/'page.json'))['moves']; J=[]
    for i in range(N):
        a=random.choice(list(m)); t=random.uniform(.15,.9)*m[a]['length']; to=random.choice([g for g in SETS if g not in(m[a]['to'],m[a]['from'])]); J+=[dict(ids=[a,b],at=t,within=.3,i=i,to=to) for b in m if m[b]['to']==to]
    with ProcessPoolExecutor(10,mp_context=mp.get_context('spawn')) as P: R=[x for y in P.map(go,[J[i:i+12] for i in range(0,len(J),12)]) for x in y]
    B=[min((len(f),k) for k,(j,f) in enumerate(R) if j['i']==i) for i in range(N)]; easy=[i for i in range(N) if not any(h in R[B[i][1]][0]['ids'][0]+R[B[i][1]][0]['to'] for h in HARD)]
    print(f'{len(R)} ways tried, {sum(not f for _,f in R)} without a fault. Situations with a clean way: {sum(not b[0] for b in B)} of {N}; without {", ".join(HARD)}: {sum(not B[i][0] for i in easy)} of {len(easy)}')
    for n,k in B:
        if n: j,f=R[k]; print(f"   {j['ids'][0]} at {j['at']:.2f} s to {j['to']}: best {j['ids'][1]}, {n} faults, {f[0]}")
