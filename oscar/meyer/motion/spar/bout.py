"""A duel out of the table of contacts: each man weighs what every stroke would do here, sees the other's stroke late and unclearly, and answers. bout.py [exchanges] [seed] [reaction A] [reaction B] [care A] [care B]; TELL=1 prints every exchange."""
import sys,random; from clash import *
from functools import lru_cache
ACT=[a for a in J['acts'] if a!='back']; YAWS=[-30,-15,0,15,30]; ALIKE=.12; WORTH=dict(A=1.,B=-1.,double=-.7,none=0.)
def turn(p,y):
    c,s=np.cos(np.radians(y)),np.sin(np.radians(y)); return np.stack([p[...,0]*c+p[...,2]*s,p[...,1],-p[...,0]*s+p[...,2]*c],-1).astype('f4')
@lru_cache(None)
def moves(names): return row(list(names))
@lru_cache(None)
def stand(g): return dict(p=np.repeat(clip(next(n for n in M if M[n]['from']==g))[0][:1],T,0).astype('f4'),strike=np.zeros(T,bool),end=np.zeros(3),names=[],hit=-1)
@lru_cache(None)
def answers(g):
    out=[('stands',stand(g))]+[(a,moves(tuple(J['acts'][a][g]))) for a in ACT]+[('steps back',moves(tuple(J['acts']['back'][g])))]
    return out+[('to '+M[n]['to'],moves((n,))) for n in M if M[n]['from']==g and M[n]['to']!=g and not n.endswith('-back')]
def play(pairs,gap,late):
    n=len(pairs); x=clash(torch.tensor(np.stack([a['p'] if y==0 else turn(a['p'],y) for (a,y),b in pairs])),torch.tensor(np.stack([b['p'] for _,b in pairs])),torch.tensor(np.stack([a['strike'] for (a,_),b in pairs])),torch.tensor(np.stack([b['strike'] for _,b in pairs])),torch.full((n,),float(gap)),torch.full((n,),int(round(late*FPS))))
    x={k:v.numpy() for k,v in x.items()}; out=[]
    for i in range(n):
        a,b=x['a'][i],x['b'][i]; w='none' if min(a,b)>=T else 'double' if abs(a-b)<=.3*FPS else 'A' if a<b else 'B'; e=min(a,b,T-1); near=x['near'][i][:e+1].min()
        out.append(dict(won=w,part=PARTS[x['pa'][i] if a<=b else x['pb'][i]],time=float(min(a,b)/FPS),bind=bool(x['meet'][i]<min(a,b)),near=float(near)))
    return out
def value(r): return WORTH[r['won']]-(1.2 if r['near']<.35 else 0)
def weigh(v,care):
    v=np.array(v,float); p=np.exp((v-v.max())/care); return p/p.sum()
def exchange(g,h,gap,see,care,rng):
    """g attacks h. see: reaction of the one who answers. care: (attacker, answerer); small is sure of the best, large is careless"""
    still=play([((moves(tuple(J['acts'][a][g])),y),stand(h)) for a in ACT for y in YAWS],gap,0); plans=[]
    for i,a in enumerate(ACT):
        k=[(abs(y),y) for j,y in enumerate(YAWS) if still[i*len(YAWS)+j]['won']=='A' and still[i*len(YAWS)+j]['near']>=.35]
        if k: plans.append((a,moves(tuple(J['acts'][a][g])),min(k)[1]))
    if not plans: return None
    ans=answers(h); grid=play([((m,y),b) for _,m,y in plans for _,b in ans],gap,see); V=np.array([-value(r) if r['won']!='double' else WORTH['double'] for r in grid]).reshape(len(plans),len(ans))
    for k,r in enumerate(grid):
        if r['near']<.35: V.flat[k]=-1.2 if r['won']!='A' else -1
    prior=np.ones(len(plans))/len(plans); f=min(T-1,int(round((see)*FPS))); tip=np.stack([turn(m['p'][f:f+1],y)[0,1] for _,m,y in plans]); same=np.linalg.norm(tip[:,None]-tip[None],axis=-1)<ALIKE
    belief=[same[i]*prior/(same[i]*prior).sum() for i in range(len(plans))]; reply=[weigh(b@V,care[1]) for b in belief]
    gain=[-(reply[i]*V[i]).sum()+(V[i]*reply[i]*0).sum() for i in range(len(plans))]; pa=weigh(gain,care[0]); i=rng.choices(range(len(plans)),pa)[0]; j=rng.choices(range(len(ans)),reply[i])[0]
    r=dict(grid[i*len(ans)+j]); r.update(attack=plans[i][0],yaw=plans[i][2],answer=ans[j][0],chance=float(pa[i]),chance_answer=float(reply[i][j]),alike=int(same[i].sum()),plans=len(plans),end=(plans[i][1],ans[j][1])); return r
if __name__=='__main__':
    arg=[float(x) for x in sys.argv[1:]]+[60,1,.25,.25,.15,.15][len(sys.argv)-1:]; n,seed=int(arg[0]),int(arg[1]); see=dict(A=arg[2],B=arg[3]); care=dict(A=arg[4],B=arg[5]); rng=random.Random(seed); torch.set_num_threads(3); GU=list(J['acts']['thrust']); from collections import Counter; score=Counter(); kinds=Counter(); acts=Counter(); ans=Counter()
    for k in range(n):
        g,h=rng.choice(GU),rng.choice(GU); gap=rng.uniform(2.1,2.8); who=rng.choice('AB'); o='B' if who=='A' else 'A'; r=exchange(g,h,gap,see[o],(care[who],care[o]),rng)
        if r is None: score['no opening']+=1; continue
        won={'A':who,'B':o}.get(r['won'],r['won']); score[won]+=1; kinds[{'A':'attack lands','B':'answer lands'}.get(r['won'],'double' if r['won']=='double' else 'parried' if r['bind'] else 'avoided')]+=1; acts[r['attack']]+=1; ans[r['answer'].split()[0]]+=1
        if os.environ.get('TELL'): print(f"{gap:.1f} m  {who} in {g}, {r['plans']} openings: {r['attack']} ({r['chance']:.0%}, looks like {r['alike']-1} others)  {o} in {h}: {r['answer']} ({r['chance_answer']:.0%})  -> {won if r['won'] in 'AB' else r['won']}{' after a bind' if r['bind'] else ''} {r['part']+' %.2f s'%r['time'] if r['won']!='none' else ''}")
    print(dict(score),dict(kinds),acts.most_common(8),ans.most_common(6))
