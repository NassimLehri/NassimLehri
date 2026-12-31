"""Image 25 : chiffres du calendrier remplacés par des points. Image 34 : la boîte fleurie devient une boîte en fer-blanc nue, comme sur l'image 22. Une fois, après l'installation."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def crop(p,B,k): im=Image.open(p).convert('RGB'); return im,im.crop(B).resize(((B[2]-B[0])*k,(B[3]-B[1])*k),3)
def pose(im,g,B,p): im.paste(g.resize((B[2]-B[0],B[3]-B[1]),Image.LANCZOS),B[:2]); im.save(p)
p='images/25_Vingt_ans_apres_le_jeune_chef.png'; B=(1050,190,1160,340); im,g=crop(p,B,6); d=ImageDraw.Draw(g)
fond=Image.new('RGB',g.size,(233,234,232)); m=Image.new('L',g.size); ImageDraw.Draw(m).polygon([(84,482),(505,470),(503,795),(82,805)],fill=255); g=Image.composite(fond,g,m.filter(ImageFilter.GaussianBlur(4))); d=ImageDraw.Draw(g)
for r in range(5):
    for c in range(7):
        x,y=117+c*60,560+r*52-c*2
        if (r,c) in ((0,0),(4,4),(4,5),(4,6)): continue
        d.ellipse((x-7,y-6,x+7,y+6),fill=(150,152,152))
pose(im,g,B,p)
p='images/34_Marco_chez_son_pere.png'; B=(870,430,1070,540); im,g=crop(p,B,8); doux=g.filter(ImageFilter.GaussianBlur(45))
m=Image.new('L',g.size); k=ImageDraw.Draw(m)
for poly in ([(216,342),(606,440),(606,570),(212,470)],[(655,440),(940,350),(880,440),(790,500),(655,560)],[(440,225),(560,180),(735,205),(765,270),(840,275),(640,318)]): k.polygon(poly,fill=255)
# teinte unie de chaque face, plutôt qu'un flou qui baverait
f=g.copy(); q=ImageDraw.Draw(f); a=np.asarray(g)
for poly in ([(200,330),(612,430),(612,580),(200,480)],[(648,430),(960,335),(880,450),(790,510),(648,575)],[(430,220),(560,170),(745,195),(770,275),(850,275),(640,325)]):
    z=Image.new('L',g.size); ImageDraw.Draw(z).polygon(poly,fill=1); q.polygon(poly,fill=tuple(int(v) for v in np.median(a[np.asarray(z)>0],0)))
g=Image.composite(f,g,m.filter(ImageFilter.GaussianBlur(5)))
z=Image.new('L',g.size); ImageDraw.Draw(z).polygon([(188,228),(300,200),(330,216),(400,212),(445,180),(570,152),(745,186),(738,225),(775,268),(900,262),(985,285),(930,400),(850,495),(720,545),(618,585),(582,600),(205,490),(190,300)],fill=255)
z=np.asarray(z.filter(ImageFilter.GaussianBlur(3)))[...,None]/255; a=np.asarray(g).astype(float); l=(a@[.3,.59,.11])[...,None]
g=Image.fromarray((a*(1-z)+(a*.12+l*.88*np.array([.96,.99,1.02]))*z).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(g,'RGBA')
for w in ([(250,385),(330,420)],[(470,470),(560,500)],[(700,480),(740,455)],[(520,215),(610,240)]): d.line(w,fill=(70,72,74,150),width=5)
pose(im,g,B,p)
