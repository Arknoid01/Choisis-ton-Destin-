"""Fresque « huile » : la bande 3D des 5 pièces (maison_3d.py) repeinte en peinture à l'huile de couverture fantasy.
Style retenu par Yannick le 2026-11-06 (essai A, gen_style.py). Pas de mots « cinematic / highly detailed ».
usage (COMFY_URL=…) :
  python3 -I gen_huile.py zones <bande.png> <dossier> [graines…]   → <pièce>_<g>.png (une zone repeinte, avec marges)
  python3 -I gen_huile.py montage <dossier> <sortie.png> g1 g2 g3 g4 g5   → bande assemblée (graine choisie par zone)
  python3 -I gen_huile.py hires <bande.png> <sortie.png>            → ×1,5 + passe légère par fenêtres fondues
  python3 -I gen_huile.py affine <bande.png> <sortie.png>           → netteté : 2400 px de haut, repeinte par carrés de 1024"""
import io, json, os, sys, time, uuid, urllib.request
from PIL import Image, ImageFilter

URL = os.environ.get('COMFY_URL', '').rstrip('/'); UA = {'User-Agent': 'Mozilla/5.0'}
CKPT = 'DreamShaper.safetensors'
ORDER = ['galerie', 'bibliotheque', 'hall', 'bureau', 'salon']
ZW, ZH, MARGE = 768, 1344, 96

STYLE = ("classic epic fantasy book cover painting, traditional oil on canvas, visible brushstrokes, muted earthy palette "
         "of slate blue, moss green, umber and ochre, warm candlelight, restrained, timeless, painterly")
NEG = ("photo, photorealistic, 3d render, cgi, octane, unreal engine, glossy, plastic, hdr, oversaturated, "
       "text, letters, watermark, signature, frame, people, person, blurry, lowres, deformed")
# Variantes « dessinées » (2026-11-08, Yannick veut un accueil plus dessiné) : FRESQUE_STYLE=encre|plume
DESSIN = {
    'encre': ("illustrated fantasy novel plate, hand drawn pen and ink outlines with watercolor washes on textured paper, "
              "visible ink linework, light crosshatching in the shadows, muted earthy palette of slate blue, moss green, "
              "umber and ochre, warm candlelight, storybook illustration"),
    'plume': ("detailed pen and ink drawing of an old fantasy book illustration, bold black ink contours and fine hatching, "
              "flat watercolor tints, sepia and ochre with touches of red and slate blue, cream paper texture, hand drawn"),
}
FSTYLE = os.environ.get('FRESQUE_STYLE', 'huile')
if FSTYLE in DESSIN:
    STYLE = DESSIN[FSTYLE]
    NEG += ", oil painting, smooth gradients, airbrush, soft blur, photographic lighting"
DN = float(os.environ.get('DN', '.62'))
ONLY = os.environ.get('ZONES', '').split(',') if os.environ.get('ZONES') else None
ARCH = "seen through a great pointed stone archway of an old medieval northern castle, dark carved stone around"
SCENES = {
    'galerie': "a gallery of magic portals: three tall arched stone portals glowing, the central one opening onto a "
               "violet fairytale castle under the stars, the left one onto a green enchanted forest, the right one onto a "
               "deep blue starry sky, red carpet on a polished stone floor",
    'bibliotheque': "an old library with towering carved wooden bookcases full of leather books, a wooden ladder, a reading "
                    "lectern with an open book and two candles, a ring chandelier of candles, red carpet",
    'hall': "the hall of stories, a tall arched leaded window and a round rose window, carved wooden bookcases, candles, "
            "a bronze armillary sphere on a stone pedestal in the middle, a round red carpet medallion",
    'bureau': "a scholar's study, a large old parchment map of imaginary lands framed on the stone wall, a heavy wooden desk "
              "with an open leather journal, an inkwell and a candle, a leather armchair, a globe on a stand",
    'salon': "a cozy travellers' lounge, a large stone fireplace with a crackling fire, candles on the mantel, a cork board "
             "covered with pinned letters above it, two red leather armchairs facing the fire, a small round table with teacups",
}


def req(path, data=None, ctype=None):
    h = dict(UA)
    if ctype: h['Content-Type'] = ctype
    return urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers=h), timeout=300).read()


