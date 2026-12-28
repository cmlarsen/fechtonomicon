"""acts_rdl.py cuts | NAME ... [fresh] | list | save | restore : the five hidden cuts after Ringeck, Danzig and Lew, solved with acts.py from the places the sword passes. Results: work/acts_rdl/NAME.json, kept in solved/acts_rdl.jsonl.
acts_rdl.py strike NAME ... [fresh] | strike list | strike save | strike restore : the same with the timing of a blow (strike.py), and the Oberhau and the thrusts, which are moves of flow_rdl.py. Results: work/strikes_rdl/NAME.json, kept in solved/strikes_rdl.jsonl.
acts_rdl.py joins ARGS : acts_joins.py for these: which move is played from which guard, and how far the moves may overlap. Results: work/acts_rdl/plan.json and tight.json.
Text for each: ../../liechtenauer/research/rdl/CUTS.md. From the right as the glosses teach them; NAME_other is the same from the left, where the texts name only the Krumphau from the left Schrankhut (short edge; so krumphau_other begins there, not at the shoulder) and the second Zwerchhau. The place of the hands and the end after the hit are ours where the text is silent."""
import os,sys,textwrap
import numpy as np
import flow_rdl,flow,acts
from flow import turned
from flow_rdl import swap
acts.OUT=flow.WORK/'acts_rdl'; acts.STORE=flow.HERE/'solved'/'acts_rdl.jsonl'; acts.STEPS=[]
K=lambda *L:[(t,c,turned(z,e).numpy()) for t,c,z,e in L]
ASIDE=(0.,-.32)
CUTS=[]; CALM=1.7
def cut(name,a,b,ways,**k):
    flip=lambda v:[v[0],-v[1],v[2]]; CUTS.extend((name,'keys',True,{'slow':CALM,**k,'a':a,'b':b,'keys':K(*w)}) for w in ways); CUTS.extend((name+'_other','keys',True,{'slow':CALM,**k,'a':swap(a),'b':swap(b),'keys':K(*[(t,flip(c),flip(z),flip(e)) for t,c,z,e in w])}) for w in ways)
cut('zornhau','TagShoulder','LangortRDL_other',
 [[(.55,[.24,-.22,-.02],(.12,-.10,.98),(.95,.28,-.08)),(.95,[x,y,-.20],(.80,.08,.60),(.45,.45,-.70)),(1.15,[x,y,-.20],(.82,.05,.57),(.5,.3,-.75)),(1.60,[.60,.03,-.04],(.97,-.12,.20),(.2,.2,-.97))] for x in(.36,.42) for y in(-.02,.05)],T=1.95,hit=.95,foot=[.55,1.2])
cut('scheitelhau','TagRDL','LangortRDL_other',
 [[(.55,[.20,-.08,.48],(.20,-.05,.98),(.98,.0,-.2)),(.95,[.50,.0,up],(.99,-.03,.10),(.10,.10,-.99)),(1.25,[.50,.02,up+.03],(.985,-.06,-low),(-low,.10,-.98)),(1.45,[.50,.02,up+.03],(.985,-.06,-low),(-low,.10,-.98))] for up in(.20,.26) for low in(.20,.30)],T=2.1,hit=.95,foot=[.48,1.14],slow=1.15)
