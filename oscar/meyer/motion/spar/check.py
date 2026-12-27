import clash as C; from bout import *
rng=random.Random(3); GU=list(J['acts']['thrust']); torch.set_num_threads(4); pairs=[]
while len(pairs)<900:
    g,h=rng.choice(GU),rng.choice(GU); pairs.append(((moves(tuple(J['acts'][rng.choice(ACT)][g])),rng.choice(YAWS)),rng.choice(answers(h))[1]))
def go(s): C.SUB=s; return [r for k in range(0,900,150) for r in play(pairs[k:k+150],2.3,.25)]
c,f=go(3),go(15); d=[(x,y) for x,y in zip(c,f) if x['won']!=y['won']]; print('same result with a 5 times finer grid: %d of 900'%(900-len(d)),[(x['won'],y['won'],round(x['time'],2),round(y['time'],2)) for x,y in d][:12])
for s in [.1,.15,.2,.25,.3,.4]:
    n=[]
    for g in GU:
        t=np.stack([moves(tuple(J['acts'][a][g]))['p'][int(s*FPS),1] for a in ACT]); n.append((np.linalg.norm(t[:,None]-t[None],axis=-1)<ALIKE).sum(1).mean())
    print('after %.2f s a stroke looks like %.1f of the 8'%(s,np.mean(n)))
