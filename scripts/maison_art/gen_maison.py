"""Décors de la Maison des Histoires (accueil Fableris) — SDXL Juggernaut sur ComfyUI.
usage: COMFY_URL=https://<pod>-8188.proxy.runpod.net python3 -I gen_maison.py <sortie> [nom…]
Chaque image : passe de base + passe haute définition (img2img léger). 4 graines par décor.
Les fichiers déjà présents sont sautés (reprise possible)."""
import json, os, sys, time, urllib.request

URL = os.environ['COMFY_URL'].rstrip('/'); UA = {'User-Agent': 'Mozilla/5.0'}
OUT = sys.argv[1]; ONLY = set(sys.argv[2:])
os.makedirs(OUT, exist_ok=True)
CKPT = 'juggernaut_xl_v9.safetensors'

STYLE = ("cinematic fantasy concept art, warm candlelight and golden glow, rich wood and stone, "
         "deep shadows, volumetric light, dust motes, highly detailed, painterly, magical atmosphere, sharp focus")
NEG = ("text, letters, words, watermark, logo, signature, frame, border, ui, interface, blurry, lowres, "
       "worst quality, jpeg artifacts, deformed, duplicate, cropped")
NOBODY = "people, person, man, woman, character, figure, crowd, "

# nom: (largeur, hauteur, facteur hires, prompt, négatif en plus, graines)
SCENES = {
    'hall': (1536, 640, 2.0,
        "first person view inside a grand gothic mansion hall of stories, wide symmetrical panorama, "
        "four tall arched wooden doorways evenly spaced along the back wall, the far left doorway glowing with a "
        "swirling blue magic portal, a golden armillary sphere on a pedestal in the center, red carpet leading "
        "forward, polished marble floor reflecting candles, chandeliers, tall stained glass window, red banners "
        "with a golden feather emblem, bookshelves and plants, " + STYLE,
        NOBODY, [9101, 9102, 9103, 9104]),
    'bibliotheque': (832, 1216, 1.6,
        "inside a cozy magical gothic library, towering bookshelves, a wooden ladder, tall blue stained glass "
        "window, a large wooden reading desk in the foreground with an open glowing book and candles, a golden "
        "armillary sphere, red banners with a golden feather emblem, empty space in the lower half for reading, "
        + STYLE, NOBODY, [9201, 9202, 9203, 9204]),
    'galerie': (832, 1216, 1.6,
        "gallery of worlds, a grand gothic hall with three tall arched magic portals, one showing a purple "
        "fairytale castle, one showing a starry space nebula with a spaceship, one showing a glowing green "
        "enchanted forest tree, light spilling on a reflective marble floor, red banners with golden feather, "
        + STYLE, NOBODY, [9301, 9302, 9303, 9304]),
    'bureau': (832, 1216, 1.6,
        "a scholar's private study, large carved wooden desk with an open journal, quill and candles, "
        "a leather armchair, an old world map on the wall, a globe, stacks of books, plants, "
        "sunbeams through a tall window, " + STYLE, NOBODY, [9401, 9402, 9403, 9404]),
    'salon': (832, 1216, 1.6,
        "a warm travellers' lounge in a gothic mansion, crackling fireplace, chesterfield leather sofas and "
        "armchairs, low table with teacups, a cork notice board covered with pinned letters and notes, "
        "lanterns, bookshelves, cozy, " + STYLE, NOBODY, [9501, 9502, 9503, 9504]),
    'archiviste': (1024, 1024, 1.5,
        "portrait of a kind wise old archivist, long white hair and white beard, warm gentle smile, "
        "brown hooded scholar robe with leather straps, head and shoulders, three quarter view, "
        "dark warm library background softly blurred, candlelight rim light, fantasy character portrait, "
        "painterly, highly detailed face", "crowd, two people, hands, ", [9601, 9602, 9603, 9604]),
    # 2e passe (2026-11-06) : Archiviste peint (pas photo), Galerie avec 3 vrais portails
    'archiviste2': (1024, 1024, 1.5,
        "digital painting of a kind old archivist storyteller, storybook fantasy illustration, painterly brush "
        "strokes, long white hair and white beard, round brass spectacles, warm gentle smile, brown hooded scholar "
        "robe with leather straps and a quill pen tucked in, head and shoulders, three quarter view, dark warm "
        "library background softly blurred, candlelight rim light, rich golden palette",
        "photo, photograph, photorealistic, realistic skin texture, 3d render, wizard hat, staff, crowd, two people, hands, ",
        [9701, 9702, 9703, 9704, 9705, 9706]),
    'galerie2': (832, 1216, 1.6,
        "triptych of three tall gothic arched magic portals side by side in a grand candlelit stone gallery, "
        "the left portal opens onto a purple twilight fairytale castle, the middle portal opens onto deep blue outer "
        "space with stars, planets and a nebula, the right portal opens onto a glowing emerald enchanted forest "
        "with a giant tree, each portal casting its own colored light on a reflective marble floor, red banners, "
        + STYLE, NOBODY, [9801, 9802, 9803, 9804, 9805, 9806, 9807, 9808]),
}


