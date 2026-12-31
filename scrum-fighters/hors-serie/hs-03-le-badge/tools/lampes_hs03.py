"""Variantes de la lampe pour le montage (fx.swap) : 09e (tout éteint), 10v et 21v (verte allumée), 17r (rouge allumée). Usage : python3 tools/lampes_hs03.py"""
import glob,os
import numpy as np,cv2
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def disc(a,u,v,ru,rv=None,s=.12):  # masque doux d'une ampoule (coordonnées en fractions)
    h,w=a.shape[:2]; m=np.zeros((h,w),np.float32); cv2.ellipse(m,(int(u*w),int(v*h)),(int(ru*w),int((rv or ru*w/h)*h)),0,0,360,1,-1); return cv2.GaussianBlur(m,(0,0),max(1,s*ru*w))[...,None]
def halo(a,u,v,r):  # dégradé rond
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; return np.clip(1-np.hypot(x-u*w,y-v*h)/(r*w),0,1)[...,None]
def neutre(a,c,z,k):  # retire la lueur (canal c, en BGR) dans la zone z
    o=[i for i in range(3) if i!=c]; t=a[...,o].mean(2)*1.06; b=a.copy(); b[...,c]=np.minimum(a[...,c],t); q=np.clip(z*k,0,1); return a*(1-q)+b*q
def eteint(a,c,m):  # ampoule éteinte : teinte sombre, sans filament lumineux
    L=a.mean(2,keepdims=True)/255; f=np.full(3,.16); f[c]=.72; b=(40+150*np.minimum(L,.62))*f; return a*(1-m)+b*m
def allume(a,c,u,v,m,r):
    b=a.copy(); L=a.mean(2,keepdims=True); f=np.full(3,.45); f[c]=1.0; b=L*1.1*f+np.array([120. if i==c else 18. for i in range(3)]); a=a*(1-m)+b*m
    k=np.full(3,.35); k[c]=1.; k2=np.full(3,.9); k2[c]=1.
    return a+halo(a,u,v,r)**2*k*110+halo(a,u,v,r*.28)**1.3*k2*190*m
R,G=2,1
def go(src,dst,f):
    a=cv2.imread(glob.glob(f'images/{src}_*.png')[0]).astype(np.float32); cv2.imwrite(f'images/{dst}.png',f(a).clip(0,255).astype(np.uint8))
def f09(a):
    m=disc(a,.692,.355,.047); a=neutre(a,G,(halo(a,.692,.355,.13)>0)*(1-m),1); return eteint(a,G,m)
def vert(ur,vr,rr,ug,vg,rg,hr,box):
    def f(a):
        m=disc(a,ur,vr,rr); h,w=a.shape[:2]; z=np.zeros((h,w),np.float32); 
        for x0,y0,x1,y1 in box: z[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]=1
        z=cv2.GaussianBlur(z,(0,0),12)[...,None]
        a=eteint(neutre(a,R,z*(1-m),1),R,m); return allume(a,G,ug,vg,disc(a,ug,vg,rg),hr)
    return f
def f17(a):
    m=disc(a,.643,.45,.092); a=eteint(neutre(a,G,(halo(a,.643,.45,.3)>0)*(1-m),1),G,m); return allume(a,R,.371,.41,disc(a,.371,.41,.104),.32)
if __name__=='__main__':
    go('09','09e_Lampe_eteinte',f09); go('17','17r_Lampe_rouge',f17)
    go('10','10v_Lampe_verte',vert(.3945,.162,.0255,.459,.17,.0235,.12,[(.27,0,.52,.32)]))
    go('21','21v_Lampe_verte',vert(.6085,.285,.031,.695,.267,.032,.17,[(.3,0,1,.32),(.47,.2,1,.75)]))
