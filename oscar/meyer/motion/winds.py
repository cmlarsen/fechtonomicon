"""winds.py positions [NAME ...] | moves [NAME | NAME.in | NAME.out ...] | choice NAME ... | save [NAME ...] : the work at the sword. Two men stand in the bind, each with the pose of a stroke that was caught; one of them winds, thrusts along the blade, doubles, strikes around or changes over the blade.
Meyer 1570: I.19r.4 doubling with the short edge, I.18r.3 striking around, I.20v.3-21r.1 and I.63r.4-64v.1 winding. The thrusts with the hilt before the head and the changing over (Mutieren) are from the glosses on Liechtenauer (R, D, L).
positions: BindR (both cut from the right, his blade on the left of mine, right foot in front), BindL (both from the left), and the end of every action. A name with n in front (nBindR, nWindR) is the same with the other foot in front, as the short strokes of quick.py end; ours, no source gives it. Three of the nine have no twin: with that foot in front the forearms cross. moves: bind -> hit -> guard, one track each. Lengths and steps are ours, no source gives them."""
import sys
from duel import *
import duel
OUT=duel.OUT=WORK/'winds'; STORE=HERE/'solved'/'winds.jsonl'; ROOM=2.05
S=duel.S={k:v['pose'] for k,v in json.loads(open(HERE/'solved'/'flow.jsonl').readline())['stations'].items()}
def flick(): return json.loads(open(HERE/'solved'/'duel.jsonl').readline())['positions']['Flick']
def bound(side):
    """the sword of a man in the bind: both men stand alike, half a turn apart about the point where the blades touch"""
    y=1 if side=='R' else -1; z=nrm(np.array([.87,.20*y,.42])); n=np.cross(z,ROUND@z); n=nrm(n)*y; at=np.array([ROOM/2,0,1.38])+n*TOUCH/2*(1 if n[1]*y<0 else -1); return sword(at,.42,z,(.45,.55*y,-.70))
ACTS=dict(
 WindR=dict(up='Ochs_other',low='Pflug',step=.44,to='Ochs_other',hit=(.95,'face',(.96,-.17,-.20)),kind='thrust',T=.82,line=.42),
 WindL=dict(up='Ochs',low='Pflug_other',step=.38,to='Ochs',hit=(.95,'face',(.96,.17,-.20)),kind='thrust',T=.96,line=.52),
 OrtR=dict(up='Langort',low='Pflug',step=.36,to='Langort',hit=(.95,'face',(.96,.10,.14)),kind='thrust',T=.76,line=.34),
 OrtL=dict(up='Langort_other',low='Pflug_other',step=.36,to='Langort_other',hit=(.95,'face',(.96,-.10,.14)),kind='thrust',T=.76,line=.34),
 DuplR=dict(up='Flick',low='Pflug',step=.34,to='Langort',hit=(.84,'head',(.86,.42,.12)),edge=(.40,-.90,.1),kind='change',T=.80),
 UmschlagR=dict(up='Langort_other',low='Pflug',step=.34,to='Langort',hit=(.84,'far',(.90,.14,.24)),edge=(.12,-.30,-.94),kind='cut',T=1.0,keys=[(.40,[.34,.06,.34],turned((-.05,.40,.92),(.90,-.35,.1)).numpy())]),
 UmschlagL=dict(up='Langort',low='Pflug_other',step=.34,to='Langort_other',hit=(.84,'far',(.90,-.14,.24)),edge=(.12,.30,-.94),kind='cut',T=1.0,keys=[(.40,[.34,-.06,.34],turned((-.05,-.40,.92),(.90,.35,.1)).numpy())]),
 MutR=dict(up='Ochs_other',low='Pflug',step=.44,to='Langort',hit=(.95,'belly',(.90,-.10,-.42)),kind='thrust',T=.96,line=.52),
 MutL=dict(up='Ochs',low='Pflug_other',step=.44,to='Langort_other',hit=(.95,'belly',(.90,.10,-.42)),kind='thrust',T=.96,line=.52))
swap=lambda g:g[:-6] if g.endswith('_other') else g+'_other'; NEAR='n'; bind_=lambda n:(NEAR if n[0]==NEAR else '')+'Bind'+n[-1]
ACTS.update({NEAR+n:{**m,'low':swap(m['low']),'to':dict(R='Langort_other',L='Langort')[n[-1]]} for n,m in ACTS.items()})
ACTS['nUmschlagR'].update(T=1.1,step=.22); [ACTS.pop(n) for n in('nWindR','nWindL','nMutR')]
def spot(him,what,side):
    y=1 if side=='R' else -1; h,n,p=np_(him['head']),np_(him['neck']),np_(him['pel'])
    return dict(face=h+[-.09,0,-.02],head=h+[-.03,.05*y,.05],far=h+[-.02,-.06*y,.05],belly=n+(p-n)*.42+[-.13,0,0])[what]
