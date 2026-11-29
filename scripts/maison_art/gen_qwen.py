"""Fableris Kids (2026-11-11) — album illustré avec Qwen-Image-Edit 2511 (modèle d'édition à images de référence).

Le collage de gen_album.py (personnages collés puis img2img .40) donne des personnages trop grands / posés devant et des
détails inventés (bonnet). Ici le modèle place lui-même les personnages dans le décor à partir de leurs dessins :
  image1 = décor vide (ou page existante à corriger), image2 = planche des personnages de la page (sprites détourés sur blanc).
Modèles sur le volume (scripts/maison_art/prestart_qwen.sh) : qwen_image_edit_2511_fp8mixed + qwen_2.5_vl_7b_fp8_scaled
+ qwen_image_vae + LoRA Lightning 4 pas.

usage (COMFY_URL=…) :
  python3 -I gen_qwen.py compose <histoire> <dossier> <scène> "<consigne>" [graines…]  → qwen/<scène>_<g>.png (+ _refs.png)
  python3 -I gen_qwen.py all <histoire,…|tout> [graines…] [--dry]                → toutes les pages, consignes auto
  python3 -I gen_qwen.py fix <image> "<consigne>" <sortie sans .png> [graines…] [--ref <image2>]  → <sortie>_<g>.png
"""
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image

KEEP = (" The characters must look exactly like in image 2: same shapes, same colors, same clothes and accessories, "
        "nothing added (no extra hat or object that is not in image 2). Keep the background, the composition, the colors and the soft hand painted watercolor children's "
        "picture book style of image 1. Everyone is seen from a little distance and stays small in the scene, in natural "
        "proportion with the place: a standing child is about one third of the image height. The characters stand on the "
        "ground with light soft shadows in the colors of the scene (no purple blobs), lit by the light of the scene, painted "
        "in the same watercolor style. Each character appears only once.")


def F():
    import gen_fresque as G
    return G


