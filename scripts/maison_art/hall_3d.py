"""Essai « pièce 3D » du Hall (alternative aux décors générés par IA) — Blender, scène 100 % procédurale.
usage: blender -b --factory-startup -P hall_3d.py -- <sortie_dossier> [échantillons] [cpu|gpu]
Rend deux calques pour la profondeur au glissement :
  hall3d_fond.png   — la salle (opaque)
  hall3d_avant.png  — le premier plan (arche, livres, fougère) sur fond transparent
Repère : caméra à hauteur d'œil, face au mur du fond (axe +Y), z vers le haut, unités = mètres."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else '/tmp/hall3d'
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
DEVICE = argv[2] if len(argv) > 2 else 'cpu'
os.makedirs(OUT, exist_ok=True)
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene


# ── Matériaux ──────────────────────────────────────────────────
def mat(name, color, rough=.6, metal=0., emit=None, strength=0., noise=0., bump=0., scale=8.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if emit:
        bs.inputs['Emission Color'].default_value = (*emit, 1)
        bs.inputs['Emission Strength'].default_value = strength
    if noise or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        if noise:
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
            mix.inputs['Factor'].default_value = noise
            mix.inputs[6].default_value = (*color, 1)
            mix.inputs[7].default_value = (color[0] * .55, color[1] * .55, color[2] * .55, 1)
            nt.links.new(nz.outputs['Fac'], mix.inputs['Factor'])
            nt.links.new(mix.outputs[2], bs.inputs['Base Color'])
        if bump:
            b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
            nt.links.new(nz.outputs['Fac'], b.inputs['Height'])
            nt.links.new(b.outputs['Normal'], bs.inputs['Normal'])
    return m


def stone_mat():
    """Pierre claire en blocs (texture de briques procédurale)."""
    m = bpy.data.materials.new('pierre'); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = .75; br.inputs['Mortar Size'].default_value = .008
    br.inputs['Color1'].default_value = (.36, .30, .25, 1); br.inputs['Color2'].default_value = (.31, .26, .21, 1)
    br.inputs['Mortar'].default_value = (.22, .18, .15, 1)
    br.offset = .5; br.squash = 1.0
    # coordonnées : plan XZ du mur
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); com = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nt.links.new(sep.outputs['X'], com.inputs['X']); nt.links.new(sep.outputs['Z'], com.inputs['Y']); nt.links.new(sep.outputs['Y'], com.inputs['Z'])
    nt.links.new(com.outputs[0], br.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = .55
    nt.links.new(br.outputs['Color'], mix.inputs[6]); nt.links.new(nz.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], bs.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35
    nt.links.new(br.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = .85
    return m


M = {
    'pierre': stone_mat(),
    'pierre_s': mat('pierre_sombre', (.20, .16, .14), .8, noise=.5, bump=.2, scale=10),
    'bois': mat('bois', (.16, .08, .04), .45, noise=.6, bump=.15, scale=30),
    'sol': mat('sol', (.16, .13, .12), .12, noise=.5, scale=2.5),
    'rouge': mat('rouge', (.34, .03, .04), .8, noise=.2, scale=40),
    'or': mat('or', (.85, .62, .28), .28, metal=1.),
    'bougie': mat('cire', (.85, .80, .68), .5),
    'flamme': mat('flamme', (1, .7, .3), 1., emit=(1, .62, .25), strength=40),
    'vitrail': mat('vitrail', (1, .7, .35), .2, emit=(1, .5, .18), strength=1.1, noise=.6, scale=6),
    'rosace': mat('rosace', (.9, .45, .5), .2, emit=(.9, .32, .3), strength=1.3),
    'orbe': mat('orbe', (1, .8, .5), .2, emit=(1, .78, .45), strength=25),
    'feuille': mat('feuille', (.05, .12, .04), .6),
}
BOOK_COLS = [(.30, .05, .06), (.06, .16, .16), (.32, .22, .08), (.14, .08, .20), (.24, .10, .06), (.10, .07, .05), (.20, .16, .10)]
BOOK_M = [mat(f'livre{i}', c, .55, noise=.15, scale=60) for i, c in enumerate(BOOK_COLS)]

COL_AVANT = bpy.data.collections.new('avant'); scn.collection.children.link(COL_AVANT)


def link(o, front=False):
    (COL_AVANT if front else scn.collection).objects.link(o)
    return o


def box(name, loc, size, m, front=False, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = size; o.rotation_euler = rot
    me.materials.append(m); return link(o, front)


def cyl(name, loc, r, h, m, verts=32, front=False, rot=(0, 0, 0), r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    me.materials.append(m); return link(o, front)


def torus(name, loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o


def arch_outline(x0, x1, zs, r=None, n=24):
    """Points (x, z) d'un arc brisé de x0 à x1 posé à zs."""
    span = x1 - x0; r = r or span; cx = (x0 + x1) / 2
    c1 = x0 + r          # centre de l'arc gauche
    a_end = math.acos((cx - c1) / r)
    angles = [math.pi - t * (math.pi - a_end) / n for t in range(n + 1)]     # de x0 jusqu'au sommet
    pts = [(c1 + r * math.cos(a), zs + r * math.sin(a)) for a in angles]
    pts2 = [(2 * cx - x, z) for x, z in reversed(pts[:-1])]
    return pts + pts2


