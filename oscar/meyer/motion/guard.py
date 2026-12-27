"""guard.py stale [STORE] : every solved motion that does not begin or end in the guard it names, as the guard is now (work/flow/stations.json). STORE: a folder with the .jsonl files of another state, read instead of the work folder.
guard.py who GUARD ... : what hangs on these guards, by name: moves, strokes, and the winds that borrow a body from them.
guard.py same OLDWORK [NAME ...] : the motions that differ from those in the folder OLDWORK, and what they changed of their meaning: kind, step, length and side of the step, leading edge, time and place of the hit, way round of the sword."""
import sys
from flow import *
FOLDERS=('flow','acts','strikes','winds'); WHERE=('cross','head','elR','elL','wrR','wrL','knR','knL','neck'); LIMIT=.02
APART=dict(shift=.12,turned=25.,hit=.12,place=.12,point=15.,T=.25); LATE=.12
def motions(work,folders=FOLDERS):
    for d in folders:
        for f in sorted((Path(work)/d).glob('*.json')):
            x=json.load(open(f)) if f.stem not in('page','plan','tight','quick','stations','positions') and not f.stem.startswith('choice') else {}
            if isinstance(x,dict) and 'men' in x and 'plan' in x: yield d,f.stem,x
def kept(store):
    for f in('acts','strikes','quick','winds'):
        for x in map(json.loads,open(Path(store)/f'{f}.jsonl')):
            if 'men' in x and 'plan' in x: yield f,x.get('name'),x
def off(p,g): return max(float(np.linalg.norm((np_(p[k])-np_(p['pel']))@np_(p['Rpel'])-(np_(g[k])-np_(g['pel']))@np_(g['Rpel']))) for k in WHERE)
def stale(L):
    S=stations(); out=[]
    for d,n,x in L:
        p=x['plan']; M=x['men'][0]; bad=[(g,round(off(q,S[g])*1000)) for g,q in((p.get('from'),M[0]),(p.get('to'),M[-1])) if g in S and not p.get('moves') and off(q,S[g])>LIMIT]
        if bad: out.append((d,n,bad))
    return out
def who(G):
    import winds
    L=[(d,n) for d,n,x in motions(WORK) if d!='winds' and {x['plan'].get('from'),x['plan'].get('to')}&set(G)]
    return L+[('winds',n) for n,m in winds.ACTS.items() if {str(m.get(k)) for k in('up','low','to')}&set(G)]
def meaning(x):
    p=x['plan']; M=x['men'][0]; n=len(M); z=np.array([np_(m['Rs'])[:,2] for m in M]); e=np.array([np_(m['Rs'])[:,0] for m in M]); c=np.array([m['cross'] for m in M],float); t=c+z*BLADE; o=dict(kind=p.get('kind'),step=p.get('step'),stay=p.get('stay'),T=float(p['T']))
    o['shift']=np.array([np_(M[-1]['an'+s])-np_(M[0]['an'+s]) for s in 'RL'])[:,:2]; o['turned']=float(np.degrees(np.unwrap([math.atan2(np_(m['Rpel'])[1,1],np_(m['Rpel'])[0,1]) for m in M])[[0,-1]]@[-1,1]))
    if p.get('hit') and p['kind'] in('cut','rise','thrust'):
        i=min(n-2,max(1,round(n*p['hit']/p['T']))); o['hit']=float(p['hit']); o['way']=(t,z,n/p['T'],i); j=max(1,i-round(.12*n)); v=np.diff(c+z*.7,axis=0)[j:i]; o['edge']=int(np.sign((v*e[j:i]).sum()))
    return o
def same(old,want):
    out=[]; seen=0
    for d,n,x in motions(WORK):
        f=Path(old)/d/f'{n}.json'
        if want and n not in want or not f.exists() or f.read_bytes()==(WORK/d/f'{n}.json').read_bytes(): continue
        seen+=1; a,b=meaning(json.load(open(f))),meaning(x); bad=[f'{k} {a[k]} -> {b[k]}' for k in('kind','step','stay','edge') if a.get(k)!=b.get(k)]
        bad+=[f'{k} {np.round(a[k],2).tolist()} -> {np.round(b[k],2).tolist()}' for k in('T','shift','turned','hit') if k in a and k in b and np.abs(np.asarray(a[k])-np.asarray(b[k])).max()>APART[k]*(max(a['T'],1) if k=='T' else 1)]
        if 'way' in a and 'way' in b:
            (t,z,_,i),(u,y,r,_)=a['way'],b['way']; w=np.linalg.norm(u-t[i],axis=1)+.25*np.linalg.norm(y-z[i],axis=1); w[np.abs(np.arange(len(u))-b['hit']*r)>LATE*r]=9; j=int(w.argmin()); g=float(np.degrees(np.arccos(np.clip(z[i]@y[j],-1,1)))); q=float(np.linalg.norm(u[j]-t[i]))
            if q>APART['place'] or g>APART['point']: bad.append(f'the blow passes {q*100:.0f} cm and {g:.0f} degrees from its old place, nearest at {j/r:.2f} s')
        if bad: out.append((d,n,bad))
    return seen,out
if __name__=='__main__':
    how,*A=sys.argv[1:]
    if how=='stale': L=stale(kept(A[0]) if A else motions(WORK)); [print(d,n,*(f'{g} {v} mm' for g,v in b)) for d,n,b in L]; print(len(L),'motions do not fit their guards')
    if how=='who': L=who(A); [print(d,*[n for e,n in L if e==d]) for d in FOLDERS]; print({d:sum(e==d for e,_ in L) for d in FOLDERS})
    if how=='same': n,L=same(A[0],A[1:]); [print(d,x,*b,sep='\n   ') for d,x,b in L]; print(n,'motions changed,',len(L),'of them mean something else')
