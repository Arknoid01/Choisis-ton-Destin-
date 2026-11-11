from PIL import Image
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album'; O='/mnt/jeux/fableris-art/kids/album/retouche'
C={'chercher_maison':(f'{A}/ville_sous_eau/chercher_maison.webp',606,811,'swimming'),
   'devant_maison':(f'{A}/ville_sous_eau/devant_maison.webp',595,822,'sitting'),
   'jouer_marelle':(f'{A}/ville_sous_eau/jouer_marelle.webp',660,860,'sitting'),
   'remonter':(f'{A}/ville_sous_eau/remonter.webp',616,714,'swimming'),
   'boulangere':(f'{O}/ville_sous_eau__boulangere_1.png',670,692,'sitting on the fish'),
   'enfants_marelle':(f'{O}/ville_sous_eau__enfants_marelle_3.png',487,714,'sitting')}
S=360
def box(src,cx,cy):
    im=Image.open(src).convert('RGB').resize((900,900),Image.LANCZOS)
    x=min(max(cx-S//2,0),900-S); y=min(max(cy-S//2,0),900-S); return im,(x,y,x+S,y+S)
if __name__=='__main__':
    sh=Image.new('RGB',(6*300,300))
    for i,(k,(src,cx,cy,_)) in enumerate(C.items()):
        im,b=box(src,cx,cy); sh.paste(im.crop(b).resize((300,300)),(i*300,0))
    sh.save('crops.jpg')
