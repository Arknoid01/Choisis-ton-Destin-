"""Fresque de la Maison (accueil Fableris) — une seule image large, 5 zones portrait côte à côte :
   Galerie · Bibliothèque · Hall · Bureau · Salon.
On part du Hall (centre) puis on prolonge l'image de proche en proche (outpainting) : chaque nouvelle zone
voit le bord de la précédente → même sol, même lumière. Un pilier de pierre sépare deux zones.

usage (COMFY_URL=https://<pod>-8188.proxy.runpod.net) :
  python3 -I gen_fresque.py hall   <dossier> [graines…]                → hall_<g>.png
  python3 -I gen_fresque.py extend <bande.png> left|right <zone> <dossier> [graines…] → <zone>_<g>.png (bande complète)
  python3 -I gen_fresque.py hires  <bande.png> <sortie.png>             → passe haute définition par fenêtres
"""
import io, json, os, sys, time, uuid, urllib.request
from PIL import Image

URL = os.environ['COMFY_URL'].rstrip('/'); UA = {'User-Agent': 'Mozilla/5.0'}
CKPT = 'juggernaut_xl_v9.safetensors'
ZW, ZH = 768, 1344          # une zone (portrait ~ écran de téléphone)
CTX = 448                   # bande de contexte reprise de la zone voisine
HIRES = 1.5

STYLE = ("cinematic fantasy concept art, warm candlelight and golden glow, rich dark wood and carved stone, "
         "deep shadows, volumetric light, dust motes, highly detailed, painterly, magical atmosphere, sharp focus, "
         "front view, eye level, same polished marble floor and red carpet runner along the bottom")
NEG = ("text, letters, words, watermark, logo, signature, frame, border, ui, interface, blurry, lowres, "
       "worst quality, jpeg artifacts, deformed, duplicate, cropped, people, person, man, woman, character, "
       "figure, crowd, fisheye, split screen, panel")
PILLAR = "a massive carved stone pillar with a golden sconce standing at the {edge} edge of the image, "

ZONES = {
    'hall': "the central grand hall of a gothic mansion of stories, a tall arched stained glass window, "
            "a golden armillary sphere glowing on a pedestal in the middle, red banners with a golden feather "
            "emblem, a chandelier, ",
    'bibliotheque': "a magical library alcove of the same mansion, towering bookshelves full of old books, a wooden "
            "ladder, a reading desk with an open glowing book and candles, ",
    'galerie': "the gallery of worlds, a tall arched magic portal swirling with blue and violet light showing a "
            "fairytale castle and a starry nebula, smaller glowing portals, ",
    'bureau': "a scholar's study corner of the same mansion, a large carved wooden desk with an open journal, a "
            "quill and candles, an old hand-drawn fantasy map of imaginary islands on the wall, a globe, a leather armchair, ",
    'salon': "a cozy travellers' lounge of the same mansion, a crackling stone fireplace, leather armchairs, a "
            "cork notice board covered with pinned letters, lanterns, ",
}


# ── Fableris Kids (2026-11-09) : FRESQUE_THEME=kids → la Cabane aux Histoires (livre illustré pour enfants)
#    FRESQUE_STYLE_KIDS=gouache|aquarelle choisit le rendu
if os.environ.get('FRESQUE_THEME') == 'kids':
    KSTYLES = {
        'gouache': ("children's picture book illustration, gouache and colored pencil on textured paper, soft rounded shapes, "
                    "bright warm cheerful colors, sunny daylight, cozy and whimsical, simple clean shapes, "
                    "front view, eye level, same honey-colored wooden plank floor and round rug along the bottom"),
        'aquarelle': ("whimsical watercolor children's book illustration, loose ink outlines, soft watercolor washes, "
                      "pastel sky blue, sunflower yellow, coral and leaf green, morning sunlight, cozy and magical, "
                      "front view, eye level, same honey-colored wooden plank floor and round rug along the bottom"),
        'livre': ("hand painted watercolor and ink illustration from a classic children's storybook, flat painted look, visible "
                  "brush texture and pencil outlines, not a photo, warm wooden treehouse walls made of planks, "
                  "sunflower yellow, coral, sky blue and leaf green, soft morning sunlight, whimsical and cozy, "
                  "front view, eye level, same honey-colored wooden plank floor and round rug along the bottom"),
    }
    STYLE = KSTYLES[os.environ.get('FRESQUE_STYLE_KIDS', 'gouache')]
    if os.environ.get('FRESQUE_STYLE_KIDS') == 'livre':
        NEG += ", photograph, realistic lighting, glass walls, conservatory, sunroom, modern interior, real trees outside" 
    NEG += (", dark, gloomy, horror, scary, gothic, stone, candles, night, photo, photorealistic, 3d render, cgi, "
            "glossy, harsh shadows, animal, dog")
    PILLAR = "a thick rounded tree trunk with leaves and a small lantern standing at the {edge} edge of the image, "
    ZONES = {
        'hall': "inside a big cozy treehouse made for reading stories, a large round window open on a blue sky and green "
                "leaves, a hanging swing chair with cushions, colorful bunting flags, a rope ladder, potted plants, "
                "warm sunlight beams, ",
        'bibliotheque': "the book corner of the same treehouse, curved wooden shelves full of colorful children's books, "
                        "big floor cushions, a small reading lamp, paper stars hanging from the ceiling, ",
        'galerie': "the magic doors corner of the same treehouse, a huge hollow tree trunk with three tiny round fairy doors "
                   "of different heights, one blue, one yellow, one green, each slightly open with warm golden glowing light, "
                   "sparkles and fireflies coming out, little paper stars, painted storybook magic, ",
        'bureau': "a child's little wooden drawing desk with a small chair in the middle of the picture, the desk covered with "
                  "crayons, paper sheets and a jar of colored pencils, many colorful children's drawings pinned on the wooden "
                  "wall above the desk, a big treasure map of a cute island, a small globe on a shelf, craft corner of the same treehouse, ",
        'salon': "the news corner of the same treehouse, a big cork board covered with colorful notes and postcards, "
                 "a little red mailbox, a cozy sofa with a knitted blanket, a teapot on a small table, ",
    }


