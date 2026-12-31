"""Image 07 : la collègue rousse devient châtain foncé, pour ne pas la confondre avec la développeuse (image 08). Une fois, après l'installation."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
p='images/07_Jeune_Marco_arrive_au_bureau.png'; im=Image.open(p).convert('RGB'); a=np.asarray(im).astype(float)
z=Image.new('L',im.size); ImageDraw.Draw(z).polygon([(738,262),(822,262),(826,374),(796,374),(788,340),(768,310),(742,322),(736,300)],fill=1)
l=a@[.3,.59,.11]; m=(np.asarray(z)>0)&(a[...,0]-a[...,1]>28)&(l<135)
m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))[...,None]/255
b=(l*.88)[...,None]*np.array([1.12,.96,.84]); Image.fromarray((a*(1-m)+b*m).clip(0,255).astype(np.uint8)).save(p)