def wall_with_holes(name, y, x0, x1, z0, z1, holes, m, thick=.3, front=False):
    """Mur plein (plan XZ, profondeur y → y + thick) percé de trous (listes de points (x, z)),
    par soustraction booléenne d'un prisme par trou (fiable quelle que soit la taille du trou)."""
    wall = box(name, ((x0 + x1) / 2, y + thick / 2, (z0 + z1) / 2), (x1 - x0, thick, z1 - z0), m, front)
    for k, h in enumerate(holes):
        me = bpy.data.meshes.new(f'{name}_trou{k}'); bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((x, -.5, z)) for x, z in h])
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += thick + 1
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        cut = bpy.data.objects.new(f'{name}_trou{k}', me); cut.location = (0, y, 0)
        scn.collection.objects.link(cut)
        mod = wall.modifiers.new(f'trou{k}', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cut
        bpy.context.view_layer.objects.active = wall
        with bpy.context.temp_override(object=wall, active_object=wall):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut)
    return wall


def pane(name, pts, y, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, 0, z)) for x, z in pts]); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = (0, y, 0); me.materials.append(m); return link(o)


def candle(x, y, z, h=.22, s=1., front=False):
    cyl('cire', (x, y, z + h / 2), .03 * s, h, M['bougie'], 16, front)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.022 * s, location=(x, y, z + h + .035 * s), segments=16, ring_count=8)
    f = bpy.context.active_object; f.scale = (1, 1, 2.1); f.data.materials.append(M['flamme'])
    if front: scn.collection.objects.unlink(f); COL_AVANT.objects.link(f)
    L = bpy.data.lights.new('feu', 'POINT'); L.energy = 18 * s; L.color = (1, .62, .3); L.shadow_soft_size = .05
    lo = bpy.data.objects.new('feu', L); lo.location = (x, y - .05, z + h + .1)
    link(lo, False)


# ── La salle ───────────────────────────────────────────────────
BACK = 6.0           # mur du fond (y)
W = 4.4              # demi-largeur visible
# sol
box('sol', (0, 2.5, -.05), (14, 12, .1), M['sol'])
# mur du fond percé : grande fenêtre en arc brisé + rosace
win = [(-.75, .9)] + arch_outline(-.75, .75, 3.6) + [(.75, .9)]
rose = [(math.cos(t / 32 * 2 * math.pi) * .55, 5.25 + math.sin(t / 32 * 2 * math.pi) * .55) for t in range(32)]
wall_with_holes('mur_fond', BACK, -7, 7, 0, 9, [win, rose], M['pierre'], .45)
pane('vitrail', win, BACK + .2, M['vitrail'])
pane('rosace', rose, BACK + .2, M['rosace'])
# résille de la fenêtre et de la rosace
for x in (-.375, 0, .375):
    box('meneau', (x, BACK - .02, 2.6), (.05, .08, 3.4), M['pierre_s'])