CUTS+=[('schielhau','film',False,dict(a='TagShoulder',b='OchsRDL_other',film='schielhau-'+f,hit=h,edge=-1,aim=aim,off=(.05,-.08),slow=1.2,after=n)) for f,h in(('a',58),('b',52)) for aim in(8,15) for n in(6,18)][2:]
CUTS+=[('zwerchhau','film',False,dict(a='TagShoulder',b='OchsRDL_other',film='zwerch-'+f,hit=h,edge=-1,aim=aim,off=(.05,-.12),slow=1.2,after=n)) for f,h in(('a',56),('b',67)) for aim in(8,15) for n in(6,18)][:6]
CUTS+=[('krumphau','film',True,dict(film='krumphau-b',hit=48,grip=True,a='TagShoulder',b='SchrankhutRDL_other',aim=aim,off=(0.,-.25),after=after,hold=hold,slow=1.2)) for aim in(-25,-40) for after,hold in((4,12),(7,9))]
CUTS+=[('krumphau_low','later',True,dict(a='SchrankhutRDL',b='SchrankhutRDL_other',like='krumphau',start=x,over=.62,off=(0.,-.25),slow=slow)) for x in(-.42,-.32) for slow in(1.,1.2)]
CUTS=[c for c in CUTS if c[0]!='scheitelhau_other']
TO_OCHS,TO_SCHRANK='TagShoulder_other-OchsRDL','SchrankhutRDL_other-SchrankhutRDL'
CUTS+=[('scheitelhau_other','bent',False,dict(like='TagRDL_other-LangortRDL',hit=.64,slow=slow,knots=[(.3,0,0,(0,0,.04)),(.45,-18,0,(0,0,.09)),(.57,-30,0,(0,0,.17)),(.67,-24,0,(0,0,up)),(.80,-14,0,(0,0,up)),(.9,-5,0,(0,0,.08))])) for up in(.22,.27) for slow in(1.45,1.65)]
CUTS+=[('zwerchhau_other','bent',False,dict(like=TO_OCHS,hit=.8,last=2.53,way=True,knots=[(.14,-15,0,(0,0,.03),10),(.28,-38,0,(0,0,.09),20),(.42,-30,0,(.01,0,.10),10),(.62,-9,0,(.02,0,.07),0),(.8,-3,0,(.03,.02,.02),0)])),
 ('schielhau_other','bent',False,dict(like=TO_OCHS,hit=.8,last=2.2,way=True,knots=[(.25,13,12,(0,0,.02)),(.45,26,28,(0,0,.05)),(.65,18,35,(0,0,.05)),(.8,-6,35,(.02,.02,.04)),(.9,-3,17,(.01,.01,.02))])),
 ('krumphau_other','bent',False,dict(like=TO_SCHRANK,edge=-1,slow=1.25,hit=.62,knots=[(.25,40,0,(.03,0,.12),0),(.42,75,0,(.10,0,.2),-16),(.62,62,0,(.12,.05,.2),-40),(.8,28,0,(.06,.03,.1),-26)]))]
from more_rdl import MORE; CUTS+=MORE
def from_film(name,a,b,film,aim=0,other=False,**k):
    """as in acts.py, with the filmed man turned to his left by `aim` degrees: the blow lands on the line to the other man; other: the film as film_other.py made it"""
    r=np.radians(aim); Q=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1.]])
    def shot(film,*z):
        X=shot_(film+'_other'*other,*z); o=X['pel'][0]*[1,1,0]; X={**X,'pel':(X['pel']-o)@Q.T+o,'cross':(X['cross']-o)@Q.T+o,'yaw':X['yaw']+r}
        for w in('Rs','Rhead'): X[w]=Q@X[w]
        for w in 'RL': X['ball'+w]=(X['ball'+w]-o[:2])@Q[:2,:2].T+o[:2]; X['fy'+w]=X['fy'+w]+r
        return X
    acts.shot=shot
    try: return film_(name,a,b,film,**k)
    finally: acts.shot=shot_
def from_later(name,a,b,like,start,over,off=(0.,0.),mirror=0,then=(),keep=(0.,.2),**k):
    """another guard joins a solved stroke when its point is high: from `start` seconds before the hit the sword goes the same way; keep: moments at and after the hit that are kept, then: more of them; mirror: seen in the mirror, 1 with the same edge first, -1 with the other"""
    import json; x=json.load(open(acts.OUT/f'{like}.json')); M=x['men'][0]; h=x['plan']['hit']; T=x['plan']['T']; keys=[]
    for t in sorted((start,start+.13,start+.26,*keep,*then)):
        p=M[round((h+t)*30)]; m=(np.array(p['shR'])+np.array(p['shL']))/2; c,R=np.array(p['cross'])-m,np.array(p['Rs']); x_,z_=mirror*acts.MIRROR@R[:,0],acts.MIRROR@R[:,2]; keys.append((over+t-start,(acts.MIRROR@c if mirror else c).tolist(),np.stack([x_,np.cross(z_,x_),z_],1) if mirror else R))
    hit=over-start; return keys_(name,a,b,keys,hit+T-h,[max(.15,hit-.62),hit+.05],hit,off=off,**k)
