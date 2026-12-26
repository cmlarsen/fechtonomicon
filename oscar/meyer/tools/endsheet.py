"""End-on views (build.py ... end) of every figure with a plumb line through the centre of mass. endsheet.py OUT_PREFIX"""
import sys,glob,os
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=sorted(glob.glob(H+'/renders/*_end.png'))+sorted(glob.glob(H+'/sets/*/renders/*_end.png')); n=0
for k in range(0,len(F),28):
    o=Image.new('RGB',(7*290,4*310),'white'); d=ImageDraw.Draw(o)
    for i,f in enumerate(F[k:k+28]):
        m=Image.open(f).convert('RGB').resize((290,290)); ImageDraw.Draw(m).line((145,20,145,290),fill=(255,0,255)); o.paste(m,(i%7*290,i//7*310+20)); d.text((i%7*290+6,i//7*310+5),os.path.basename(f)[:-8],fill='black')
    n+=1; o.save(f'{sys.argv[1]}{n}.png'); print(f'{sys.argv[1]}{n}.png')
