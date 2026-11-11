import subprocess, os
from PIL import Image, ImageFilter
Q='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/scripts/maison_art/gen_qwen.py'
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album'
O='/mnt/jeux/fableris-art/kids/album/retouche/lot2'; os.makedirs(O,exist_ok=True)
DIR='/mnt/jeux/fableris-art/kids/album/cirque_faux_sourires/sprites/directeur_sourire_1202.cut.png'
KEEP=" Change nothing else in image 1: same background, same other characters, same composition, same colors, same soft watercolor children's picture book style."
FACE=("The ringmaster must have the same natural face as the man in image 2: normal warm skin color (no white face paint, no mime makeup), "
      "his black moustache and kind expression. Keep his top hat, clothes, pose, place and size exactly as in image 1. Do not zoom, keep the same framing."+KEEP)
# (clé, page, centre x, centre y ou None = image entière, consigne, ref)
J=[('fin_amis','aikito_v2/fin_amis',None,None,"Remove the man in the blue sweater sitting on the flowers on the right side, with his arms open; paint flowers and the white house wall there instead. Keep the man kneeling in the middle of the street, the red haired girl, the child and the puppy exactly as they are."+KEEP,None),
   ('grand_moment','cirque_faux_sourires/grand_moment',None,None,FACE,DIR),
   ('photo_directeur','cirque_faux_sourires/photo_directeur',None,None,FACE,DIR),
   ('scene_finale','cirque_faux_sourires/scene_finale',465,470,FACE,DIR),
   ('remonter','ville_sous_eau/remonter',616,714,"The puppy swims with normal dog hind legs and a short black dog tail: remove the yellow fish tail behind the puppy, it is not part of the dog. Keep the puppy's head, blue diving mask and red scarf, same place and size. Do not zoom, keep the same framing."+KEEP,None)]
S=360
for k,page,cx,cy,p,ref in J:
    im=Image.open(f'{A}/{page}.webp').convert('RGB')
    if cx is None: src=f'{O}/{k}_in.png'; im.save(src)
    else:
        x=min(max(cx-S//2,0),900-S); y=min(max(cy-S//2,0),900-S); b=(x,y,x+S,y+S); src=f'{O}/{k}_in.png'; im.crop(b).save(src)
    if not all(os.path.exists(f'{O}/{k}_{g}.png') for g in (1,2,3)):
        subprocess.run(['python3','-I',Q,'fix',src,p,f'{O}/{k}','1','2','3']+(['--ref',ref] if ref else []))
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
sh.save('lot2_cmp.jpg',quality=85); print('FINI')
