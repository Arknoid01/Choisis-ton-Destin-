"""Fableris Kids (2026-11-09) — Aikito, le petit chien philosophe qui guide l'enfant (remplace l'Archiviste).
usage : COMFY_URL=… python3 -I gen_kids.py aikito <dossier> [graines…]   → aikito_<design>_<g>.png (1024²)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['FRESQUE_THEME'] = 'kids'
import gen_fresque as F

STYLE = ("children's picture book character illustration, gouache and colored pencil, soft rounded shapes, warm cheerful "
         "colors, friendly big expressive eyes, simple plain light cream background, full body, sitting, facing the viewer, "
         "centered, cute but not babyish")
NEG = ("text, letters, watermark, signature, frame, border, photo, photorealistic, 3d render, cgi, glossy, scary, "
       "aggressive, teeth, human, person, multiple dogs, extra legs, deformed, blurry, lowres, busy background")
DESIGNS = {
    'noirblanc': "a small fluffy black and white puppy with big floppy black ears, a white muzzle and a white chest, "
                 "black patches on the back, wearing a little red scarf",
    'roux':    "a small fluffy ginger and cream puppy with big floppy ears and a white chest, wearing a little red scarf",
    'lunettes':"a small shiba inu style ginger dog with a white muzzle, wearing tiny round glasses and a blue scarf, wise and curious look",
    'tache':   "a small white dog with one brown patch over the eye and brown floppy ears, wearing a little green satchel full of books",
}


if F.KIDS_LORA:
    STYLE = "KidsRedmAF, Kids Book, " + STYLE


def txt2img(prompt, seed, size=(1024, 1024)):
    wf = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": F.CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": prompt}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": NEG}},
        "l": {"class_type": "EmptyLatentImage", "inputs": {"width": size[0], "height": size[1], "batch_size": 1}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
              "latent_image": ["l", 0], "seed": seed, "steps": 34, "cfg": 6.0, "sampler_name": "dpmpp_2m",
              "scheduler": "karras", "denoise": 1.0}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "kids/a"}},
    }
    return F.run(wf)


a = sys.argv[1:]
if a and a[0] == 'aikito':
    out = a[1]; os.makedirs(out, exist_ok=True)
    seeds = [int(x) for x in a[2:]] or [901, 902, 903]
    keep = os.environ.get('AIKITO_DESIGNS', '').split(',') if os.environ.get('AIKITO_DESIGNS') else list(DESIGNS)
    for name, d in ((k, v) for k, v in DESIGNS.items() if k in keep):
        for sd in seeds:
            p = f'{out}/aikito_{name}_{sd}.png'
            if os.path.exists(p): continue
            txt2img(f'{d}, {STYLE}', sd).save(p); print('ok', p, flush=True)
else:
    print(__doc__)
