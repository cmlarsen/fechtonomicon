# pgrid.py out cols tile file[@x0,y0,x1,y1] ... : labelled measuring grid in the ORIGINAL pixels of each file
import sys; from PIL import Image, ImageDraw, ImageFont
out,cols,T,*fs=sys.argv[1:]; cols,T=int(cols),int(T); ims=[]
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',17)
for f in fs:
    p,_,b=f.partition('@'); im=Image.open(p).convert('RGB'); b=tuple(map(int,b.split(','))) if b else (0,0,*im.size)
    im=im.crop(b); k=min(T/im.width,T/im.height); im=im.resize((int(im.width*k),int(im.height*k)),3); d=ImageDraw.Draw(im,'RGBA')
    st=next(s for s in(20,50,100,200,500,1000) if s*k>=62)
    for a,ax in((0,0),(1,1)):
        lo,hi=b[ax],b[ax+2]
        for v in range(-(-lo//st)*st,hi,st):
            q=(v-lo)*k; d.line([(q,0),(q,im.height)] if ax==0 else [(0,q),(im.width,q)],fill=(0,60,255,95),width=1)
            for r in((0,im.height//2) if ax==0 else (0,im.width//2)):
                xy=(q+2,r) if ax==0 else (r,q+1); d.rectangle((*xy,xy[0]+9*len(str(v))+3,xy[1]+17),fill=(255,255,255,190)); d.text(xy,str(v),fill=(200,0,0),font=F)
    d.rectangle((40,im.height-22,40+10*len(p.split('/')[-1]),im.height),fill=(255,255,255,220)); d.text((42,im.height-21),p.split('/')[-1],fill=(0,0,0),font=F); ims.append(im)
hs=[max(i.height for i in ims[j:j+cols]) for j in range(0,len(ims),cols)]; W=Image.new('RGB',(cols*T,sum(hs)))
for i,im in enumerate(ims): W.paste(im,(i%cols*T,sum(hs[:i//cols])))
W.save(out)
