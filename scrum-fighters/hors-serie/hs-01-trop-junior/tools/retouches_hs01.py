"""Retouches légères : 12 (la nuit à la fenêtre devient le jour, il est 13 h à l'horloge), 05 (faux mot sur un store)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
p='images/12_Vieux_monsieur_et_Rosa.png'; im=Image.open(p); K=6
if np.asarray(im)[20:50,5:35].mean()<120:
    # vitres (coordonnées ×4 relevées sur l'agrandissement), repeintes : ciel clair, immeuble d'en face, garde-corps
    P=[[(0,0),(222,0),(238,284),(0,242)],[(0,296),(240,328),(278,702),(0,674)],[(0,716),(276,742),(276,1110),(0,1108)],[(0,1150),(276,1160),(276,1622),(0,1632)]]
    W,Hh=74*K,412*K; q=K/4; sc=lambda pts:[(x*q,y*q) for x,y in pts]
    d=Image.new('RGB',(W,Hh)); D=ImageDraw.Draw(d)
    for y in range(Hh): t=y/Hh; D.line([(0,y),(W,y)],fill=(int(170+45*t),int(203+25*t),int(228+10*t)))
    D.ellipse(sc([(-60,470),(190,600)]),fill=(228,238,244)); D.ellipse(sc([(60,520),(330,640)]),fill=(224,235,242))
    D.polygon(sc([(0,830),(48,830),(48,800),(84,800),(84,872),(150,940),(156,975),(0,975)]),fill=(128,142,158))
    D.rectangle(sc([(0,975),(158,1640)]),fill=(219,210,192)); D.rectangle(sc([(158,990),(184,1640)]),fill=(196,190,178))
    for y in(1004,1160,1280,1420): D.rectangle(sc([(78,y),(110,y+72)]),fill=(134,152,168),outline=(110,112,116),width=K//2); D.rectangle(sc([(-10,y),(22,y+72)]),fill=(134,152,168),outline=(110,112,116),width=K//2)
    g=(62,66,74)
    for y,e in((1218,34),(1330,18)): D.rectangle(sc([(0,y),(230,y+e)]),fill=g)
    for x in(42,158): D.rectangle(sc([(x,1240),(x+18,1640)]),fill=g)
    for x0,x1 in((68,152),(-50,34)): D.arc(sc([(x0,1356),(x1,1530)]),180,360,fill=g,width=2*K); D.arc(sc([(x0,1440),(x1,1700)]),90,270,fill=g,width=2*K); D.ellipse(sc([(x0+34,1410),(x0+64,1452)]),outline=g,width=2*K)
    v=Image.new('L',(W,Hh)); [ImageDraw.Draw(v).polygon(sc(o),fill=255) for o in P]
    d=d.resize((74,412),Image.LANCZOS); v=v.resize((74,412),Image.LANCZOS)
    im.paste(d,(0,0),v); im.save(p)
p='images/05_Sofia_court_rue_en_pente.png'; im=Image.open(p); b=(735,353,758,362); x=im.crop((760,353,762,362)).resize((23,9)); im.paste(x,b[:2]); im.save(p)
# 18 : emblème de marque sur la calandre
p='images/18_Parking_cinq_infirmieres.png'; im=Image.open(p); m=Image.new('L',(1344*4,756*4)); q=lambda P:[((760+x/6)*4,(450+y/6)*4) for x,y in P]
ImageDraw.Draw(m).polygon(q([(604,262),(738,232),(792,448),(646,482)]),fill=255); im.paste((58,57,56),(0,0),m.resize(im.size,Image.LANCZOS)); im.save(p)
# 22 : recadrage (Sofia semblait debout dans un trou de la table) ; à lancer une seule fois après installation
import sys
if '22' in sys.argv: p='images/22_Victor_se_penche.png'; Image.open(p).crop((165,22,1191,599)).resize((1344,756),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5,60,2)).save(p)
# 33 : profondeur de champ (la foule avait des visages à moitié vides) ; une seule fois après installation
if '33' in sys.argv:
    p='images/33_Manteau_rouge_de_dos.png'; im=Image.open(p); m=Image.new('L',im.size); d=ImageDraw.Draw(m)
    d.polygon([(785,240),(1344,0),(1344,756),(1225,756),(1130,600),(785,560)],fill=255)
    d.polygon([(0,190),(60,190),(95,225),(215,225),(250,500),(225,756),(0,756)],fill=255)
    im=Image.composite(im.filter(ImageFilter.GaussianBlur(4.5)),im,m.filter(ImageFilter.GaussianBlur(14))); im.save(p)
# 35 : même profondeur de champ derrière Sofia ; une seule fois après installation
if '35' in sys.argv:
    p='images/35_Rosa_et_Sofia_face_a_face.png'; im=Image.open(p); m=Image.new('L',im.size); d=ImageDraw.Draw(m)
    d.polygon([(1040,250),(1344,120),(1344,756),(1190,756),(1150,600),(1040,590)],fill=255)
    im=Image.composite(im.filter(ImageFilter.GaussianBlur(4)),im,m.filter(ImageFilter.GaussianBlur(12))); im.save(p)