for z in (1.6, 2.4, 3.2):
    box('traverse', (0, BACK - .02, z), (1.5, .08, .05), M['pierre_s'])
for k in range(8):
    a = k * math.pi / 4
    box('rayon', (math.cos(a) * .3, BACK - .02, 5.25 + math.sin(a) * .3), (.6, .06, .04), M['pierre_s'], rot=(0, -a, 0))
torus('anneau', (0, BACK - .02, 5.25), .22, .03, M['pierre_s'], rot=(math.pi / 2, 0, 0))
# appui de fenêtre
box('appui', (0, BACK - .2, .85), (1.8, .4, .12), M['pierre_s'])

# bibliothèques de part et d'autre de la fenêtre
def bookcase(x0, x1, y, z0=0, z1=3.4, rows=6):
    w = x1 - x0; cxm = (x0 + x1) / 2
    box('caisson', (cxm, y + .2, (z0 + z1) / 2), (w + .12, .4, z1 - z0), M['bois'])
    box('corniche', (cxm, y - .02, z1 + .08), (w + .3, .5, .16), M['bois'])
    rh = (z1 - z0 - .1) / rows
    for r in range(rows):
        zb = z0 + .08 + r * rh
        box('etagere', (cxm, y - .03, zb), (w, .36, .035), M['bois'])
        x = x0 + .02
        while x < x1 - .05:
            bw = random.choice([.035, .04, .05, .06, .07])
            bh = rh * random.uniform(.6, .88)
            if x + bw > x1 - .02: break
            lean = random.random() < .07
            o = box('livre', (x + bw / 2, y - .02, zb + .02 + bh / 2), (bw, .24 * random.uniform(.8, 1), bh), random.choice(BOOK_M),
                    rot=(0, math.radians(12) if lean else 0, 0))
            x += bw + (.05 if lean else random.choice([0, .003, .006]))
    for sx in (x0 - .04, x1 + .04):
        box('montant', (sx, y - .02, (z0 + z1) / 2), (.08, .45, z1 - z0), M['bois'])

bookcase(-2.75, -1.05, BACK - .45)
bookcase(1.05, 2.75, BACK - .45)

# piliers + voûte
def pillar(x, y, h=6.5):
    cyl('fut', (x, y, h / 2), .28, h, M['pierre_s'], 40)
    box('base', (x, y, .15), (.8, .8, .3), M['pierre_s'])
    box('chapiteau', (x, y, h - .1), (.75, .75, .25), M['pierre_s'])
    for k in range(8):
        a = k * math.pi / 4
        cyl('cannelure', (x + math.cos(a) * .27, y + math.sin(a) * .27, h / 2), .045, h - .6, M['pierre_s'], 10)

for x in (-1.75, 1.75):
    pillar(x, 3.9, 6.0)
arc = [(-1.75, 5.9)] + arch_outline(-1.75, 1.75, 5.9, 2.3) + [(1.75, 5.9)]
outer = [(x * 1.07, z + .35) for x, z in arc]
# bandeau de l'arc (anneau entre deux arcs)
me = bpy.data.meshes.new('arc'); bm = bmesh.new()
a1 = [bm.verts.new((x, 0, z)) for x, z in arc[1:-1]]; a2 = [bm.verts.new((x, 0, z)) for x, z in outer[1:-1]]
for i in range(len(a1) - 1): bm.faces.new((a1[i], a1[i + 1], a2[i + 1], a2[i]))
ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += .6
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('arc', me); o.location = (0, 3.6, 0); me.materials.append(M['pierre_s']); link(o)
# murs latéraux (fermer la salle)
box('mur_g', (-4.6, 3, 4), (.4, 8, 8), M['pierre'])
box('mur_d', (4.6, 3, 4), (.4, 8, 8), M['pierre'])
box('plafond', (0, 3, 9), (10, 8, .3), M['pierre_s'])

