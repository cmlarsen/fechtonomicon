"""lead.py films | strikes | rdl | FILE ... [all] : who goes first in a stroke. The blade starts, the body follows, the foot lands with the hit or just after it.
Why, with the places in Meyer, Ringeck, Danzig and the Nuremberg manuscript: ../research/STRIKING.md; the numbers behind LIMITS: ENGINE.md, findings 207 to 212.
order(M,fps,hit) measures one man, faults(order,kind) says what is wrong. The stroke begins when the point last rises above a quarter of its top speed before the hit. `all` prints the good ones too."""
import json,os,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
WORK=Path(os.environ.get('OSCAR_WORK',os.path.expanduser('~/Library/Caches/oscar-motion/work'))); FILMS=Path(os.path.expanduser('~/Library/Caches/oscar-motion/work'))
FILMED=('zornhau','krumphau','schielhau','sturzhau','zwerch','oberhau')
LIMITS=dict(cut=dict(hips=.40,chest=.45,halfhips=.75,halffoot=.75,early=.10,late=.22),thrust=dict(hips=.40,chest=.60,halfhips=.75,halffoot=.75,early=.10,late=.25))
def order(M,fps,hit,before=1.3):
    """hips, chest: shares of their way to the hit that are done when the stroke begins; lift, land: the foot that steps, seconds after the beginning and after the hit; half, halfhips, halffoot: seconds before the hit when the point has made half of its way, and the shares done by then"""
    g=lambda k:smooth(np.array([p[k] for p in M],float),max(.016*fps,.3),axis=0,mode='nearest'); v=lambda x:np.linalg.norm(np.diff(x,axis=0),axis=1)*fps
    tip=g('cross')+g('Rs')[:,:,2]*np.median([np.linalg.norm(np.subtract(p['tip'],p['cross'])) for p in M]); pel=g('pel')[:,:2]; R=g('Rch'); a=max(0,round((hit-before)*fps)); h=min(round(hit*fps),len(M)-2); vt=v(tip); k=a+int(np.argmax(vt[a:h+1])); top=vt[k]; b=k
    while b>a and vt[b]>top/4: b-=1
    vp=v(pel); turn=np.abs(np.diff(np.unwrap(np.arctan2(R[:,1,0],R[:,0,0]))))*fps; part=lambda x:float(x[a:b].sum()/max(x[a:h].sum(),1e-6)); way={s:np.linalg.norm(g('an'+s)[min(len(M)-1,h+round(.35*fps)),:2]-g('an'+s)[a,:2]) for s in 'RL'}; s=max(way,key=way.get); o=dict(hit=hit,begin=hit-b/fps,top=float(top),hips=part(vp),hipsway=float(vp[a:h].sum()/fps),chest=part(turn),chestway=float(np.degrees(turn[a:h].sum()/fps)),pace=float(vp[a:h+1].max()),step=float(way[s]))
    far=np.linalg.norm(tip-tip[h],axis=1); c=a+int(np.argmax(far[a:h+1])); o['half']=next((i for i in range(c,h+1) if far[i]<far[c]/2),h); i=o['half']; q=np.linalg.norm(pel-pel[a],axis=1); o.update(half=(h-i)/fps,halfhips=float(q[i]/max(q[h],1e-6)),halffoot=None,halfhilt=float(np.linalg.norm((g('cross')-(g('shR')+g('shL'))/2)[i])/max(np.linalg.norm(g('cross')-(g('shR')+g('shL'))/2,axis=1)[i:h+1].max(),1e-6)))
    if way[s]<.25: return o|dict(lift=None,land=None)
    z=np.linalg.norm(g('an'+s)[:,:2]-g('an'+s)[a,:2],axis=1); o['halffoot']=float(z[i]/way[s])
    f=v(g('an'+s)[:,:2]); e=min(len(f)-1,h+round(.4*fps)); i=j=a+int(np.argmax(f[a:e]))
    while i>a and f[i]>.4: i-=1
    while j<e and f[j]>.4: j+=1
    return o|dict(lift=(i-b)/fps,land=(j-h)/fps)