def from_bent(name,like,hit,knots,edge=1,slow=1.,hold=0,last=None,way=False,**_):
    """a solved guard change or stroke with another way of the sword, its last frame held for `hold` more, `slow` times as long or `last` seconds in all: knots are (part of the way, degrees the point is lifted, degrees the edge is turned about the blade, metres the hilt moves, degrees the point goes to his left, degrees it tips forward). The arms keep their order, one over the other, which no other beginning finds. way: the sword goes the way kept in rdl_ways.json instead (part of the time, crossguard, blade, long edge), which was solved from the knots before the right Ochs had crossed arms; only the body is that of the guard change"""
    import json; from scipy.interpolate import PchipInterpolator; from scipy.spatial.transform import Rotation as Ro
    S=acts.stations(); x=json.load(open((flow.WORK/'flow_rdl' if '-' in like else acts.OUT)/f'{like}.json')); m=dict(x['plan']); P=[acts.pull(p) for p in x['men'][0]]; P+=P[-1:]*hold; slow=last/((len(P)-1)/acts.FPS) if last else slow; o,n=acts.pace_({k:np.stack([acts.np_(p[k]) for p in P]) for k in P[0]},slow); T=(n-1)/acts.FPS; u=np.linspace(0,1,n); k=[(0.,0,0,(0,0,0)),*knots,(1.,0,0,(0,0,0))]; f=PchipInterpolator([a[0] for a in k],np.array([[a[1],a[2],*a[3],*(a[4:] or [0]),*([0]*(len(a)<6))] for a in k],float))(u); R=o['Rs'].numpy().astype(float); a=np.cross(R[:,:,2],[0,0,1.]); a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),.15)
    o['Rs']=acts.T_((Ro.from_rotvec(np.radians(f[:,5:6])*[0,0,1.])*Ro.from_rotvec(np.radians(f[:,6:])*[0,1.,0])*Ro.from_rotvec(a*np.radians(f[:,:1]))*Ro.from_matrix(R)*Ro.from_rotvec(np.radians(f[:,1:2])*[0,0,1.])).as_matrix()).float(); o['cross']=o['cross']+acts.T_(f[:,2:5]).float()
    if way:
        w=np.array(json.load(open(flow.HERE/'rdl_ways.json'))[name]); v=[0.,*w[:,0],1.]; c=o['cross'].numpy(); o['cross']=acts.T_(PchipInterpolator(v,np.r_[c[:1],w[:,1:4],c[-1:]])(u)).float(); o['Rs']=acts.T_(flow.RotationSpline(v,Ro.from_matrix(np.stack([R[0],*(turned(z,e).numpy() for z,e in zip(w[:,4:7],w[:,7:])),R[-1]])))(u).as_matrix()).float()
    h=hit*T; m.update(kind='cut' if edge>0 else 'rise',hit=h,sweep=[max(.05,h-.35),h+.05],T=T,n=n,foot=[z*slow for z in m['foot']],through=None,slow=slow,like=like); return S[m['from']],S[m['to']],m,{k:v.float() for k,v in o.items()},acts.torch.arange(n)/acts.FPS