# bannières rouges à plume d'or
def banner(x, y, z_top=6.0, h=2.4, w=.62):
    me = bpy.data.meshes.new('banniere'); bm = bmesh.new()
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, -h), (0, -h + .28), (-w / 2, -h)]
    bm.faces.new([bm.verts.new((px, 0, pz)) for px, pz in pts])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('banniere', me); o.location = (x, y, z_top); me.materials.append(M['rouge']); link(o)
    sol = o.modifiers.new('ep', 'SOLIDIFY'); sol.thickness = .015
    box('tringle', (x, y, z_top + .03), (w + .2, .04, .04), M['or'])
    # plume (losange allongé doré, légèrement devant)
    me2 = bpy.data.meshes.new('plume'); bm = bmesh.new()
    pp = [(0, .42), (.11, .05), (.02, -.38), (-.02, -.38), (-.11, .05)]
    bm.faces.new([bm.verts.new((px, 0, pz)) for px, pz in pp]); bm.to_mesh(me2); bm.free()
    p = bpy.data.objects.new('plume', me2); p.location = (x, y - .02, z_top - h / 2 + .1); me2.materials.append(M['or']); link(p)

banner(-1.95, BACK - .9, 5.6)
banner(1.95, BACK - .9, 5.6)

# appliques sur les piliers
for x in (-1.75, 1.75):
    d = 1 if x < 0 else -1
    box('bras', (x + .3 * d, 3.6, 2.5), (.3, .06, .06), M['or'])
    cyl('coupelle', (x + .45 * d, 3.6, 2.55), .07, .04, M['or'], 20)
    candle(x + .45 * d, 3.6, 2.57, .2)
# bougies sur l'appui de fenêtre et sur les bibliothèques
for x, h in ((-.6, .18), (-.45, .28), (.5, .22), (.65, .15)):
    candle(x, BACK - .25, .91, h, .9)
for x in (-2.3, -1.5, 1.4, 2.4):
    candle(x, BACK - .55, 3.58, .16, .8)

# tapis + médaillon au sol
cyl('medaillon', (0, 3.2, .005), 1.6, .01, M['rouge'], 64)
torus('medaillon_or', (0, 3.2, .012), 1.3, .025, M['or'])
torus('medaillon_or2', (0, 3.2, .012), .7, .02, M['or'])
cyl('medaillon_c', (0, 3.2, .008), .7, .012, M['pierre_s'], 64)
box('tapis', (0, .6, .006), (1.1, 4.4, .012), M['rouge'])

