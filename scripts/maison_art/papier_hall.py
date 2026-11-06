"""Essai « papier découpé » du Hall (alternative aux décors générés par IA).
Dessiné en code : 5 plans de papier (SVG) + lueurs de bougies + grain de papier.
usage: python3 -I papier_hall.py <racine du dépôt>
  → papier.js (window.SFPapier.hall = HTML des plans) + assets/maison/papier/grain.png
Repère : viewBox 600 x 1050 (une zone portrait), l'essentiel entre x = 80 et 520 ;
les plans débordent de -200 à 800 pour la profondeur au glissement."""
import json, math, os, random, sys
from PIL import Image

ROOT = sys.argv[1]
random.seed(7)
CX = 300
VB = 'viewBox="0 0 600 1050" preserveAspectRatio="xMidYMid slice"'

# Papiers (du fond vers l'avant : de plus en plus sombre, lumière dans le dos)
SKY_T, SKY_B = '#1d1428', '#3a2436'
WALL = '#4a2d3b'
SHELF = '#3a2230'
L2 = '#2a1922'
L3 = '#1f131a'
FRONT = '#110b12'
GOLD = '#d8b878'
RED = '#8e2734'
BOOKS = ['#6b2a35', '#2f4a4a', '#6d5530', '#3d2a4a', '#5a2e2a', '#2b1a24', '#4e3a28']


def arch(x0, x1, ys, r=None):
    """Arc brisé de x0 à x1 posé à la hauteur ys (r = rayon, par défaut arc équilatéral)."""
    span = x1 - x0
    r = r or span
    cx = (x0 + x1) / 2
    dx = cx - (x0 + r)
    top = ys - math.sqrt(r * r - dx * dx)
    return f'L{x0},{ys} A{r},{r} 0 0 1 {cx:.1f},{top:.1f} A{r},{r} 0 0 1 {x1},{ys}', top


def window_path(x0, x1, ys, yb, r=None):
    a, _ = arch(x0, x1, ys, r)
    return f'M{x0},{yb} {a} L{x1},{yb} Z'


def flame(x, y, s=1.0):
    return (f'<path d="M{x},{y - 16 * s} C{x + 6 * s},{y - 7 * s} {x + 5 * s},{y} {x},{y} '
            f'C{x - 5 * s},{y} {x - 6 * s},{y - 7 * s} {x},{y - 16 * s} Z" fill="#ffd27a"/>'
            f'<path d="M{x},{y - 9 * s} C{x + 2.5 * s},{y - 4 * s} {x + 2 * s},{y} {x},{y} '
            f'C{x - 2 * s},{y} {x - 2.5 * s},{y - 4 * s} {x},{y - 9 * s} Z" fill="#fff4d6"/>')


def candle(x, ybase, h=26, s=1.0):
    return (f'<rect x="{x - 4 * s}" y="{ybase - h}" width="{8 * s}" height="{h}" rx="1.5" fill="#e9dcc0"/>'
            + flame(x, ybase - h - 2, s))


def feather(x, y, s=1.0):
    """Plume dorée (emblème des bannières)."""
    return (f'<path d="M{x},{y - 34 * s} C{x + 14 * s},{y - 20 * s} {x + 12 * s},{y + 6 * s} {x + 2 * s},{y + 22 * s} '
            f'L{x - 1 * s},{y + 30 * s} L{x - 1 * s},{y + 20 * s} C{x - 12 * s},{y + 4 * s} {x - 10 * s},{y - 20 * s} {x},{y - 34 * s} Z" '
            f'fill="{GOLD}"/><path d="M{x},{y - 30 * s} L{x - 0.5 * s},{y + 26 * s}" stroke="{RED}" stroke-width="{1.6 * s}"/>')


def bookshelf(x0, x1, y0, y1, rows=5):
    out = [f'<rect x="{x0 - 8}" y="{y0 - 14}" width="{x1 - x0 + 16}" height="{y1 - y0 + 20}" fill="{SHELF}"/>']
    rh = (y1 - y0) / rows
    for r in range(rows):
        yb = y0 + (r + 1) * rh
        x = x0
        while x < x1 - 6:
            w = random.choice([7, 8, 9, 10, 12, 14])
            h = rh * random.uniform(.62, .9)
            if x + w > x1: break
            lean = random.random() < .08
            col = random.choice(BOOKS)
            if lean:
                out.append(f'<rect x="{x}" y="{yb - h}" width="{w}" height="{h}" fill="{col}" transform="rotate(-12 {x + w} {yb})"/>')
                x += w + 6
            else:
                out.append(f'<rect x="{x}" y="{yb - h}" width="{w}" height="{h}" fill="{col}"/>')
                if random.random() < .35:
                    out.append(f'<rect x="{x}" y="{yb - h * .78}" width="{w}" height="2" fill="{GOLD}" opacity=".55"/>')
                x += w + random.choice([0, 0, 1, 2])
        out.append(f'<rect x="{x0 - 8}" y="{yb - 2}" width="{x1 - x0 + 16}" height="7" fill="{L2}"/>')
    return ''.join(out)