def get(path):
    return urllib.request.urlopen(urllib.request.Request(URL + path, headers=UA), timeout=180).read()


def post(path, body):
    r = urllib.request.Request(URL + path, data=json.dumps(body).encode(),
                               headers={**UA, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=180).read())


def sampler(pos, neg, latent, seed, denoise, steps):
    return {"class_type": "KSampler", "inputs": {"model": ["ck", 0], "positive": pos, "negative": neg,
            "latent_image": latent, "seed": seed, "steps": steps, "cfg": 6.0, "sampler_name": "dpmpp_2m",
            "scheduler": "karras", "denoise": denoise}}


def workflow(w, h, hires, pos, neg, seed, prefix):
    hw, hh = int(w * hires) // 8 * 8, int(h * hires) // 8 * 8
    return {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": pos}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["ck", 1], "text": neg}},
        "l": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "k": sampler(["p", 0], ["n", 0], ["l", 0], seed, 1.0, 32),
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "u": {"class_type": "ImageScale", "inputs": {"image": ["d", 0], "upscale_method": "lanczos",
              "width": hw, "height": hh, "crop": "disabled"}},
        "e2": {"class_type": "VAEEncode", "inputs": {"pixels": ["u", 0], "vae": ["ck", 2]}},
        "k2": sampler(["p", 0], ["n", 0], ["e2", 0], seed + 1, 0.32, 24),
        "d2": {"class_type": "VAEDecode", "inputs": {"samples": ["k2", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d2", 0], "filename_prefix": prefix}},
    }


def main():
    pend = {}
    for name, (w, h, hires, pos, neg_extra, seeds) in SCENES.items():
        if ONLY and name not in ONLY:
            continue
        for i, seed in enumerate(seeds):
            key = f'{name}_{i}'
            if os.path.exists(f'{OUT}/{key}.png'):
                continue
            wf = workflow(w, h, hires, pos, neg_extra + NEG, seed, f'maison/{key}')
            pend[post('/prompt', {"prompt": wf})['prompt_id']] = key
    t0 = time.time()
    while pend:
        time.sleep(4)
        for pid in list(pend):
            try:
                hist = json.loads(get('/history/' + pid))
            except Exception as e:
                print('réseau', e, flush=True); continue
            if pid not in hist:
                continue
            for o in hist[pid]['outputs'].values():
                for im in o.get('images', []):
                    data = get(f"/view?filename={im['filename']}&subfolder={im['subfolder']}&type=output")
                    open(f"{OUT}/{pend[pid]}.png", 'wb').write(data)
            print('ok', pend.pop(pid), '%.0fs' % (time.time() - t0), flush=True)
    print('fini', flush=True)


main()