shot_,film_,keys_=acts.shot,acts.from_film,acts.from_keys; acts.HOW.update(film=from_film,later=from_later,bent=from_bent); acts.CUTS=CUTS
OBER=('TagShoulder-AlberRDL','TagShoulder_other-AlberRDL_other','TagShoulder-PflugRDL_other'); POINT=[f'{a}-LangortRDL' for a in('OchsRDL','OchsRDL_other','PflugRDL','PflugRDL_other','AlberRDL','SchrankhutRDL_other')]+['AlberRDL_other-LangortRDL_other']
if sys.argv[1:2]==['strike']: os.environ['RDL_STRIKE']='1'; sys.argv=sys.argv[1:]
if os.environ.get('RDL_STRIKE'):
    import strike
    strike.STRIKES=flow.WORK/'strikes_rdl'; strike.KEPT=flow.HERE/'solved'/'strikes_rdl.jsonl'; strike.wanted=lambda:[*OBER,*POINT,*dict.fromkeys(c[0] for c in CUTS if c[0] in HIT)]
    AGAIN=dict(zornhau=(.12,.50),scheitelhau=(.02,.32),zornhau_other=(.12,.50),scheitelhau_other=(.02,.32)); law=strike.law; timed=strike.timed; source=strike.source
    HIT=dict(zornhau=2.05,scheitelhau=1.38,schielhau=1.50,zwerchhau=1.50,krumphau=1.42,krumphau_low=1.32,zornhau_other=2.05,scheitelhau_other=1.40,schielhau_other=1.73,zwerchhau_other=2.0,krumphau_other=1.15,zwerch_low=2.0,zwerch_low_other=2.08,fehler=2.63,fehler_other=2.60)
    def source_(name):
        """a solved way lags behind the times it was asked for, so the moment of the hit is read from the way itself: where the edge is at the head, or on the hands for the Krumphau"""
        x=source(name); x['plan']['hit']=HIT.get(name,x['plan']['hit']); return x
    strike.source=source_
    def twice(tt,hit,T,before,after,top,run,brake,then):
        """a blow that stops and goes on: most of the way after the hit is made in a second push, from then[0] to then[1] seconds after it"""
        a,b=then; stop=min(.12,after/3); v=law(tt,hit,T,before,stop,top,run,brake); w=(b-a); rest=after-stop; first=rest*(.75 if a>.05 else .45); e=min(T,hit+b+.55); v=v+strike.bump(tt,hit+a,hit+b)*2*first/w; return v+strike.bump(tt,hit+b-.1,e)*2*(rest-first)/(e-hit-b+.1)
    def timed_(name,**k):
        k['pace']=k.get('pace',1.2)*(CALM/1.15 if name[:7]=='zornhau' else 1)
        strike.law=(lambda *a:twice(*a,AGAIN[name])) if name in AGAIN else law
        try: return timed(name,**k)
        finally: strike.law=law
    strike.timed=timed_
    def astray(m,M):
        """degrees between the blade in the last third of a second before the hit and the nearest direction of the solved cut: a blow made possible by the solver may have become another cut"""
        B=np.array([p['Rs'] for p in strike.source(m['name_'])['men'][0]])[:,:,2]; h=int(m['hit']*strike.FAST); return float(np.degrees(np.arccos(np.clip(np.array([p['Rs'] for p in M[max(0,h-20):h+1]])[:,:,2]@B.T,-1,1))).min(1).mean())
    score=strike.score; strike.score=lambda m,M,f,E:score(m,M,f,E)+(12*max(0,astray(m,M)-6) if m.get('name_','')[-6:]=='_other' else 0)
    LOW=('zwerch_low','fehler'); aim={}; possible,drive,score_=strike.possible,strike.drive,strike.score
    def possible_(q,add):
        """a cut to a lower opening has its point at the hip when it hits: a fast stroke made possible by the solver would rise to the chest"""
        possible(q,add)
        if aim: add('low',(strike.pos(q['tip'][:,2]-.93)/.04)**2*aim['near'],2.)
    def drive_(m,base,t,*a,**k):
        if m.get('name_','').removesuffix('_other') in LOW: aim['near']=strike.torch.exp(-((t-m['hit']+.02)/.045)**2)
        try: return drive(m,base,t,*a,**k)
        finally: aim.clear()
    strike.possible,strike.drive=possible_,drive_
    strike.score=lambda m,M,f,E:score_(m,M,f,E)+(400*max(0,min(p['cross'][2]+p['Rs'][2][2]*strike.BLADE for p in M[int(m['hit']*strike.FAST)-3:int(m['hit']*strike.FAST)+3])-1.) if m.get('name_','').removesuffix('_other') in LOW else 0)
    if os.environ.get('PACES'):
        grid=strike.grid; strike.grid=lambda kind:[{**k,'pace':float(q)} for k in grid(kind) if k['pace']==1.2 for q in os.environ['PACES'].split(',')]
