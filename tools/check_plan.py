import json,re,sys,itertools
html=open(sys.argv[1],encoding='utf-8').read()
P=json.loads(re.search(r'<script id="plan-data" type="application/json">(.*?)</script>',html,re.S).group(1))
area=lambda r:(r[1]-r[0])*(r[3]-r[2])
inside=lambda a,b:a[0]>=b[0]-1e-9 and a[1]<=b[1]+1e-9 and a[2]>=b[2]-1e-9 and a[3]<=b[3]+1e-9
def overlap(a,b):
    return min(a[1],b[1])-max(a[0],b[0])>1e-9 and min(a[3],b[3])-max(a[2],b[2])>1e-9
ok=True
def bad(m):
    global ok; ok=False; print("GAGAL:",m)
tot=0
for L in P['levels']:
    s=L['slab']; rooms=L['rooms']
    for r in rooms:
        if not inside(r['r'],s): bad(f"L{L['id']} {r['n']} di luar pelat")
    for a,b in itertools.combinations(rooms,2):
        if overlap(a['r'],b['r']): bad(f"L{L['id']} tumpang tindih {a['n']} / {b['n']}")
    sa=sum(area(r['r']) for r in rooms)
    if abs(sa-area(s))>1e-6: bad(f"L{L['id']} jumlah luas ruang {sa} != pelat {area(s)}")
    for h in L['holes']:
        if not any(inside(h,r['r']) for r in rooms): bad(f"L{L['id']} lubang tangga tidak di dalam satu ruang")
    # pintu/jendela harus ada di sisi ruang
    edges=[]
    for r in rooms:
        if r.get('open'): continue
        x0,x1,z0,z1=r['r']
        edges+= [('h',z0,x0,x1),('h',z1,x0,x1),('v',x0,z0,z1),('v',x1,z0,z1)]
    for d in L['doors']:
        o=d['o']; c=d['z'] if o=='h' else d['x']; p=d['x'] if o=='h' else d['z']; w=d['w']
        hit=[e for e in edges if e[0]==o and abs(e[1]-c)<1e-6 and e[2]-1e-6<=p-w/2 and p+w/2<=e[3]+1e-6]
        if not hit: bad(f"L{L['id']} bukaan {d} tidak berada penuh pada satu dinding")
    enc=sum(area(r['r']) for r in rooms if not r.get('open'))
    tot+=enc
    print(f"L{L['id']}: pelat {area(s):.1f} m2, tertutup {enc:.1f} m2, bukaan {len(L['doors'])}")
# lubang tangga: sesuai geometri
for S in P['stairs']:
    h=S['hole']; 
    if abs((h[1]-h[0])-3.0)>1e-6 or abs((h[3]-h[2])-2.0)>1e-6: bad(f"hole {S['id']} bukan 3.0x2.0")
    if abs(h[0]-S['x0'])>1e-6 or abs(h[2]-S['z0'])>1e-6: bad(f"hole {S['id']} tidak sesuai x0/z0")
# tinggi lantai
ys=[L['y'] for L in P['levels']]
for a,b in zip(ys,ys[1:]):
    if abs((a-b)-P['floorH'])>1e-6: bad("tinggi antarlantai tidak 3.3")
print("total tertutup",round(tot,2))
print("OK" if ok else "ADA MASALAH")
