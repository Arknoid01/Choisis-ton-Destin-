# Lot 3 (2026-11-11) : trapéziste en l'air, Tom plus grand, faux texte cirque, jean turquoise (Ville sous l'eau).
import subprocess, os
from PIL import Image, ImageFilter
Q='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/scripts/maison_art/gen_qwen.py'
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album'
O='/mnt/jeux/fableris-art/kids/album/retouche/lot3'; os.makedirs(O,exist_ok=True)
KEEP=" Change nothing else in image 1: same background, same other characters, same composition, same colors, same soft watercolor children's picture book style. Do not zoom, keep the same framing."
JEAN=("Change only the color of the child's blue jeans to teal turquoise jeans (a green-blue teal color, like #2a9d9a), keeping the same folds and shading. "
      "Keep the yellow hoodie, red shoes, the puppy and the water exactly as they are."+KEEP)
# (clé, page, centre x, centre y ou None = image entière, consigne)
J=[('trapeziste','cirque_faux_sourires/trapeziste',None,None,
    "The young woman acrobat in the blue sparkly leotard must sit on a trapeze swing bar hanging from two ropes high up in the air under the tent, "
    "her legs dangling in the empty air, holding the ropes, smiling shyly down. She is not sitting on the wooden platform any more: the platform edge under her is empty."+KEEP),
   ('regard_tom','mots_quon_garde/regard_tom',640,740,
    "Make the blond boy with round glasses and striped t-shirt bigger, about the same size as the child in the yellow hoodie, sitting alone on the grass with his school bag next to him, "
    "his head slightly lowered, looking sad and disappointed toward the child."+KEEP),
   ('affiche_cirque','cirque_faux_sourires/affiche_cirque',None,None,
    "Remove all the lettering and fake text painted on the banners, flags and signs: the banners become plain colored banners decorated with simple stars and stripes. "
    "There must be no letters or words anywhere in the picture."+KEEP),
   ('bureau_directeur','cirque_faux_sourires/bureau_directeur',780,230,
    "Remove the lettering and fake text on the poster pinned on the wall: keep the painted faces on the poster, and paint plain colors and simple stars where the text was. No letters or words."+KEEP),
   ('ville_fin_rester','ville_sous_eau/fin_rester',None,None,JEAN),
   ('ville_fin_surface','ville_sous_eau/fin_surface',None,None,JEAN),
   ('ville_regarder_surface','ville_sous_eau/regarder_surface',None,None,JEAN)]
# jean : recadrage 360 autour de l'enfant (le modèle zoome sinon)
CROPS={'ville_fin_rester':(342,780),'ville_fin_surface':(324,820),'ville_regarder_surface':(306,820)}
S=360
for k,page,cx,cy,p in J:
    if k in CROPS: cx,cy=CROPS[k]
    im=Image.open(f'{A}/{page}.webp').convert('RGB')
    src=f'{O}/{k}_in.png'
    if cx is None: im.save(src)
    else:
        x=min(max(cx-S//2,0),900-S); y=min(max(cy-S//2,0),900-S); b=(x,y,x+S,y+S); im.crop(b).save(src)
    if not all(os.path.exists(f'{O}/{k}_{g}.png') for g in (1,2,3)):
        subprocess.run(['python3','-I',Q,'fix',src,p,f'{O}/{k}','1','2','3'])
    for g in (1,2,3):
        e=Image.open(f'{O}/{k}_{g}.png').convert('RGB')
        if cx is None: out=e.resize((900,900),Image.LANCZOS)
        else:
            m=Image.new('L',(S,S),0); m.paste(255,(24,24,S-24,S-24)); m=m.filter(ImageFilter.GaussianBlur(12))
            out=im.copy(); out.paste(e.resize((S,S),Image.LANCZOS),b[:2],m)
        out.save(f'{O}/{k}_full_{g}.png')
T=420; sh=Image.new('RGB',(4*T,len(J)*T),'white')
for r,(k,page,*_) in enumerate(J):
    for c,f in enumerate([f'{A}/{page}.webp']+[f'{O}/{k}_full_{g}.png' for g in (1,2,3)]):
        sh.paste(Image.open(f).convert('RGB').resize((T-4,T-4)),(c*T,r*T))
sh.save(f'{O}/lot3_cmp.jpg',quality=85); print('FINI')