def svg(body, defs=''):
    return f'<svg {VB} overflow="visible" aria-hidden="true"><defs>{defs}</defs>{body}</svg>'


# ── Plan 0 : fond (voûte sombre, lueur chaude) ─────────────────
p0 = svg(
    f'<rect x="-200" y="0" width="1000" height="1050" fill="url(#pg0)"/>'
    f'<ellipse cx="{CX}" cy="520" rx="420" ry="460" fill="url(#pg0g)"/>',
    f'<linearGradient id="pg0" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY_T}"/><stop offset="1" stop-color="{SKY_B}"/></linearGradient>'
    f'<radialGradient id="pg0g"><stop offset="0" stop-color="#ffb35c" stop-opacity=".35"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>')

# ── Plan 1 : mur du fond (vitrail, rosace, bibliothèques, sol) ──
WX0, WX1, WYS, WYB = 245, 355, 470, 770
RY, RR = 300, 42
win = window_path(WX0, WX1, WYS, WYB)
lattice = []
for i in range(1, 4):
    x = WX0 + i * (WX1 - WX0) / 4
    lattice.append(f'<path d="M{x},{WYB} L{x},{WYS - 30}" stroke="{WALL}" stroke-width="5"/>')
for y in range(int(WYS) + 40, WYB, 62):
    lattice.append(f'<path d="M{WX0},{y} L{WX1},{y}" stroke="{WALL}" stroke-width="5"/>')
rose = [f'<circle cx="{CX}" cy="{RY}" r="{RR}" fill="url(#pg1r)"/>',
        f'<circle cx="{CX}" cy="{RY}" r="{RR * .42}" fill="none" stroke="{WALL}" stroke-width="5"/>']
for k in range(8):
    a = k * math.pi / 4
    rose.append(f'<path d="M{CX + math.cos(a) * RR * .42:.1f},{RY + math.sin(a) * RR * .42:.1f} '
                f'L{CX + math.cos(a) * RR:.1f},{RY + math.sin(a) * RR:.1f}" stroke="{WALL}" stroke-width="4.5"/>')
wall = (f'<path fill-rule="evenodd" fill="{WALL}" d="M-200,150 H800 V870 H-200 Z '
        f'{win} M{CX + RR},{RY} A{RR},{RR} 0 1 0 {CX - RR},{RY} A{RR},{RR} 0 1 0 {CX + RR},{RY} Z"/>')
frame_w = f'<path d="{win}" fill="none" stroke="{SHELF}" stroke-width="10"/>'
floor = (f'<rect x="-200" y="860" width="1000" height="190" fill="url(#pg1f)"/>'
         f'<path d="M262,1050 L286,905 L314,905 L338,1050 Z" fill="{RED}"/>'
         f'<ellipse cx="{CX}" cy="955" rx="190" ry="44" fill="{RED}"/>'
         f'<ellipse cx="{CX}" cy="955" rx="150" ry="33" fill="none" stroke="{GOLD}" stroke-width="3"/>'
         f'<ellipse cx="{CX}" cy="955" rx="92" ry="20" fill="{L2}"/>'
         + ''.join(f'<path d="M{CX},{955} L{CX + math.cos(k * math.pi / 8) * 150:.1f},{955 + math.sin(k * math.pi / 8) * 33:.1f}" '
                   f'stroke="{GOLD}" stroke-width="1.6" opacity=".7"/>' for k in range(16))
         + f'<ellipse cx="{CX}" cy="955" rx="40" ry="9" fill="{GOLD}" opacity=".8"/>')
p1 = svg(
    f'<path d="{win}" fill="url(#pg1w)"/>' + ''.join(lattice) + ''.join(rose) + wall + frame_w
    + bookshelf(95, 222, 440, 830) + bookshelf(378, 505, 440, 830) + floor,
    f'<linearGradient id="pg1w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe2a0"/><stop offset=".55" stop-color="#e8a24e"/><stop offset="1" stop-color="#7fb7c4"/></linearGradient>'
    f'<radialGradient id="pg1r"><stop offset="0" stop-color="#fff0c4"/><stop offset=".6" stop-color="#e9a04a"/><stop offset="1" stop-color="#8e3b4a"/></radialGradient>'
    f'<linearGradient id="pg1f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2430"/><stop offset="1" stop-color="#1e1218"/></linearGradient>')

