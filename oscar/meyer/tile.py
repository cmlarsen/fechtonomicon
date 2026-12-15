import sys; from PIL import Image, ImageDraw
d,out,cols,w,h,*n=sys.argv[1:]; cols,w,h=int(cols),int(w),int(h); W=Image.new('RGB',(cols*w,-(-len(n)//cols)*h))
for i,f in enumerate(n):
    im=Image.open(f if '/' in f else f'{d}/{f}.png').convert('RGB'); im.thumbnail((w,h)); W.paste(im,(i%cols*w,i//cols*h)); ImageDraw.Draw(W).text((i%cols*w+8,i//cols*h+8),f.split('/')[-1],fill=(200,0,0))
W.save(out)