def wf(G, img1, img2, prompt, seed, steps=4):
    n = {
        "U": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_edit_2511_fp8mixed.safetensors", "weight_dtype": "default"}},
        "C": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image"}},
        "V": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "L": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["U", 0], "strength_model": 1.0,
              "lora_name": "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"}},
        "MS": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["L", 0], "shift": 3.1}},
        "CN": {"class_type": "CFGNorm", "inputs": {"model": ["MS", 0], "strength": 1.0}},
        "I1": {"class_type": "LoadImage", "inputs": {"image": G.upload(img1)}},
        "P": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["C", 0], "vae": ["V", 0], "prompt": prompt, "image1": ["I1", 0]}},
        "N": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["C", 0], "vae": ["V", 0], "prompt": "", "image1": ["I1", 0]}},
        "PK": {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["P", 0], "reference_latents_method": "index_timestep_zero"}},
        "NK": {"class_type": "FluxKontextMultiReferenceLatentMethod", "inputs": {"conditioning": ["N", 0], "reference_latents_method": "index_timestep_zero"}},
        "E": {"class_type": "VAEEncode", "inputs": {"pixels": ["I1", 0], "vae": ["V", 0]}},
        "K": {"class_type": "KSampler", "inputs": {"model": ["CN", 0], "positive": ["PK", 0], "negative": ["NK", 0], "latent_image": ["E", 0],
              "seed": seed, "steps": steps, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "D": {"class_type": "VAEDecode", "inputs": {"samples": ["K", 0], "vae": ["V", 0]}},
        "S": {"class_type": "SaveImage", "inputs": {"images": ["D", 0], "filename_prefix": "qwen/x"}},
    }
    if img2 is not None:
        n["I2"] = {"class_type": "LoadImage", "inputs": {"image": G.upload(img2)}}
        for k in ("P", "N"): n[k]["inputs"]["image2"] = ["I2", 0]
    return G.run(n)


def refs(d, scene, root):
    """Planche blanche : les personnages de la page côte à côte, tailles relatives du layout."""
    persos = []
    for spr, cx, fy, h, *flip in sorted(d['layout'][scene]['persos'], key=lambda q: q[1]):
        if not spr.rsplit('_', 1)[-1].isdigit(): spr = f"{spr}_{d['layout'].get('_picks', {})[spr]}"
        s = Image.open(f'{root}/sprites/{spr}.cut.png')
        if flip and flip[0]: s = s.transpose(Image.FLIP_LEFT_RIGHT)
        persos.append((s, h))
    hmax = max(h for _, h in persos); H = 760
    ims = [s.resize((max(1, int(s.width * H * h / hmax / s.height)), int(H * h / hmax)), Image.LANCZOS) for s, h in persos]
    W = sum(i.width for i in ims) + 60 * (len(ims) + 1)
    sheet = Image.new('RGBA', (W, H + 120), 'white'); x = 60
    for i in ims: sheet.alpha_composite(i, (x, H + 60 - i.height)); x += i.width + 60
    return sheet.convert('RGB')


def square(img, size=1024):
    return img.convert('RGB').resize((size, size), Image.LANCZOS)


def load(story):  # = gen_album.load (gen_album exécute sa ligne de commande à l'import)
    d = json.load(open(os.path.join(HERE, 'album', story + '.json')))
    d['layout'] = json.load(open(os.path.join(HERE, 'album', story + '_layout.json')))
    return d


ART = '/mnt/jeux/fableris-art/kids/album'
ROOTS = {'boo_maison_grise': 'boo'}          # dossier source ≠ nom de l'histoire
POSE = {  # suffixe du nom de sprite → ce que fait le personnage (l'apparence vient de l'image 2)
    'aikito_assis': 'sits', 'aikito_content': 'sits happily with its tail wagging', 'aikito_couche': 'lies down calmly',
    'aikito_marche': 'trots along', 'aikito_masque_assis': 'sits, wearing its diving mask', 'aikito_nage': 'swims',
    'boo_bonbon': 'holds a candy', 'boo_face': 'floats, facing the viewer', 'boo_salut': 'floats and waves hello',
    'boo_timide': 'floats shyly, half hiding', 'clown_assis': 'sits, a bit sad', 'clown_vrai': 'smiles a true warm smile',
    'directeur_photo': 'poses proudly', 'directeur_sourire': 'smiles kindly',
    'enfant_assis': 'sits cross-legged on the ground, seen from behind', 'enfant_dos': 'stands, seen from behind',
    'enfant_marche': 'walks forward, seen from behind', 'enfant_nage': 'swims', 'enfant_tend': 'holds out a hand, seen from behind',
    'gris_couleurs': 'smiles among bright colors', 'gris_filet': 'holds a net on a long pole', 'gris_triste': 'looks sad',
    'leonie_assise': 'sits', 'leonie_debout': 'stands', 'leonie_rit': 'laughs', 'lumignon_content': 'floats happily, glowing softly',
    'lumignon_flotte': 'floats, glowing softly', 'lumignon_peur': 'looks frightened and shy, glowing faintly',
    'tom_debout': 'stands', 'tom_dessine': 'draws in a sketchbook', 'tom_sourit': 'smiles', 'tom_triste': 'looks sad',
    'trapeziste_balancoire': 'swings on a trapeze high up',
    'enfant_branche': 'holds a very long branch toward the ice, seen from behind', 'barnabe_penche': 'bends down, a hand on his sore back',
    'barnabe_sourit': 'smiles widely, holding a cone of chestnuts', 'odile_lettre': 'stands holding a white envelope',
    'odile_grelot': 'holds up a tiny golden bell on a red ribbon', 'odile_rit': 'laughs joyfully', 'odile_assise': 'sits on a chair, telling a story',
    'odile_casquette': 'walks happily in her postwoman cap', 'rouge_gorge_vole': 'flies, very small', 'rouge_gorge_pose': 'is perched, very small',
}
NOMS = {'aikito': 'the black and white puppy', 'enfant': 'the child', 'child': 'the child in the starry cape', 'boo': 'the little white ghost',
        'lumignon': 'the tiny glowing blue sea creature', 'leonie': 'the little red-haired girl', 'tom': 'the blond boy with glasses',
        'gris': 'the man in grey', 'clown': 'the clown', 'directeur': 'the ringmaster', 'trapeziste': 'the acrobat', 'mounec': 'the old fisherman',
        'barnabe': 'the old chestnut seller', 'odile': 'the old lady with round glasses', 'rouge': 'the tiny robin'}


def consigne(d, scene):
    v = d['layout'][scene]
    if v.get('qwen'): return v['qwen']
    key = v.get('decor', scene)
    if key not in d['decors']: key = key.rsplit('_', 1)[0]
    parts = []
    for spr, cx, fy, h, *flip in sorted(v['persos'], key=lambda q: q[1]):
        base = spr.rsplit('_', 1)[0] if spr.rsplit('_', 1)[-1].isdigit() else spr
        who = NOMS.get(base.split('_')[0], d['characters'].get(base.split('_')[0], 'the character'))
        where = 'on the left' if cx < .38 else 'on the right' if cx > .62 else 'in the middle'
        parts.append(f"{where}, {who} {POSE.get(base, '')}".strip())
    n = len(parts)
    import re
    scene_txt = re.sub(r',?\s*(an? )?empty [^,]*(foreground|in the foreground)', '', d['decors'][key])
    return (f"The scene: {scene_txt}. Add the {'character' if n == 1 else f'{n} characters'} from image 2 into image 1, "
            f"from left to right as in image 2: " + '; '.join(parts) + '.')


def scene_inputs(d, scene, root):
    dec = d['layout'][scene].get('decor', scene)
    if not dec.rsplit('_', 1)[-1].isdigit(): dec = f"{dec}_{d['layout'].get('_picks', {}).get(dec, 1201)}"
    return square(Image.open(f'{root}/decors/{dec}.png')), refs(d, scene, root)


a = sys.argv[1:]
cmd = a[0] if a else ''
if cmd == 'all':
    # all <histoire,…|tout> [graines…] [--dry] : toutes les pages, consignes automatiques, reprend là où ça s'est arrêté
    dry = '--dry' in a; a = [x for x in a if x != '--dry']
    import glob
    stories = sorted(os.path.basename(f)[:-12] for f in glob.glob(f'{HERE}/album/*_layout.json')) if a[1] == 'tout' else a[1].split(',')
    seeds = [int(x) for x in a[2:]] or [1, 2, 3]; G = None if dry else F()
    for st in stories:
        d = load(st); root = f"{ART}/{ROOTS.get(st, st)}"; os.makedirs(f'{root}/qwen', exist_ok=True)
        for scene in [k for k in d['layout'] if not k.startswith('_')]:
            c = consigne(d, scene)
            if dry: print(st, scene, '→', c); continue
            todo = [sd for sd in seeds if not os.path.exists(f'{root}/qwen/{scene}_{sd}.png')]
            if not todo: continue
            bg, rf = scene_inputs(d, scene, root); rf.save(f'{root}/qwen/{scene}_refs.png')
            for sd in todo:
                for essai in range(3):
                    try: wf(G, bg, rf, c + KEEP, sd).save(f'{root}/qwen/{scene}_{sd}.png'); break
                    except Exception as e: print('  erreur, nouvel essai :', e, flush=True)
            print(st, scene, todo, flush=True)
    sys.exit()
if cmd not in ('compose', 'fix'):
    print(__doc__); sys.exit()

if cmd == 'compose':
    story, root, scene, consigne = a[1:5]; seeds = [int(x) for x in a[5:]] or [1]
    d = load(story); G = F()
    bg, rf = scene_inputs(d, scene, root)
    os.makedirs(f'{root}/qwen', exist_ok=True); rf.save(f'{root}/qwen/{scene}_refs.png')
    for sd in seeds:
        out = f'{root}/qwen/{scene}_{sd}.png'
        wf(G, bg, rf, consigne + KEEP, sd).save(out); print(out, flush=True)
else:
    ref = None
    if '--ref' in a:  # --ref <image> : image 2 = référence d'apparence (ex. le vrai Aikito détouré, collé sur blanc)
        i = a.index('--ref'); r = Image.open(a[i + 1]).convert('RGBA'); a = a[:i] + a[i + 2:]
        ref = Image.new('RGBA', (r.width + 120, r.height + 120), 'white'); ref.alpha_composite(r, (60, 60)); ref = ref.convert('RGB')
    src, consigne, out = a[1:4]; seeds = [int(x) for x in a[4:]] or [1]; G = F()
    im = square(Image.open(src))
    for sd in seeds:
        wf(G, im, ref, consigne, sd).save(f'{out}_{sd}.png'); print(f'{out}_{sd}.png', flush=True)
