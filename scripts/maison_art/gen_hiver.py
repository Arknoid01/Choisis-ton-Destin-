"""Fableris Noël 2026 — version hiver des fresques (Maison adulte et Cabane Kids) avec Qwen-Image-Edit 2511.

La fresque (6856x2400, 8 bandes webp) est réassemblée, réduite à 1328 px de haut, retouchée en 4 fenêtres carrées qui se
chevauchent (même graine, même consigne), puis les fenêtres sont fondues linéairement dans les recouvrements pour éviter
les coutures, et le tout est remis à 6856x2400 et redécoupé en 8 bandes : assets/<maison|kids>/fresque_hiver_<i>.webp.

usage (COMFY_URL=…) :
  python3 -I gen_hiver.py gen <maison|kids> <dossier> [graines…]     → <dossier>/<theme>_<g>.png (fresque entière réduite)
  python3 -I gen_hiver.py export <maison|kids> <image.png>           → assets/<theme>/fresque_hiver_<i>.webp
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
W, H, PARTS = 6856, 2400, 8
WH = 1328                                    # hauteur de travail (multiple de 16)
WW = round(W * WH / H / 16) * 16             # largeur de travail
NWIN = 4

PROMPTS = {
    'maison': ("Turn this scene into a cozy Christmas winter night inside the same old library hall: snow falling behind the windows "
               "and the stained glass, a little snow on the outside window ledges, fir garlands with red ribbons and small warm golden "
               "lights draped along the arches and the tops of the bookshelves, a few more lit candles. Keep exactly the same "
               "composition, architecture, windows, bookshelves, furniture and objects, the same painted style, colors and lighting. "
               "Do not add people, animals, text or a Christmas tree."),
    'kids': ("Turn this summer scene into a snowy Christmas winter day: a layer of snow on the branches, the roofs, the ledges and the "
             "ground, the leaves become a few sparse frosty leaves and evergreen fir twigs, small icicles, warm golden lights in the "
             "windows, red ribbons and small colored fairy lights hanging from the branches, gentle falling snowflakes, soft pale "
             "winter sky. Keep exactly the same composition, the treehouse, the doors, the swings, the shelves and all the objects, "
             "and the same soft hand painted watercolor children's picture book style. Do not add people, animals or text."),
}


def assemble(theme):
    full = Image.new('RGB', (W, H))
    x = 0
    for i in range(PARTS):
        b = Image.open(f'{ROOT}/assets/{theme}/fresque_{i}.webp').convert('RGB')
        full.paste(b, (x, 0)); x += b.width
    return full


def windows():
    stride = (WW - WH) / (NWIN - 1)
    return [round(i * stride) for i in range(NWIN)]


def wf(G, img, prompt, seed):
    n = {
        "U": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_edit_2511_fp8mixed.safetensors", "weight_dtype": "default"}},
        "C": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image"}},
        "V": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "L": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["U", 0], "strength_model": 1.0,
              "lora_name": "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"}},
        "MS": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["L", 0], "shift": 3.1}},
        "CN": {"class_type": "CFGNorm", "inputs": {"model": ["MS", 0], "strength": 1.0}},
        "I1": {"class_type": "LoadImage", "inputs": {"image": G.upload(img)}},
        "P": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["C", 0], "vae": ["V", 0], "prompt": prompt, "image1": ["I1", 0]}},
        "N": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["C", 0], "vae": ["V", 0], "prompt": "", "image1": ["I1", 0]}},
        "PK": {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["P", 0], "reference_latents_method": "index_timestep_zero"}},
        "NK": {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["N", 0], "reference_latents_method": "index_timestep_zero"}},
        "E": {"class_type": "VAEEncode", "inputs": {"pixels": ["I1", 0], "vae": ["V", 0]}},
        "K": {"class_type": "KSampler", "inputs": {"model": ["CN", 0], "positive": ["PK", 0], "negative": ["NK", 0], "latent_image": ["E", 0],
              "seed": seed, "steps": 4, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "D": {"class_type": "VAEDecode", "inputs": {"samples": ["K", 0], "vae": ["V", 0]}},
        "S": {"class_type": "SaveImage", "inputs": {"images": ["D", 0], "filename_prefix": "hiver/x"}},
    }
    return G.run(n)


def blend(tiles, xs, feather=14):
    """Assemble les fenêtres par couture à coût minimal (« image quilting ») : dans chaque recouvrement, un chemin vertical
    (programmation dynamique, ±1 px par ligne) passe là où les deux fenêtres diffèrent le moins (piliers, murs), puis fondu
    étroit (±feather px) le long du chemin. Un fondu linéaire sur tout le recouvrement (≈500 px) laissait des images
    fantômes (rosace en double, balançoires transparentes) quand les deux fenêtres ne dessinaient pas la même chose."""
    import numpy as np
    def uniform_filter(a, size):                                     # flou boîte (python -I : pas de scipy)
        k = np.ones(size) / size; pad = size // 2
        a = np.pad(a, pad, mode='edge')
        a = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, a)
        return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, a)
    out = np.asarray(tiles[0].resize((WH, WH), Image.LANCZOS), dtype=float)
    canvas = np.zeros((WH, WW, 3)); canvas[:, :WH] = out
    filled = WH                                                     # colonnes déjà posées : [0, filled)
    for k in range(1, len(xs)):
        b = np.asarray(tiles[k].resize((WH, WH), Image.LANCZOS), dtype=float)
        x0 = xs[k]; ov = filled - x0
        A = canvas[:, x0:filled]; B = b[:, :ov]
        cost = uniform_filter(np.abs(A - B).sum(2), size=9)
        m = 2 * feather + 4                                          # garder la couture loin des bords du recouvrement
        cost[:, :m] = cost[:, -m:] = 1e9
        acc = cost.copy(); back = np.zeros(cost.shape, dtype=int)
        for y in range(1, WH):
            prev = acc[y - 1]
            l = np.r_[1e18, prev[:-1]]; r = np.r_[prev[1:], 1e18]
            st = np.stack([l, prev, r]); i = st.argmin(0)
            acc[y] += st[i, np.arange(ov)]; back[y] = i - 1
        seam = np.zeros(WH, dtype=int); seam[-1] = acc[-1].argmin()
        for y in range(WH - 1, 0, -1): seam[y - 1] = seam[y] + back[y, seam[y]]
        cols = np.arange(ov)[None, :]
        w = np.clip((cols - seam[:, None] + feather) / (2 * feather), 0, 1)[..., None]   # 0 → A, 1 → B
        canvas[:, x0:filled] = A * (1 - w) + B * w
        canvas[:, filled:x0 + WH] = b[:, ov:]
        filled = x0 + WH
        print(f'  couture {k} : x≈{x0 + int(np.median(seam))} (coût moyen {cost[np.arange(WH), seam].mean():.0f})', flush=True)
    return Image.fromarray(canvas.clip(0, 255).astype('uint8'))


a = sys.argv[1:]
cmd = a[0] if a else ''
if cmd == 'gen':
    import gen_fresque as G
    theme, out = a[1], a[2]; seeds = [int(x) for x in a[3:]] or [1]
    os.makedirs(out, exist_ok=True)
    small = assemble(theme).resize((WW, WH), Image.LANCZOS); small.save(f'{out}/{theme}_avant.png')
    xs = windows()
    for sd in seeds:
        tiles = []
        for k, x0 in enumerate(xs):
            p = f'{out}/{theme}_{sd}_w{k}.png'
            if not os.path.exists(p):
                for essai in range(3):
                    try: wf(G, small.crop((x0, 0, x0 + WH, WH)), PROMPTS[theme], sd).save(p); break
                    except Exception as e: print('  erreur, nouvel essai :', e, flush=True)
            tiles.append(Image.open(p).convert('RGB'))
        blend(tiles, xs).save(f'{out}/{theme}_{sd}.png'); print(f'{out}/{theme}_{sd}.png', flush=True)
elif cmd == 'export':
    theme, src = a[1], a[2]
    full = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
    bw = W // PARTS
    for i in range(PARTS):
        x0 = i * bw; x1 = W if i == PARTS - 1 else x0 + bw
        p = f'{ROOT}/assets/{theme}/fresque_hiver_{i}.webp'
        full.crop((x0, 0, x1, H)).save(p, quality=82, method=6); print(p, os.path.getsize(p) // 1024, 'Ko')
else:
    print(__doc__)