def lever(M,fps,hit):
    """the sword as a lever between the hands: turn, the fastest turning of the blade near the hit in degrees a second; pommel, its slowest speed along the swing in the last 0.25 s, below zero when it is pulled against the blow; cocked and laid, the angle between blade and right forearm at its widest before the hit and at the hit"""
    g=lambda k:smooth(np.array([p[k] for p in M],float),max(.016*fps,.6),axis=0,mode='nearest'); Z=g('Rs')[:,:,2]; Z/=np.linalg.norm(Z,axis=1)[:,None]; d=np.gradient(Z,axis=0)*fps; w=np.linalg.norm(d,axis=1); d=d/np.maximum(w,1e-6)[:,None]; v=np.gradient(g('cross')-Z*.27,axis=0)*fps; h=min(round(hit*fps),len(M)-1); a=max(0,h-round(.25*fps)); f=g('wrR')-g('elR'); f/=np.linalg.norm(f,axis=1)[:,None]; q=np.degrees(np.arccos(np.clip((f*Z).sum(1),-1,1)))
    return dict(turn=float(np.degrees(w[max(0,h-round(.12*fps)):h+round(.05*fps)+1].max())),pommel=float((v*d).sum(1)[a:h+1].min()),cocked=float(q[a:h+1].max()),laid=float(q[h]))
def line_of(M,fps,hit,ahead=None):
    """how straight the point comes down, seen by the man it is aimed at, in metres. hook: how far it goes out to one side and back again between the beginning of the swing (a quarter of its top speed) and 0.15 s after the hit; bow: how far it leaves the straight line between its highest place and 0.15 s after the hit; side: how far it goes across from the highest place on, above zero to his own left"""
    g=lambda k:smooth(np.array([p[k] for p in M],float),max(.016*fps,.3),axis=0,mode='nearest'); tip=g('cross')+g('Rs')[:,:,2]*np.median([np.linalg.norm(np.subtract(p['tip'],p['cross'])) for p in M]); a=np.array([1.,0.]) if ahead is None else np.asarray(ahead,float)/np.linalg.norm(ahead); h=min(round(hit*fps),len(M)-1); b=max(0,h-round(.35*fps)); i=b+int(np.argmax(tip[b:h+1,2])); e=min(len(M)-1,h+round(.15*fps)); across=tip[:,:2]@np.array([-a[1],a[0]]); vt=np.linalg.norm(np.diff(tip,axis=0),axis=1)*fps; q=b+int(np.argmax(vt[b:h+1])); j=q; top=vt[q]
    while j>0 and vt[j]>top/4: j-=1
    w=across[min(i,j):e+1]; y=across[i:e+1]; z=tip[i:e+1,2]; c=np.array([y[-1]-y[0],z[-1]-z[0]]); n=max(np.linalg.norm(c),1e-6)
    return dict(hook=float(max(min(w.max()-w[0],w.max()-w[-1]),min(w[0]-w.min(),w[-1]-w.min()))),bow=float(np.abs((y-y[0])*c[1]-(z-z[0])*c[0]).max()/n),side=float(y[-1]-y[0]))
def hooked(o,hook=.06,bow=.15):
    """for a cut that goes straight down through the man: after the highest place the films of the Oberhau, Zornhau and Sturzhau stay under 3 and 14 cm, but for one Oberhau that meets the other blade. Before it those men swing out by a metre, because they come out of another movement; ours starts from a still guard and has no reason to (the user, 1 January 2027: no J in the way of the point)"""
    return ([f"HOOKED  the point goes {100*o['hook']:.0f} cm out to the side and back, {100*hook:.0f} allowed"] if o['hook']>hook else [])+([f"BOWED  the point leaves the straight line by {100*o['bow']:.0f} cm, {100*bow:.0f} allowed"] if o['bow']>bow else [])
