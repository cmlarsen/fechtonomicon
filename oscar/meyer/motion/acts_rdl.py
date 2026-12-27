"""acts_rdl.py cuts | NAME ... [fresh] | list | save | restore : the five hidden cuts after Ringeck, Danzig and Lew, solved with acts.py from the places the sword passes. Results: work/acts_rdl/NAME.json, kept in solved/acts_rdl.jsonl.
acts_rdl.py strike NAME ... [fresh] | strike list | strike save | strike restore : the same with the timing of a blow (strike.py), and the Oberhau and the thrusts, which are moves of flow_rdl.py. Results: work/strikes_rdl/NAME.json, kept in solved/strikes_rdl.jsonl.
acts_rdl.py joins ARGS : acts_joins.py for these: which move is played from which guard, and how far the moves may overlap. Results: work/acts_rdl/plan.json and tight.json.
Text for each: ../../liechtenauer/research/rdl/CUTS.md. All from the right, as the glosses teach them. The place of the hands and the end after the hit are ours where the text is silent."""
import os,sys,textwrap
import numpy as np
import flow_rdl,flow,acts
from flow import turned
acts.OUT=flow.WORK/'acts_rdl'; acts.STORE=flow.HERE/'solved'/'acts_rdl.jsonl'; acts.STEPS=[]
K=lambda *L:[(t,c,turned(z,e).numpy()) for t,c,z,e in L]
ASIDE=(0.,-.32)
CUTS=[]; CALM=1.7
def cut(name,a,b,ways,**k): CUTS.extend((name,'keys',True,{'slow':CALM,**k,'a':a,'b':b,'keys':K(*w)}) for w in ways)
cut('zornhau','TagShoulder','OrtRDL',
 [[(.55,[.24,-.22,-.02],(.12,-.10,.98),(.95,.28,-.08)),(.95,[x,y,-.20],(.80,.08,.60),(.45,.45,-.70)),(1.15,[x,y,-.20],(.82,.05,.57),(.5,.3,-.75)),(1.60,[.60,.03,-.04],(.97,-.12,.20),(.2,.2,-.97))] for x in(.36,.42) for y in(-.02,.05)],T=1.95,hit=.95,foot=[.55,1.2])
cut('scheitelhau','TagRDL','OrtRDL',
 [[(.55,[.20,-.08,.48],(.20,-.05,.98),(.98,.0,-.2)),(.95,[.50,.0,up],(.99,-.03,.10),(.10,.10,-.99)),(1.25,[.50,.02,up+.03],(.985,-.06,-low),(-low,.10,-.98)),(1.45,[.50,.02,up+.03],(.985,-.06,-low),(-low,.10,-.98))] for up in(.20,.26) for low in(.20,.30)],T=2.1,hit=.95,foot=[.48,1.14],slow=1.15)
CUTS+=[('schielhau','film',False,dict(a='TagShoulder',b='OchsRDL_other',film='schielhau-'+f,hit=h,edge=-1,aim=aim,off=(.05,-.08),slow=1.2,after=n)) for f,h in(('a',58),('b',52)) for aim in(8,15) for n in(6,18)][2:]
CUTS+=[('zwerchhau','film',False,dict(a='TagShoulder',b='OchsRDL_other',film='zwerch-'+f,hit=h,edge=-1,aim=aim,off=(.05,-.12),slow=1.2,after=n)) for f,h in(('a',56),('b',67)) for aim in(8,15) for n in(6,18)][:6]
CUTS+=[('krumphau','film',True,dict(film='krumphau-b',hit=48,grip=True,a='TagShoulder',b='SchrankhutRDL_other',aim=aim,off=(0.,-.25),after=after,hold=hold,slow=1.2)) for aim in(-25,-40) for after,hold in((4,12),(7,9))]
CUTS+=[('krumphau_low','later',True,dict(a='SchrankhutRDL',b='SchrankhutRDL_other',like='krumphau',start=x,over=.62,off=(0.,-.25),slow=slow)) for x in(-.42,-.32) for slow in(1.,1.2)]
def from_film(name,a,b,film,aim=0,**k):
    """as in acts.py, with the filmed man turned to his left by `aim` degrees: the blow lands on the line to the other man"""
    r=np.radians(aim); Q=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1.]])
    def shot(*z):
        X=shot_(*z); o=X['pel'][0]*[1,1,0]; X={**X,'pel':(X['pel']-o)@Q.T+o,'cross':(X['cross']-o)@Q.T+o,'yaw':X['yaw']+r}
        for w in('Rs','Rhead'): X[w]=Q@X[w]
        for w in 'RL': X['ball'+w]=(X['ball'+w]-o[:2])@Q[:2,:2].T+o[:2]; X['fy'+w]=X['fy'+w]+r
        return X
    acts.shot=shot
    try: return film_(name,a,b,film,**k)
    finally: acts.shot=shot_
def from_later(name,a,b,like,start,over,off,**k):
    """another guard joins a solved stroke when its point is high: from `start` seconds before the hit the sword goes the same way"""
    import json; x=json.load(open(acts.OUT/f'{like}.json')); M=x['men'][0]; h=x['plan']['hit']; T=x['plan']['T']; keys=[]
    for t in(start,start+.13,start+.26,0.,.2):
        p=M[round((h+t)*30)]; m=(np.array(p['shR'])+np.array(p['shL']))/2; keys.append((over+t-start,(np.array(p['cross'])-m).tolist(),np.array(p['Rs'])))
    hit=over-start; return keys_(name,a,b,keys,hit+T-h,[max(.15,hit-.62),hit+.05],hit,off=off,**k)