def req(path, data=None, ctype=None):
    h = dict(UA)
    if ctype: h['Content-Type'] = ctype
    return urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers=h), timeout=300).read()


def upload(img):
    buf = io.BytesIO(); img.save(buf, 'PNG')
    b = uuid.uuid4().hex; name = f'fresque_{b[:8]}.png'
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
            f'Content-Type: image/png\r\n\r\n').encode() + buf.getvalue() + \
           f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode()
    return json.loads(req('/upload/image', body, f'multipart/form-data; boundary={b}'))['name']


# LoRA « livre pour enfants » (StoryBook Redmond V2, SDXL, OpenRAIL-M) : KIDS_LORA=<force>
# Coupé en 2 fichiers (_p1/_p2, chacun la moitié des modules) car l'envoi ComfyUI est limité à 100 Mo :
# appliquer les deux à la même force = le LoRA entier.
KIDS_LORA = float(os.environ.get('KIDS_LORA', '0') or 0)
if KIDS_LORA:
    STYLE = "KidsRedmAF, Kids Book, " + STYLE


def with_lora(wf):
    if not KIDS_LORA or "ck" not in wf: return wf
    def fix(v):
        if isinstance(v, list) and len(v) == 2 and v[0] == "ck" and v[1] in (0, 1): return ["L2", v[1]]
        if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
        return v
    out = {k: (n if k == "ck" else fix(n)) for k, n in wf.items()}
    out["L1"] = {"class_type": "LoraLoader", "inputs": {"model": ["ck", 0], "clip": ["ck", 1],
                 "lora_name": "StorybookRedmondV2_p1.safetensors", "strength_model": KIDS_LORA, "strength_clip": KIDS_LORA}}
    out["L2"] = {"class_type": "LoraLoader", "inputs": {"model": ["L1", 0], "clip": ["L1", 1],
                 "lora_name": "StorybookRedmondV2_p2.safetensors", "strength_model": KIDS_LORA, "strength_clip": KIDS_LORA}}
    return out


def run(wf):
    wf = with_lora(wf)
    pid = json.loads(req('/prompt', json.dumps({"prompt": wf}).encode(), 'application/json'))['prompt_id']
    while True:
        time.sleep(3)
        try: hist = json.loads(req('/history/' + pid))
        except Exception as e: print('réseau', e, flush=True); continue
        if pid not in hist: continue
        st = hist[pid].get('status', {})
        if st.get('status_str') == 'error': raise SystemExit('ComfyUI: ' + json.dumps(st)[:800])
        for o in hist[pid]['outputs'].values():
            for im in o.get('images', []):
                return Image.open(io.BytesIO(req(f"/view?filename={im['filename']}&subfolder={im['subfolder']}&type=output"))).convert('RGB')


def base_nodes(pos):
    return {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": pos}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": NEG}},
    }


