"""still_look.py OUT POSE ... : still poses from four sides (front, his left, behind, along the line to the opponent) into OUT/POSE.jpg. A play by its name shows both men where they stand. Runs two Blenders at a time."""
import sys,json,os,subprocess; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from still import world
BL='/Applications/Blender.app/Contents/MacOS/Blender'; O=Path(sys.argv[1]).resolve(); O.mkdir(parents=True,exist_ok=True); A={}; PJ={}
for f in [H.parent/'poses.json',*H.parent.glob('sets/*/poses.json')]:
    A.update(json.load(open(f))); g=f.with_name('pairs.json'); PJ.update(json.load(open(g)) if g.exists() else {})
def one(n):
    men=[A[n+'_A'],world(A[n+'_B'],PJ[n])] if n in PJ else [A[n]]; W=O/'work'; (W/n).mkdir(parents=True,exist_ok=True)
    for p in men: [p.setdefault(x,0.) for x in('ovR','ovL','kovR','kovL')]
    json.dump(dict(name=n,fps=30,trim=[0,1],men=[[p]*2 for p in men]),open(W/n/'motion.json','w')); r=subprocess.run([BL,'-b','--factory-startup','-P','anim.py','--',n,'look','frames:0'],cwd=H,env=dict(os.environ,OSCAR_WORK=str(W)),capture_output=True,text=True)
    L=[W/n/'look'/f'0000_{v}.jpg' for v in('front','left','back','end')]; miss=[str(x) for x in L if not x.exists()]
    if miss: return n+' FAILED '+(r.stdout+r.stderr)[-600:]
    subprocess.run(['magick','montage',*map(str,L),'-tile','4x1','-geometry','720x480+2+2',str(O/f'{n}.jpg')],check=True); return str(O/f'{n}.jpg')
if __name__=='__main__':
    with ThreadPoolExecutor(2) as P: [print(x,flush=True) for x in P.map(one,sys.argv[2:])]
