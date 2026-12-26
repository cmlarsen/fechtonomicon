from PIL import Image,ImageFont,ImageDraw
im=Image.new('RGB',(2064,2472),'#10232a')
d=ImageDraw.Draw(im)
def label(x,y,strg,size,color='white',weight='Bold'):
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial '+weight+'.ttf',size)
 d.text((x,y),strg,font=font,fill=color,anchor='lt')
label(52,45,'OSCAR',86,'#ff9945','Black')
label(510,71,'Open-hand movement studies',51)
label(1750,84,'01   —   09',34,'#a7cfcc')
for i,name in enumerate(['Neutral','Lower','Gather','Reach','Rise','Sweep','Float','Sink','Return']):
 x=48+664*(i%3);y=172+766*(i//3)
 im.paste(Image.open(str(i+1)+'.png').convert('RGB'),(x,y))
 label(x+24,y+24,'0'+str(i+1),32,'#ffad64')
 label(x+6,y+713,name,31)
im.save('Oscar-poses.jpg',quality=95)
im.thumbnail((680,850));im.save('check.png')