def ks(model, latent, seed, denoise, steps, pos=("p", 0), neg=("n", 0)):
    return {"class_type": "KSampler", "inputs": {"model": model, "positive": list(pos), "negative": list(neg),
            "latent_image": latent, "seed": seed, "steps": steps, "cfg": 6.0, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": denoise}}


def save(src):
    return {"class_type": "SaveImage", "inputs": {"images": src, "filename_prefix": "fresque/x"}}


def ramp(w, h, high_left):
    """Masque horizontal : 255 sur le premier quart côté « haut », puis descente linéaire jusqu'à 0."""
    row = []
    for x in range(w):
        t = x / (w - 1) if high_left else 1 - x / (w - 1)       # 0 côté haut → 1 côté bas
        row.append(255 if t < .25 else int(255 * max(0, 1 - (t - .25) / .75)))
    m = Image.new('L', (w, 1)); m.putdata(row)
    return m.resize((w, h))


def cmd_hall(out, seeds):
    os.makedirs(out, exist_ok=True)
    for s in seeds:
        wf = base_nodes(ZONES['hall'] + PILLAR.format(edge='left') + "and another at the right edge, " + STYLE)
        wf.update({"l": {"class_type": "EmptyLatentImage", "inputs": {"width": ZW, "height": ZH, "batch_size": 1}},
                   "k": ks(["ck", 0], ["l", 0], s, 1.0, 32),
                   "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
                   "s": save(["d", 0])})
        run(wf).save(f'{out}/hall_{s}.png'); print('ok hall', s, flush=True)


def cmd_extend(strip_path, side, zone, out, seeds):
    os.makedirs(out, exist_ok=True)
    strip = Image.open(strip_path).convert('RGB')
    W, H = strip.size
    ctx = strip.crop((0, 0, CTX, H)) if side == 'left' else strip.crop((W - CTX, 0, W, H))
    name = upload(ctx)
    edge = 'right' if side == 'left' else 'left'   # le pilier côté zone existante
    pos = ZONES[zone] + PILLAR.format(edge=edge) + STYLE
    for s in seeds:
        wf = base_nodes(pos)
        wf.update({
            "img": {"class_type": "LoadImage", "inputs": {"image": name}},
            "pad": {"class_type": "ImagePadForOutpaint", "inputs": {"image": ["img", 0],
                    "left": ZW if side == 'left' else 0, "right": ZW if side == 'right' else 0,
                    "top": 0, "bottom": 0, "feathering": 96}},
            "dd": {"class_type": "DifferentialDiffusion", "inputs": {"model": ["ck", 0]}},
            "ic": {"class_type": "InpaintModelConditioning", "inputs": {"positive": ["p", 0], "negative": ["n", 0],
                   "vae": ["ck", 2], "pixels": ["pad", 0], "mask": ["pad", 1], "noise_mask": True}},
            "k": ks(["dd", 0], ["ic", 2], s, 1.0, 34, pos=("ic", 0), neg=("ic", 1)),
            "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
            "s": save(["d", 0])})
        gen = run(wf)                              # (CTX + ZW) x H
        new = gen.crop((0, 0, ZW, H)) if side == 'left' else gen.crop((CTX, 0, CTX + ZW, H))
        # raccord : on garde aussi la bande de contexte régénérée, fondue sur 160 px vers l'original
        res = Image.new('RGB', (W + ZW, H))
        if side == 'left':
            res.paste(strip, (ZW, 0)); res.paste(new, (0, 0))
            seam = gen.crop((ZW, 0, ZW + CTX, H)); x0 = ZW
            m = ramp(CTX, H, high_left=True)       # régénéré côté nouvelle zone → original au loin
        else:
            res.paste(strip, (0, 0)); res.paste(new, (W, 0))
            seam = gen.crop((0, 0, CTX, H)); x0 = W - CTX
            m = ramp(CTX, H, high_left=False)
        res.paste(seam, (x0, 0), m)
        res.save(f'{out}/{zone}_{s}.png'); print('ok', zone, s, res.size, flush=True)


def cmd_hires(strip_path, out):
    """Agrandit ×HIRES puis repasse chaque zone en img2img léger (fenêtres qui se chevauchent, fondues)."""
    order = ['galerie', 'bibliotheque', 'hall', 'bureau', 'salon']
    strip = Image.open(strip_path).convert('RGB')
    n = round(strip.width / ZW); assert n == len(order), (strip.size, n)
    big = strip.resize((int(strip.width * HIRES) // 8 * 8, int(strip.height * HIRES) // 8 * 8), Image.LANCZOS)
    zw, ov = big.width // n, 192
    res = big.copy()
    for i, zone in enumerate(order):
        x0, x1 = max(0, i * zw - ov), min(big.width, (i + 1) * zw + ov)
        name = upload(big.crop((x0, 0, x1, big.height)))
        wf = base_nodes(ZONES[zone] + STYLE)
        wf.update({"img": {"class_type": "LoadImage", "inputs": {"image": name}},
                   "e": {"class_type": "VAEEncode", "inputs": {"pixels": ["img", 0], "vae": ["ck", 2]}},
                   "k": ks(["ck", 0], ["e", 0], 7700 + i, 0.30, 24),
                   "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
                   "s": save(["d", 0])})
        tile = run(wf)
        m = Image.new('L', tile.size, 255)
        px = m.load()
        for x in range(tile.width):
            a = 255
            if x0 > 0 and x < ov: a = int(255 * x / ov)
            if x1 < big.width and x >= tile.width - ov: a = min(a, int(255 * (tile.width - 1 - x) / ov))
            for y in range(tile.height): px[x, y] = a
        res.paste(tile, (x0, 0), m); print('hires', zone, flush=True)
    res.save(out); print('fini', res.size, flush=True)


a = sys.argv[1:]
if a[0] == 'hall': cmd_hall(a[1], [int(x) for x in a[2:]] or [8101, 8102, 8103, 8104])
elif a[0] == 'extend': cmd_extend(a[1], a[2], a[3], a[4], [int(x) for x in a[5:]] or [1, 2, 3, 4])
elif a[0] == 'hires': cmd_hires(a[1], a[2])
