import copy, importlib, json, os
import numpy as np, gripuse as gu
from sets_common import R, HANDS
H=os.path.dirname(os.path.abspath(__file__)); SW={'R':'L','L':'R'}; other=lambda n:n[:-1]+SW[n[-1]] if n[-1] in SW else n
BASE=dict(Tag='',Ochs='',Pflug='',Alber='',Zornhut='',Langort='',Wechsel='',Nebenhut='',Nebenhut2='modern',Eisenport='meyer3',Hangetort='meyer2',Schluessel='meyer2',Einhorn='meyer2',Schrankhut='meyer2')
KEY=dict(Eisenport='M3_Eisenport')
ARMS=('elR','elL','wrR','wrL')
def source(n):
    s=BASE[n]; k=KEY.get(n,n); d=f'{H}/sets/{s}/' if s else H+'/'; read=lambda f:json.load(open(d+f))
    f='params_pairs.json' if os.path.exists(d+'params_pairs.json') else 'params.json'
    return importlib.import_module(f'set_{s}' if s else 'guards').G[k],read(f)[k],read('poses.json')[k],s,k
def turned(n):
    g,p,r,s,k=source(n); g=copy.deepcopy(g); m=lambda v:[-v[0],*v[1:]]
    o={x:g[x] for x in('k','s','hy','tipy','hyw','tw','ew','stance','hipz','side','square','cline','ground','behind','front','over','offthigh','guardclear','lean','hw','textonly','tipw','lift','heelup') if x in g}
    o['img']=g['img'] if isinstance(g['img'],str) else f"refs/{g['img']}.jpg"
    o['px']={other(a):(-u,w) for a,(u,w) in g['px'].items() if a not in ARMS}
    o.update(opp=-g['opp'],yaw=tuple(-a for a in g['yaw']),lead=SW[g['lead']],text=g['text'],show='--',ext=.995 if s in('','meyer2') else .985,edge=m(np.array(r['Rs'])[:,0].tolist()),of=(s,k))
    if g.get('foot'): o['foot']={SW[a]:-v for a,v in g['foot'].items()}
    for x in('toe','heel','straight'):
        if g.get(x): o[x]=''.join(SW[a] for a in g[x])
    if g.get('air'): o['air']={SW[a]:v for a,v in g['air'].items()}
    return dict(o,**HANDS)
G={n+'_other':turned(n) for n in BASE}
PLACE=dict(
 Pflug_other=dict(cross=(.36,-.21,.80),way=(.94,.07,.33),edge=(.33,.0,-.94),pull=25,body=dict(head=(.10,.0,1.43),shR=(-.08,-.11,1.13),shL=(.23,.11,1.13),elR=(-.02,-.24,.87),elL=(.24,-.06,.90))),
 Eisenport_other=dict(cross=(.54,-.06,.68),way=(.95,.03,.32),edge=(.32,.0,-.95)),
 Schluessel_other=dict(cross=(.05,.27,1.22),way=(.985,-.11,.06),edge=(-.05,.25,.96),pull=30),
 Ochs_other=dict(cross=(.22,.22,1.38),way=(.98,-.10,-.09),edge=(.20,-.05,.98)),
 Zornhut_other=dict(cross=(-.36,.13,1.25),way=(-.50,-.70,-.50),edge=(-.30,-.40,.86)),
 Tag_other=dict(cross=(-.10,-.06,1.68),way=(-.90,.02,.42),edge=(.42,.0,.90),pull=40),
 Schrankhut_other=dict(cross=(.55,.30,.74),way=(.66,.50,-.56),edge=(-.35,-.10,-.93)),
 Hangetort_other=dict(cross=(.46,-.14,1.42),way=(.78,.26,-.57),edge=(.55,-.15,.8)),
)
def world(n,v): s=np.sign(G[n]['opp']); return [v[0]*s,v[1]*s,v[2]]
for n,o in PLACE.items():
    c,w=world(n,o['cross']),np.array(world(n,o['way'])); w=w/np.linalg.norm(w); G[n].update(hy=c[1],hyw=o.get('pull',10),tipy=float(c[1]+w[1]*.92),tw=8,edge=world(n,o['edge']),ew=6)
    r=source(n[:-6])[2]; k=r['s']*np.exp(r['cam'][0]); at=lambda v:(float((v[0]-r['cam'][1])*k),float(-(r['cam'][2]+v[2]*np.cos(np.radians(10))+v[1]*np.sin(np.radians(10)))*k))
    a=np.array(c)+[-r['pel'][0],r['pel'][1],0]; G[n]['px'].update(cross=at(a),tip=at(a+w*.94),**{b:at(np.array(world(n,v))+[-r['pel'][0],r['pel'][1],0]) for b,v in o.get('body',{}).items()}); G[n].update(bw=2)
R(G,'Pflug_other',yaw=(38,34),xarms='R',hipz=.67,tw=20,clear=.015)
R(G,'Eisenport_other',yaw=(65,78))
R(G,'Schluessel_other',yaw=(-38,-38),rest='R',front=.05)
R(G,'Tag_other',yaw=(-60,-70),sight=.15)
R(G,'Ochs_other',yaw=(-40,-45),front=.05)
R(G,'Zornhut_other',behind=None,front=-.1,clear=.005)
R(G,'Wechsel_other',front=.02,ew=26,tw=5,clear=.012,elow=dict(L=.10),level=.14)
R(G,'Hangetort_other',ext=.94)
R(G,'Nebenhut_other',ext=.95)
R(G,'Schrankhut_other',front=.05,elow=dict(L=.06,R=.06),clear=.01)
R(G,'Nebenhut2_other',elow=dict(L=.16),clear=.005,level=.06)
R(G,'Zornhut_other',upright=True,gaze=.3,handsoff=(.218,.165))
