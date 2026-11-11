import numpy as np
from PIL import Image, ImageFilter
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album/cirque_faux_sourires/bureau_directeur.webp'
im=Image.open(A).convert('RGB'); a=np.asarray(im).astype(float)
x0,x1,y0,y1=819,895,160,240
reg=a[y0:y1,x0:x1]; lum=reg.mean(2)
out=reg.copy(); mask=np.zeros(lum.shape,bool)
for r in range(reg.shape[0]):
    row=lum[r]; light=row>np.percentile(row,55)
    bg=np.median(reg[r][light],axis=0)
    dark=row<bg.mean()-18
    mask[r]=dark; out[r][dark]=bg
m=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
# recalcul avec masque dilaté
mm=np.asarray(m)/255.0
for r in range(reg.shape[0]):
    row=lum[r]; bg=np.median(reg[r][row>np.percentile(row,55)],axis=0); out[r]=reg[r]*(1-mm[r,:,None])+bg*mm[r,:,None]
sm=Image.fromarray(out.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
a2=a.copy(); a2[y0:y1,x0:x1]=np.asarray(sm)*mm[...,None]+out*(1-mm[...,None])
Image.fromarray(a2.clip(0,255).astype(np.uint8)).save('/mnt/jeux/fableris-art/kids/album/retouche/lot3/bureau_directeur_local.png')
Image.fromarray(a2.clip(0,255).astype(np.uint8)).crop((760,130,900,390)).resize((280,520)).save(__file__.replace('poster.py','post2.png'))