# ── Plan 2 : piliers, voûte, bannières, appliques ──────────────
def pillar(x0, x1):
    return (f'<rect x="{x0}" y="170" width="{x1 - x0}" height="740" fill="{L2}"/>'
            f'<rect x="{x0 - 10}" y="300" width="{x1 - x0 + 20}" height="18" fill="{L2}"/>'
            f'<rect x="{x0 - 14}" y="880" width="{x1 - x0 + 28}" height="30" fill="{L2}"/>'
            f'<rect x="{x0 - 6}" y="860" width="{x1 - x0 + 12}" height="22" fill="{L2}"/>'
            + ''.join(f'<rect x="{x0 + k}" y="330" width="3" height="520" fill="{L3}" opacity=".6"/>' for k in (12, 22, 32)))


def banner(x0, x1, y0, y1):
    m = (x0 + x1) / 2
    return (f'<rect x="{x0 - 6}" y="{y0 - 6}" width="{x1 - x0 + 12}" height="6" fill="{GOLD}"/>'
            f'<path d="M{x0},{y0} H{x1} V{y1} L{m},{y1 - 26} L{x0},{y1} Z" fill="{RED}"/>'
            f'<path d="M{x0 + 5},{y0 + 8} V{y1 - 12}" stroke="{GOLD}" stroke-width="1.5" opacity=".6"/>'
            f'<path d="M{x1 - 5},{y0 + 8} V{y1 - 12}" stroke="{GOLD}" stroke-width="1.5" opacity=".6"/>'
            + feather(m, (y0 + y1) / 2 - 10, .9))


def sconce(x, y, side):
    d = 1 if side == 'l' else -1
    return (f'<path d="M{x},{y + 20} q{18 * d},0 {22 * d},-18 l{6 * d},0 q-2,24 -{28 * d},26 z" fill="{L3}"/>'
            f'<rect x="{x + 18 * d - 9}" y="{y - 4}" width="18" height="6" rx="2" fill="{GOLD}"/>'
            + candle(x + 18 * d, y - 4, 22, .9))


vault, _ = arch(105, 495, 330, 250)
p2 = svg(
    f'<path d="M-200,0 H800 V330 L495,330 {vault.replace("L105,330 ", "")} L105,330 L-200,330 Z" fill="none"/>'
    f'<path d="M105,330 {vault[len("L105,330 "):]}" fill="none" stroke="{L2}" stroke-width="22"/>'
    f'<path d="M-200,0 H800 V160 H-200 Z" fill="{L2}"/>'
    + pillar(55, 105) + pillar(495, 545)
    + f'<rect x="-200" y="170" width="255" height="740" fill="{L2}"/><rect x="545" y="170" width="255" height="740" fill="{L2}"/>'
    + banner(132, 176, 200, 430) + banner(424, 468, 200, 430)
    + sconce(105, 540, 'l') + sconce(495, 540, 'r'))

# ── Plan 3 : sphère armillaire sur son piédestal ───────────────
SX, SY, SR = CX, 600, 60
ped = (f'<path d="M272,905 L328,905 L322,885 L314,880 C306,840 304,790 310,760 C318,745 318,735 308,726 '
       f'L292,726 C282,735 282,745 290,760 C296,790 294,840 286,880 L278,885 Z" fill="{L3}"/>'
       f'<rect x="262" y="898" width="76" height="12" rx="2" fill="{L3}"/>'
       f'<rect x="280" y="{SY + SR + 4}" width="40" height="10" rx="3" fill="{GOLD}"/>'
       f'<path d="M{SX},{SY + SR + 4} L{SX},{726}" stroke="{L3}" stroke-width="10"/>')
sphere = (f'<circle cx="{SX}" cy="{SY}" r="{SR}" fill="none" stroke="{GOLD}" stroke-width="5"/>'
          f'<ellipse cx="{SX}" cy="{SY}" rx="{SR}" ry="{SR * .3}" fill="none" stroke="{GOLD}" stroke-width="4" transform="rotate(-22 {SX} {SY})"/>'
          f'<ellipse cx="{SX}" cy="{SY}" rx="{SR * .3}" ry="{SR}" fill="none" stroke="{GOLD}" stroke-width="4" transform="rotate(28 {SX} {SY})"/>'
          f'<ellipse cx="{SX}" cy="{SY}" rx="{SR}" ry="{SR * .55}" fill="none" stroke="{GOLD}" stroke-width="2.5" opacity=".75" transform="rotate(60 {SX} {SY})"/>'
          f'<path d="M{SX - SR - 12},{SY + 18} L{SX + SR + 12},{SY - 18}" stroke="{GOLD}" stroke-width="3"/>'
          f'<circle cx="{SX}" cy="{SY}" r="13" fill="#ffcf7a"/><circle cx="{SX}" cy="{SY}" r="6" fill="#fff4d6"/>')
