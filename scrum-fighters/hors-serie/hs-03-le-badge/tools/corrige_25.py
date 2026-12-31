"""Image 25 : chiffres du calendrier remplacés par des points. Une fois, après l'installation."""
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
