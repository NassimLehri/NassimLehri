"""Petites corrections des images HS02 (à lancer UNE fois après installation). Usage : images_hs02.py 08 11 15"""
import sys,glob
import numpy as np,cv2
def poly(sh,pts):
    m=np.zeros(sh[:2],np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return m
def mix(a,b,m,s=.8): m=cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]; return (a*(1-m)+b*m).clip(0,255).astype(np.uint8)
def im08(a):  # trace blanche sur la joue
    m=np.zeros(a.shape[:2],np.uint8); m[309:323,573:590]=255; return cv2.inpaint(a,m,4,cv2.INPAINT_TELEA)
def im15(a):  # fil parasite qui sort de la main de Jo
    m=np.zeros(a.shape[:2],np.uint8); cv2.polylines(m,[np.array([[651,114],[659,125],[669,132],[683,139]],np.int32)],False,255,7); return cv2.inpaint(a,m,3,cv2.INPAINT_TELEA)
def im11(a):  # Marco : sans lunettes, gilet gris, chemise bleu clair ; Sofia : haut blanc
    f=a.astype(np.float32); L=f.mean(2)
    g=(poly(a.shape,[(236,366),(252,378),(262,392),(238,402),(233,425),(246,450),(265,461),(267,488),(258,494),(228,496),(214,508),(208,508),(200,440),(203,400)])>0)&(L>38)&(L<100)
    a=mix(a,(L*1.15+62)[...,None]*np.array([.98,1.,1.]),g)
    c=(poly(a.shape,[(232,364),(241,364),(270,392),(284,425),(314,440),(314,470),(286,478),(262,468),(232,430),(232,404),(256,388)])>0)&(L>125)&(f[...,2]-f[...,0]<40)
    a=mix(a,f*np.array([1.09,1.,.88]),c)
    s=(poly(a.shape,[(141,336),(148,338),(160,340),(172,336),(181,372),(185,420),(186,466),(172,468),(153,466),(154,420),(152,382),(147,356)])>0)&(L>90)&(f[...,2]>f[...,0]+12)&(f[...,2]-f[...,0]<62)&(L<185)
    a=mix(a,(L*1.12+58)[...,None]*np.array([1.,1.,1.]),s)
    m=np.zeros(a.shape[:2],np.uint8); cv2.line(m,(259,346),(269,349),255,3); return cv2.inpaint(a,m,3,cv2.INPAINT_TELEA)
def im19(a):  # écran : ni logo ni texte lisible, flou de profondeur
    m=poly(a.shape,[(0,0),(737,0),(737,244),(690,238),(645,250),(600,286),(545,315),(0,333)])
    b=a.copy(); t=poly(a.shape,[(0,307),(180,306),(180,328),(0,333)]); b[t>0]=np.median(a[312:322,300:420].reshape(-1,3),0)
    t=poly(a.shape,[(0,304),(420,300),(420,318),(0,333)]); b[t>0]=(150,120,75)
    n=(m>0).astype(np.float32)[...,None]; k=lambda x:cv2.GaussianBlur(x,(0,0),5)
    d=k(b.astype(np.float32)*n)/np.maximum(k(n[...,0])[...,None],1e-3); return mix(a,d,m>0,1)
def im22(a):  # la figurante de gauche ressemblait à Sofia : veste bleu-gris, cheveux noirs
    f=a.astype(np.float32); L=f.mean(2); d=f[...,2]-f[...,0]
    z=lambda *q:poly(a.shape,[(80+x/3.386,215+y/3.386) for x,y in q])>0
    j=z((45,395),(165,330),(190,316),(222,420),(250,575),(238,600),(250,660),(255,690),(218,1000),(48,965),(90,745),(45,640))|z((280,335),(378,372),(412,440),(436,590),(452,650),(438,715),(400,725),(428,968),(385,985),(350,660),(345,590),(330,450))
    j&=~z((350,480),(368,478),(380,515),(428,466),(436,490),(404,590),(395,635),(362,625),(348,580))&~z((236,592),(270,508),(318,452),(326,475),(296,590),(247,645))&(L>60)&(d>26)
    a=mix(a,L[...,None]*np.array([.80,.80,.66]),j)
    k=(poly(a.shape,[(118,232),(150,224),(196,232),(196,300),(140,320),(120,310)])>0)&(L<95)
    return mix(a,(L*.62)[...,None]*np.array([1.08,1.,.98]),k)
for n in sys.argv[1:]:
    p=glob.glob(f'images/{n}_*.png')[0]; cv2.imwrite(p,globals()['im'+n](cv2.imread(p))); print(p)
