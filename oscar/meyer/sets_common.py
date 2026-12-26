def P(s):
    """'head 1 2; shR 3 4' -> {'head':(1,2),'shR':(3,4)}"""
    return {a.split()[0]:tuple(map(float,a.split()[1:])) for a in s.split(';') if a.strip()}
def C(G,s,**k):
    """drawn direction of the crossguard, 'NAME x z; ...' (x right, z up); also sets shared options"""
    for a in s.split(';'):
        if a.strip(): n,x,z=a.split(); G[n]['cross']=(float(x),0,float(z))
    for g in G.values():
        for q,v in k.items(): g.setdefault(q,v)
def R(G,names,**k):
    """Changes from the user's review: options for several poses. px='name x y;...' corrects single landmarks, None removes an option."""
    for n in names.split():
        for q,v in k.items():
            if q=='px': G[n]['px']=dict(G[n]['px'],**{a:b for a,b in P(v).items()})
            elif v is None: G[n].pop(q,None)
            else: G[n][q]=v
HANDS=dict(gR='shake',gL='pommel',kn=(4,0),wst=dict(R=1.5,L=1.2))   # handshake grip, left hand on the pommel, knuckles in line with the true edge
