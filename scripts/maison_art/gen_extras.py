"""Images complémentaires de la Maison (2026-11-07), même style huile que la fresque.
usage (COMFY_URL=…) :
  python3 -I gen_extras.py carte <fresque.png> <dossier> [graines…]  → carte fantasy repeinte sur le parchemin du Bureau
  python3 -I gen_extras.py poser <fresque.png> <carte_g.png> <sortie.png>  → recolle la carte choisie dans la fresque
  python3 -I gen_extras.py livres <dossier> [graines…]            → pages blanches / livres sur table en bois
  python3 -I gen_extras.py ckpts                                   → liste des checkpoints du pod"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_huile as H

# Parchemin de la carte dans la fresque 6856x2400 (repéré à l'œil le 2026-11-07)
MAP = (4478, 878, 5030, 1232)
CROP = (4370, 670, 5138, 1438)          # 768x768 autour
CARTE = ("an antique hand-drawn fantasy map of imaginary kingdoms on aged parchment, invented coastline and islands, "
         "mountains drawn as small peaks, forests, rivers, a compass rose, sea serpent, sepia ink and faded green, "
         "old cartography, no real world continents, " + H.STYLE)
NEG_CARTE = H.NEG + ", world map, earth, america, europe, africa, australia, globe, modern map"


def masked_img2img(img, mask, prompt, neg, seed, denoise, steps=34):
    name, mname = H.upload(img), H.upload(mask.convert('RGB'))
    wf = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": H.CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": prompt}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": neg}},
        "img": {"class_type": "LoadImage", "inputs": {"image": name}},
        "mi": {"class_type": "LoadImage", "inputs": {"image": mname}},
        "m": {"class_type": "ImageToMask", "inputs": {"image": ["mi", 0], "channel": "red"}},
        "e": {"class_type": "VAEEncode", "inputs": {"pixels": ["img", 0], "vae": ["ck", 2]}},
        "l": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["e", 0], "mask": ["m", 0]}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
              "latent_image": ["l", 0], "seed": seed, "steps": steps, "cfg": 6.5, "sampler_name": "dpmpp_2m",
              "scheduler": "karras", "denoise": denoise}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "extras/x"}},
    }
    return H.run(wf)


def map_mask(size, feather=10, inset=6):
    m = Image.new('L', size, 0)
    x0, y0, x1, y1 = (MAP[0] - CROP[0] + inset, MAP[1] - CROP[1] + inset, MAP[2] - CROP[0] - inset, MAP[3] - CROP[1] - inset)
    ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))


def cmd_carte(fresque, out, seeds):
    os.makedirs(out, exist_ok=True)
    win = Image.open(fresque).convert('RGB').crop(CROP)
    # On efface les continents : parchemin uni (couleur moyenne + grain), sinon le modèle recopie la Terre
    hard = map_mask(win.size, 0, 0)
    blank = win.filter(ImageFilter.GaussianBlur(60))
    win_b = Image.composite(blank, win, hard)
    win_b.save(f'{out}/_efface.png')
    for sd in seeds:
        p = f'{out}/carte_{sd}.png'
        if os.path.exists(p): continue
        r = masked_img2img(win_b, map_mask(win.size), CARTE, NEG_CARTE, sd, .9)
        Image.composite(r, win, map_mask(win.size)).save(p)
        print('ok carte', sd, flush=True)


def cmd_poser(fresque, carte, out):
    f = Image.open(fresque).convert('RGB')
    f.paste(Image.open(carte).convert('RGB'), CROP[:2])
    f.save(out); print('posé →', out)


# Livres : txt2img SDXL (Juggernaut) en portrait écran puis passe huile DreamShaper pour coller au style
LIVRES = {
    'page': ("a single blank page of aged cream parchment paper filling the frame, top-down view, subtle fibers, "
             "soft foxing and stains at the edges, warm candlelight, nothing written", (832, 1472)),
    'ouvert': ("an old open leather-bound book with blank cream pages lying on a dark rustic wooden table, seen from above, "
               "a candle and an inkwell with a quill beside it, warm candlelight, nothing written on the pages", (832, 1472)),
    'ouvert_large': ("an old open leather-bound book with two blank cream pages lying on a rustic wooden table, seen from "
                     "above, candle, quill, scattered dried leaves, warm candlelight, nothing written", (1472, 832)),
    'ferme': ("a closed old leather-bound book with brass corners resting on a worn wooden table, a candle, warm "
              "candlelight, dark background, seen from slightly above", (832, 1472)),
}
NEG_LIVRE = H.NEG.replace('text, letters', 'text, letters, writing, words, handwriting, illustration on page')


def txt2img_xl(prompt, neg, size, seed, ckpt):
    wf = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": prompt}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": neg}},
        "l": {"class_type": "EmptyLatentImage", "inputs": {"width": size[0], "height": size[1], "batch_size": 1}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
              "latent_image": ["l", 0], "seed": seed, "steps": 34, "cfg": 5.5, "sampler_name": "dpmpp_2m",
              "scheduler": "karras", "denoise": 1.0}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "extras/l"}},
    }
    return H.run(wf)


def cmd_livres(out, seeds, ckpt='juggernaut_xl_v9.safetensors'):
    os.makedirs(out, exist_ok=True)
    for kind, (prompt, size) in LIVRES.items():
        for sd in seeds:
            p = f'{out}/{kind}_{sd}.png'
            if os.path.exists(p): continue
            base = txt2img_xl(f'{prompt}, {H.STYLE}', NEG_LIVRE, size, sd, ckpt)
            base.save(f'{out}/_xl_{kind}_{sd}.png')
            H.NEG, old = NEG_LIVRE, H.NEG
            try: H.img2img(base, f'{prompt}, {H.STYLE}', sd, .35, 28).save(p)
            finally: H.NEG = old
            print('ok', kind, sd, flush=True)


# 2e série (2026-11-07) : la palette ardoise/mousse de H.STYLE tachait les pages en bleu-vert,
# et les livres sortaient imprimés et trop petits → prompts dédiés, palette chaude, pas de passe huile sur la page.
CHAUD = "traditional oil painting, warm umber, ochre and cream palette, soft warm candlelight, painterly, restrained"
LIVRES2 = {
    'papier': ("a plain blank sheet of old cream paper, completely empty, flat lay seen from directly above, filling the "
               "entire frame edge to edge, subtle paper fibers, very faint warm foxing near the edges, evenly lit, "
               "soft warm beige", (832, 1472), False),
    'table': ("an empty dark rustic oak wooden table top seen from directly above, worn planks with visible grain, "
              "warm candlelight from one side, nothing on the table, " + CHAUD, (832, 1472), True),
    'livre': ("close-up from directly above of a large open old book with completely blank empty cream pages, the open "
              "book fills most of the frame, leather cover edges, lying on a dark wooden table, warm candlelight, "
              "the pages are empty with no text, " + CHAUD, (832, 1472), True),
}
NEG2 = ("text, letters, writing, words, handwriting, printed page, typography, illustration, drawing on page, blue, "
        "green, moss, plants, leaves, " + H.NEG)


def cmd_livres2(out, seeds, ckpt='juggernaut_xl_v9.safetensors'):
    os.makedirs(out, exist_ok=True)
    for kind, (prompt, size, huile) in LIVRES2.items():
        for sd in seeds:
            p = f'{out}/{kind}_{sd}.png'
            if os.path.exists(p): continue
            base = txt2img_xl(prompt, NEG2, size, sd, ckpt)
            if huile:
                H.NEG, old = NEG2, H.NEG
                try: base = H.img2img(base, prompt, sd, .3, 26)
                finally: H.NEG = old
            base.save(p); print('ok', kind, sd, flush=True)


a = sys.argv[1:]
if a[0] == 'livres2': cmd_livres2(a[1], [int(x) for x in a[2:]] or [31, 32, 33, 34])
elif a[0] == 'carte': cmd_carte(a[1], a[2], [int(x) for x in a[3:]] or [11, 12, 13, 14, 15, 16])
elif a[0] == 'poser': cmd_poser(a[1], a[2], a[3])
elif a[0] == 'livres': cmd_livres(a[1], [int(x) for x in a[2:]] or [21, 22, 23])
elif a[0] == 'ckpts': print(json.loads(H.req('/object_info/CheckpointLoaderSimple'))['CheckpointLoaderSimple']['input']['required']['ckpt_name'][0])
