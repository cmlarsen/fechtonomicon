"""still.py [set or pose or play ...] : the still poses of all sets against the limits of a body (human.py): joints, bones, limbs through the own body, weight over the feet; in plays also limbs and swords through the other man (a blade that lies on its target shows a few mm)."""
import sys,json,glob; from human import *
H=Path(__file__).resolve().parents[1]
def world(r,off):
    """the second man where he stands in the play"""
    c,s=math.cos(off[2]),math.sin(off[2]); R=np.array([[c,-s,0],[s,c,0],[0,0,1]]); d=np.array([off[0],off[1],0]); o=dict(r)
    for k,x in r.items():
        a=np.array(x,float) if isinstance(x,list) else None
        if k=='Jsp': o[k]=[(R@np.array(p,float)+d).tolist() for p in x]
        elif k=='Rsp': o[k]=[(R@np.array(p,float)).tolist() for p in x]
        elif a is None or k in('hv','tau','fy','cam','lf','phi'): continue
        elif a.shape==(3,3): o[k]=(R@a).tolist()
        elif a.shape==(3,): o[k]=(R@a+(0 if k[:2] in('ft','en','kp') else d)).tolist()
    return o
def between(A,B):
    X=model(2); D=mj.MjData(X); T=Track([[A]*2,[B]*2]); put(X,D,T.at(np.zeros(1)),0); mj.mj_kinematics(X,D); g=[X.geom(i).name for i in range(X.ngeom)]; ft=np.zeros(6); o={}
    for i,a in enumerate(g):
        for j,b in enumerate(g):
            if a[:1]!='A' or b[:1]!='B' or a[1:2]!='.' and b[1:2]!='.': continue
            d=mj.mj_geomDistance(X,D,i,j,.01,ft)
            if d<-.004: k=(a if a[1]=='.' else "A's sword",b if b[1]=='.' else "B's sword"); o[k]=max(o.get(k,0),-d*1000)
    return [f'MEN     {a} and {b}: {d:.0f} mm' for (a,b),d in sorted(o.items(),key=lambda x:-x[1])]
def one(men):
    for p in men: [p.setdefault(x,0.) for x in('ovR','ovL','kovR','kovL')]
    f=[x.split(' at clip')[0].replace('RANGE   ','')+(', possible'+x.split(', possible')[1].split(' (')[0] if ', possible' in x else '') for m in men for x in test(dict(name='x',trim=[0,8],fps=30,men=[[m]*9]),deep=6,slack=.5)[0]]; return f
if __name__=='__main__':
    want=set(sys.argv[1:]); n=ok=0
    for f in [H/'poses.json',*sorted(H.glob('sets/*/poses.json'))]:
        S=json.load(open(f)); name='first8' if f.parent==H else f.parent.name; PJ=json.load(open(f.with_name('pairs.json'))) if f.with_name('pairs.json').exists() else {}
        for k,p in S.items():
            if want and not want&{name,k,k[:-2]}: continue
            e=[x.replace('A.','') for x in one([p])]; n+=1; ok+=not e; print(f'{name:13}{k:24}weight {100*float(sway(tensors([p]))[0]):4.1f} cm  '+('; '.join(e) or 'ok'))
            if k[-2:]=='_B' and k[:-2] in PJ: e=between(S[k[:-2]+'_A'],world(p,PJ[k[:-2]])); e and print(' '*13+f'{k[:-2]:24}'+'; '.join(e))
    print(ok,'of',n,'men without a fault')