def upload(img):
    buf = io.BytesIO(); img.save(buf, 'PNG'); b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="huile_{b[:8]}.png"\r\nContent-Type: image/png\r\n\r\n').encode() \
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


def img2img(img, prompt, seed, denoise, steps=32):
    name = upload(img)
    wf = {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": prompt}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": NEG}},
        "img": {"class_type": "LoadImage", "inputs": {"image": name}},
        "e": {"class_type": "VAEEncode", "inputs": {"pixels": ["img", 0], "vae": ["ck", 2]}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": ["p", 0], "negative": ["n", 0],
              "latent_image": ["e", 0], "seed": seed, "steps": steps, "cfg": 6.0, "sampler_name": "dpmpp_2m",
              "scheduler": "karras", "denoise": denoise}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "huile/x"}},
    }
    return run(wf)


def ramp_mask(w, h, left, right):
    """Masque : fondu sur `left` px à gauche et `right` px à droite."""
    m = Image.new('L', (w, h)); row = []
    for x in range(w):
        a = 255
        if left and x < left: a = int(255 * x / left)
        if right and x >= w - right: a = min(a, int(255 * (w - 1 - x) / right))
        row.append(a)
    line = Image.new('L', (w, 1)); line.putdata(row)
    return line.resize((w, h))


def zone_window(strip, i, zw, marge):
    x0, x1 = max(0, i * zw - marge), min(strip.width, (i + 1) * zw + marge)
    return x0, x1, strip.crop((x0, 0, x1, strip.height))


def cmd_zones(strip_path, out, seeds):
    os.makedirs(out, exist_ok=True)
    strip = Image.open(strip_path).convert('RGB')
    assert strip.size == (ZW * 5, ZH), strip.size
    for i, room in enumerate(ORDER):
        if ONLY and room not in ONLY: continue
        x0, x1, win = zone_window(strip, i, ZW, MARGE)
        w8 = win.width // 8 * 8
        win = win.crop((0, 0, w8, ZH))
        for sd in seeds:
            p = f'{out}/{room}_{sd}.png'
            if os.path.exists(p): continue
            img2img(win, f'{SCENES[room]}, {ARCH}, {STYLE}', sd, DN).save(p)
            print('ok', room, sd, flush=True)


def cmd_montage(d, out, seeds):
    res = Image.new('RGB', (ZW * 5, ZH))
    for i, (room, sd) in enumerate(zip(ORDER, seeds)):
        tile = Image.open(f'{d}/{room}_{sd}.png')
        x0 = max(0, i * ZW - MARGE)
        res.paste(tile, (x0, 0), ramp_mask(tile.width, ZH, MARGE if i else 0, MARGE if i < 4 else 0))
    res.save(out); print('montage', res.size)


