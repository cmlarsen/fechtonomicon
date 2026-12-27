"""heads.py [guard ...] : how upright the head is in every guard and how far the hands are from it. side: head tilted to a shoulder, degrees; up: face turned up; neck: turned against the chest; wrists: right and left, cm from the middle of the head; elbows: how far they are bent."""
import glob,json,math,os,sys
import numpy as np, limits
H=os.path.dirname(os.path.abspath(__file__))
for f in [H+'/poses.json',*(f'{H}/sets/{s}/poses.json' for s in('meyer2','meyer3','modern','other','lefty','rdl'))]:
    for n,p in json.load(open(f)).items():
        if n[-2:] in('_A','_B') or sys.argv[1:] and n not in sys.argv[1:]: continue
        R=np.array(p['Rhead']); a=limits.angles(p); d=[np.linalg.norm(np.array(p['wr'+s])-p['head'])*100 for s in 'RL']
        print(f"{n:24s} side {math.degrees(math.asin(R[2,0])):6.1f}  up {math.degrees(math.asin(-R[2,1])):6.1f}  neck {a['neck_turn']:5.0f}  wrists {d[0]:3.0f} {d[1]:3.0f}  elbows {a['elbow.R']:4.0f} {a['elbow.L']:4.0f}")
