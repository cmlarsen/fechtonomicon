from PIL import Image
img=Image.new('RGB',(900,990))
for j in range(9):img.paste(Image.open(str(j+1)+'.png').resize((300,330)),(j%3*300,j//3*330))
img.save('check.png')