p3 = svg(ped + sphere)

# ── Plan 4 : premier plan (grande arche, livres, fougère) ──────
fa, _ = arch(18, 582, 600, 360)
front = f'<path fill-rule="evenodd" fill="{FRONT}" d="M-200,-10 H800 V1060 H-200 Z M18,1060 {fa} L582,1060 Z"/>'
# Pierres de l'arche (joints)
joints = ''.join(f'<path d="M{x},{y} l{d},0" stroke="#000" stroke-width="2" opacity=".45"/>'
                 for x, y, d in [(-10, 700, 28), (-10, 820, 28), (-10, 940, 28), (572, 700, 28), (572, 820, 28), (572, 940, 28)])
books = ''
y = 1050
for w, h, col, dx in [(118, 26, '#3d1e26', 22), (104, 22, '#1f2e30', 30), (110, 24, '#3a2a1a', 18), (86, 20, '#2a1a2e', 34)]:
    y -= h
    books += f'<rect x="{dx}" y="{y}" width="{w}" height="{h}" rx="3" fill="{col}"/><rect x="{dx}" y="{y + h * .4}" width="{w}" height="2" fill="{GOLD}" opacity=".5"/>'
books += candle(80, y, 34, 1.1)
fern = ''
for k in range(9):
    ang = -150 + k * 15
    L = 120 - abs(k - 4) * 9
    x2 = 540 + math.cos(math.radians(ang)) * L
    y2 = 1000 + math.sin(math.radians(ang)) * L
    fern += f'<path d="M540,1000 Q{(540 + x2) / 2 + 8},{(1000 + y2) / 2 - 14} {x2:.1f},{y2:.1f}" stroke="{FRONT}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    for t in range(2, 9):
        px = 540 + (x2 - 540) * t / 9
        py = 1000 + (y2 - 1000) * t / 9
        fern += f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="9" ry="3.5" fill="{FRONT}" transform="rotate({ang + 60} {px:.1f} {py:.1f})"/>'
pot = f'<path d="M505,1000 H575 L566,1050 H514 Z" fill="{FRONT}"/>'
p4 = svg(front + joints + books + fern + pot)

# ── Lueurs (plan à part, sans ombre portée : seules elles s'animent) ──
def glow(x, y, r, cls=''):
    return f'<circle class="pg-glow {cls}" cx="{x}" cy="{y}" r="{r}" fill="url(#pgg)"/>'


glows = svg(
    glow(123, 508, 70, 'a') + glow(477, 508, 70, 'b') + glow(80, y - 42, 80, 'c') + glow(SX, SY, 110, 'd')
    + f'<ellipse class="pg-win" cx="{CX}" cy="560" rx="150" ry="260" fill="url(#pgw)"/>',
    '<radialGradient id="pgg"><stop offset="0" stop-color="#ffd38a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="pgw"><stop offset="0" stop-color="#ffe4a8" stop-opacity=".22"/><stop offset="1" stop-color="#ffe4a8" stop-opacity="0"/></radialGradient>')

layers = [('p0', p0, .62), ('p1', p1, .45), ('p2', p2, .25), ('p3', p3, .12), ('glow', glows, .12), ('p4', p4, -.12)]
html = ''.join(f'<div class="pl pl-{n}" style="--lag:{lag}">{s}</div>' for n, s, lag in layers) + '<div class="pl pl-grain"></div>'

# Grain de papier (petite tuile répétée)
os.makedirs(f'{ROOT}/assets/maison/papier', exist_ok=True)
g = Image.new('L', (160, 160))
g.putdata([max(0, min(255, int(random.gauss(128, 26)))) for _ in range(160 * 160)])
g.convert('RGB').save(f'{ROOT}/assets/maison/papier/grain.png', optimize=True)

with open(f'{ROOT}/papier.js', 'w') as f:
    f.write('/* Généré par scripts/maison_art/papier_hall.py — essai de décor « papier découpé » (Hall). */\n')
    f.write('window.SFPapier = { hall: ' + json.dumps(html, ensure_ascii=False) + ' };\n')
print('ok', len(html), 'octets')
