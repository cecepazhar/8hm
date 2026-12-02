#!/usr/bin/env python3
"""Hitung volume pekerjaan dari data denah (index.html). Output: JSON ke stdout / file."""
import json, re, math, sys, itertools

SRC = sys.argv[1]; OUT = sys.argv[2]
html = open(SRC, encoding='utf-8').read()
P = json.loads(re.search(r'<script id="plan-data" type="application/json">(.*?)</script>', html, re.S).group(1))
WALLH = P['wallH']; T25 = math.tan(math.radians(P['site']['slopeDeg'])); FLAT = P['site']['flat']
ground = lambda x: 0.0 if x <= FLAT else -(x - FLAT) * T25
area = lambda r: (r[1] - r[0]) * (r[3] - r[2])
Q = {}


# --- halaman belakang (dulu fase 2, kini dibangun sekaligus) ---
_T=P['taman']; _tr=_T['terrace']['r']; _items={i['n']:i for i in _T['items']}
_kol=[i for i in _T['items'] if i['n'].startswith('Kolam')][0]; _art=[i for i in _T['items'] if i['n'].startswith('Kamar tamu')][0]
Q['taman']={'teras_m2':area(_tr),'kolam_m2':area(_kol['r']),'art_m2':area(_art['r']),
  'teras_beton_m3':area(_tr)*0.15,'dpt_teras_m2':(_tr[3]-_tr[2])*1.2+2*(_tr[1]-_tr[0])*0.8}

# --- luas lantai ---
Q['luas_tertutup'] = {f"L{L['id']}": sum(area(r['r']) for r in L['rooms'] if not r.get('open')) for L in P['levels']}
Q['luas_tertutup_total'] = sum(Q['luas_tertutup'].values())
Q['carport'] = sum(area(r['r']) for L in P['levels'] for r in L['rooms'] if r.get('open'))
Q['dek'] = area(P['deck']['r'])
Q['pelat_total'] = sum(area(L['slab']) for L in P['levels']) + Q['dek']
Q['lubang_tangga'] = sum(area(h) for L in P['levels'] for h in L['holes'])

# --- dinding ---
def runs(L):
    d = {}
    for rm in L['rooms']:
        if rm.get('open'): continue
        x0, x1, z0, z1 = rm['r']
        for o, c, a, b in (('h', z0, x0, x1), ('h', z1, x0, x1), ('v', x0, z0, z1), ('v', x1, z0, z1)):
            d.setdefault((o, round(c, 3)), []).append([a, b])
    out = []
    for (o, c), ivs in d.items():
        ivs.sort(); merged = []
        for iv in ivs:
            if merged and iv[0] <= merged[-1][1] + 1e-3: merged[-1][1] = max(merged[-1][1], iv[1])
            else: merged.append(list(iv))
        for a, b in merged: out.append((o, c, a, b))
    return out
ext_len = int_len = 0.0; open_area = 0.0
door_n = win_n = slide_n = 0; door_area = win_area = 0.0; frame_len = 0.0
per_level_wall = {}
for L in P['levels']:
    s = L['slab']; el = il = 0.0
    for o, c, a, b in runs(L):
        ext = (o == 'h' and (abs(c - s[2]) < 1e-6 or abs(c - s[3]) < 1e-6)) or (o == 'v' and (abs(c - s[0]) < 1e-6 or abs(c - s[1]) < 1e-6))
        if ext: el += b - a
        else: il += b - a
    ext_len += el; int_len += il; per_level_wall[f"L{L['id']}"] = {'eksterior_m': el, 'interior_m': il}
    for d in L['doors']:
        t = d['type']; sl = d.get('s', 0.9 if t == 'win' else 0); hh = d.get('hh', 2.4 if t == 'slide' else 2.1)
        a_ = d['w'] * (hh - sl); open_area += a_; frame_len += 2 * (d['w'] + (hh - sl)) if t != 'door' else (d['w'] + 2 * hh)
        if t == 'door': door_n += 1; door_area += a_
        elif t == 'win': win_n += 1; win_area += a_
        else: slide_n += 1; win_area += a_
