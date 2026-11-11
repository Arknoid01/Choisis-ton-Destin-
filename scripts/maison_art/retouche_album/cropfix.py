import subprocess, os, sys
from PIL import Image, ImageFilter
from crops import C, box
Q='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/scripts/maison_art/gen_qwen.py'
REF='/mnt/jeux/fableris-art/kids/album/aikito_v2/sprites/aikito_assis_1202.cut.png'
O='/mnt/jeux/fableris-art/kids/album/retouche/crop'; os.makedirs(O,exist_ok=True)
for k,(src,cx,cy,pose) in C.items():
    im,b=box(src,cx,cy); cp=f'{O}/{k}_in.png'; im.crop(b).save(cp)
    p=("Repaint the dog in image 1 so it looks like the puppy from image 2: round head, white face with black patches around the eyes, "
       "soft floppy ears folded down (not pointed, not upright), white chest and white paws, black and white body, red scarf, "
       f"and it wears a blue diving mask over its eyes. Keep the dog exactly at the same place, the same size and in the same {pose} pose. "
       "Do not zoom, keep the same framing. Change nothing else in image 1: same background, same water, same colors, same soft watercolor style.")
    if not all(os.path.exists(f'{O}/{k}_{g}.png') for g in (1,2,3)):
        subprocess.run(['python3','-I',Q,'fix',cp,p,f'{O}/{k}','1','2','3','--ref',REF])
    # recollage avec bord adouci
    m=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); m.paste(255,(24,24,m.width-24,m.height-24)); m=m.filter(ImageFilter.GaussianBlur(12))
    for g in (1,2,3):
        e=Image.open(f'{O}/{k}_{g}.png').convert('RGB').resize(m.size,Image.LANCZOS)
        out=im.copy(); out.paste(e,b[:2],m); out.save(f'{O}/{k}_full_{g}.png')
print('FINI')
