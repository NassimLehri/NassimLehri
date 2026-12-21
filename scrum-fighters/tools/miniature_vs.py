import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys
I=sys.argv[1]; OUT=sys.argv[2]; S=sys.argv[3] if len(sys.argv)>3 else 'fonts/'
W,H=1280,720
def key(p,crop,olive=False):
    im=Image.open(p).convert('RGB').crop(crop); a=np.asarray(im).astype(float)
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=np.clip((g-np.maximum(r,b)-25)/50,0,1)       # 1 = green
    if olive: m=np.maximum(m,np.clip((g-(r+b)/2-35)/40,0,1))
    alpha=(1-m)*255
    g2=np.minimum(g,np.maximum(r,b))              # despill
    a[...,1]=np.where(m<1,g2,g)
    rgba=np.dstack([a,alpha]).astype(np.uint8)
    out=Image.fromarray(rgba,'RGBA'); out.putalpha(out.getchannel('A').filter(ImageFilter.GaussianBlur(1)))
    return out
# fond : tour sous l'orage, assombrie, teintée bleu à gauche / rouge à droite
bg=Image.open(I+'/01_Gratte_ciel_orage.png').convert('RGB').resize((W,H))
bg=ImageEnhance.Brightness(bg).enhance(.45).filter(ImageFilter.GaussianBlur(3))
b=np.asarray(bg).astype(float); x=np.linspace(0,1,W)[None,:,None]
blue=np.array([30,90,255.]); red=np.array([255,40,40.])
tint=blue*(1-x)+red*x
b=b*.55+tint*.35*np.ones((H,1,1))
# éclair diagonal au centre
bg=Image.fromarray(np.clip(b,0,255).astype(np.uint8))
d=ImageDraw.Draw(bg)
pts=[(700,0),(610,250),(680,260),(560,470),(640,480),(520,720)]
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).line(pts,fill=255,width=26)
glow=glow.filter(ImageFilter.GaussianBlur(14))
bg=Image.composite(Image.new('RGB',(W,H),(255,240,180)),bg,glow)
ImageDraw.Draw(bg).line(pts,fill=(255,255,235),width=7)
# personnages
ren=key(I+'/13a_Ren_combat_fond_vert.png',(60,0,1100,756))
ger=key(I+'/13b_Gerard_aura_rouge_fond_vert.png',(330,0,960,756),olive=True)
ren=ren.resize((int(ren.width*.95),int(ren.height*.95)))
ger=ger.resize((int(ger.width*.95),int(ger.height*.95)))
bg=bg.convert('RGBA')
bg.alpha_composite(ren,(-200,H-ren.height+40))
bg.alpha_composite(ger,(W-ger.width+90,H-ger.height+40))
# texte
F=lambda s: ImageFont.truetype(S+'bangers.ttf',s)
def txt(xy,t,size,fill,anchor='mm',stroke=10):
    l=Image.new('RGBA',(W,H)); dd=ImageDraw.Draw(l)
    dd.text((xy[0]+6,xy[1]+8),t,font=F(size),fill=(0,0,0,200),anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0,200))
    bg.alpha_composite(l.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(bg).text(xy,t,font=F(size),fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0))
txt((330,110),'SCRUM',150,(95,180,255))
txt((640,330),'VS',190,(255,214,0),stroke=12)
txt((960,110),'SAFe',150,(255,90,80))
txt((640,640),'3 MOIS POUR TOUT CHANGER',72,(255,255,255),stroke=8)
# badge épisode
ImageDraw.Draw(bg).rounded_rectangle((24,22,190,82),12,fill=(255,214,0),outline=(0,0,0),width=4)
ImageDraw.Draw(bg).text((107,53),'ÉPISODE 1',font=F(38),fill=(0,0,0),anchor='mm')
bg.convert('RGB').save(OUT,quality=92)