def cmd_hires(strip_path, out):
    strip = Image.open(strip_path).convert('RGB')
    big = strip.resize((int(strip.width * 1.5) // 8 * 8, int(strip.height * 1.5) // 8 * 8), Image.LANCZOS)
    zw, ov = big.width // 5, 144
    res = big.copy()
    for i, room in enumerate(ORDER):
        x0, x1, win = zone_window(big, i, zw, ov)
        w8 = win.width // 8 * 8; win = win.crop((0, 0, w8, big.height))
        tile = img2img(win, f'{SCENES[room]}, {ARCH}, {STYLE}', 9100 + i, .28, 24)
        res.paste(tile, (x0, 0), ramp_mask(tile.width, tile.height, ov if i else 0, ov if i < 4 else 0))
        print('hires', room, flush=True)
    res.save(out); print('fini', res.size)


def cmd_affine(strip_path, out, height=2400, tile=1024, ov=160, denoise=.38, sharpen=True):
    """Netteté : agrandit à la hauteur réelle de l'écran puis repeint par carrés de `tile` px qui se
    chevauchent (le modèle peint alors les détails à cette échelle au lieu d'étirer l'image)."""
    strip = Image.open(strip_path).convert('RGB')
    W = int(strip.width * height / strip.height) // 8 * 8
    big = strip.resize((W, height), Image.LANCZOS)
    res = big.copy()
    # Contours accentués avant la passe : à faible débruitage le modèle recopie le flou qu'on lui donne.
    # (testé 2026-11-06 : .30 = presque rien ; .38 net sans invention ; ≥ .45 ajoute fresques et personnages)
    if sharpen: big = big.filter(ImageFilter.UnsharpMask(radius=2.5, percent=140, threshold=2))
    def starts(total):
        n = max(1, -(-(total - ov) // (tile - ov)))
        step = (total - tile) / max(1, n - 1)
        return [round(i * step) for i in range(n)]
    xs, ys = starts(W), starts(height)
    zw = W / 5
    for y0 in ys:
        for x0 in xs:
            t = big.crop((x0, y0, x0 + tile, y0 + tile))
            room = ORDER[min(4, int((x0 + tile / 2) // zw))]
            out_t = img2img(t, f'{SCENES[room]}, {ARCH}, {STYLE}, crisp brushwork, sharp focus', 7000 + x0 + y0, denoise, 26)
            m = Image.new('L', (tile, tile), 255); px = m.load()
            for yy in range(tile):
                for xx in range(tile):
                    a = 1.0
                    if x0 > 0 and xx < ov: a = min(a, xx / ov)
                    if x0 + tile < W and xx >= tile - ov: a = min(a, (tile - 1 - xx) / ov)
                    if y0 > 0 and yy < ov: a = min(a, yy / ov)
                    if y0 + tile < height and yy >= tile - ov: a = min(a, (tile - 1 - yy) / ov)
                    px[xx, yy] = int(255 * a)
            res.paste(out_t, (x0, y0), m)
            print('carré', x0, y0, room, flush=True)
    res.save(out); print('fini', res.size)


def upscale_model(img, model):
    """Agrandit ×4 par un modèle ESRGAN du volume (ComfyUI ImageUpscaleWithModel)."""
    name = upload(img)
    wf = {"img": {"class_type": "LoadImage", "inputs": {"image": name}},
          "m": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": model}},
          "u": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["m", 0], "image": ["img", 0]}},
          "s": {"class_type": "SaveImage", "inputs": {"images": ["u", 0], "filename_prefix": "huile/up"}}}
    return run(wf)


def cmd_affine2x(strip_path, out, final_h=2400, denoise=.35):
    """Netteté ++ (2026-11-08) : repeint à DOUBLE hauteur (4800) puis réduit à 2400 → détail fin réel.
    Si UPSCALER (modèle ESRGAN du volume) est donné, la bande est d'abord agrandie par lui, par morceaux."""
    strip = Image.open(strip_path).convert('RGB')
    up = os.environ.get('UPSCALER')
    if up:
        parts, n = [], 6; w = strip.width // n
        for i in range(n):
            x0, x1 = max(0, i * w - 32), min(strip.width, (i + 1) * w + 32)
            t = upscale_model(strip.crop((x0, 0, x1, strip.height)), up)
            k = t.width / (x1 - x0)
            parts.append((t, x0, k))
            print('esrgan', i, flush=True)
        k = parts[0][2]
        big = Image.new('RGB', (round(strip.width * k), round(strip.height * k)))
        for t, x0, _ in parts:
            l = 0 if x0 == 0 else round(32 * k)
            big.paste(t.crop((l, 0, t.width, t.height)), (round(x0 * k) + l, 0))
        tmp = out + '.esrgan.png'; big.save(tmp); strip_path = tmp
    cmd_affine(strip_path, out + '.4800.png', height=final_h * 2, denoise=denoise, sharpen=not up)
    big = Image.open(out + '.4800.png')
    W = int(big.width * final_h / big.height) // 8 * 8
    big.resize((W, final_h), Image.LANCZOS).save(out); print('réduit', W, final_h)


a = sys.argv[1:] if __name__ == '__main__' else ['']
if a[0] == 'zones': cmd_zones(a[1], a[2], [int(x) for x in a[3:]] or [501, 502])
elif a[0] == 'montage': cmd_montage(a[1], a[2], [int(x) for x in a[3:]])
elif a[0] == 'hires': cmd_hires(a[1], a[2])
elif a[0] == 'affine': cmd_affine(a[1], a[2])
elif a[0] == 'affine2x': cmd_affine2x(a[1], a[2])