if sys.argv[1:2]==['joins']: os.environ['RDL_JOINS']='1'; sys.argv=sys.argv[1:]
if os.environ.get('RDL_JOINS'):
    import acts_joins,flow_joins
    ALL=flow_rdl.NAMES; J=acts_joins; J.ACTS=flow_joins.FLOW=acts.OUT; J.STRIKES=flow.WORK/'strikes_rdl'
    FROM={c:'TagShoulder' for c in('oberhau','zornhau','krumphau','zwerchhau','schielhau','zwerch_low','fehler')}|{'scheitelhau':'TagRDL','verkehrer':'PflugRDL','krone':'PflugRDL'}; RIGHT=[swap(n) if n=='AlberRDL' else n for n in ALL if not n.endswith('_other')]; BY=('SchrankhutRDL','TagShoulder','TagRDL','LangortRDL','TagShoulder_other','TagRDL_other','LangortRDL_other')
    SHORTER={}
    def plan(m):
        """as in acts_joins.py; every cut begins on the side of the body the sword is on"""
        out={}
        for g in ALL:
            left=g not in RIGHT; way=swap if left else lambda n:n
            for c,a in FROM.items(): a={'krumphau':'SchrankhutRDL_other','krone':'AlberRDL'}.get(c,way(a)) if left else a; i={'oberhau':f"{a}-{way('AlberRDL')}-strike"}.get(c,c+('_other' if left else '')); out.setdefault(c,{})[g]=[i] if g==a else [f'{g}-{a}',i]
            if g=='SchrankhutRDL': out['krumphau'][g]=['krumphau_low']
            far='LangortRDL_other' if (g!='LangortRDL')!=left or g=='LangortRDL_other' else 'LangortRDL'; side='' if far.endswith('_other') else '_other'; to=[] if g==far else [f'{g}-{far}']
            for c in('slice_over','slice_under'): out.setdefault(c,{})[g]=[*to,c+side]
            out.setdefault('press',{})[g]=['press'+('_other' if g=='OchsRDL' else '')] if g in('OchsRDL','OchsRDL_other') else [*to,'slice_under'+side,'press'+side]
            by=way('PflugRDL'); point='LangortRDL_other' if g=='AlberRDL_other' else 'LangortRDL'; out.setdefault('thrust',{})[g]=[f'{g}-{by}',f'{by}-LangortRDL-strike'] if g in BY else [f'{g}-{point}-strike']
        bad=[(c,g,i) for c,x in out.items() for g,i in x.items() if any(k not in m for k in i)]; assert not bad,bad; return out
    def pairs(m,p):
        plain={f'{a}-{b}' for a in ALL for b in flow_rdl.NAMES if a!=b}; real={k for c in p.values() for x in c.values() for i,k in enumerate(x) if i==len(x)-1 or k not in plain}; return [[a,b] for a in sorted(real|plain) for b in sorted(real|plain) if m[a]['to']==m[b]['from'] and (a in real or b in real)]
    FIVE=('zornhau','krumphau','zwerchhau','schielhau','scheitelhau'); J.plan,J.pairs=plan,pairs; J.WHOLE=[FIVE,('zornhau','thrust','oberhau'),('scheitelhau','thrust','krumphau'),('zwerchhau','thrust','zornhau'),('krumphau','thrust','schielhau'),('schielhau','thrust','scheitelhau'),('oberhau','thrust','zwerchhau'),('thrust','thrust','thrust'),('zwerch_low','zwerchhau','zwerchhau','zwerch_low'),('fehler','thrust','krone'),('verkehrer','thrust','slice_over'),('slice_under','press','slice_over'),('krone','thrust','fehler'),('press','zwerch_low','verkehrer')]
if __name__=='__main__':
    m=acts_joins if os.environ.get('RDL_JOINS') else strike if os.environ.get('RDL_STRIKE') else acts
    exec(textwrap.dedent(open(m.__file__).read().split("if __name__=='__main__':\n")[1]).replace('from acts_list import CUTS,STEPS','').replace("('Tag','Tag_other','Pflug_other','Pflug','Ochs','Alber_other')",repr(tuple(flow_rdl.NAMES))),m.__dict__)