Q['dinding'] = {'eksterior_m': ext_len, 'interior_m': int_len, 'tinggi': WALLH, 'per_lantai': per_level_wall}
Q['dinding']['luas_kotor'] = (ext_len + int_len) * WALLH
Q['bukaan'] = {'pintu': door_n, 'jendela': win_n, 'pintu_geser_kaca': slide_n, 'luas_total': open_area, 'luas_kaca_dan_jendela': win_area, 'luas_pintu': door_area, 'keliling_kusen_m': frame_len}
Q['dinding']['luas_bersih'] = Q['dinding']['luas_kotor'] - open_area
# plester: eksterior 1 sisi luar + 1 sisi dalam; interior 2 sisi
Q['plester_m2'] = ext_len * WALLH * 2 + int_len * WALLH * 2 - open_area * 2
Q['hebel_m3'] = Q['dinding']['luas_bersih'] * 0.10

# --- atap ---
roof = []
for R in P['roofs']:
    rise = R.get('rise', 1.5); hs = (8 + 2 * 0.6) / 2; Ls = math.hypot(hs, rise); ln = (R['x1'] + R['ox1']) - (R['x0'] - R['ox0'])
    roof.append({'lvl': R['lvl'], 'panjang': ln, 'luas_miring': 2 * ln * Ls, 'rise': rise})
Q['atap'] = roof; Q['atap_total_m2'] = sum(r['luas_miring'] for r in roof)
# plafon: area terbuka ke atap
def subtract(r, h):
    x0, x1, z0, z1 = r; a0, a1, b0, b1 = h
    if a1 <= x0 or a0 >= x1 or b1 <= z0 or b0 >= z1: return [r]
    hx0, hx1, hz0, hz1 = max(a0, x0), min(a1, x1), max(b0, z0), min(b1, z1); out = []
    if hx0 > x0: out.append([x0, hx0, z0, z1])
    if hx1 < x1: out.append([hx1, x1, z0, z1])
    if hz0 > z0: out.append([hx0, hx1, z0, hz0])
    if hz1 < z1: out.append([hx0, hx1, hz1, z1])
    return out
pl = 0.0
for L in P['levels']:
    pieces = [L['slab']]
    for u in P['levels']:
        if u['id'] < L['id']: pieces = [q for p in pieces for q in subtract(p, u['slab'])]
    pl += sum(area(p) for p in pieces)
Q['plafon_m2'] = pl

# --- tanah ---
def tH(x, z):
    h = ground(x)
    for L in P['levels']:
        s = L['slab']
        mz = 0.9 if L['y'] < 0 else 0.0
        if s[0] - 1e-2 <= x <= s[1] + 1e-2 and s[2] - mz <= z <= s[3] + mz: h = min(h, L['y'] - 0.45)
    d = P['deck']['r']
    if d[0] <= x <= d[1] + 0.5 and d[2] - 0.9 <= z <= d[3] + 0.9: h = min(h, P['deck']['y'] - 0.4)
    return h
cut = 0.0; dx = 0.1
x = 0.05
while x < 36:
    z = 0.05
    while z < 10:
        g = ground(x); t = tH(x, z)
        if g > t: cut += (g - t) * dx * dx
        z += dx
    x += dx
Q['galian_m3'] = cut
pod = P['podium']['r']; fill = 0.0; x = pod[0] + 0.05
while x < pod[1]:
    fill += max(0.0, P['podium']['y1'] - ground(x)) * 0.1 * (pod[3] - pod[2]); x += 0.1
