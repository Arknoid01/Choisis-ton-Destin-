from PIL import Image, ImageFilter
A='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie/assets/kids/album/mots_quon_garde/regard_tom.webp'
im=Image.open(A).convert('RGB')
x0,y0,x1,y1=568,680,698,855; k=1.4
p=im.crop((x0,y0,x1,y1)); W,H=int(p.width*k),int(p.height*k); p=p.resize((W,H),Image.LANCZOS)
cx=(x0+x1)//2; px=cx-W//2; py=y1+8-H
m=Image.new('L',(W,H),0); m.paste(255,(16,16,W-16,H-10)); m=m.filter(ImageFilter.GaussianBlur(9))
out=im.copy(); out.paste(p,(px,py),m)
out.save('/mnt/jeux/fableris-art/kids/album/retouche/lot3/regard_tom_local.png')
out.crop((380,500,900,900)).save(__file__.replace('tom.py','tom2.png'))
