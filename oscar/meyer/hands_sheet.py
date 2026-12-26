"""Hands on the plate | same direction | each hand from the finger side and the thumb side -> Meyer_hands.jpg"""
import sys; from PIL import Image, ImageDraw, ImageFont
from guards import G
from body import *
f=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf',s); H=440; W=Image.new('RGB',(6*H,8*(H+34)),(244,238,226)); d=ImageDraw.Draw(W)
for i,(n,g) in enumerate(G.items()):
    y=i*(H+34); d.text((10,y+3),n,font=f(24),fill=(60,35,20))
    for j,t in enumerate(('plate','same view','right hand: fingers','right: thumb side','left hand: fingers','left: thumb side')): d.text((j*H+(130 if j==0 else 10),y+6),t,font=f(17),fill=(120,90,65))
    a=Image.open(f"refs/{g['img']}.jpg").convert('RGB'); k=g['k']; p=g['px']; Q=[p[q] for q in('wrR','wrL','cross') if q in p]; cx=sum(q[0] for q in Q)/len(Q)/k; cy=sum(q[1] for q in Q)/len(Q)/k; h=.31*g['s']/k
    W.paste(a.crop((int(cx-h),int(cy-h),int(cx+h),int(cy+h))).resize((H,H),3),(0,y+34))
    for j,s in enumerate(('hands','Rf','Rt','Lf','Lt')): W.paste(Image.open(f'renders/{n}_{s}.png').convert('RGB').resize((H,H),3),((j+1)*H,y+34))
W.save('Meyer_hands.jpg',quality=90)