def positions_(P,want):
    f=OUT/'positions.json'; o=json.load(open(f)) if f.exists() else {}; need=lambda n:not want or n in want
    def keep(n,*a,**k): o[n]=settle(P,n,*a,**k); json.dump(o,open(f,'w'))
    for s,g,l in(('R','Langort','Pflug'),('L','Langort_other','Pflug_other')):
        for b,low in(('Bind'+s,l),(NEAR+'Bind'+s,swap(l))):
            if need(b): keep(b,blend(S[g] if b[0]!=NEAR else o['Bind'+s],S[low],bound(s),0.,(.04,0,0)),S[g] if b[0]!=NEAR else o['Bind'+s],look=[ROOM,0,1.38],firm=.003,turn=2,hips=.10,free=.14)
    for n,m in ACTS.items():
        if not need(n): continue
        s=n[-1]; him=across(o[bind_(n)],ROOM); at=spot(him,m['hit'][1],s); L,_,z=m['hit']; z=nrm(np.array(z,float)); up=o[n[1:]] if n[0]==NEAR else flick() if m['up']=='Flick' else S[m['up']]; edge=m.get('edge') or np_(up['Rs'])[:,0]
        same=lead(o[bind_(n)])==lead(S[m['low']]); a=pull(o[bind_(n)]); b=pull(S[m['low']]); foot='R' if lead(S[m['low']])=='L' else 'L'; d=(a['ball'+foot]-b['ball'+foot]).numpy() if not same else (a['ball'+foot]-b['ball'+foot]).numpy()+[m['step'],0]
        keep(n,blend(up,S[m['low']],sword(at,L,z,edge),float(d[0]),(.10,0,.02),float(d[1])),up,look=np_(him['head']),turn=12,firm=.02,hips=.16,free=.16,aim=(L,at),lean=1.6)
def job_(a):
    n,which,PA,PB,m,spin,out=a; m=dict(m); r=solve_one((n,m,PA,PB,None,spin,out)); return n,which,r
def moves_(P,want,o=None):
    o=o or json.load(open(OUT/'positions.json')); J={}
    for n,m in ACTS.items():
        if want and not {n,n+'.in',n+'.out'}&set(want): continue
        A,B=o[bind_(n)],o[n]; G=S[m['to']]; same=lead(A)==lead(B); go=lead(B); T=m['T']; hit=T-.06
        w=dict(a=bind_(n),b=n,kind=m['kind'],T=T,go=go,foot=(.03,.03+min(.42,T-.16)) if same else (.24,T-.10),keys=m.get('keys',[]),hit=hit,clear=None,**({'line':m['line']} if 'line' in m else {}),**({'sweep':[hit-.26,hit]} if m['kind']=='cut' else {}))
        b=pull(B); g=pull(G); d=(b['ball'+go]-g['ball'+go]).numpy(); G=moved(G,float(d[0]),float(d[1])); z=dict(a=n,b=m['to'],kind='change',T=.80,go='RL'[go=='R'],foot=(.18,.56),keys=[],hit=.7,clear=None)
        for which,PA,PB,x in(('in',A,B,w),('out',B,G,z)):
            if want and not {n,f'{n}.{which}'}&set(want): continue
            J.setdefault((n,which),[]).extend(P.submit(job_,(n,which,PA,PB,x,spin,out)) for spin in(0,1) for out in(0.,.10))
    for (n,which),L in J.items():
        R=sorted((x.result()[2] for x in L),key=lambda x:x[0]); c,way,m,M,E,f,near,s=R[0]; json.dump(dict(plan={k:v for k,v in m.items() if k!='keys'},faults_text=f,men=[M],E=E),open(OUT/f'{n}.{which}.json','w'),default=float); print(f'{n:10s} {which:3s} way {way} {len(f)} faults {E} {s:.0f} s; others {[round(x[0]) for x in R[1:]]}'+''.join('\n     '+x for x in f),flush=True)
def choice_(P,want):
    """the way in, solved to each of the bodies found for the end; the best one is kept"""
    for n in want:
        o=json.load(open(OUT/'positions.json')); W=json.load(open(OUT/f'choice_{n}.json')); best=None
        for w in W:
            moves_(P,[n+'.in'],{**o,n:w}); x=json.load(open(OUT/f'{n}.in.json')); c=len(x['faults_text'])*1000+sum(x['E'].values())
            if best is None or c<best[0]: best=(c,w,x)
            if c<900: break
        o[n]=best[1]; json.dump(o,open(OUT/'positions.json','w')); json.dump(best[2],open(OUT/f'{n}.in.json','w')); print('took',n,round(best[0]))
def join(n):
    a,b=(json.load(open(OUT/f'{n}.{w}.json')) for w in('in','out')); A,B=a['men'][0],b['men'][0]; M=A+[{**p,**{k:A[0][k] for k in('hR','hL') if k in A[0]}} for p in B[1:]]
    return dict(name=n,plan=dict(a['plan'],T=(len(M)-1)/FPS,n=len(M),to=ACTS[n]['to'],shift_end=[round(float(x),6) for x in np_(B[-1]['anR'])[:2]-np_(S[ACTS[n]['to']]['anR'])[:2]]),faults_text=a['faults_text']+b['faults_text'],fps=FPS,trim=[0,len(M)-1],men=[M])
def save_(want=()):
    """an action that was not solved in this work folder is taken from the store as it is"""
    old={x['name']:x for x in map(json.loads,open(STORE)) if 'name' in x}; have=lambda n:(OUT/f'{n}.in.json').exists() and (OUT/f'{n}.out.json').exists(); L=[dict(positions=json.load(open(OUT/'positions.json')),room=ROOM)]+[join(n) if have(n) else old[n] for n in ACTS if (have(n) or n in old) and (not want or n in want)]; bad=[(x['name'],x['faults_text']) for x in L[1:] if x['faults_text']]; assert not bad,bad
    STORE.write_text(''.join(json.dumps(ROUGH(x),separators=(',',':'),default=float)+'\n' for x in L)); print(len(L)-1,'actions',round(STORE.stat().st_size/1e6,1),'MB')
if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True); av=sys.argv[1:]
    if av[0]=='save': save_(av[1:]); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get("POOL",6)),mp_context=mp.get_context('spawn')) as P: dict(positions=positions_,moves=moves_,choice=choice_)[av[0]](P,av[1:])
