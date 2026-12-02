#!/usr/bin/env python3
"""Hasilkan gambar tampak dan potongan (SVG) dari data denah di index.html.
Konvensi: x = jarak dari jalan ke barat (m), z = melintang lahan (0 selatan, 10 utara), y = tinggi dari level jalan."""
import json, re, math, sys, os

SRC = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
html = open(SRC, encoding='utf-8').read()
P = json.loads(re.search(r'<script id="plan-data" type="application/json">(.*?)</script>', html, re.S).group(1))
LV = {L['id']: L for L in P['levels']}
WALLH = P['wallH']; T25 = math.tan(math.radians(P['site']['slopeDeg'])); FLAT = P['site']['flat']
ground = lambda x: 0.0 if x <= FLAT else -(x - FLAT) * T25
ZONE = {'carport':'#a9a9a2','publik':'#d5bf94','kerja':'#7fa3bd','keluarga':'#e3d3a6','ibadah':'#8fc2ab','baca':'#b9a6cf','servis':'#b4bbbe','sirkulasi':'#d9d9d1','kamar':'#a9c79f'}

S = 34          # px per meter
M = 70          # margin
INK = '#14211b'; WALL = '#e8e2d4'; CONC = '#b7bab4'; GLASS = '#9cc7d9'; WOOD = '#a87b4f'; ROOF = '#3b464e'; GRASS = '#8fb26b'; EARTH = '#a89377'

def f(v): return f'{v:.1f}'

