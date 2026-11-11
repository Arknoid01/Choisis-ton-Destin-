import os, numpy as np, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from jean import A, hsv, hoodie
O='/mnt/jeux/fableris-art/kids/album/retouche/jean'; os.makedirs(O,exist_ok=True)
L=['aikito_v2/fin_douce','aikito_v2/idee_cle','aikito_v2/nuage','aikito_v2/sasseoir',
   'cirque_faux_sourires/observer_public','cirque_faux_sourires/petite_fille',
   'mots_quon_garde/aikito_mots','mots_quon_garde/aller_parler','mots_quon_garde/dessin_ensemble','mots_quon_garde/fausse_excuse',
   'mots_quon_garde/fin_demain','mots_quon_garde/fin_repare','mots_quon_garde/mot_papier','mots_quon_garde/silence_repare','mots_quon_garde/vraie_excuse',
   'ville_sous_eau/fin_rester','ville_sous_eau/fin_surface','ville_sous_eau/regarder_surface']
for p in L:
    im=Image.open(A+p+'.webp').convert('RGB'); h=hsv(im); b=hoodie(h)
    x0,y0,x1,y1=b; w=x1-x0; hh=y1-y0
    R=np.zeros(h.shape[:2]); R[int(y0+0.45*hh):min(900,int(y1+0.9*hh)), max(0,int(x0-0.6*w)):min(900,int(x1+0.6*w))]=1
    H,Sa,V=h[...,0],h[...,1],h[...,2]
    wgt=np.clip((H-130)/5,0,1)*np.clip((168-H)/5,0,1)*np.clip((Sa-50)/30,0,1)*R
    h2=h.copy(); h2[...,0]=H-18*wgt
    out=Image.fromarray(h2.round().clip(0,255).astype(np.uint8),'HSV').convert('RGB')
    out.save(f"{O}/{p.replace('/','__')}.png"); print(p, b, int((wgt>0.5).sum()))
T=300; n=len(L); sh=Image.new('RGB',(4*T,((n+1)//2)*T),'white')
for i,p in enumerate(L):
    r,c=i//2,(i%2)*2
    sh.paste(Image.open(A+p+'.webp').convert('RGB').resize((T-4,T-4)),(c*T,r*T))
    sh.paste(Image.open(f"{O}/{p.replace('/','__')}.png").resize((T-4,T-4)),((c+1)*T,r*T))
sh.save(os.path.dirname(__file__)+'/jean_cmp.jpg',quality=85)
