"""La Maison des Histoires en 3D : les 5 pièces de la fresque (Galerie · Bibliothèque · Hall · Bureau · Salon),
chacune vue à travers la même arche de pierre (ses montants = séparations entre zones de la fresque).
Réutilise les outils, matériaux et la salle du Hall de hall_3d.py.
usage: blender -b --factory-startup -P maison_3d.py -- <dossier> <pièce> [échantillons] [cpu|gpu]
  → <dossier>/<pièce>.png (768 x 1344, comme une zone de fresque)"""
import bpy, bmesh, math, random, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, ROOM = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 48
DEVICE = argv[3] if len(argv) > 3 else 'cpu'
os.makedirs(OUT, exist_ok=True)

SRC = open(os.path.join(HERE, 'hall_3d.py'), encoding='utf-8').read()
HEAD = SRC.split('# ── La salle')[0]
HALL = SRC.split('# ── La salle')[1].split('# ── Premier plan')[0].split('\n', 1)[1]     # sans la fin de la ligne de titre
sys.argv = ['hall_3d.py', '--', OUT, str(SAMPLES), DEVICE]
exec(compile(HEAD, 'hall_3d.py (outils)', 'exec'))      # matériaux, box, cyl, torus, arch_outline, wall_with_holes, candle…

BACK = 6.0
M['papier'] = mat('parchemin', (.62, .50, .32), .7, noise=.5, bump=.1, scale=6)
M['liege'] = mat('liege', (.35, .22, .12), .9, noise=.6, bump=.3, scale=40)
M['cuir'] = mat('cuir', (.30, .06, .04), .45, noise=.3, bump=.1, scale=25)
M['feu'] = mat('feu', (1, .4, .1), 1., emit=(1, .38, .08), strength=30)
M['braise'] = mat('braise', (.2, .05, .02), .8, emit=(1, .25, .05), strength=4)
M['suie'] = mat('suie', (.02, .015, .012), .9)


def light(name, loc, energy, color=(1, .62, .3), kind='POINT', size=.1):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color; L.shadow_soft_size = size
    o = bpy.data.objects.new(name, L); o.location = loc; link(o); return o