class View:
    def __init__(self, h0, h1, y0, y1, flip, title, sub, hlab=None):
        self.h0, self.h1, self.y0, self.y1, self.flip = h0, h1, y0, y1, flip
        self.W = int((h1 - h0) * S + 2 * M); self.H = int((y1 - y0) * S + 2 * M + 40)
        self.out = []; self.title = title; self.sub = sub; self.hlab = hlab or ('', '')
    def X(self, a): return M + ((self.h1 - a) if self.flip else (a - self.h0)) * S
    def Y(self, y): return M + 20 + (self.y1 - y) * S
    def rect(self, a0, a1, y0, y1, fill, stroke=INK, sw=1, dash=None, op=None, extra=''):
        xa, xb = sorted((self.X(a0), self.X(a1))); ya, yb = sorted((self.Y(y0), self.Y(y1)))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' fill-opacity="{op}"' if op is not None else ''
        s = f'stroke="{stroke}" stroke-width="{sw}"' if stroke else 'stroke="none"'
        self.out.append(f'<rect x="{f(xa)}" y="{f(ya)}" width="{f(xb-xa)}" height="{f(yb-ya)}" fill="{fill}"{o} {s}{d} {extra}/>')
    def poly(self, pts, fill, stroke=INK, sw=1, op=None, dash=None):
        p = ' '.join(f'{f(self.X(a))},{f(self.Y(y))}' for a, y in pts)
        o = f' fill-opacity="{op}"' if op is not None else ''
        d = f' stroke-dasharray="{dash}"' if dash else ''
        s = f'stroke="{stroke}" stroke-width="{sw}"' if stroke else 'stroke="none"'
        self.out.append(f'<polygon points="{p}" fill="{fill}"{o} {s}{d}/>')
    def line(self, a0, y0, a1, y1, stroke=INK, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.out.append(f'<line x1="{f(self.X(a0))}" y1="{f(self.Y(y0))}" x2="{f(self.X(a1))}" y2="{f(self.Y(y1))}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def text(self, a, y, t, size=12, anchor='middle', fill=INK, weight=400, dx=0, dy=0, rot=None):
        r = f' transform="rotate({rot} {f(self.X(a)+dx)} {f(self.Y(y)+dy)})"' if rot else ''
        self.out.append(f'<text x="{f(self.X(a)+dx)}" y="{f(self.Y(y)+dy)}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}" font-family="DejaVu Sans, Arial, sans-serif"{r}>{t}</text>')
    def raw_text(self, px, py, t, size=12, anchor='start', fill=INK, weight=400):
        self.out.append(f'<text x="{px}" y="{py}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}" font-family="DejaVu Sans, Arial, sans-serif">{t}</text>')
    def levels_guides(self, ys, labels):
        for y, lab in zip(ys, labels):
            self.line(self.h0, y, self.h1, y, stroke='#7a8a82', sw=.7, dash='6 4')
            self.raw_text(8, self.Y(y) - 4, lab, 11, 'start', '#37463f', 600)
    def scalebar(self):
        px = M; py = self.H - 22
        self.out.append(f'<line x1="{px}" y1="{py}" x2="{px+5*S}" y2="{py}" stroke="{INK}" stroke-width="2"/>')
        for i in range(0, 6):
            self.out.append(f'<line x1="{px+i*S}" y1="{py-4}" x2="{px+i*S}" y2="{py+4}" stroke="{INK}" stroke-width="1"/>')
        self.raw_text(px + 5 * S + 10, py + 4, '5 m', 11)
    def save(self, name):
        head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}"><rect width="100%" height="100%" fill="#fbfbf8"/>'
        title = f'<text x="{M}" y="34" font-size="20" font-weight="700" fill="{INK}" font-family="DejaVu Sans, Arial, sans-serif">{self.title}</text><text x="{M}" y="54" font-size="12" fill="#56655d" font-family="DejaVu Sans, Arial, sans-serif">{self.sub}</text>'
        foot = f'<text x="{self.W-12}" y="{self.H-8}" text-anchor="end" font-size="10" fill="#56655d" font-family="DejaVu Sans, Arial, sans-serif">Rumah Lereng 3 Lantai · konsep awal · bukan gambar kerja</text>'
        if self.hlab[0]:
            foot += f'<text x="{M}" y="{M+8}" font-size="11" font-weight="700" fill="#37463f" font-family="DejaVu Sans, Arial, sans-serif">{self.hlab[0]}</text><text x="{self.W-M}" y="{M+8}" text-anchor="end" font-size="11" font-weight="700" fill="#37463f" font-family="DejaVu Sans, Arial, sans-serif">{self.hlab[1]}</text>'
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(head + title + ''.join(self.out) + foot + '</svg>')

RF_Y = 3.05
def rooftop_side(v):
    """Rooftop dilihat dari samping (sumbu x): slab, pagar, gazebo, toren."""
    v.rect(1.9, 24.1, RF_Y, RF_Y + .25, CONC, sw=.8)
    v.rect(1.9, 24.1, RF_Y + .25 + 1.0, RF_Y + .25 + 1.08, '#4b5359', sw=.5)
    for x in [1.95 + k * 2.2 for k in range(11)]: v.line(x, RF_Y + .25, x, RF_Y + 1.33, stroke='#4b5359', sw=.6)
    b = RF_Y + .25
    v.rect(16.3, 19.7, b + 2.5, b + 2.62, WOOD, sw=.6)
    for x in (16.4, 19.6): v.rect(x - .08, x + .08, b, b + 2.5, WOOD, sw=.5)
    v.poly([(16.1, b + 2.62), (19.9, b + 2.62), (18.0, b + 3.72)], '#a3472f', stroke=INK, sw=.7)
    v.rect(22.0, 23.6, b + 2.2, b + 2.28, '#4b5359', sw=.5)
    for x in (22.1, 23.5): v.rect(x - .05, x + .05, b, b + 2.2, '#4b5359', sw=.4)
    v.rect(22.1, 22.9, b + 2.28, b + 3.68, '#2e6f8f', sw=.6); v.rect(22.75, 23.55, b + 2.28, b + 3.68, '#2e6f8f', sw=.6)
    v.rect(3.2, 5.6, b, b + 1.6, '#c9b48a', stroke=INK, sw=.6)   # kandang ayam
def rooftop_front(v):
    """Rooftop dilihat dari depan/belakang (sumbu z)."""
    b = RF_Y + .25
    v.rect(.9, 9.1, RF_Y, b, CONC, sw=.8)
    v.rect(.9, 9.1, b + 1.0, b + 1.08, '#4b5359', sw=.5)
    for z in [1.0 + k * 1.0 for k in range(9)]: v.line(z, b, z, b + 1.08, stroke='#4b5359', sw=.6)
    v.rect(2.0, 5.4, b + 2.5, b + 2.62, WOOD, sw=.6)
    for z in (2.1, 5.3): v.rect(z - .08, z + .08, b, b + 2.5, WOOD, sw=.5)
    v.poly([(1.8, b + 2.62), (5.6, b + 2.62), (3.7, b + 3.72)], '#a3472f', stroke=INK, sw=.7)
    v.rect(1.3, 2.9, b + 2.2, b + 2.28, '#4b5359', sw=.5); v.rect(1.4, 2.2, b + 2.28, b + 3.68, '#2e6f8f', sw=.6); v.rect(2.05, 2.85, b + 2.28, b + 3.68, '#2e6f8f', sw=.6)
def roofs_side(v):
    rooftop_side(v)
    """Atap dilihat dari samping (N/S): band horizontal."""
    for R in P['roofs']:
        L = LV[R['lvl']]; eave = L['y'] + WALLH; rise = R.get('rise', 1.5)
        v.rect(R['x0'] - R['ox0'], R['x1'] + R['ox1'], eave, eave + rise + .14, ROOF, stroke=INK, sw=.8)

def openings_h(L, z):
    return [d for d in L['doors'] if d['o'] == 'h' and abs(d['z'] - z) < 1e-6]
def openings_v(L, x):
    return [d for d in L['doors'] if d['o'] == 'v' and abs(d['x'] - x) < 1e-6]
def spec(d):
    t = d['type']
    s = d.get('s', 0.9 if t == 'win' else 0); h = d.get('hh', 2.4 if t == 'slide' else 2.1)
    return s, h

def draw_side(zface, flip, name, title, sub, hlab):
    """Tampak utara (zface=9) atau selatan (zface=1): sumbu horizontal = x."""
    v = View(0, 36, -16.8, 5.8, flip, title, sub, hlab)
    # latar langit sudah putih; bukit tidak digambar
    L1, L2, L3 = LV[1], LV[2], LV[3]
    # podium
    p = P['podium']; v.rect(p['r'][0], p['r'][1], p['y0'], p['y1'], CONC)
    # pelat dan dinding tiap lantai
    for L in (L2, L3, L1):
        s = L['slab']; y = L['y']
        v.rect(s[0], s[1], y - .3, y, CONC)
        if L['id'] == 1:
            v.rect(7.5, s[1], y, y + WALLH, WALL)
            # carport: tiang + balok
            for px in (2.3, 7.2): v.rect(px - .14, px + .14, y, y + WALLH, WOOD, sw=.6)
            v.rect(2, 7.5, y + WALLH - .25, y + WALLH, WOOD, sw=.6)
        else:
            v.rect(s[0], s[1], y, y + WALLH, WALL)
        for d in openings_h(L, zface):
            sl, hh = spec(d)
            v.rect(d['x'] - d['w'] / 2, d['x'] + d['w'] / 2, y + sl, y + hh, GLASS if d['type'] != 'door' else WOOD, sw=.8)
    # dek, kolom, pagar
    dk = P['deck']; v.rect(dk['r'][0], dk['r'][1], dk['y'] - .3, dk['y'], '#a07a52')
    for k in range(0, 9):
        a = dk['r'][0] + (dk['r'][1] - dk['r'][0]) * k / 8; v.line(a, dk['y'], a, dk['y'] + 1.0, stroke='#4b5359', sw=.8)
    v.line(dk['r'][0], dk['y'] + 1.0, dk['r'][1], dk['y'] + 1.0, stroke='#4b5359', sw=1.4)
    cz = 1.2 if zface == 1 else 8.8
    for xs, lv in (([10, 12.5, 14.5], L2), ([19, 22.5, 25.6], L3), ([27.5, 29.6], L3)):
        for x in xs:
            top = lv['y'] - .3; bot = ground(x) - .2
            if top - bot > .25: v.rect(x - .18, x + .18, bot, top, CONC, sw=.7)
    # tiang atap dek
    v.rect(29.75 - .1, 29.95 + .1, dk['y'], dk['y'] + WALLH, WOOD, sw=.5)
    roofs_side(v)
    # tanah (menutupi bagian di bawah muka tanah di depan fasad)
    pts = [(-0.5, -17.5)] + [(x / 2, ground(x / 2)) for x in range(-1, 73)] + [(36, -17.5)]
    v.poly(pts, GRASS, stroke='#4f6b3a', sw=1.2, op=.95)
    # arsir tanah
    for x in range(0, 36, 2):
        g = ground(x); v.line(x, g, x - 1.2, g - 1.2, stroke='#4f6b3a', sw=.5)
    # tangga luar samping (sisi selatan, z 0,15-0,9): 2 flight + bordes menuju pintu L2 dan teras L3
    if zface == 1:
        for (xa, ya, xb, yb) in ((2.0, 0.0, 8.0, -3.3), (10.0, -3.3, 16.0, -6.6)):
            n = int(abs(xb - xa) / .3); dxs = (xb - xa) / n; ry = (yb - ya) / n
            for k in range(n): v.rect(xa + k * dxs, xa + (k + 1) * dxs, ya + k * ry - .25, ya + k * ry, '#c9c6bd', sw=.4)
            v.line(xa, ya + .95, xb, yb + .95, stroke='#4b5359', sw=1.2)
        v.rect(8.0, 10.0, -3.55, -3.3, '#b9b6ad', sw=.5); v.rect(16.0, 24.3, -6.85, -6.6, '#b9b6ad', sw=.5)
        v.text(5, -1.2, 'tangga luar', 9, fill='#555', weight=700)
    # halaman belakang
    T = P['taman']['terrace']
    v.rect(T['r'][0], T['r'][1], T['y'] - .3, T['y'], '#b8b4aa', stroke='#555')
    for it in P['taman']['items']:
        v.rect(it['r'][0], it['r'][1], T['y'], T['y'] + (3.26 if it['n'].startswith('Kamar') else it['h']), '#e6dfd0', stroke='#555')
    v.text(33, -13.5 + 3.4, 'Teras, kolam, kamar ART', 9, fill='#555', weight=700)
    # batas lahan & jalan
    v.line(0, 6, 0, -17, stroke='#c97a14', sw=1, dash='2 3'); v.line(35, 6, 35, -17, stroke='#c97a14', sw=1, dash='2 3')
    v.text(-0.1, 5.2, 'jalan', 10, 'end', '#56655d', dx=-2) if not flip else v.text(-0.1, 5.2, 'jalan', 10, 'start', '#56655d', dx=4)
    v.levels_guides([0, -3.3, -6.6], ['+0,00 level jalan', '-3,30 lantai 2', '-6,60 lantai 3'])
    # label lantai
    for L, lab in ((L1, 'LANTAI 1'), (L2, 'LANTAI 2'), (L3, 'LANTAI 3')):
        mid = (L['slab'][0] + L['slab'][1]) / 2
        v.text(mid, L['y'] + 1.5, lab, 11, fill='#37463f', weight=700)
    v.scalebar(); v.save(name)

def draw_end(east, name, title, sub, hlab, ymin=-16.8):
    """Tampak timur (dari jalan, melihat ke barat) atau barat (dari bawah, melihat ke timur): sumbu horizontal = z."""
    flip = not east   # timur: utara di kanan; barat: utara di kiri
    v = View(0, 10, ymin, 5.8, flip, title, sub, hlab)
    L1, L2, L3 = LV[1], LV[2], LV[3]
    # bukit di belakang (hanya tampak barat)
    if not east:
        v.rect(-.5, 10.5, -15.4, 0, '#cfe0bf', stroke=None)
    # kolom (jauh -> dekat) hanya tampak barat
    cols = []
    for xs, lv in (([10, 12.5, 14.5], L2), ([19, 22.5, 25.6], L3), ([27.5, 29.6], L3)):
        for x in xs:
            for z in (1.2, 5, 8.8):
                cols.append((x, z, lv['y'] - .3))
    # L1
    L = L1; y = L['y']
    if east:
        # dinding lobi di belakang carport + pintu
        v.rect(1, 9, y, y + WALLH, WALL)
        for d in openings_v(L, 7.5):
            sl, hh = spec(d); v.rect(d['z'] - d['w'] / 2, d['z'] + d['w'] / 2, y + sl, y + (hh if d['type'] != 'door' else 2.1), WOOD, sw=.8)
        # mobil dan motor
        for f_ in L['furn']:
            if f_['k'] == 'car': v.rect(f_['r'][2], f_['r'][3], y + .25, y + 1.38, f_['c'], sw=.8)
            elif f_['k'] == 'box' and f_['r'][0] < 5: v.rect(f_['r'][2], f_['r'][3], y, y + f_['h'], f_['c'], sw=.6)
        for z in (1.3, 8.7): v.rect(z - .14, z + .14, y, y + WALLH, WOOD, sw=.6)
        v.rect(1, 9, y + WALLH - .25, y + WALLH, WOOD, sw=.6)
        v.rect(1, 9, y - .3, y, CONC)
    else:
        v.rect(1, 9, y, y + WALLH, WALL); v.rect(1, 9, y - .3, y, CONC)
    # atap R1 profil segitiga
    def gable(R, show_tri=True):
        Lr = LV[R['lvl']]; eave = Lr['y'] + WALLH; rise = R.get('rise', 1.5)
        v.poly([(0.4, eave), (9.6, eave), (5, eave + rise)], ROOF if (east or not show_tri) else WALL, stroke=INK, sw=.8, op=None)
        if show_tri and not east:
            v.poly([(1, eave), (9, eave), (5, eave + rise * (4 / 4.6))], WALL, stroke=INK, sw=.8)
            v.line(0.4, eave, 9.6, eave, stroke=ROOF, sw=3)
            v.line(0.4, eave, 5, eave + rise, stroke=ROOF, sw=3); v.line(9.6, eave, 5, eave + rise, stroke=ROOF, sw=3)
    if east:
        rooftop_front(v)
    else:
        # barat: L2, L3 fasad dan dek
        for L, xw in ((L1, 24), (L2, 24), (L3, 24)):
            y = L['y']
            v.rect(1, 9, y - .3, y, CONC); v.rect(1, 9, y, y + WALLH, WALL)
            for d in openings_v(L, xw):
                sl, hh = spec(d); v.rect(d['z'] - d['w'] / 2, d['z'] + d['w'] / 2, y + sl, y + hh, GLASS if d['type'] != 'door' else WOOD, sw=.8)
        # roof gable
        rooftop_front(v)
        # kolom
        for x, z, top in sorted(cols):
            bot = ground(x) - .2
            if top - bot > .25: v.rect(z - .18, z + .18, bot, top, CONC, sw=.7)
        # dek + pagar + atap rendah R3
        dk = P['deck']; v.rect(1, 9, dk['y'] - .3, dk['y'], '#a07a52')
        for k in range(0, 9):
            a = 1 + 8 * k / 8; v.line(a, dk['y'], a, dk['y'] + 1.0, stroke='#4b5359', sw=.8)
        v.line(1, dk['y'] + 1.0, 9, dk['y'] + 1.0, stroke='#4b5359', sw=1.4)
        R3 = P['roofs'][0]; e3 = LV[3]['y'] + WALLH
        v.poly([(0.4, e3), (9.6, e3), (5, e3 + R3['rise'] + .14)], ROOF, sw=.8)
        for z in (1.2, 5, 8.8): v.rect(z - .1, z + .1, dk['y'], e3, WOOD, sw=.5)
        # halaman belakang
        T = P['taman']['terrace']
        v.rect(T['r'][2], T['r'][3], T['y'] - .3, T['y'], '#b8b4aa', stroke='#555')
        for it in P['taman']['items']:
            v.rect(it['r'][2], it['r'][3], T['y'], T['y'] + (3.26 if it['n'].startswith('Kamar') else it['h']), '#e6dfd0', stroke='#555')
    if east:
        # tanah menutup semua di bawah level jalan
        v.rect(-.5, 10.5, -17.6, 0, GRASS, stroke='#4f6b3a', sw=1.2, op=.97)
        v.text(5, -1.0, 'muka tanah di jalan (+0,00). Lahan menurun ke belakang rumah', 11, fill='#2f4a22', weight=600)
        v.text(5, -1.9, 'lantai 2 dan 3 tidak tampak dari jalan', 11, fill='#2f4a22')
    else:
        v.rect(-.5, 10.5, -17.6, ground(35) - .1, GRASS, stroke='#4f6b3a', sw=1.2, op=.97)
    # batas lahan
    v.line(0, 6, 0, -17, stroke='#c97a14', sw=1, dash='2 3'); v.line(10, 6, 10, -17, stroke='#c97a14', sw=1, dash='2 3')
    v.levels_guides([0, -3.3, -6.6] if not east else [0], ['+0,00', '-3,30', '-6,60'] if not east else ['+0,00'])
    v.scalebar(); v.save(name)

def draw_section(zc, name):
    v = View(0, 36, -16.8, 5.8, True, 'Potongan A-A memanjang', f'Dipotong di z = {zc:.1f} m (melintang lahan), melihat ke utara · timur (jalan) di kanan, lahan menurun ke barat di kiri', ('barat (turun, view)', 'timur (jalan)'))
    # tanah (potong)
    pts = [(-0.5, -17.5)] + [(x / 2, ground(x / 2)) for x in range(-1, 73)] + [(36, -17.5)]
    v.poly(pts, EARTH, stroke='#6b5a40', sw=1.2, op=.45)
    for x in range(0, 36, 1):
        g = ground(x) - 0.6; v.line(x, g, x - .5, g - .6, stroke='#6b5a40', sw=.5)
    p = P['podium']; v.rect(p['r'][0], p['r'][1], p['y0'], p['y1'], '#9ea19b', sw=1.2)
    def hatch_rect(a0, a1, y0, y1):
        v.rect(a0, a1, y0, y1, '#8b8e88', sw=1)
    for L in P['levels']:
        y = L['y']; s = L['slab']
        # ruang yang terpotong bidang z=zc
        for rm in L['rooms']:
            r = rm['r']
            if r[2] <= zc <= r[3]:
                if rm.get('open'):
                    v.rect(r[0], r[1], y, y + WALLH, '#ffffff', stroke=None)
                    v.text((r[0] + r[1]) / 2, y + 1.4, 'Carport', 10, fill='#56655d')
                    continue
                v.rect(r[0], r[1], y, y + WALLH, ZONE[rm['t']], stroke=None, op=.85)
        # pelat (kecuali lubang tangga pada z=zc)
        pieces = [(s[0], s[1])]
        for h in L['holes']:
            if h[2] <= zc <= h[3]:
                new = []
                for a, b in pieces:
                    if h[1] <= a or h[0] >= b: new.append((a, b)); continue
                    if h[0] > a: new.append((a, h[0]))
                    if h[1] < b: new.append((h[1], b))
                pieces = new
        for a, b in pieces: hatch_rect(a, b, y - .3, y)
        # dinding yang terpotong (dinding tegak lurus sumbu x pada z=zc)
        xs = set()
        for rm in L['rooms']:
            if rm.get('open'): continue
            r = rm['r']
            if r[2] <= zc <= r[3]: xs.add(round(r[0], 3)); xs.add(round(r[1], 3))
        for x in sorted(xs):
            door = any(d['o'] == 'v' and abs(d['x'] - x) < 1e-6 and abs(d['z'] - zc) < d['w'] / 2 for d in L['doors'])
            win = [d for d in L['doors'] if d['o'] == 'v' and abs(d['x'] - x) < 1e-6 and abs(d['z'] - zc) < d['w'] / 2 and d['type'] != 'door']
            if win:
                sl, hh = spec(win[0])
                v.rect(x - .08, x + .08, y, y + sl, '#6e6f6a', sw=.8); v.rect(x - .08, x + .08, y + hh, y + WALLH, '#6e6f6a', sw=.8)
                v.rect(x - .03, x + .03, y + sl, y + hh, GLASS, sw=.6)
            elif door:
                v.rect(x - .08, x + .08, y + 2.1, y + WALLH, '#6e6f6a', sw=.8)
            else:
                v.rect(x - .08, x + .08, y, y + WALLH, '#6e6f6a', sw=.8)
        # label ruang
        for rm in L['rooms']:
            r = rm['r']
            if r[2] <= zc <= r[3] and not rm.get('open'):
                v.text((r[0] + r[1]) / 2, y + 1.2, rm['n'].replace('&', 'dan') if (r[1] - r[0]) > 2.6 else rm['n'].split(' ')[0], 9, fill=INK, weight=600)
    # tangga terpotong
    for S_ in P['stairs']:
        z0 = S_['z0']; x0 = S_['x0']; top = S_['top']; n = 9; dx = 2.4 / n; ri = 1.65 / n
        if z0 <= zc <= z0 + 1.0:  # flight A
            for i in range(n): v.rect(x0 + i * dx, x0 + (i + 1) * dx, top - i * ri - .14, top - i * ri, WOOD, sw=.6)
        elif z0 + 1.05 <= zc <= z0 + 2.0:  # flight B
            for j in range(n):
                yt = top - 1.65 - (j + 1) * ri; v.rect(x0 + 2.4 - (j + 1) * dx, x0 + 2.4 - j * dx, yt - .14, yt, WOOD, sw=.6)
            v.rect(x0 + 2.4, x0 + 3, top - 1.65 - .16, top - 1.65, WOOD, sw=.6)
    # dek
    dk = P['deck']; v.rect(dk['r'][0], dk['r'][1], dk['y'] - .3, dk['y'], '#8b8e88')
    for x in (27.5, 29.6): v.rect(x - .18, x + .18, ground(x) - .2, dk['y'] - .3, CONC, sw=.7)
    for x in (19, 22.5, 25.6): v.rect(x - .18, x + .18, ground(x) - .2, LV[3]['y'] - .3, CONC, sw=.7)
    for x in (10, 12.5, 14.5):
        top = LV[2]['y'] - .3; bot = ground(x) - .2
        if top - bot > .25: v.rect(x - .18, x + .18, bot, top, CONC, sw=.7)
    # atap (potong pada z=zc)
    for R in P['roofs']:
        L = LV[R['lvl']]; eave = L['y'] + WALLH; rise = R.get('rise', 1.5); hs = 4.6
        yy = eave + rise * (1 - abs(zc - 5) / hs)
        v.rect(R['x0'] - R['ox0'], R['x1'] + R['ox1'], yy, yy + .14, ROOF, sw=.8)
    b0 = RF_Y + .25
    v.rect(1.9, 24.1, RF_Y, b0, CONC, sw=.8); v.rect(1.9, 24.1, b0 + 1.0, b0 + 1.08, '#4b5359', sw=.5)
    if 2.0 <= zc <= 5.4:
        v.rect(16.3, 19.7, b0 + 2.5, b0 + 2.62, WOOD, sw=.6); v.poly([(16.1, b0 + 2.62), (19.9, b0 + 2.62), (18.0, b0 + 3.72)], '#a3472f', stroke=INK, sw=.7)
    # tanah dekat jalan & halaman belakang
    T = P['taman']['terrace']; v.rect(T['r'][0], T['r'][1], T['y'] - .3, T['y'], '#b8b4aa', stroke='#555')
    v.levels_guides([0, -3.3, -6.6], ['+0,00 level jalan', '-3,30 lantai 2', '-6,60 lantai 3'])
    # garis kemiringan
    v.text(30, ground(30) + .3, f'lereng ±{P["site"]["slopeDeg"]}° (asumsi)', 11, fill='#3d5a2a', weight=700, dy=-4)
    v.scalebar(); v.save(name)

draw_side(1, True,  'tampak-selatan.svg', 'Tampak Selatan', 'Dilihat dari sisi selatan lahan, melihat ke utara · timur (jalan) di kanan', ('barat (turun, view)', 'timur (jalan)'))
draw_side(9, False, 'tampak-utara.svg',   'Tampak Utara',   'Dilihat dari sisi utara lahan, melihat ke selatan · timur (jalan) di kiri', ('timur (jalan)', 'barat (turun, view)'))
draw_end(True,  'tampak-timur.svg', 'Tampak Timur (dari jalan)', 'Dilihat dari jalan, melihat ke barat · utara di kanan', ('selatan', 'utara'), ymin=-3.2)
draw_end(False, 'tampak-barat.svg', 'Tampak Barat (sisi view)',  'Dilihat dari bawah lereng, melihat ke timur · utara di kiri', ('utara', 'selatan'))
draw_section(2.8, 'potongan-a-a.svg')
print('selesai ->', OUT)
