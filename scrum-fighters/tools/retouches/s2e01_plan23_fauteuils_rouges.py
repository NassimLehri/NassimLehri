import numpy as np, sys
from PIL import Image, ImageFilter
src='saison-2/episode-01/images/23_Sofia_se_tourne_vers_Ren.png'
rgb=np.asarray(Image.open(src).convert('RGB')).astype(float)
hsv=np.asarray(Image.open(src).convert('HSV')).astype(float)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
zone=np.zeros(V.shape,bool)
ren0=np.zeros(V.shape,bool); ren0[375:756,640:1145]=True
for x0,y0,x1,y1 in [(196,365,258,705),(100,365,258,402),(280,370,672,560),(700,375,1150,756),(958,214,1185,430),
                    (1175,385,1252,756),(140,205,300,372),(1150,205,1240,420)]:
    zone[y0:y1,x0:x1]=True
c=zone&(((H>=160)&(H<=240)&(S<72))|((H>=148)&(H<160)&(S<58)&~ren0))&(V<np.where(ren0,95,128))
ren=np.zeros(V.shape,bool); ren[375:756,640:1145]=True
c&=~(ren&((S>=48)|(H<168)))
m=Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
m=np.asarray(m)>0
vmax=np.asarray(Image.fromarray(V.astype(np.uint8)).filter(ImageFilter.MaxFilter(7))).astype(float)
m&=zone&(V<np.where(ren0,100,132))&(S<75)&(vmax<np.where(ren0,112,165))&~(ren&(S>=50))&~((H>=0)&(H<40)&(S>40))   # pas sur la peau / les cheveux bruns
a=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
lum=(rgb@[0.299,0.587,0.114])[...,None]
red=np.concatenate([lum*1.85+10, lum*0.5+2, lum*0.5+4],axis=2)
out=np.clip(rgb*(1-a)+red*a,0,255).astype(np.uint8)
Image.fromarray(out).save(sys.argv[1])
