"""Rendu de la plume de lecture (mode papier) depuis un modèle Meshy .glb, fond transparent.
La plume est posée en diagonale : pointe en bas à gauche, barbes vers le haut à droite.
usage : blender -b -P plume_render.py -- <plume.glb> <sortie.png> [taille=320]
Écrit aussi <sortie>.json avec la position de la pointe (en fraction de l'image) pour l'ancrer au texte."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT = argv[0], argv[1]
SIZE = int(argv[2]) if len(argv) > 2 else 320

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
pts = np.array([list(o.matrix_world @ v.co) for o in meshes for v in o.data.vertices])
c = pts.mean(0)
# Axes principaux : a1 = longueur de la plume, a3 = épaisseur (normale du plan des barbes)
_, _, vt = np.linalg.svd(pts - c, full_matrices=False)
a1, a2, a3 = vt[0], vt[1], vt[2]
t = (pts - c) @ a1
w = np.abs((pts - c) @ a2)
lo, hi = t.min(), t.max(); L = hi - lo
# La pointe = l'extrémité la plus fine (barbes absentes près du bec)
thin_lo = np.percentile(w[t < lo + .12 * L], 90); thin_hi = np.percentile(w[t > hi - .12 * L], 90)
if thin_hi < thin_lo: a1 = -a1; t = -t; lo, hi = -hi, -lo
nib = c + a1 * lo
# Repère : x = a1 (pointe → barbes), y = a2, z = a3 ; puis rotation de 45° dans le plan image
R = Matrix([list(a1), list(np.cross(a3, a1)), list(a3)])          # lignes = nouveaux axes
if R.determinant() < 0: R[2] = -R[2]
rot45 = Matrix.Rotation(math.radians(48), 3, 'Z')
M = (rot45 @ R).to_4x4() @ Matrix.Translation(Vector(-c))
for o in meshes:
    o.matrix_world = M @ o.matrix_world
P = np.array([list(M @ Vector(p)) for p in pts]); nibP = M @ Vector(nib)
xmin, ymin = P[:, 0].min(), P[:, 1].min(); xmax, ymax = P[:, 0].max(), P[:, 1].max()
span = max(xmax - xmin, ymax - ymin) * 1.06
cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
cam.data.type = 'ORTHO'; cam.data.ortho_scale = span
cam.location = (cx, cy, 10); bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
# Lumière chaude de bougie à gauche + contre-jour doré
for name, loc, e, col in [('key', (-3, -1, 4), 600, (1, .82, .6)), ('rim', (3, 3, 2), 400, (1, .9, .65)), ('fill', (0, -4, 6), 150, (.75, .8, 1))]:
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA'))
    l.data.energy = e; l.data.color = col; l.data.size = 3
    l.location = loc; l.rotation_euler = (Vector((cx, cy, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(l)
# Matière : moins de brillant plastique (style encre)
for m in bpy.data.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b:
        if not b.inputs['Roughness'].is_linked: b.inputs['Roughness'].default_value = .6
        if b.inputs['Metallic'].is_linked or b.inputs['Metallic'].default_value > .5: pass
        else: b.inputs['Roughness'].default_value = max(.55, b.inputs['Roughness'].default_value)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
import os
sc.view_settings.exposure = float(os.environ.get('EXPO', '0'))   # plume claire : -0.7 pour garder le détail des barbes
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
fx = .5 + (nibP.x - cx) / span; fy = .5 - (nibP.y - cy) / span
json.dump({'nib': [round(fx, 4), round(fy, 4)], 'size': SIZE}, open(OUT + '.json', 'w'))
print('PLUME', OUT, fx, fy)
