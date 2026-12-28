"""heads.py [guard ...] : how upright the head is in every guard and how far the hands are from it. side: head tilted to a shoulder, degrees; up: face turned up; neck: turned against the chest; wrists: right and left, cm from the middle of the head; elbows: how far they are bent.
heads.py limits [guard ...] : what every guard has to keep (LIMITS), on the pose as drawn and as eased for the moves (OSCAR_WORK/flow/stations.json, else solved/). Lists what misses; changes nothing. EXCEPT: guards that may miss one, with the reason."""
import glob,json,math,os,sys
import numpy as np, limits
H=os.path.dirname(os.path.abspath(__file__)); SETS=[H+'/poses.json',*(f'{H}/sets/{s}/poses.json' for s in('meyer2','meyer3','modern','other','lefty','rdl'))]
LIMITS=dict(tilt=5.,wrist=20.,floor=1.,side=0.); LEFT='Langort Pflug Hangetort Eisenport Wechsel'.split(); EXCEPT={**{n:dict(side='a low guard held in the middle (the user, 27 December 2026)') for n in('Alber_other','AlberRDL','AlberRDL_other')},'TagRDL':dict(wrist='stays as it is (the user, 27 December 2026)')}
def measure(n,p):
    """tilt of the head to a shoulder in degrees; in cm: nearer wrist to the middle of the head, lowest point of the sword, hands to the named side of the line from the hips to the opponent"""
    v={k:np.array(p[k],float) for k in('Rhead','head','wrR','wrL','haR','haL','pel','tip','pommel')}; f=-1 if v['Rhead'][0,1]>0 else 1; b=n.replace('_other','').replace('RDL',''); left=(b in LEFT)!=n.endswith('_other')
    if n.endswith('RDL') or n.endswith('RDL_other') or b=='TagShoulder': left=n.endswith('_other')
    return dict(tilt=abs(math.degrees(math.asin(v['Rhead'][2,0]))),wrist=min(np.linalg.norm(v['wr'+s]-v['head']) for s in 'RL')*100,floor=min(v['tip'][2],v['pommel'][2])*100,side=((v['haR']+v['haL'])/2-v['pel'])[1]*f*(1 if left else -1)*100)
def misses(m): return {k:round(float(x),1) for k,x in m.items() if (x>LIMITS[k]+.05 if k=='tilt' else x<LIMITS[k]-.05)}
def eased():
    w=os.environ.get('OSCAR_WORK'); S={}
    for f in('flow','flow_rdl'): S.update(json.loads(open(f'{H}/motion/solved/{f}.jsonl').readline())['stations'])
    if w and os.path.exists(w+'/flow/stations.json'): S.update(json.load(open(w+'/flow/stations.json')))
    return {n:x['pose'] for n,x in S.items()}
def check(names):
    drawn={}; [drawn.setdefault(n.replace('M3_',''),p) for f in SETS for n,p in json.load(open(f)).items()]; bad=0; E=eased()
    for n,p in E.items():
        if names and n not in names: continue
        a,b=misses(measure(n,p)),misses(measure(n,drawn[n])) if n in drawn else {}; why=EXCEPT.get(n,{}); open_={k for k in(*a,*b) if k not in why}; bad+=bool(open_)
        if a or b: print(f"{n:18s} eased {a or 'ok'} | drawn {b or 'ok'}",*(f'| allowed, {k}: {why[k]}' for k in why))
    print(f'{bad} of {len(names or E)} guards miss a limit')
if sys.argv[1:2]==['limits']: check(sys.argv[2:]); sys.exit()
for f in [H+'/poses.json',*(f'{H}/sets/{s}/poses.json' for s in('meyer2','meyer3','modern','other','lefty','rdl'))]:
    for n,p in json.load(open(f)).items():
        if n[-2:] in('_A','_B') or sys.argv[1:] and n not in sys.argv[1:]: continue
        R=np.array(p['Rhead']); a=limits.angles(p); d=[np.linalg.norm(np.array(p['wr'+s])-p['head'])*100 for s in 'RL']
        print(f"{n:24s} side {math.degrees(math.asin(R[2,0])):6.1f}  up {math.degrees(math.asin(-R[2,1])):6.1f}  neck {a['neck_turn']:5.0f}  wrists {d[0]:3.0f} {d[1]:3.0f}  elbows {a['elbow.R']:4.0f} {a['elbow.L']:4.0f}")
