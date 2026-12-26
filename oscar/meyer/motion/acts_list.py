"""The strokes and steps that acts.py solves, as data: (name, how, search the arms first, what it needs). Every entry with the same name is one more way to try; the best stays."""
import numpy as np
from flow import turned
other=lambda n:n[:-6] if n.endswith('_other') else n+'_other'
def keys(L,side=1): return [(t,None if c is None else [c[0],side*c[1],c[2]],turned((z[0],side*z[1],z[2]),(e[0],side*e[1],e[2])).numpy()) for t,c,z,e in L]
MITTEL=[(.62,[.10,-.42,-.10],(-.35,-.93,-.10),(.93,-.35,0)),(.90,[.42,-.22,-.05],(.55,-.83,.05),(.83,.55,0)),(1.08,[.62,.0,-.04],(.97,.0,.12),(0,1,0))]
UNTER=[(.45,[.30,-.30,-.25],(-.15,-.45,-.88),(.95,.1,-.2)),(.80,[.50,-.28,-.35],(.60,-.45,-.66),(.62,-.1,.78)),(1.08,[.62,-.10,-.02],(.95,-.12,.22),(-.25,.35,.90))]
HITS={'zwerch-a':56,'zwerch-b':67,'schielhau-a':58,'schielhau-b':52,'krumphau-a':43,'krumphau-b':48,'mittelhau-a':47,'mittelhau-b':50}
CUTS=[]
for side,tag in((1,''),(-1,'_other')):
    at=lambda n:n if side>0 else other(n)
    for slow in(1.,1.15):
        for up in(.05,.30):
            for wide in(.70,.88): CUTS.append(('mittelhau'+tag,'keys',True,dict(a=at('Zornhut'),b=at('Langort'),keys=keys([(.56,[.02,-.40,.0],(-.72+.3*(wide-.7),-wide*.8,up),(.75,-.55,0)),(.84,[.36,-.26,.0],(.35,-.93,.10),(.93,.35,0)),(1.08,[.62,.0,-.03],(.97,.0,.14),(0,1,0))],side),T=1.7,foot=[.52,1.08],hit=1.08,slow=slow)))
        for f in 'ab': CUTS.append(('mittelhau_gather'+tag,'film',True,dict(a=at('Zornhut'),b=at('Langort_other'),film='mittelhau-'+f,hit=HITS['mittelhau-'+f],mirror=0 if side>0 else 1,off=(.28,0.),slow=slow)))
    for over in(.2,.3,.4):
        CUTS.append(('unterhau'+tag,'route',False,dict(route=[at('Nebenhut')+'-'+at('Langort'),at('Langort')+'-'+at('Ochs_other')],over=[over],hit_of=0)))
    aside=(0.,-.3*side); film=dict(mirror=0 if side>0 else 1)
    for slow in(1.,1.2):
        for f in 'ab':
            for arms in((False,True) if side>0 else (True,)):
                CUTS.append((('zwerch' if side>0 else 'zwerch_film')+tag,'film',arms,dict(a=at('Zornhut'),b=at('Ochs_other'),film='zwerch-'+f,hit=HITS['zwerch-'+f],edge=-1 if side>0 else 1,mirror=0 if side>0 else -1,off=aside,slow=slow)))
                CUTS.append(('schiel'+tag,'film',arms,dict(a=at('Tag'),b=at('Ochs_other'),film='schielhau-'+f,hit=HITS['schielhau-'+f],edge=-1,off=aside,slow=slow,**film)))
        if slow>1:
            for after,hold in((2,14),(4,12),(7,9)): CUTS.append(('krump'+tag,'film',True,dict(a=at('Zornhut'),b=at('Eisenport'),film='krumphau-b',hit=HITS['krumphau-b'],off=aside,slow=slow,after=after,hold=hold,grip=True,**film)))
    if side<0:
        for a_,b_ in((.3,.8),(.4,1.),(.5,1.1),(.6,1.2),(.7,1.3),(.3,1.2)):
            for arms in(False,True): CUTS.append(('zwerch'+tag,'two',arms,dict(first='mittelhau'+tag,second='zwerch_film'+tag,fade=(a_,b_))))
STEPS=[]
for slow in(1.,1.2):
    STEPS+=[('gather','feet',False,dict(a='Pflug',moves=[('L',.18,.62,.72,0,0),('R',.72,1.16,.72,0,0)],T=1.45,slow=slow)),
     ('gather_back','feet',False,dict(a='Pflug',moves=[('R',.18,.62,-.72,0,0),('L',.72,1.16,-.72,0,0)],T=1.45,slow=slow)),
     ('advance','feet',False,dict(a='Pflug',moves=[('R',.18,.52,.45,0,0),('L',.60,.94,.45,0,0)],T=1.2,slow=slow)),
     ('retreat','feet',False,dict(a='Pflug',moves=[('L',.18,.52,-.45,0,0),('R',.60,.94,-.45,0,0)],T=1.2,slow=slow)),
     ('triangle','feet',False,dict(a='Pflug',moves=[('L',.22,.72,.15,-.75,-20)],T=1.15,end=(0,0),slow=slow)),
     ('triangle2','feet',False,dict(a='Pflug',moves=[('R',.18,.56,.10,-.40,5),('L',.66,1.18,.20,-1.17,25),('R',1.28,1.62,.21,-.69,25)],T=1.95,turn=25,slow=slow)),
     ('broken','feet',False,dict(a='Pflug_other',moves=[('R',.25,.75,.95,-.06,30),('R',.68,1.18,0,0,0)],T=1.55,slow=slow)),
     ('slope','keys',True,dict(a='Pflug_other',b='Pflug',keys=[],T=1.6,foot=[.35,.92],hit=.92,off=(0.,-.5),kind='change',slow=slow)),
     ('slope_other','keys',True,dict(a='Pflug',b='Pflug_other',keys=[],T=1.6,foot=[.35,.92],hit=.92,off=(0.,.5),kind='change',slow=slow))]
