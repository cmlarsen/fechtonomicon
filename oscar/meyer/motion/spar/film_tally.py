"""film_tally.py NAME=EXCHANGES.jsonl[,OUT-m.npz] ... : exchanges coded by eye from sparring films, as counts a duel can be compared with (stage/spar/test/bouts.gd). With the track from film_measure.py it also gives the distance at which each first stroke starts."""
import sys,json,numpy as np
from collections import Counter
REAL=('cut down','cut up','cut across','thrust','counter-cut'); q=lambda x,p=(25,50,75):' '.join(f'{v:.2f}' for v in np.percentile(x,p)) if len(x) else '-'
def share(c):
    n=sum(c.values()); return ', '.join(f'{k} {v/n:.0%}' for k,v in c.most_common()) if n else '-'
def tally(name,E,m=None):
    strokes=[a for e in E for a in e['actions'] if a['what'] in REAL]; hit=[e for e in E if e['who_hit'] in('L','R','both')]
    step=Counter(a['step'] for a in strokes if a['step']!='?'); d=Counter(e['defence'].split(':')[0] for e in E); gaps=[b['t']-a['end'] for a,b in zip(E,E[1:]) if 0<b['t']-a['end']<20]
    print(f'TALLY {name} {len(E)} exchanges, {len(strokes)} strokes, {len(hit)} with a hit, {sum(e["who_hit"]=="both" for e in hit)} of them double')
    print('  length s        ',q([e['end']-e['t'] for e in E]),' gap s',q(gaps),' strokes in one',dict(sorted(Counter(sum(a['what'] in REAL for a in e['actions']) for e in E).items())))
    print('  opens with feint',f'{np.mean([e["actions"][0]["what"]=="feint" for e in E if e["actions"]]):.0%}','  step:',share(step)); print('  first answer:   ',share(d))
    print('  answer after s  ',q([e['answer_delay'] for e in E if e['answer_delay']]),' bind s',q([e['bind'] for e in E if e['bind']]),' binds in',f'{np.mean([bool(e["bind"]) for e in E]):.0%}'); print('  leaves after hit',q([e['leaves_in'] for e in hit if e['leaves_in'] is not None]),' sword then:',share(Counter(e['sword_after'].split(' (')[0] for e in hit)))
    if m:
        z=np.load(m); far=[]; stay=[]
        for e in E:
            a=[a for a in e['actions'] if a['what'] in REAL]; i=np.searchsorted(z['t'],a[0]['at'] if a and isinstance(a[0]['at'],(int,float)) else e['t'])
            if i<len(z['t']) and z['use'][i]: far.append(z['d'][i])
        for a,b in zip(E,E[1:]):
            w=(z['t']>a['end']+.5)&(z['t']<b['t']-.5)&z['use']; stay+=list(z['d'][w])
        print('  first stroke from',q(far),' m, between exchanges',q(stay),'m')
if __name__=='__main__':
    every=[]
    for x in sys.argv[1:]:
        name,f=x.split('='); f,_,m=f.partition(','); E=[json.loads(l) for l in open(f) if l.strip()]; every+=E; tally(name,E,m or None)
    if len(sys.argv)>2: tally('all',sorted(every,key=lambda e:0))
