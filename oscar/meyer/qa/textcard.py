"""Card that stands in for the picture when a pose is made from words alone. Run after changing the words: python qa/textcard.py"""
import os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS={'sets/meyer3/refs/Eisenport_text.png':('No picture: posed from the text alone','Meyer 1570, I.8r.4',
 'stehe mit deinem rechten Fuß vor, halt dein Schwerdt mit dem Hefft vor deinem Knie, mit stracken hangenden Armen, das dein orth ubersich aus dem Manne gegen seinem gesicht stehe ... wan du mit den füssen weit stehest, also das der Leib nider kompt',
 'Stand with your right foot forward. Hold your sword with the hilt before your knee, with straight, hanging arms, so that your point stands up and out at the man\'s face ... when you stand with your feet wide, so that the body comes down.')}
F=lambda s,i=0:ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia'+(' Italic' if i else '')+'.ttf',s)
def wrap(d,t,f,w):
    out=['']
    for x in t.split():
        if d.textlength((out[-1]+' '+x).strip(),font=f)>w: out.append(x)
        else: out[-1]=(out[-1]+' '+x).strip()
    return out
for p,(a,b,de,en) in CARDS.items():
    im=Image.new('RGB',(1000,1050),(233,223,203)); d=ImageDraw.Draw(im); y=90
    for t,f,c,lh,gap in((a,F(40),(120,40,25),52,12),(b,F(30),(95,85,70),40,50),(de,F(38,1),(40,34,28),54,50),(en,F(34),(40,34,28),48,0)):
        for l in wrap(d,t,f,820): d.text((90,y),l,font=f,fill=c); y+=lh
        y+=gap
    assert y<1030,y; os.makedirs(os.path.dirname(f'{H}/{p}'),exist_ok=True); im.save(f'{H}/{p}')