shot_,film_,keys_=acts.shot,acts.from_film,acts.from_keys; acts.HOW.update(film=from_film,later=from_later); acts.CUTS=CUTS
OBER=('TagShoulder-AlberRDL','TagShoulder-PflugRDL_other'); POINT=[f'{a}-LangortRDL' for a in flow_rdl.NAMES if a not in('LangortRDL','TagShoulder','TagRDL','SchrankhutRDL')]
if sys.argv[1:2]==['strike']: os.environ['RDL_STRIKE']='1'; sys.argv=sys.argv[1:]
if os.environ.get('RDL_STRIKE'):
    import strike
    strike.STRIKES=flow.WORK/'strikes_rdl'; strike.KEPT=flow.HERE/'solved'/'strikes_rdl.jsonl'; strike.wanted=lambda:[*OBER,*POINT,*dict.fromkeys(c[0] for c in CUTS)]
    AGAIN=dict(zornhau=(.12,.50),scheitelhau=(.02,.32)); law=strike.law; timed=strike.timed; source=strike.source
    HIT=dict(zornhau=2.05,scheitelhau=1.38,schielhau=1.50,zwerchhau=1.50,krumphau=1.42,krumphau_low=1.32)
    def source_(name):
        """a solved way lags behind the times it was asked for, so the moment of the hit is read from the way itself: where the edge is at the head, or on the hands for the Krumphau"""
        x=source(name); x['plan']['hit']=HIT.get(name,x['plan']['hit']); return x
    strike.source=source_
    def twice(tt,hit,T,before,after,top,run,brake,then):
        """a blow that stops and goes on: most of the way after the hit is made in a second push, from then[0] to then[1] seconds after it"""
        a,b=then; stop=min(.12,after/3); v=law(tt,hit,T,before,stop,top,run,brake); w=(b-a); rest=after-stop; first=rest*(.75 if a>.05 else .45); e=min(T,hit+b+.55); v=v+strike.bump(tt,hit+a,hit+b)*2*first/w; return v+strike.bump(tt,hit+b-.1,e)*2*(rest-first)/(e-hit-b+.1)
    def timed_(name,**k):
        k['pace']=k.get('pace',1.2)*(CALM/1.15 if name=='zornhau' else 1)
        strike.law=(lambda *a:twice(*a,AGAIN[name])) if name in AGAIN else law
        try: return timed(name,**k)
        finally: strike.law=law
    strike.timed=timed_
    if os.environ.get('PACES'):
        grid=strike.grid; strike.grid=lambda kind:[{**k,'pace':float(q)} for k in grid(kind) if k['pace']==1.2 for q in os.environ['PACES'].split(',')]
if sys.argv[1:2]==['joins']: os.environ['RDL_JOINS']='1'; sys.argv=sys.argv[1:]
if os.environ.get('RDL_JOINS'):
    import acts_joins,flow_joins
    ALL=flow_rdl.NAMES+flow_rdl.ENDS; J=acts_joins; J.ACTS=flow_joins.FLOW=acts.OUT; J.STRIKES=flow.WORK/'strikes_rdl'
    FROM=dict(oberhau=('TagShoulder','TagShoulder-AlberRDL-strike'),zornhau=('TagShoulder','zornhau'),krumphau=('TagShoulder','krumphau'),zwerchhau=('TagShoulder','zwerchhau'),schielhau=('TagShoulder','schielhau'),scheitelhau=('TagRDL','scheitelhau')); BY=dict(SchrankhutRDL='PflugRDL',TagShoulder='PflugRDL',TagRDL='PflugRDL',LangortRDL='PflugRDL',OrtRDL='PflugRDL_other')
    SHORTER={'zwerchhau>OchsRDL_other-TagShoulder':.2}
    def plan(m):
        """as in acts_joins.py; every cut begins on the right side, as the glosses teach it, so from any other guard the fencer goes there first"""
        out={c:{g:[i] if g==a else [f'{g}-{a}',i] for g in ALL} for c,(a,i) in FROM.items()}; out['krumphau']['SchrankhutRDL']=['krumphau_low']
        out['thrust']={g:[f'{g}-{BY[g]}',f'{BY[g]}-LangortRDL-strike'] if g in BY else [f'{g}-LangortRDL-strike'] for g in ALL}
        bad=[(c,g,i) for c,x in out.items() for g,i in x.items() if any(k not in m for k in i)]; assert not bad,bad; return out
    def pairs(m,p):
        real={x[-1] for c in p.values() for x in c.values()}; plain={f'{a}-{b}' for a in ALL for b in flow_rdl.NAMES if a!=b}; return [[a,b] for a in sorted(real|plain) for b in sorted(real|plain) if m[a]['to']==m[b]['from'] and (a in real or b in real)]
    FIVE=('zornhau','krumphau','zwerchhau','schielhau','scheitelhau'); J.plan,J.pairs=plan,pairs; J.WHOLE=[FIVE,('zornhau','thrust','oberhau'),('scheitelhau','thrust','krumphau'),('zwerchhau','thrust','zornhau'),('krumphau','thrust','schielhau'),('schielhau','thrust','scheitelhau'),('oberhau','thrust','zwerchhau'),('thrust','thrust','thrust')]
if __name__=='__main__':
    m=acts_joins if os.environ.get('RDL_JOINS') else strike if os.environ.get('RDL_STRIKE') else acts
    exec(textwrap.dedent(open(m.__file__).read().split("if __name__=='__main__':\n")[1]).replace('from acts_list import CUTS,STEPS','').replace("('Tag','Tag_other','Pflug_other','Pflug','Ochs','Alber_other')",repr(tuple(flow_rdl.NAMES))),m.__dict__)
