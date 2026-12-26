"""Balance check: where the centre of mass falls against the area the feet cover, seen from above.
balance.py [set ...]   prints one line per figure, the worst first. Reads poses.json only."""
import json, os, sys
import numpy as np
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# share of body mass and where along the segment (de Leva 1996, men); the sword is 1.5 kg on a man of 75 kg
def com(r):
    v=lambda k:np.asarray(r[k],float); P=[]; add=lambda m,p:P.append((m,p))
    add(.0694,v('head')); pel,neck=v('pel'),v('neck'); js=[np.asarray(x,float) for x in r['Jsp']]
    add(.1117,pel*.8+js[0]*.2); add(.1633,js[1]); add(.1596,js[2]*.45+neck*.55)
    for s in 'RL':
        a=lambda i,j,f:v(i+s)*(1-f)+v(j+s)*f
        add(.0271,a('sh','el',.577)); add(.0162,a('el','wr',.457)); add(.0061,v('ha'+s)); add(.1416,a('hi','kn',.41)); add(.0433,a('kn','an',.446)); add(.0137,a('an','to',.44))
    add(.02,v('cross')+(v('tip')-v('cross'))*.06); m=sum(x for x,_ in P); return sum(x*p for x,p in P)/m
def hull(P):
    P=sorted(map(tuple,P)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(Q):
        h=[]
        for p in Q:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(P)+half(P[::-1]))
def sole(r,s,i,air=0):
    """corners of the part of this sole that is on the floor"""
    a,f=np.asarray(r['an'+s],float)[:2],np.asarray(r['ft'+s],float)[:2]; n=np.array([-f[1],f[0]]); up=r['lf'][i]>.1; t=np.asarray(r['to'+s],float)[:2]
    b=t-f*.032; back=b-f*.02 if up else a-f*.055
    if r['lf'][i]<-.1: return [a-f*.055+n*.028,a-f*.055-n*.028,a-f*.01+n*.03,a-f*.01-n*.03]      # only the heel is down
    if air: return []
    return [back+n*.030,back-n*.030,b+n*.042,b-n*.042,t+n*.03+f*.02,t-n*.03+f*.02]
def margin(r,air={}):
    """metres the centre of mass lies inside (+) or outside (-) the feet; offset across the line through the feet; share of the way from rear (0) to front (1) foot"""
    c=com(r)[:2]; H=hull(sole(r,'R',0,air.get('R',0))+sole(r,'L',1,air.get('L',0))); E=np.roll(H,-1,0)-H; n=np.c_[-E[:,1],E[:,0]]/np.linalg.norm(E,axis=1)[:,None]; m=((c-H)*n).sum(1).min()
    mid=lambda s:(np.asarray(r['an'+s],float)[:2]+np.asarray(r['to'+s],float)[:2])/2; a,b=mid('R'),mid('L'); d=b-a; w=np.linalg.norm(d); u=d/w; return m,(c-a)@np.array([-u[1],u[0]]),(c-a)@u/w,w,c
if __name__=='__main__':
    sys.path.insert(0,HERE); import importlib, edits; rows=[]
    for k in sys.argv[1:] or ['','meyer2','meyer_action','meyer3','fiore','fiore_plays','variants']:
        G=importlib.import_module('set_'+k if k else 'guards').G; edits.overlay(G)
        for n,r in json.load(open(os.path.join(HERE,'sets',k,'poses.json') if k else HERE+'/poses.json')).items():
            if n not in G: continue
            g=G[n]; m,o,t,w,c=margin(r,g.get('air',{})); t=1-t if g.get('lead')=='R' else t; rows.append((m,n,k,o,t,w,np.asarray(r['anR'])[1]-c[1],np.asarray(r['anL'])[1]-c[1],(np.asarray(r['pel'])-np.r_[c,0])[1],(np.asarray(r['neck'])-np.r_[c,0])[1],abs(abs(r['anR'][1]-r['anL'][1])),g.get('air')))
    for x in sorted(rows): print(f"{x[1]:20s} inside {x[0]*100:6.1f} cm | across the foot line {x[3]*100:6.1f} | toward the front foot {x[4]:.2f} | feet apart {x[5]*100:4.0f}, in depth {x[10]*100:4.0f} | y from the mass: right foot {x[6]*100:5.0f} left {x[7]*100:5.0f} pelvis {x[8]*100:4.0f} neck {x[9]*100:4.0f}",x[11] or '')