def portal_mat(name, c1, c2, scale=3., strength=4.):
    """Surface de portail : tourbillon de deux couleurs, émissif."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord'); tw = nt.nodes.new('ShaderNodeTexWave')
    tw.wave_type = 'RINGS'; tw.inputs['Scale'].default_value = scale; tw.inputs['Distortion'].default_value = 6
    tw.inputs['Detail'].default_value = 6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs['Object'], tw.inputs['Vector']); nt.links.new(tw.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


# ── Coque commune : sol, murs, plafond, arche de premier plan, brume, caméra ──
def shell(back_holes=()):
    box('sol', (0, 2.5, -.05), (14, 12, .1), M['sol'])
    wall_with_holes('mur_fond', BACK, -7, 7, 0, 9, list(back_holes), M['pierre'], .45)
    box('mur_g', (-4.6, 3, 4), (.4, 8, 8), M['pierre'])
    box('mur_d', (4.6, 3, 4), (.4, 8, 8), M['pierre'])
    box('plafond', (0, 3, 9), (10, 8, .3), M['pierre_s'])
    # arche de premier plan, plus étroite que dans l'essai du Hall : ses montants séparent les zones
    fr = [(-.66, -1)] + arch_outline(-.66, .66, 2.3, 1.0) + [(.66, -1)]
    wall_with_holes('arche_avant', -.6, -6, 6, -1.5, 9, [fr], M['pierre_s'], .4)
    light('appoint', (0, -1.5, 4.5), 45, (.55, .6, .85), 'AREA', 4).rotation_euler = (math.radians(70), 0, 0)
    w = bpy.data.worlds.new('monde'); scn.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (.01, .008, .012, 1)
    vol = bpy.data.materials.new('brume'); vol.use_nodes = True
    nt = vol.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = .03
    nt.links.new(pv.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    box('brume', (0, 3, 4), (9, 7, 8.5), vol)
    cam = bpy.data.cameras.new('cam'); cam.lens = 22; cam.sensor_fit = 'VERTICAL'
    c = bpy.data.objects.new('cam', cam); c.location = (0, -3.2, 1.65); c.rotation_euler = (math.radians(94), 0, 0); link(c)
    scn.camera = c


def carpet():
    box('tapis', (0, 1.2, .006), (1.1, 5.4, .012), M['rouge'])


# ── Les pièces ─────────────────────────────────────────────────
def room_hall():
    # La salle de hall_3d.py telle quelle (fenêtre, rosace, bibliothèques, piliers, sphère armillaire…)
    exec(compile(HALL, 'hall_3d.py (salle)', 'exec'), globals())
    light('fenetre', (0, BACK + 2.5, 4.2), 2500, (1, .72, .42), 'SPOT', .3).rotation_euler = (math.radians(-65), 0, 0)
    bpy.data.lights['fenetre'].spot_size = math.radians(40)
    # l'essai avait sa propre arche/caméra : on ne garde que la salle
    fr = [(-.66, -1)] + arch_outline(-.66, .66, 2.3, 1.0) + [(.66, -1)]
    wall_with_holes('arche_avant', -.6, -6, 6, -1.5, 9, [fr], M['pierre_s'], .4)
    light('appoint', (0, -1.5, 4.5), 45, (.55, .6, .85), 'AREA', 4).rotation_euler = (math.radians(70), 0, 0)
    w = bpy.data.worlds.new('monde'); scn.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (.01, .008, .012, 1)
    vol = bpy.data.materials.new('brume'); vol.use_nodes = True
    nt = vol.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = .035
    nt.links.new(pv.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    box('brume', (0, 3, 4), (9, 7, 8.5), vol)
    cam = bpy.data.cameras.new('cam'); cam.lens = 22; cam.sensor_fit = 'VERTICAL'
    c = bpy.data.objects.new('cam', cam); c.location = (0, -3.2, 1.65); c.rotation_euler = (math.radians(94), 0, 0); link(c)
    scn.camera = c


def room_galerie():
    """Galerie des Mondes : trois portails dans le mur du fond, chacun ouvre un univers."""
    big = [(-.85, .25)] + arch_outline(-.85, .85, 3.3) + [(.85, .25)]
    left = [(-2.45, .25)] + arch_outline(-2.45, -1.45, 2.4) + [(-1.45, .25)]
    right = [(1.45, .25)] + arch_outline(1.45, 2.45, 2.4) + [(2.45, .25)]
    shell([big, left, right])
    worlds = [(big, 'monde_conte', (.35, .2, .8), (.95, .6, .95), 0),        # château de conte : violet / rose
              (left, 'monde_foret', (.05, .35, .15), (.6, .95, .5), -1.95),  # forêt enchantée : vert
              (right, 'monde_etoiles', (.02, .03, .2), (.5, .7, 1.0), 1.95)] # cosmos : bleu nuit
    for pts, nm, c1, c2, x in worlds:
        pane(nm, pts, BACK + .25, portal_mat(nm, c1, c2))
        light(nm + '_l', (x, BACK - .8, 1.6), 120, tuple(min(1, v * 1.2) for v in c2), 'POINT', .6)
        # encadrement doré du portail (marches + chambranle)
        box(nm + '_marche', (x, BACK - .35, .12), ((pts[-1][0] - pts[0][0]) + .5, .5, .25), M['pierre_s'])
    for x in (-1.2, 1.2):
        cyl('colonnette', (x, BACK - .3, 1.8), .09, 3.6, M['pierre_s'], 20)
    for x in (-3.0, 3.0):
        cyl('vasque', (x, 4.4, .5), .16, 1.0, M['pierre_s'], 20, r2=.12)
        candle(x, 4.4, 1.0, .2)
    carpet()


def room_bibliotheque():
    """Bibliothèque : rayonnages du sol au plafond, échelle, pupitre de lecture avec livre ouvert."""
    shell()
    bookcase(-2.75, -.95, BACK - .45, 0, 4.2, 8)
    bookcase(-.85, .85, BACK - .45, 0, 4.6, 9)
    bookcase(.95, 2.75, BACK - .45, 0, 4.2, 8)
    # échelle appuyée sur le rayonnage central
    for x in (.25, .65):
        box('montant_echelle', (x, BACK - .9, 2.1), (.05, .05, 4.3), M['bois'], rot=(math.radians(-8), 0, 0))
    for k in range(12):
        z = .3 + k * .33
        box('barreau', (.45, BACK - .9 + (z - 2.1) * .14, z), (.42, .04, .03), M['bois'])
    # pupitre de lecture
    box('pupitre', (0, 3.3, .45), (.9, .55, .9), M['bois'])
    box('plateau', (0, 3.25, .95), (1.0, .65, .06), M['bois'], rot=(math.radians(-15), 0, 0))
    for sx in (-1, 1):
        box('page', (sx * .19, 3.22, 1.0), (.36, .46, .015), M['papier'], rot=(math.radians(-15), sx * math.radians(-6), 0))
    candle(-.38, 3.45, .98, .16)
    candle(.4, 3.45, .98, .24)
    light('lecture', (0, 3.0, 1.6), 25)
    # lustre de bougies
    torus('lustre', (0, 3.6, 3.6), .5, .03, M['or'])
    for k in range(6):
        a = k * math.pi / 3
        candle(math.cos(a) * .5, 3.6 + math.sin(a) * .5, 3.62, .12, .8)
    box('chaine', (0, 3.6, 5.8), (.03, .03, 4.4), M['or'])
    light('fenetre_haute', (0, BACK - 1, 6.5), 300, (1, .75, .5), 'AREA', 2).rotation_euler = (math.radians(-30), 0, 0)
    carpet()


def room_bureau():
    """Bureau : grande carte au mur, table de travail, journal, globe, fauteuil, fenêtre étroite."""
    win = [(1.95, 1.0)] + arch_outline(1.95, 2.6, 3.4) + [(2.6, 1.0)]
    shell([win])
    pane('vitre', win, BACK + .2, M['vitrail'])
    light('soleil', (2.3, BACK + 2, 3.5), 1200, (1, .75, .45), 'SPOT', .3).rotation_euler = (math.radians(-70), 0, math.radians(15))
    # carte au mur dans un cadre de bois
    box('cadre', (-.2, BACK - .05, 2.9), (2.5, .06, 1.7), M['bois'])
    box('carte', (-.2, BACK - .1, 2.9), (2.3, .04, 1.5), M['papier'])
    # table de travail
    box('table', (0, 3.9, .78), (1.8, .9, .07), M['bois'])
    for sx in (-.8, .8):
        for sy in (3.55, 4.25):
            box('pied', (sx, sy, .38), (.08, .08, .76), M['bois'])
    box('journal', (-.2, 3.8, .83), (.5, .36, .03), M['cuir'], rot=(0, 0, .1))
    box('page_j', (-.2, 3.78, .85), (.44, .3, .01), M['papier'], rot=(0, 0, .1))
    cyl('encrier', (.35, 3.75, .86), .05, .1, M['suie'], 16)
    box('plume', (.42, 3.72, .97), (.01, .01, .25), M['papier'], rot=(.3, .4, 0))
    candle(.7, 4.0, .82, .2)
    for i in range(4):
        box('livre_pile', (-.7, 4.05, .85 + i * .06), (.3, .22, .055), BOOK_M[i], rot=(0, 0, random.uniform(-.2, .2)))
    # fauteuil derrière la table
    box('assise', (0, 4.75, .45), (.7, .6, .15), M['cuir'])
    box('dossier', (0, 5.05, .95), (.7, .12, .9), M['cuir'])
    # globe sur pied
    cyl('pied_globe', (-2.0, 4.4, .45), .05, .9, M['bois'], 12)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.32, location=(-2.0, 4.4, 1.2), segments=48, ring_count=24)
    g = bpy.context.active_object; g.data.materials.append(M['papier']); bpy.ops.object.shade_smooth()
    torus('meridien_globe', (-2.0, 4.4, 1.2), .36, .02, M['or'], rot=(math.pi / 2, 0, .4))
    # étagère basse
    bookcase(-2.75, -1.6, BACK - .45, 0, 1.6, 3)
    light('lampe', (0, 3.6, 1.6), 30)
    carpet()


def room_salon():
    """Salon des Voyageurs : cheminée allumée, fauteuils, table basse, tableau de liège couvert de lettres."""
    shell()
    # cheminée : manteau de pierre, foyer sombre, feu
    box('manteau_g', (-.85, BACK - .35, .8), (.35, .7, 1.6), M['pierre_s'])
    box('manteau_d', (.85, BACK - .35, .8), (.35, .7, 1.6), M['pierre_s'])
    box('linteau', (0, BACK - .35, 1.75), (2.2, .75, .35), M['pierre_s'])
    box('tablette', (0, BACK - .55, 1.97), (2.5, .5, .1), M['bois'])
    box('foyer', (0, BACK - .1, .7), (1.35, .3, 1.4), M['suie'])
    box('atre', (0, BACK - .5, .04), (2.4, 1.0, .08), M['pierre_s'])
    for k in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.1, .2), location=(random.uniform(-.35, .35), BACK - .35, .25 + random.uniform(0, .25)))
        f = bpy.context.active_object; f.scale = (1, .6, 1.8); f.data.materials.append(M['feu'])
    box('buches', (0, BACK - .35, .14), (.8, .2, .14), M['braise'])
    light('feu', (0, BACK - .9, .6), 220, (1, .45, .15), 'POINT', .4)
    for x in (-.9, -.6, .7, 1.0):
        candle(x, BACK - .55, 2.02, .18, .9)
    box('hotte', (0, BACK - .3, 3.6), (1.6, .5, 3.2), M['pierre'])
    # tableau de liège couvert de lettres
    box('liege', (0, BACK - .6, 3.2), (1.5, .04, 1.0), M['liege'])
    for k in range(14):
        x = random.uniform(-.6, .6); z = 3.2 + random.uniform(-.38, .38)
        box('lettre', (x, BACK - .63, z), (random.uniform(.14, .24), .01, random.uniform(.12, .2)), M['papier'], rot=(0, random.uniform(-.25, .25), 0))
    # fauteuils face au feu
    for sx in (-1, 1):
        x = sx * 1.45
        box('assise', (x, 3.9, .42), (.8, .75, .25), M['cuir'], rot=(0, 0, sx * -.5))
        box('dossier', (x + sx * .22, 4.1 - .15, .95), (.8, .18, .85), M['cuir'], rot=(0, 0, sx * -.5))
        box('accoudoir', (x, 3.9, .62), (.9, .16, .2), M['cuir'], rot=(0, 0, sx * -.5 + math.pi / 2))
    # table basse + tasses
    cyl('table_basse', (0, 3.6, .42), .45, .06, M['bois'], 32)
    cyl('pied_table', (0, 3.6, .2), .07, .4, M['bois'], 12)
    for x in (-.15, .18):
        cyl('tasse', (x, 3.55, .5), .045, .07, M['bougie'], 16)
    # lanternes murales
    for x in (-2.6, 2.6):
        box('lanterne', (x, BACK - .25, 2.6), (.18, .18, .3), M['or'])
        light('lanterne_l', (x, BACK - .5, 2.6), 40)
    carpet()


ROOMS = {'galerie': room_galerie, 'bibliotheque': room_bibliotheque, 'hall': room_hall, 'bureau': room_bureau, 'salon': room_salon}
if ROOM != 'hall':
    # bookcase/pillar/banner sont définis dans la salle du Hall : on les récupère sans construire le Hall
    defs = {}
    for name in ('bookcase', 'pillar', 'banner'):
        i = HALL.index(f'def {name}(')
        j = HALL.index('\n\n', i)
        exec(compile(HALL[i:j], f'hall_3d.py ({name})', 'exec'), globals())
ROOMS[ROOM]()

scn.render.engine = 'CYCLES'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 6; scn.cycles.volume_bounces = 1
if DEVICE == 'gpu':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scn.cycles.device = 'GPU'
scn.render.resolution_x, scn.render.resolution_y = 768, 1344
scn.render.image_settings.file_format = 'PNG'
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'
scn.view_settings.exposure = .6
scn.render.filepath = f'{OUT}/{ROOM}.png'
bpy.ops.render.render(write_still=True)
print('FINI', ROOM)