# sphère armillaire sur piédestal
cyl('socle', (0, 3.2, .1), .45, .2, M['pierre_s'], 32)
cyl('colonne', (0, 3.2, .75), .14, 1.1, M['pierre_s'], 24, r2=.1)
cyl('vasque', (0, 3.2, 1.35), .1, .1, M['pierre_s'], 24, r2=.3)
cyl('tige', (0, 3.2, 1.6), .025, .4, M['or'], 12)
SZ = 2.05
torus('meridien', (0, 3.2, SZ), .42, .022, M['or'], rot=(0, 0, math.radians(20)))
torus('meridien2', (0, 3.2, SZ), .42, .02, M['or'], rot=(math.pi / 2, 0, math.radians(-30)))
torus('equateur', (0, 3.2, SZ), .42, .02, M['or'], rot=(math.radians(70), math.radians(20), 0))
torus('ecliptique', (0, 3.2, SZ), .36, .015, M['or'], rot=(math.radians(20), math.radians(-60), 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(0, 3.2, SZ), segments=32, ring_count=16)
orb = bpy.context.active_object; orb.data.materials.append(M['orbe']); bpy.ops.object.shade_smooth()
Lo = bpy.data.lights.new('orbe', 'POINT'); Lo.energy = 60; Lo.color = (1, .7, .4); Lo.shadow_soft_size = .1
lo = bpy.data.objects.new('orbe_l', Lo); lo.location = (0, 3.1, SZ); link(lo)

# ── Premier plan (calque à part) ───────────────────────────────
fr = [(-.82, -1)] + arch_outline(-.82, .82, 2.2, 1.25) + [(.82, -1)]
wall_with_holes('arche_avant', -.6, -6, 6, -1.5, 9, [fr], M['pierre_s'], .4, front=True)
# pile de livres + bougie (bas gauche), fougère en pot (bas droite)
z = 0
for i, (w, h) in enumerate([(.42, .09), (.36, .08), (.39, .085), (.3, .07)]):
    box('pile', (-.62 + random.uniform(-.02, .02), -.95, z + h / 2), (w * .6, .2, h * .7), BOOK_M[i], front=True, rot=(0, 0, random.uniform(-.15, .15)))
    z += h * .7
candle(-.62, -.95, z, .2, 1.0, front=True)
cyl('pot', (.66, -.95, .12), .11, .24, M['pierre_s'], 24, front=True, r2=.14)
for k in range(11):
    a = k / 11 * 2 * math.pi
    L = random.uniform(.3, .48)
    me = bpy.data.meshes.new('fronde'); bm = bmesh.new()
    pts = []
    for t in range(9):
        u = t / 8; wdt = .07 * math.sin(math.pi * u)
        pts.append((u * L, wdt, u * L * .9 - (u * u) * L * .7))
    vs = [bm.verts.new((x, y, zz)) for x, y, zz in pts] + [bm.verts.new((x, -y, zz)) for x, y, zz in reversed(pts)]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('fronde', me); o.location = (.66, -.95, .24); o.rotation_euler = (0, 0, a)
    me.materials.append(M['feuille']); COL_AVANT.objects.link(o)

# ── Lumière d'ambiance : lumière chaude par la fenêtre + appoint froid ──
sun = bpy.data.lights.new('fenetre', 'SPOT'); sun.energy = 2500; sun.spot_size = math.radians(40); sun.shadow_soft_size = .3; sun.color = (1, .72, .42)
s = bpy.data.objects.new('fenetre_l', sun); s.location = (0, BACK + 2.5, 4.2); s.rotation_euler = (math.radians(-65), 0, 0); link(s)
fill = bpy.data.lights.new('appoint', 'AREA'); fill.energy = 45; fill.size = 4; fill.color = (.55, .6, .85)
f = bpy.data.objects.new('appoint_l', fill); f.location = (0, -1.5, 4.5); f.rotation_euler = (math.radians(70), 0, 0); link(f)
w = bpy.data.worlds.new('monde'); scn.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (.01, .008, .012, 1)
# brume légère pour les rayons
vol = bpy.data.materials.new('brume'); vol.use_nodes = True
nt = vol.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
pv = nt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = .035
nt.links.new(pv.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
box('brume', (0, 3, 4), (9, 7, 8.5), vol)

# ── Caméra (portrait, comme une zone de la fresque) ────────────
cam = bpy.data.cameras.new('cam'); cam.lens = 22; cam.sensor_fit = 'VERTICAL'
c = bpy.data.objects.new('cam', cam); c.location = (0, -3.2, 1.65); c.rotation_euler = (math.radians(90 + 4), 0, 0); link(c)
scn.camera = c

# ── Rendu ──────────────────────────────────────────────────────
scn.render.engine = 'CYCLES'
scn.cycles.samples = SAMPLES; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 6; scn.cycles.volume_bounces = 1
if DEVICE == 'gpu':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scn.cycles.device = 'GPU'
scn.render.resolution_x, scn.render.resolution_y = 1080, 1890
scn.render.image_settings.file_format = 'PNG'
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'
scn.view_settings.exposure = .6

# Calque 1 : la salle sans le premier plan
COL_AVANT.hide_render = True
scn.render.film_transparent = False
scn.render.filepath = f'{OUT}/hall3d_fond.png'
bpy.ops.render.render(write_still=True)
# Calque 2 : premier plan seul (le reste masqué mais éclaire toujours)
COL_AVANT.hide_render = False
for o in scn.collection.objects:
    if o.name.startswith('brume'): o.hide_render = True          # la brume resterait visible dans l'arche
    elif o.type == 'MESH': o.is_holdout = True
scn.render.film_transparent = True
scn.render.filepath = f'{OUT}/hall3d_avant.png'
bpy.ops.render.render(write_still=True)
print('FINI')
