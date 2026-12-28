import copy, importlib, json, os
import set_other as L
SW=L.SW; other=L.other
def source(n):
    if n.endswith('_other'):
        d=f'{L.H}/sets/other/'; read=lambda f:json.load(open(d+f)); return L.G[n],read('params.json')[n],read('poses.json')[n],'other',n
    return L.source(n)
def mirrored(n):
    g=source(n)[0]; o={k:copy.deepcopy(g[k]) for k in('k','s','img','text','hy','tipy','ground','behind','front','over','textonly','upright') if k in g}
    if not isinstance(o['img'],str): o['img']=f"refs/{o['img']}.jpg"
    import gripuse as gu
    hands=g.get('hands') or ('thumb' if n in gu.THUMB else 'handshake','pommel')
    o.update(px={other(a):(-u,w) for a,(u,w) in g['px'].items()},opp=-g['opp'],yaw=tuple(-a for a in g['yaw']),lead=SW[g['lead']],hands=hands[::-1],kn=(0,0),ext=g.get('ext',.995 if L.BASE[n.split('_')[0]] in('','meyer2') else .985),show='--',mirrored=True,mesh=(n,True),lefty=True)
    if g.get('air'): o['air']={SW[a]:v for a,v in g['air'].items()}
    return o
NAMES=[n+s for n in L.BASE for s in('','_other')]
G={n+'_lefty':mirrored(n) for n in NAMES}