def faults(o,kind='cut'):
    L=LIMITS['thrust' if kind=='thrust' else 'cut']; out=[]
    if o['hipsway']>.12 and o['hips']>L['hips']: out.append(f"LED BY THE HIPS  {100*o['hips']:.0f}% of {100*o['hipsway']:.0f} cm done when the blade starts, {100*L['hips']:.0f}% allowed")
    if o['chestway']>25 and o['chest']>L['chest']: out.append(f"LED BY THE CHEST  {100*o['chest']:.0f}% of {o['chestway']:.0f} degrees done when the blade starts, {100*L['chest']:.0f}% allowed")
    if o['hipsway']>.12 and o['halfhips']>L['halfhips']: out.append(f"BLADE BEHIND THE HIPS  {100*o['halfhips']:.0f}% of their way done when the point has made half of its own, {100*L['halfhips']:.0f}% allowed")
    if o['land'] is not None:
        if o['halffoot']>L['halffoot']: out.append(f"BLADE BEHIND THE FOOT  {100*o['halffoot']:.0f}% of the step done when the point has made half of its way, {100*L['halffoot']:.0f}% allowed")
        if o['lift']<-.05: out.append(f"FOOT FIRST  it leaves the floor {-o['lift']:.2f} s before the blade starts")
        if o['land']<-L['early']: out.append(f"FOOT EARLY  lands {-o['land']:.2f} s before the hit")
        if o['land']>L['late']: out.append(f"FOOT LATE  lands {o['land']:.2f} s after the hit")
    return out
def cost(o,kind='cut'):
    """how far the body runs ahead of the blade, 0 for a stroke like the filmed ones in the middle of their range"""
    c=60*max(0,o['halfhips']-.62)+40*max(0,o['hips']-.20)
    return c if o['land'] is None else c+60*max(0,o['halffoot']-.52)+100*max(0,-.02-o['lift'])+80*max(0,abs(o['land']-.06)-.08)
def touch(x):
    """the first touch of A's blade on steel or man that belongs to the blow"""
    J=x['impacts']; f=[j['t'] for j in J if j['kind']=='flesh' and j['parts'][0][0]=='A'] or [j['t'] for j in J]; s=[j['t'] for j in J if j['kind']=='steel' and 0<f[0]-j['t']<.35] if f else []; return (s or f or [None])[0]
def films():
    for n in FILMED:
        for s in 'ab':
            p=FILMS/f'{n}-{s}'/'physics.json'
            if p.exists(): x=json.load(open(p)); t=touch(x); yield f'{n}-{s}','cut',order(x['men'][0],x['fps'],t)
def solved(files):
    for f in files: x=json.load(open(f)); q=x['plan']; yield x['name'],q['kind'],order(x['men'][0],x['fps'],q['hit'])
def line(n,o): z=lambda v:'   - ' if v is None else f'{v:+.2f}'; return f"{n:38s} hit {o['hit']:.2f} begins {o['begin']:.2f} before, {o['top']:4.1f} m/s | hips {100*o['hips']:3.0f}% of {100*o['hipsway']:3.0f} cm, {o['pace']:.1f} m/s | chest {100*o['chest']:3.0f}% of {o['chestway']:3.0f} | foot lifts {z(o['lift'])} after the blade, lands {z(o['land'])} after the hit | point half way {o['half']:.2f} before: hips {100*o['halfhips']:3.0f}%, foot {'  -' if o['halffoot'] is None else f"{100*o['halffoot']:3.0f}"}%"
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a!='all']; bad=0; L=[]
    for a in A: L+=list(films() if a=='films' else solved(sorted((WORK/dict(strikes='strikes',rdl='strikes_rdl')[a]).glob('*.json')) if a in('strikes','rdl') else [a]))
    for n,k,o in L:
        f=faults(o,k); bad+=bool(f)
        if f or 'all' in sys.argv: print(line(n,o)); [print('      ',y) for y in f]
    print(f'{len(L)-bad} of {len(L)} led by the blade')
