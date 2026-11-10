"""Fableris Kids (2026-11-10) — album illustré : une image par page (scène) d'une histoire enfant.

Plusieurs personnages décrits dans un même prompt se mélangent (Boo devenait un 2e chien) → méthode « illustrateur » :
  1. sprites : chaque personnage SEUL, sur fond vert pâle uni, dans quelques poses (album/<histoire>.json → sprites)
  2. detour  : fond vert retiré → PNG transparents
  3. decors  : chaque page sans les personnages principaux (→ decors)
  4. compose : personnages collés dans le décor (album/<histoire>_layout.json), puis img2img léger (.40) pour fondre
     le collage dans l'aquarelle — les personnages restent les mêmes d'une page à l'autre.
Style = Cabane : Juggernaut XL + LoRA StoryBook Redmond V2 à 0.8, rendu « livre ».

usage (COMFY_URL=… pour sprites/decors/compose) :
  python3 -I gen_album.py sprites <histoire> <dossier> [graines…] [--only a,b]   → sprites/<nom>_<g>.png
  python3 -I gen_album.py detour  <dossier>                                      → sprites/<nom>_<g>.cut.png
  python3 -I gen_album.py decors  <histoire> <dossier> [graines…] [--only a,b]   → decors/<scene>_<g>.png
  python3 -I gen_album.py compose <histoire> <dossier> [graines…] [--only a,b]   → pages/<scene>_<g>.png (+ _collage)
  python3 -I gen_album.py planche <dossier d'images> <sortie.jpg>
  python3 -I gen_album.py export  <dossier pages> <scene=graine,…> <assets/kids/album/<histoire>>
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

STYLE = ("hand painted watercolor and ink illustration from a classic children's picture book, flat painted look, visible "
         "brush texture and pencil outlines, not a photo, soft rounded shapes, whimsical, cozy and gentle, not scary")
NEG = ("text, letters, words, watermark, logo, signature, frame, border, panel, split screen, photo, photograph, "
       "photorealistic, 3d render, cgi, glossy, realistic lighting, horror, scary, creepy, blood, skull, teeth, "
       "monster, angry, deformed, extra limbs, extra legs, duplicate, blurry, lowres, worst quality, bad anatomy")
NEG_SPRITE = NEG + ", scenery, landscape, room, ground, floor, multiple characters, two, pair, cat"
NEG_DECOR = NEG + ", dog, puppy, ghost, cat, child in blue cape"
LORA = "KidsRedmAF, Kids Book, "


def load(story):
    d = json.load(open(os.path.join(HERE, 'album', story + '.json')))
    lp = os.path.join(HERE, 'album', story + '_layout.json')
    d['layout'] = json.load(open(lp)) if os.path.exists(lp) else {}
    return d


def comfy():
    os.environ.setdefault('KIDS_LORA', '0.8')
    import gen_fresque as F           # lit COMFY_URL et KIDS_LORA à l'import
    return F


def sampler(F, pos, neg, latent, seed, denoise):
    return {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": F.CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": pos}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": neg}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
              "latent_image": latent, "seed": seed, "steps": 34, "cfg": 6.0, "sampler_name": "dpmpp_2m",
              "scheduler": "karras", "denoise": denoise}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "album/a"}},
    }


def t2i(F, pos, neg, seed):
    wf = sampler(F, pos, neg, ["l", 0], seed, 1.0)
    wf["l"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}}
    return F.run(wf)


def i2i(F, img, pos, neg, seed, denoise):
    name = F.upload(img)
    wf = sampler(F, pos, neg, ["e", 0], seed, denoise)
    wf["i"] = {"class_type": "LoadImage", "inputs": {"image": name}}
    wf["e"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["i", 0], "vae": ["ck", 2]}}
    return F.run(wf)


def batch(items, out, seeds, only, make):
    os.makedirs(out, exist_ok=True)
    for name in items:
        if only and name not in only: continue
        for sd in seeds:
            p = f'{out}/{name}_{sd}.png'
            if os.path.exists(p): continue
            make(name, sd).save(p); print('ok', p, flush=True)


def page_prompt(d, scene):
    if scene in d.get('pages', {}): return d['pages'][scene].format(**d['characters'])
    # sinon : le décor + une courte description de chaque personnage collé (préfixe du nom de sprite)
    who = []
    for p in d['layout'][scene]['persos']:
        c = d['characters'].get(p[0].split('_')[0])
        if c and c not in who: who.append(c)
    key = d['layout'][scene].get('decor', scene)
    if key not in d['decors']: key = key.rsplit('_', 1)[0]
    return d['decors'][key] + (', with ' + ', '.join(who) if who else '')


def detour(img, tol=34):
    """Fond vert pâle uni → transparent : remplissage depuis les bords (tolérance), bord adouci, recadré."""
    from PIL import Image, ImageFilter, ImageChops
    import collections
    im = img.convert('RGB'); W, H = im.size; px = im.load()
    corners = [px[2, 2], px[W - 3, 2], px[2, H - 3], px[W - 3, H - 3]]
    bg = tuple(sorted(c[i] for c in corners)[1] for i in range(3))
    near = lambda c: sum(abs(c[i] - bg[i]) for i in range(3)) < tol * 3
    seen = bytearray(W * H); q = collections.deque()
    for x in range(W): q.extend(((x, 0), (x, H - 1)))
    for y in range(H): q.extend(((0, y), (W - 1, y)))
    mask = Image.new('L', (W, H), 255); mp = mask.load()
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= W or y >= H or seen[y * W + x]: continue
        seen[y * W + x] = 1
        if not near(px[x, y]): continue
        mp[x, y] = 0
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    # herbe/ombre verte sous le personnage et halos : aucun personnage n'a de vert franc → on retire tout pixel verdâtre
    green = bg[1] > bg[0] + 10           # fond vert (sinon fond rose : remplissage seul)
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            if green and g > r + 22 and g > b + 18: mp[x, y] = 0
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert('RGBA'); out.putalpha(mask)
    return out.crop(mask.getbbox())


def compose(d, scene, src):
    """Colle les personnages du layout : [sprite, centre x (0-1), pied y (0-1), hauteur (0-1), miroir?]."""
    from PIL import Image
    dec = d['layout'][scene].get('decor', scene)
    if not dec.rsplit('_', 1)[-1].isdigit(): dec = f"{dec}_{d['layout']['_picks'].get(dec, d['layout']['_picks'].get('_decors', 1201))}"
    bg = Image.open(f"{src}/decors/{dec}.png").convert('RGBA')
    for spr, cx, fy, h, *flip in d['layout'][scene]['persos']:
        if not spr.rsplit('_', 1)[-1].isdigit(): spr = f"{spr}_{d['layout']['_picks'][spr]}"
        s = Image.open(f'{src}/sprites/{spr}.cut.png')
        if flip and flip[0]: s = s.transpose(Image.FLIP_LEFT_RIGHT)
        th = int(h * 1024); s = s.resize((max(1, int(s.width * th / s.height)), th), Image.LANCZOS)
        bg.alpha_composite(s, (int(cx * 1024 - s.width / 2), int(fy * 1024 - s.height)))
    return bg.convert('RGB')


def planche(src, out):
    from PIL import Image, ImageDraw
    files = sorted(f for f in os.listdir(src) if f.endswith('.png') and '.cut' not in f and '_collage' not in f)
    names = []
    for f in files:
        n = f.rsplit('_', 1)[0]
        if n not in names: names.append(n)
    T = 300; cols = max(sum(1 for f in files if f.rsplit('_', 1)[0] == n) for n in names)
    sheet = Image.new('RGB', (cols * T + 170, len(names) * (T + 4)), 'white'); dr = ImageDraw.Draw(sheet)
    for r, n in enumerate(names):
        dr.text((6, r * (T + 4) + T // 2), n, fill='black')
        for c, f in enumerate(f for f in files if f.rsplit('_', 1)[0] == n):
            sheet.paste(Image.open(os.path.join(src, f)).convert('RGB').resize((T, T)), (170 + c * T, r * (T + 4)))
            dr.text((174 + c * T, r * (T + 4) + 4), f.rsplit('_', 1)[1][:-4], fill='red')
    sheet.save(out, quality=82); print(out)


def export(src, picks, dst):
    from PIL import Image
    os.makedirs(dst, exist_ok=True)
    for kv in picks.split(','):
        scene, sd = kv.split('=')
        Image.open(f'{src}/{scene}_{sd}.png').convert('RGB').resize((900, 900), Image.LANCZOS) \
            .save(f'{dst}/{scene}.webp', quality=80, method=6)
        print(scene, os.path.getsize(f'{dst}/{scene}.webp') // 1024, 'Ko')


a = sys.argv[1:]
only = None
if '--only' in a: i = a.index('--only'); only = a[i + 1].split(','); a = a[:i] + a[i + 2:]
cmd = a[0] if a else ''
if cmd in ('sprites', 'decors', 'compose'):
    d = load(a[1]); root = a[2]; seeds = [int(x) for x in a[3:]] or [1201, 1202, 1203]; F = comfy()
    if cmd == 'sprites':
        batch(d['sprites'], f'{root}/sprites', seeds, only,
              lambda n, sd: t2i(F, f"{LORA}{d['sprites'][n]}, {d.get('sprite_styles', {}).get(n, d['sprite_style'])}, {STYLE}", NEG_SPRITE + ', water, puddle, splash, waves', sd))
    elif cmd == 'decors':
        batch(d['decors'], f'{root}/decors', seeds, only,
              lambda n, sd: t2i(F, f"{LORA}{d['decors'][n]}, {d.get('decor_settings', {}).get(n, d['setting'])}, {STYLE}", NEG_DECOR, sd))
    else:
        os.makedirs(f'{root}/pages', exist_ok=True)
        def make(n, sd):
            col = compose(d, n, root); col.save(f'{root}/pages/{n}_collage.png')
            dn = float(d['layout'][n].get('denoise', os.environ.get('ALBUM_DENOISE', '0.40')))
            return i2i(F, col, f"{LORA}{page_prompt(d, n)}, {d['setting']}, {STYLE}", NEG, sd, dn)
        batch([n for n in d['layout'] if not n.startswith('_')], f'{root}/pages', seeds, only, make)
elif cmd == 'repeint':
    # décor trop réaliste → repeint en aquarelle (img2img fort, garde la composition) : repeint <histoire> <dossier> <décor> [débruitage]
    from PIL import Image
    d = load(a[1]); root = a[2]; name = a[3]; dn = float(a[4]) if len(a) > 4 else 0.62; F = comfy()
    scene = name.rsplit('_', 1)[0]; src = f'{root}/decors/{name}.png'
    os.rename(src, f'{root}/decors/{name}.photo.png')
    i2i(F, Image.open(f'{root}/decors/{name}.photo.png'), f"{LORA}{d['decors'][scene]}, {d['decor_settings_paint']}, {STYLE}",
        NEG_DECOR, int(os.environ.get("SEED", 7)), dn).save(src); print('repeint', src)
elif cmd == 'detour':
    from PIL import Image
    sp = f'{a[1]}/sprites'
    for f in sorted(os.listdir(sp)):
        if f.endswith('.png') and '.cut' not in f and not os.path.exists(f'{sp}/{f[:-4]}.cut.png'):
            detour(Image.open(f'{sp}/{f}')).save(f'{sp}/{f[:-4]}.cut.png'); print('cut', f)
elif cmd == 'planche': planche(a[1], a[2])
elif cmd == 'export': export(a[1], a[2], a[3])
else: print(__doc__)
