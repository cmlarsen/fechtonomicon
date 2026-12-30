"""prints.py HERE : the sole of a right shoe as tex/print.png (full) and tex/print_line.png (outline), and a round picture of every step, tex/s-NAME.png: dark feet are where he begins, white feet where he ends."""
import json,math,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
here=Path(sys.argv[1]); clips={}
for f in sorted((here/'bake'/'clips').glob('*.json')):
    if f.stem.startswith(('acts','messer')) or f.stem in('Pflug','Pflug_other'): clips.update({c['file']:c for c in json.load(open(f))['clips']})
steps=json.load(open(here/'bake'/'clips'/'plan.json'))['steps']
OUTER=[(-.105,0),(-.098,.026),(-.07,.034),(-.03,.029),(.02,.030),(.07,.038),(.115,.040),(.150,.028),(.168,.004)]; INNER=[(.165,-.020),(.140,-.038),(.100,-.044),(.055,-.036),(.01,-.022),(-.03,-.024),(-.07,-.032),(-.098,-.024)]
def shape(n=12):
    P=[(x-.028,-y) for x,y in OUTER+INNER]; k=len(P); out=[]
    for i in range(k):
        a,b,c,d=(P[(i+j)%k] for j in(-1,0,1,2))
        for u in(j/n for j in range(n)): out.append(tuple(.5*(2*b[q]+(c[q]-a[q])*u+(2*a[q]-5*b[q]+4*c[q]-d[q])*u*u+(3*b[q]-a[q]-3*c[q]+d[q])*u**3) for q in(0,1)))
    return out
SOLE=shape(); BIG=1024; PLATE=(112,115,115,255); BEGIN=(38,56,64,255); END=(255,255,255,255); WAY=(255,196,84,255)
def sole(line):
    im=Image.new('L',(BIG,BIG),0); d=ImageDraw.Draw(im); p=[(BIG*(.5+x/.3),BIG*(.5+y/.3)) for x,y in SOLE]
    if line: d.line(p+p[:2],fill=255,width=46,joint='curve')
    else: d.polygon(p,fill=255); [d.line([(BIG*(.5+x/.3),BIG*.3),(BIG*(.5+x/.3),BIG*.7)],fill=0,width=20) for x in(-.062,)]
    im=im.resize((256,256),Image.LANCZOS); o=Image.new('RGBA',(256,256),(255,255,255,0)); o.putalpha(im); return o
sole(False).save(here/'tex'/'print.png'); sole(True).save(here/'tex'/'print_line.png')
def coin(name,ids):
    c=clips[ids[0]] if name!='slope' else clips[ids[0]]; feet={'R':[],'L':[]}; [feet[s[0]].append(s) for s in c['stands']]
    P=[]
    for f,x in feet.items():
        for i,s in enumerate(x): P.append((f,s[3],s[4],s[5] if i else s[5],i==len(x)-1,len(x)>1,i))
    if name=='broken': P=[p for p in P if p[0]=='L' or p[6]==0]+[('R',.42,-.25,-.9,True,True,9)]
    xs=[p[1] for p in P]; ys=[p[2] for p in P]; S=192*4; m=((min(xs)+max(xs))/2,(min(ys)+max(ys))/2); far=max(max(xs)-min(xs)+.42,max(ys)-min(ys)+.42,1.25); k=S*.80/far; size=max(1.25,.62*far); at=lambda x,y:(S/2-(y-m[1])*k,S/2-(x-m[0])*k)
    im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((0,0,S-1,S-1),fill=PLATE)
    def foot(f,x,y,a,color,line=False):
        g=1 if f=='R' else -1; q=[(x+u*math.cos(a)-g*v*math.sin(a),y+u*math.sin(a)+g*v*math.cos(a)) for u,v in((u*size,v*size) for u,v in SOLE)]; q=[at(*z) for z in q]; d.line(q+q[:2],fill=color,width=9,joint='curve') if line else d.polygon(q,fill=color)
    for f,x,y,a,last,moved,i in P:
        if moved and not last: foot(f,x,y,a,BEGIN if name!='broken' else END)
    for f in 'RL':
        x=[p for p in P if p[0]==f]
        for a,b in zip(x,x[1:]):
            (x0,y0),(x1,y1)=at(a[1],a[2]),at(b[1],b[2]); l=math.hypot(x1-x0,y1-y0)
            if l<60: continue
            ux,uy=(x1-x0)/l,(y1-y0)/l; s0,s1=min(.2*l,70),l-min(.32*l,95); d.line((x0+ux*s0,y0+uy*s0,x0+ux*s1,y0+uy*s1),fill=WAY,width=20); tip=(x0+ux*(s1+34),y0+uy*(s1+34)); bx,by=x0+ux*(s1-14),y0+uy*(s1-14); d.polygon([tip,(bx-uy*34,by+ux*34),(bx+uy*34,by-ux*34)],fill=WAY)
    for f,x,y,a,last,moved,i in P:
        if last or not moved: foot(f,x,y,a,END,line=name=='broken' and i==9)
    im=im.resize((192,192),Image.LANCZOS); im.save(here/'tex'/f's-{name}.png')
for n,i in steps.items(): coin(n,i)