Q['urugan_podium_m3'] = fill
h_face = P['podium']['y1'] - ground(pod[1])  # tinggi bebas dinding timur L2 (belum termasuk tertanam)
Q['dpt'] = {'dinding_depan_m2': (h_face + 0.5) * (pod[3] - pod[2]), 'dinding_samping_m2': 2 * 0.5 * (pod[1] - FLAT - 0.64) * (h_face + 0.0), 'tinggi_bebas': h_face}
Q['dpt_total_m2'] = Q['dpt']['dinding_depan_m2'] + Q['dpt']['dinding_samping_m2']
cutw=0.0
for L in P['levels']:
    if L['y']>=0: continue
    x0,x1,z0,z1=L['slab']; fl=L['y']-0.45; zs=(z1-z0)+1.8
    h0=max(0.0,ground(x0)-fl); cutw+=h0*zs
    n=int((x1-x0)/0.1); side=sum(max(0.0,ground(x0+(i+.5)*0.1)-fl)*0.1 for i in range(n)); cutw+=2*side
Q['dpt_potongan_m2']=cutw
Q['perkuatan_lereng_m2'] = 60.0  # allowance, menunggu geoteknik

# --- struktur beton (asumsi sederhana, dijelaskan di RAB) ---
Q['beton'] = {
    'pelat_m3': (Q['pelat_total'] - Q['lubang_tangga']) * 0.12,
    'balok_m3': Q['pelat_total'] * 0.57 * 0.20 * 0.40,
    'kolom_m3': 36 * 0.25 * 0.25 * WALLH * 3 + 10 * 0.35 * 0.35 * 3.5,
    'sloof_poer_m3': 36 * 0.9 * 0.9 * 0.6 + 140 * 0.20 * 0.40,
    'tangga_m3': 2 * 2 * 1.0 * 3.3 * 0.15 * 1.0,
}
Q['beton_total_m3'] = sum(Q['beton'].values())
Q['pondasi'] = {'titik': 12, 'kedalaman_m': 5.0, 'meter_lari': 12 * 5.0}
Q['kolom_titik'] = 44

# --- finishing lantai & ruang basah ---
Q['keramik_m2'] = Q['luas_tertutup_total'] - 0  # seluruh lantai tertutup
n_km = sum(1 for L in P['levels'] for r in L['rooms'] if 'KM' in r['n'] or 'Wudhu' in r['n'])
Q['kamar_mandi'] = n_km
km_wall = 0.0
for L in P['levels']:
    for r in L['rooms']:
        if 'KM' in r['n'] or 'Wudhu' in r['n']:
            x0, x1, z0, z1 = r['r']; km_wall += 2 * ((x1 - x0) + (z1 - z0)) * 2.4
Q['keramik_dinding_km_m2'] = km_wall
Q['cat_m2'] = Q['plester_m2'] + Q['plafon_m2']
Q['railing_m'] = (P['deck']['r'][3] - P['deck']['r'][2]) + 2 * (P['deck']['r'][1] - P['deck']['r'][0]) + 2 * (3 + 2.0) * 1  # dek + pagar lubang tangga
Q['titik_listrik'] = math.ceil(Q['luas_tertutup_total'] / 4)
Q['drainase_m'] = 70.0

json.dump(Q, open(OUT, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def r2(v): return round(v, 2)
print('luas tertutup', {k: r2(v) for k, v in Q['luas_tertutup'].items()}, 'total', r2(Q['luas_tertutup_total']))
print('carport', Q['carport'], 'dek', Q['dek'], 'pelat', Q['pelat_total'])
print('dinding eks/int (m)', r2(ext_len), r2(int_len), 'luas bersih', r2(Q['dinding']['luas_bersih']), 'hebel m3', r2(Q['hebel_m3']))
print('plester', r2(Q['plester_m2']), 'plafon', r2(Q['plafon_m2']), 'atap', r2(Q['atap_total_m2']))
print('bukaan', Q['bukaan'])
print('galian', r2(Q['galian_m3']), 'urugan', r2(Q['urugan_podium_m3']), 'DPT m2', r2(Q['dpt_total_m2']), 'tinggi bebas', r2(h_face))
print('beton', {k: r2(v) for k, v in Q['beton'].items()}, 'total', r2(Q['beton_total_m3']))
print('KM', n_km, 'keramik dinding km', r2(km_wall), 'titik listrik', Q['titik_listrik'], 'railing', r2(Q['railing_m']))
