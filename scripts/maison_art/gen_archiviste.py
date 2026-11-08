"""Archiviste redessiné à l'encre et lavis (2026-11-08), img2img depuis le portrait peint actuel.
usage : COMFY_URL=… python3 -I gen_archiviste.py <source.png> <dossier>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('FRESQUE_STYLE', 'encre')
import gen_huile as G
from PIL import Image

BASE = ("portrait of a kind wise old archivist, long white hair and white beard, warm gentle smile, brown hooded "
        "scholar robe, head and shoulders, three quarter view, dark library background, candlelight")
VARIANTS = {
    'encre': (BASE, [.55, .65]),
    'mystique': (BASE + ", deep hood partly shadowing the face, faint glowing golden runes floating in the air around him, "
                 "mysterious and benevolent, a small floating candle flame", [.65]),
}
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
img = Image.open(src).convert('RGB').resize((768, 768), Image.LANCZOS)
for name, (prompt, dns) in VARIANTS.items():
    for dn in dns:
        for sd in (701, 702, 703):
            p = f'{out}/{name}_{int(dn*100)}_{sd}.png'
            if os.path.exists(p): continue
            G.img2img(img, f'{prompt}, {G.STYLE}', sd, dn).save(p); print('ok', p, flush=True)
