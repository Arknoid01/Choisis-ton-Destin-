# detext.py page x0 y0 x1 y1 sortie [seuil] : efface les lettres (pixels plus sombres que le fond de leur ligne)
import sys, numpy as np
from PIL import Image, ImageFilter
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album/'
page,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]; th=float(sys.argv[7]) if len(sys.argv)>7 else 18
a=np.asarray(Image.open(page if page.endswith('.png') else A+page+'.webp').convert('RGB')).astype(float)
reg=a[y0:y1,x0:x1]; lum=reg.mean(2); mask=np.zeros(lum.shape)
bgs=[]
for r in range(reg.shape[0]):
    row=lum[r]; bg=np.median(reg[r][row>np.percentile(row,55)],axis=0); bgs.append(bg); mask[r]=row<bg.mean()-th
# colonnes de cordes/mâts : sombres juste au-dessus ET au-dessous de la zone → on les garde
bgm=np.mean([b.mean() for b in bgs])
above=a[y0-4,x0:x1].mean(1); below=a[y1+3,x0:x1].mean(1)
keep=(above<bgm-th)&(below<bgm-th)
keep=np.convolve(keep.astype(float),np.ones(5),'same')>0
mask[:,keep]=0
m=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))/255.0
o=reg.copy()
for r in range(reg.shape[0]): o[r]=reg[r]*(1-m[r,:,None])+bgs[r]*m[r,:,None]
a[y0:y1,x0:x1]=o
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(out)
