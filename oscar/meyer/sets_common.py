def P(s):
    """'head 1 2; shR 3 4' -> {'head':(1,2),'shR':(3,4)}"""
    return {a.split()[0]:tuple(map(float,a.split()[1:])) for a in s.split(';') if a.strip()}
def C(G,s,**k):
    """drawn direction of the crossguard, 'NAME x z; ...' (x right, z up); also sets shared options"""
    for a in s.split(';'):
        if a.strip(): n,x,z=a.split(); G[n]['cross']=(float(x),0,float(z))
    for g in G.values():
        for q,v in k.items(): g.setdefault(q,v)
