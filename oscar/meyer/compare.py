"""Plate | same view | three-quarter | rear, one row per guard -> Meyer_guards_compare.jpg (2 files with --split DIR)"""
import sys; from PIL import Image, ImageDraw, ImageFont
from guards import G
F=lambda s,b=0:ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia%s.ttf'%(' Bold' if b else ''),s)
def sheet(names,out,h=560):
    rows=[]
    for n in names:
        g=G[n]; a=Image.open(f"refs/{g['img']}.jpg").convert('L').convert('RGB'); a.thumbnail((660,h)); k=min(660/a.width,h/a.height); a=a.resize((int(a.width*k),int(a.height*k)),3)
        W=Image.new('RGB',(680+700+2*h,h+70),(244,238,226)); W.paste(a,((680-a.width)//2,70+(h-a.height)//2))
        W.paste(Image.open(f'renders/{n}.png').convert('RGB').resize((700,h),3),(680,70))
        for i,s in enumerate(('a' if g['opp']<0 else 'b','back')): W.paste(Image.open(f'renders/{n}_{s}.png').convert('RGB').resize((h,h),3),(1380+i*h,70))
        d=ImageDraw.Draw(W); d.text((20,14),n,font=F(38,1),fill=(60,35,20)); d.text((250,25),g['text'],font=F(24),fill=(90,65,45)); rows.append(W)
    S=Image.new('RGB',(rows[0].width,sum(r.height for r in rows))); y=0
    for r in rows: S.paste(r,(0,y)); y+=r.height
    S.save(out,quality=90)
L=list(G)
if len(sys.argv)>1: sheet(L[:4],sys.argv[1]+'/judge1.jpg',420); sheet(L[4:],sys.argv[1]+'/judge2.jpg',420)
else: sheet(L,'Meyer_guards_compare.jpg')
