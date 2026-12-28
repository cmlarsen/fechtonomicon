"""quick.py base | feints | time | all | NAME ... [fresh] : the short strokes of a sparring fight. The front foot goes forward and the other one follows, nobody passes; the hit comes 0.35 to 0.6 seconds after the start.
base: what flow.py has no move for, solved at 30 poses a second like the strokes of acts.py: snap_GUARD (the point goes up and comes down on the head), round_GUARD (the same from the other side), both to the Langort that keeps the same foot in front.
feints: feint_GUARD begins like snap and ends like round, bluff_GUARD the other way.
time: these, and the cuts, thrusts and rising cuts of flow.py without a passing step (A-B), with the timing of a real blow, by strike.py with a faster clock.
quick.py list | save | restore : what there is; the ones without a fault into solved/quick.jsonl; and back, checked again.
Set OSCAR_WORK. The film that asked for this is private: HEMA sparring, measured in ENGINE.md."""
import sys
import strike
from strike import *
import acts
SAVED=HERE/'solved'/'quick.jsonl'; GUARDS=['Zornhut','Tag','Ochs','Langort','Pflug','Alber','Einhorn','Schluessel','Hangetort','Eisenport','Schrankhut','Nebenhut','Wechsel']; OWN=('snap','round','feint','bluff'); SIDES=[g+x for g in GUARDS for x in('','_other')]
DRAWN_LEFT={'Langort','Pflug','Hangetort','Eisenport','Wechsel'}; leads_right=lambda g:(g.replace('_other','') in DRAWN_LEFT)!=g.endswith('_other'); point=lambda g:'Langort' if leads_right(g) else 'Langort_other'
CUTTERS=('Langort','Pflug','Alber','Eisenport','Ochs')
def base(tries=18):
    """the raise is not known, so it is looked for: where the hilt and the point are at the top. The same numbers every time"""
    S=stations(); L=[]
    for g in SIDES:
        if g.split('_')[0] not in CUTTERS: continue
        s=-1 if leads_right(g) else 1; end=point(g); E=S[end]; c=np_(E['cross'])-(np_(E['shR'])+np_(E['shL']))/2; R=Ro.from_euler('y',-3,degrees=True).as_matrix()@np_(E['Rs']); r=np.random.default_rng(sum(map(ord,g)))
        for k in range(tries):
            n,side=(('snap',s),('round',-s))[k%2]; x,y,z,back,wide=r.uniform(*(((.30,.0,.05,-.1,.05),(.46,.12,.30,.4,.32)) if n=='snap' else ((.36,-.09,.05,-.15,.32),(.50,.05,.32,.35,.55)))); T=r.choice([1.2,1.3,1.4]); d=np.array([back,-side*wide,1.]); d/=np.linalg.norm(d); up=turned(d,[1.,-side*.3*wide,0]).numpy()
            top=(c+[-.02,0,.02]).tolist(),R
            if k%8>5: top=[.60,-s*.08,.05],turned((.96,0,.26),(.26,0,-.96)).numpy()
            L.append((f'{n}_{g}','keys',bool(r.integers(2)),dict(a=g,b=end,T=T,foot=[.22,T-.50],hit=T-.43,off=(r.choice([.04,.12]),0.),kind='cut',keys=[(T-.74,[x,-side*y,z],up),(T-.43,*top)],found=[round(float(v),2) for v in(x,y,z,back,wide)])))
    return L
def feints():
    """begun like one stroke and ended like the other: the opponent goes to meet the first"""
    ok=lambda n:(f:=OUT/f'{n}.json').exists() and len(json.load(open(f))['faults_text'])<4; hit=lambda n:json.load(open(OUT/f'{n}.json'))['plan']['hit']
    return [(f'{n}_{g}','two',arms,dict(first=f'{a}_{g}',second=f'{b}_{g}',fade=(h-x,h-y))) for g in SIDES for n,a,b in(('feint','snap','round'),('bluff','round','snap')) if ok(f'{a}_{g}') and ok(f'{b}_{g}') for h in(hit(f'{b}_{g}'),) for x,y in((.45,.10),(.38,.05),(.55,.15)) for arms in(False,True)]
def short(): return [f.stem for f in sorted(FLOW.glob('*.json')) if '-' in f.stem and 'Nebenhut2' not in f.stem and (p:=json.load(open(f))['plan']) and p['kind'] in('cut','thrust','rise') and p['step']=='gather' and (p['to'] in('Langort','Langort_other') or p['kind']=='cut' and p['to'].split('_')[0] in('Pflug','Wechsel'))]
def grid(kind):
    if kind=='thrust': return [dict(top=a,run=r,brake=b,pace=q,hips=h,turn=u,trunk=c) for (a,r,b),q,h,u,c in product(((4.5,.7,.4),(5.5,1.,.5),(6.5,1.2,.5)),(1.7,1.95,2.2),(0,1),(0.,1.),(3.,5.))]
    return [dict(top=a,run=r,brake=1.4,hips=h,turn=u,trunk=c,lead_=l,land=d,pace=q) for (a,r),h,u,(c,l),d,q in product(((8.5,2.),(10.,2.6),(12.,3.)),(0,1),(0.,.5,1.),((3.,0.),(5.,2.)),(0.,.12),(1.7,1.95,2.2))]
strike.grid=grid
def names():
    """a stroke with a few faults may come too: strike.py solves joints and floor again and says whether they are gone"""
    return short()+sorted({j[0] for j in base()+feints() if (OUT/f'{j[0]}.json').exists() and len(json.load(open(OUT/f'{j[0]}.json'))['faults_text'])<4})
if __name__=='__main__':
    A=[x for x in sys.argv[1:] if x!='fresh']; mine=lambda n:n.split('_')[0] in OWN or n in short()
    if A==['list']: [tell(x['name'],x['plan'],x['men'][0],x['faults_text'],f"cost {x['cost']:.0f} {x['plan']['timing']['pace']} ") for x in(json.load(open(f)) for f in sorted(STRIKES.glob('*.json')) if mine(f.stem))]
    elif A==['save']: X=[x for f in sorted(STRIKES.glob('*.json')) if mine(f.stem) and not (x:=json.load(open(f)))['faults_text']]; SAVED.write_text(''.join(json.dumps(ROUGH(x),separators=(',',':'))+'\n' for x in X)); print(len(X),'saved',round(SAVED.stat().st_size/1e6,1),'MB')
    elif A==['restore']:
        STRIKES.mkdir(parents=True,exist_ok=True)
        for y in open(SAVED): x=json.loads(y); x['faults_text']=check(x['name'],x['plan'],x['men'][0])[0]; json.dump(x,open(STRIKES/f"{x['name']}.json",'w')); print(x['name'],len(x['faults_text']),'faults')
    else:
        if A in(['base'],['all']) or any((x.split('_')[0] in OWN) and not (OUT/f'{x}.json').exists() for x in A): acts.run([j for j in base() if j[0] in A or A in(['base'],['all'])])
        if A in(['feints'],['all']): acts.run(feints())
        if A not in(['base'],['feints']): strike.run([n for n in names() if A in(['time'],['all']) or n in A])
