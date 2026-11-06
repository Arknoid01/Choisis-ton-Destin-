"""Essais de direction artistique : le rendu 3D du Hall (hall_3d.py) repeint par img2img dans plusieurs styles.
La 3D impose la composition (pas de « scène moyenne » inventée par l'IA) ; le style vient du modèle et du prompt.
Pas de mots-clés « cinematic / highly detailed / volumetric » : ce sont eux qui donnent le look IA générique.
usage: COMFY_URL=… python3 -I gen_style.py <rendu.png> <dossier> [style…]"""
import io, json, os, sys, time, uuid, urllib.request
from PIL import Image

URL = os.environ['COMFY_URL'].rstrip('/'); UA = {'User-Agent': 'Mozilla/5.0'}
SRC, OUT = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[3:])
os.makedirs(OUT, exist_ok=True)

SCENE = ("the interior of an old stone hall of stories in a medieval northern kingdom, a tall arched window "
         "with leaded glass and a round rose window, carved wooden bookcases full of old books, candles, "
         "a bronze armillary sphere on a stone pedestal in the middle, a red carpet, seen through a great stone archway")
NEG_BASE = ("photo, photorealistic, 3d render, cgi, octane, unreal engine, glossy, plastic, hdr, oversaturated, "
            "text, letters, watermark, signature, frame, people, person, blurry, lowres, deformed")
# nom: (modèle, prompt de style, débruitage, cfg)
STYLES = {
    'huile_dreamshaper': ('DreamShaper.safetensors',
        "classic epic fantasy book cover painting, traditional oil on canvas, visible brushstrokes, muted earthy palette "
        "of slate blue, moss green, umber and ochre, soft natural light, restrained, timeless, painterly", .62, 6.0),
    'huile_sdxl': ('SDXL.safetensors',
        "classic epic fantasy book cover painting, traditional oil on canvas, visible brushstrokes, muted earthy palette "
        "of slate blue, moss green, umber and ochre, soft natural light, restrained, timeless, painterly", .62, 6.5),
    'aquarelle': ('DreamShaper.safetensors',
        "storybook illustration, ink line drawing with loose watercolor washes on textured paper, limited palette, "
        "soft edges, white paper showing through, hand drawn, nordic medieval ornaments", .68, 6.5),
    'gouache': ('DreamShaper.safetensors',
        "gouache painting for an illustrated fantasy novel, flat simplified shapes, matte opaque colors, limited cool "
        "palette with warm candle accents, celtic knotwork details carved in wood, hand painted", .66, 6.0),
}
SEEDS = [301, 302]
# Variante « fidèle à la 3D » : débruitage plus faible (composition gardée), suffixe _f
DN = float(os.environ.get('DN', '0'))


def req(path, data=None, ctype=None):
    h = dict(UA)
    if ctype: h['Content-Type'] = ctype
    return urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers=h), timeout=300).read()


def upload(img):
    buf = io.BytesIO(); img.save(buf, 'PNG'); b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="style_{b[:8]}.png"\r\nContent-Type: image/png\r\n\r\n').encode() \
        + buf.getvalue() + f'\r\n--{b}--\r\n'.encode()
    return json.loads(req('/upload/image', body, f'multipart/form-data; boundary={b}'))['name']


def run(wf):
    pid = json.loads(req('/prompt', json.dumps({"prompt": wf}).encode(), 'application/json'))['prompt_id']
    while True:
        time.sleep(3)
        try: h = json.loads(req('/history/' + pid))
        except Exception as e: print('réseau', e, flush=True); continue
        if pid not in h: continue
        if h[pid].get('status', {}).get('status_str') == 'error': raise SystemExit(json.dumps(h[pid]['status'])[:800])
        for o in h[pid]['outputs'].values():
            for im in o.get('images', []):
                return Image.open(io.BytesIO(req(f"/view?filename={im['filename']}&subfolder={im['subfolder']}&type=output"))).convert('RGB')


src = Image.open(SRC).convert('RGB').resize((768, 1344), Image.LANCZOS)
name = upload(src)
for st, (ck, style, dn, cfg) in STYLES.items():
    if ONLY and st not in ONLY: continue
    for sd in SEEDS:
        tag = f'{st}_{sd}' + ('_f' if DN else '')
        if os.path.exists(f'{OUT}/{tag}.png'): continue
        dn_used = DN or dn
        wf = {
            "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ck}},
            "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": SCENE + ", " + style}},
            "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": NEG_BASE}},
            "img": {"class_type": "LoadImage", "inputs": {"image": name}},
            "e": {"class_type": "VAEEncode", "inputs": {"pixels": ["img", 0], "vae": ["ck", 2]}},
            "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
                  "latent_image": ["e", 0], "seed": sd, "steps": 32, "cfg": cfg, "sampler_name": "dpmpp_2m",
                  "scheduler": "karras", "denoise": dn_used}},
            "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
            "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "style/x"}},
        }
        run(wf).save(f'{OUT}/{tag}.png'); print('ok', tag, flush=True)
