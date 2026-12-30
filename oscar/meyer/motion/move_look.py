"""move_look.py OUT ID[+elbow|+shoulder|+fall|+knee] ... : guard moves as the page plays them, 8 moments from two sides, as neutral numbered sheets for a fresh judge (OUT/sheets/s01.jpg ...). +fault plants a known fault. OUT/key.json says which sheet is which; never show it to the judge. strike:NAME takes a stroke of strike.py (STRIKES=strikes_rdl: of acts_rdl.py), with most of the 8 moments around the hit. step:NAME takes a step of messer_steps.py. ONLY=1,5 in the environment draws those sheets alone."""
import json,os,random,subprocess,sys; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
import numpy as np; from PIL import Image,ImageDraw; from scipy.spatial.transform import Rotation as Ro
H=Path(__file__).resolve().parent; FLOW=Path(os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work')))/'flow'; BL='/Applications/Blender.app/Contents/MacOS/Blender'
def mirror(p,s,a,m,b,pole):
    x,y,z=(np.array(p[k+s]) for k in(a,m,b)); u=(z-x)/np.linalg.norm(z-x); f=x+u*((y-x)@u); p[m+s]=(2*f-y).tolist(); p[pole+s]=(-np.array(p[pole+s])).tolist()
def swing(p,s,deg):
    x,y,z=(np.array(p[k+s]) for k in('sh','el','wr')); T=Ro.from_rotvec((z-x)/np.linalg.norm(z-x)*np.radians(deg)); p['el'+s]=(x+T.apply(y-x)).tolist(); p['en'+s]=T.apply(np.array(p['en'+s])).tolist()
def tilt(p,deg):
    T=Ro.from_euler('x',deg,degrees=True).as_matrix(); o=(np.array(p['anR'])+np.array(p['anL']))/2; o[2]=0
    for k,x in list(p.items()):
        if k=='lf' or k[:2] in('an','to','ft') or not isinstance(x,list): continue
        if k=='Jsp': p[k]=[(T@(np.array(v)-o)+o).tolist() for v in x]; continue
        if k=='Rsp': p[k]=[(T@np.array(v)).tolist() for v in x]; continue
        z=np.array(x,float)
        if z.shape==(3,3): p[k]=(T@z).tolist()
        elif z.shape==(3,): p[k]=(T@z if k[:2] in('en','kp') else T@(z-o)+o).tolist()
def plant(m,kind):
    n=len(m)
    for i,p in enumerate(m):
        far=abs(i-n/2)/n
        if kind=='elbow' and far<.2: mirror(p,'R','sh','el','wr','en')
        if kind=='shoulder' and far<.2: swing(p,'L',130)
        if kind=='knee' and far<.25: mirror(p,'L','hi','kn','an','kp')
        if kind=='fall': tilt(p,26*float(np.clip(1-far/.22,0,1)))
    return m
def sheet(O,num,m,fps,fr,weapon='feder'):
    n=f's{num:02d}'; W=O/'work'; (W/n).mkdir(parents=True,exist_ok=True); json.dump(dict(name=n,weapon=weapon,fps=30,trim=[0,len(m)-1],men=[m]),open(W/n/'motion.json','w'))
    q=subprocess.run([BL,'-b','--factory-startup','-P','anim.py','--',n,'look','frames:'+','.join(map(str,fr))],cwd=H,env=dict(os.environ,OSCAR_WORK=str(W)),capture_output=True,text=True); L=W/n/'look'
    if any(not(L/f'{f:04d}_{v}.jpg').exists() for f in fr for v in('front','left')): return n+' FAILED '+(q.stdout+q.stderr)[-600:]
    S=Image.new('RGB',(2200,1500),'white'); d=ImageDraw.Draw(S)
    for i,f in enumerate(fr):
        x,y=(i%4)*550,(i//4)*750; d.text((x+8,y+2),f'{i+1}   {f/fps:.2f} s',fill='black',font_size=24)
        for j,v in enumerate(('front','left')): S.paste(Image.open(L/f'{f:04d}_{v}.jpg').crop((0,20,600,400)).resize((550,348)),(x,y+30+j*352))
    (O/'sheets').mkdir(exist_ok=True); S.save(O/'sheets'/f'{n}.jpg',quality=88); return n+' ok'
def struck(O,num,x,kind):
    m=x['men'][0]; m=plant(m,kind) if kind else m; h,f,n=x['plan']['hit'],x['fps'],len(m)-1; return sheet(O,num,m,f,[0]+[max(0,min(n,round((h+d)*f))) for d in(-.35,-.22,-.12,-.05,.03,.15)]+[n])
def stepped(O,num,x,kind):
    m=x['men'][0]; m=plant(m,kind) if kind else m; return sheet(O,num,m,x['fps'],[round(i) for i in np.linspace(0,len(m)-1,8)],'messer')
def one(O,num,id,kind):
    if id[:5]=='step:': return stepped(O,num,json.load(open(FLOW.parent/'messer_steps'/f'{id[5:]}.json')),kind)
    if id[:7]=='strike:': return struck(O,num,json.load(open(FLOW.parent/os.environ.get('STRIKES','strikes')/f'{id[7:]}.json')),kind)
    r=subprocess.run(['node',str(H/'guards'/'run.js'),str(FLOW/'page.json'),'30'],input=json.dumps([dict(ids=[id])]),capture_output=True,text=True,check=True); m=json.loads(r.stdout)['men'][0]; m=plant(m,kind) if kind else m; src=json.load(open(FLOW/f'{id}.json'))['men'][0]
    for i,p in enumerate(m): [p.setdefault(k,v) for k,v in src[round(i*(len(src)-1)/max(1,len(m)-1))].items()]
    return sheet(O,num,m,30,[round(x) for x in np.linspace(0,len(m)-1,8)])
if __name__=='__main__':
    O=Path(sys.argv[1]).resolve(); O.mkdir(parents=True,exist_ok=True); J=[(a.split('+')+[''])[:2] for a in sys.argv[2:]]; random.seed(41); random.shuffle(J); J=[(i+1,a,b) for i,(a,b) in enumerate(J)]; json.dump(J,open(O/'key.json','w')); only=[int(x) for x in os.environ.get('ONLY','').split(',') if x]
    with ThreadPoolExecutor(3) as P: [print(x,flush=True) for x in P.map(lambda j:one(O,*j),[j for j in J if not only or j[0] in only])]
