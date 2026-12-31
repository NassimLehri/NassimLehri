"""Image 39 : retire le cordon de badge de Claire (elle n'en a pas sur les images 40 et 41). À lancer une fois après l'installation."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
p='images/39_Claire_sur_le_banc.png'; im=Image.open(p).convert('RGB'); B=(600,330,750,450)
g=im.crop(B).resize((1200,960),3); a=np.asarray(g)
creme=lambda y: tuple(int(v) for v in np.median(a[y-12:y+12,545:600].reshape(-1,3),0))
haut,bas=creme(430),creme(620); f=Image.new('RGB',g.size); d=ImageDraw.Draw(f)
for y in range(960):
    q=min(1,max(0,(y-300)/400)); d.line((0,y,1200,y),fill=tuple(round(h+(b-h)*q) for h,b in zip(haut,bas)))
m=Image.new('L',g.size); k=ImageDraw.Draw(m)
k.polygon([(374,262),(424,262),(528,738),(448,752)],fill=255); k.polygon([(724,268),(777,262),(777,350),(722,704),(636,716)],fill=255)
# les coutures du col, prolongées
d.line([(376,240),(400,256),(440,272)],fill=(58,44,40),width=8); d.line([(778,240),(752,257),(712,274)],fill=(58,44,40),width=8)
d.line([(368,322),(400,346),(450,366)],fill=(150,138,120),width=6); d.line([(784,322),(752,346),(704,366)],fill=(150,138,120),width=6)
g=Image.composite(f,g,m.filter(ImageFilter.GaussianBlur(3))); a=np.asarray(g).astype(int).copy()
# haut du cordon, entre le cou et le revers : bleu -> vert sombre du manteau
z=Image.new('L',g.size); k=ImageDraw.Draw(z); k.rectangle((358,90,404,270),fill=1); k.rectangle((742,90,800,270),fill=1)
b=(np.asarray(z)>0)&(a[...,2]>a[...,1]-4)&(a[...,2]>a[...,0]+4); a[b]=np.stack([a[...,0]*.8,a[...,1]*1.0,a[...,2]*.68],-1)[b].astype(int)
r=Image.fromarray(a.clip(0,255).astype(np.uint8)).resize((150,120),Image.LANCZOS)
c=Image.new('L',(150,120)); ImageDraw.Draw(c).polygon([(44,11),(101,11),(100,87),(46,94)],fill=255); im.paste(r,B[:2],c); im.save(p)
