import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album/'
def hsv(im): return np.asarray(im.convert('HSV')).astype(float)
def hoodie(h):
    H,S,V=h[...,0],h[...,1],h[...,2]
    m=(H>28)&(H<46)&(S>150)&(V>190)
    lab,n=nd.label(nd.binary_opening(m,iterations=2))
    if n==0: return None
    sizes=nd.sum(m,lab,range(1,n+1)); best=1+int(np.argmax(sizes))
    ys,xs=np.where(lab==best); return xs.min(),ys.min(),xs.max(),ys.max()
def legmask(h,b,band):
    x0,y0,x1,y1=b; w=x1-x0; hh=y1-y0
    R=np.zeros(h.shape[:2],bool)
    R[int(y0+0.45*hh):min(900,int(y1+0.9*hh)), max(0,int(x0-0.6*w)):min(900,int(x1+0.6*w))]=True
    H,S,V=h[...,0],h[...,1],h[...,2]
    lo,hi=band
    return R&(H>=lo)&(H<=hi)&(S>60)&(V>50)
if __name__=='__main__':
    for p in sys.argv[1:]:
        h=hsv(Image.open(A+p+'.webp')); b=hoodie(h)
        m=legmask(h,b,(105,170))
        print(p,b,m.sum(),'H med',np.median(h[...,0][m]) if m.sum() else '-', 'S',np.median(h[...,1][m]) if m.sum() else '-','V',np.median(h[...,2][m]) if m.sum() else '-')
