import json, math
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L
Q=json.load(open('/home/claude/qty.json'))
up=lambda v,s=1: math.ceil(v/s)*s
F='Arial'
def f(b=False,c='000000',s=10,i=False): return Font(name=F,bold=b,color=c,size=s,italic=i)
BLUE='0000FF'; HDR=PatternFill('solid',fgColor='1F3A2E'); SUB=PatternFill('solid',fgColor='E3EBDD'); YEL=PatternFill('solid',fgColor='FFF2A8')
thin=Side(style='thin',color='BBBBBB'); BD=Border(top=thin,bottom=thin,left=thin,right=thin)
IDR='#,##0;(#,##0);-'; wb=Workbook()

# ---------- Asumsi ----------
A=wb.active; A.title='Asumsi'
A['A1']='Asumsi & Parameter — Rumah Lereng 3 Lantai (Kab. Bandung)'; A['A1'].font=f(True,s=13)
A['A2']='Sel biru = input yang boleh diubah. Semua angka adalah ASUMSI/estimasi, ganti dengan penawaran kontraktor & hasil survei.'; A['A2'].font=f(i=True)
rows=[('Luas lantai tertutup (m²)',Q['luas_tertutup_total'],'0','Dari model denah (3 lantai × 128 m², ditumpuk lurus)'),
('Overhead & profit kontraktor',0.10,'0.0%','Asumsi; jika borongan penuh. Untuk upah-saja/swakelola bisa lebih rendah'),
('Dana tak terduga (contingency)',0.10,'0.0%','Acuan 10–15% dari total RAB (Tricipta Karya, Bandung 2026); lereng cenderung ke 15%'),
('Biaya desain/DED (arsitek+struktur+MEP)',0.06,'0.0%','Acuan 5–7% dari anggaran bangunan (Cermati)'),
('Pengawasan / konsultan MK',0.03,'0.0%','Asumsi'),
('Retribusi PBG (Rp/m²)',24500,IDR,'Rumah123 2026: ±Rp24.500–25.000/m²; tarif resmi tiap daerah — cek kalkulator simbg.pu.go.id'),
('Luas dasar hitung PBG (m²)',Q['luas_tertutup_total']+Q['carport']+Q['taman']['art_m2'],'0','Lantai tertutup + carport beratap + kamar tamu/ART (asumsi)'),
('PBG: administrasi (Rp)',500000,IDR,'Rumah123 2026'),
('PBG: pengukuran & pemetaan (Rp)',1000000,IDR,'Rumah123 2026'),
('PBG: konsultasi pihak ketiga (Rp)',5000000,IDR,'Rumah123 2026 (jika memakai jasa)'),
('Survei topografi + uji tanah (Rp)',25000000,IDR,'Asumsi; sondir/bor + topografi lahan miring'),
('Harga tanah (Rp/m²)',1500000,IDR,'Dari pengguna'),
('Luas tanah (m²)',350,'0','Dari pengguna'),
('Faktor skenario hemat',0.85,'0.00','Asumsi'),
('Faktor skenario konservatif',1.20,'0.00','Asumsi (lereng sering membengkak)')]
A['A4'],A['B4'],A['C4']='Parameter','Nilai','Catatan'
for c in 'ABC': A[c+'4'].font=f(True,'FFFFFF'); A[c+'4'].fill=HDR
for i,(n,v,nf,note) in enumerate(rows,5):
    A.cell(i,1,n).font=f(); c=A.cell(i,2,v); c.font=f(c=BLUE); c.number_format=nf; c.fill=YEL; A.cell(i,3,note).font=f(s=9)
    A.cell(i,1).border=c.border=A.cell(i,3).border=BD
P={k:f"Asumsi!$B${i}" for i,k in enumerate(['luas','oh','cont','des','mk','ret','luasPBG','adm','ukur','kons','survei','tanah','luastanah','hemat','kons2'],5)}
A.column_dimensions['A'].width=42; A.column_dimensions['B'].width=16; A.column_dimensions['C'].width=95

# ---------- RAB ----------
R=wb.create_sheet('RAB')
R['A1']='RENCANA ANGGARAN BIAYA (RAB) — RUMAH + HALAMAN BELAKANG, DIBANGUN SEKALIGUS'; R['A1'].font=f(True,s=13)
R['A2']='Volume diturunkan dari model denah (konsep awal, bukan gambar kerja). Harga satuan = ASUMSI all-in (material+upah) Bandung 2026; wajib diganti penawaran kontraktor.'; R['A2'].font=f(i=True)
hd=['No','Uraian pekerjaan','Sat','Volume','Harga satuan (Rp)','Jumlah (Rp)','Dasar volume / catatan harga']
for j,h in enumerate(hd,1):
    c=R.cell(4,j,h); c.font=f(True,'FFFFFF'); c.fill=HDR; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
vol={}; subs=[]; row=5
def div(code,name):
    global row
    R.cell(row,1,code).font=f(True); R.cell(row,2,name).font=f(True)
    for j in range(1,8): R.cell(row,j).fill=SUB
    row+=1; return row
def item(key,no,name,sat,v,price,note):
    global row
    R.cell(row,1,no).font=f(); R.cell(row,2,name).font=f(); R.cell(row,3,sat).font=f()
    c=R.cell(row,4,v); c.font=f(c=BLUE); c.number_format='#,##0.0' if isinstance(v,float) and v<1000 else '#,##0'
    c=R.cell(row,5,price); c.font=f(c=BLUE); c.number_format=IDR
    c=R.cell(row,6,f'=D{row}*E{row}'); c.font=f(); c.number_format=IDR
    R.cell(row,7,note).font=f(s=9)
    for j in range(1,8): R.cell(row,j).border=BD
    vol[key]=f"RAB!$D${row}"; row+=1
def sub(code,name,start):
    global row
    R.cell(row,2,f'Subtotal {code} — {name}').font=f(True)
    c=R.cell(row,6,f'=SUM(F{start}:F{row-1})'); c.font=f(True); c.number_format=IDR
    for j in range(1,8): R.cell(row,j).border=BD
    subs.append((code,name,row)); row+=2
s=div('A','PERSIAPAN & PEKERJAAN TANAH')
item('survei','A.1','Survei topografi & uji tanah (sondir/bor), geoteknik lereng','ls',1,f"={P['survei']}",'Mengacu Asumsi; 1 lot')
item('lahan','A.2','Pembersihan lahan, bouwplank, pengukuran','m²',350,25000,'Luas lahan 350 m²; asumsi')
item('keet','A.3','Direksi keet, gudang, listrik & air kerja, K3 dasar','ls',1,18000000,'Asumsi')
item('galian','A.4','Galian tanah (footprint lantai, tanah lereng)',"m³",up(Q['galian_m3']),90000,'Hasil model: galian di bawah footprint; asumsi alat mini-ekskavator')
item('buang','A.4b','Pembuangan tanah galian sisa (±20% mengembang)','m³',up(Q['galian_m3']*1.2),60000,'Asumsi; angkut keluar lokasi')
item('urug','A.5','Urugan padat podium carport',"m³",up(Q['urugan_podium_m3']),160000,'Hasil model (podium x 2–8, y −0,3 s/d tanah asli)')
sub('A','Persiapan & tanah',s)
s=div('B','PERKUATAN LERENG & DRAINASE')
item('dpt','B.1','Dinding penahan tanah beton bertulang (muka dinding)','m²',up(Q['dpt_total_m2']),1800000,'Hasil model (dinding depan+samping podium). Asumsi harga per m² muka dinding; desain wajib dari ahli struktur/geoteknik')
item('dptcut','B.1b','Dinding penahan potongan lereng (sisi hulu & samping lantai 2 dan 3)','m²',up(Q['dpt_potongan_m2']),1200000,'Hasil model: blok ditumpuk lurus, lantai 2–3 tertanam di lereng 15° (sisi timur dan parit samping). Tinggi sampai ±5 m di ujung timur lantai 3; desain wajib dari ahli geoteknik')
item('lereng','B.2','Perkuatan lereng tambahan (allowance: terasering, bronjong/soil nailing)','m²',60,900000,'ALLOWANCE menunggu hasil geoteknik')
item('drain','B.3','Drainase lereng, saluran keliling & sumur resapan','m',up(Q['drainase_m']),650000,'Asumsi panjang 70 m')
sub('B','Perkuatan lereng',s)
s=div('C','PONDASI')
item('pile','C.1','Bore pile Ø30 cm × 5 m (termasuk tulangan & cor)','m¹',up(Q['pondasi']['meter_lari']),450000,'12 titik × 5 m untuk podium carport & dek; blok 3 lantai bertumpu pada poer di lantai 3 (asumsi; tunggu sondir)')
item('poer','C.2','Pile cap/poer + sloof (beton bertulang K-250)','m³',round(Q['beton']['sloof_poer_m3'],1),4500000,'Perkiraan dimensi poer 0,8×0,8×0,6 + sloof')
sub('C','Pondasi',s)
s=div('D','STRUKTUR BETON BERTULANG')
item('kolom','D.1','Kolom (K-250, termasuk besi & bekisting)','m³',round(Q['beton']['kolom_m3'],1),5500000,'36 as kolom × 3 lantai 25×25 + 10 pilotis 35×35 (asumsi)')
item('balok','D.2','Balok','m³',round(Q['beton']['balok_m3'],1),5000000,'Asumsi 20×40 cm, 0,57 m/m² pelat')
item('pelat','D.3','Pelat lantai t=12 cm (L1–L3 + dek)','m³',round(Q['beton']['pelat_m3'],1),4500000,'Luas pelat 352 m² dikurangi lubang tangga')
item('tangga','D.4','Tangga beton (2 tangga U)','m³',round(Q['beton']['tangga_m3'],1),5500000,'Asumsi')
sub('D','Struktur',s)
s=div('E','DINDING & PLESTER')
item('hebel','E.1','Pasangan dinding bata ringan t=10 cm (terpasang)','m²',up(Q['dinding']['luas_bersih']),190000,'Luas bersih = dinding − bukaan (model). Material hebel Rp550–650rb/m³ (Tricipta)')
item('plester','E.2','Plester + aci dinding (2 sisi)','m²',up(Q['plester_m2']),85000,'Dari model')
sub('E','Dinding',s)
s=div('F','ATAP & PLAFON')
item('atap','F.1','Rangka baja ringan + penutup atap (teritis lebar)','m²',up(Q['atap_total_m2']),300000,'Luas miring atap dek teras (1 atap pelana landai; atap lantai 1 diganti rooftop, lihat divisi L). Rujukan Tricipta: Rp150–250rb/m² (rangka+genteng) → dinaikkan utk teritis lebar')
item('plafon','F.2','Plafon rangka hollow + gypsum','m²',up(Q['plafon_m2']),120000,'Rujukan Rp90–150rb/m² (Tricipta)')
item('talang','F.3','Talang, lisplang, nok, flashing','ls',1,25000000,'Asumsi')
sub('F','Atap & plafon',s)
s=div('G','PINTU, JENDELA & KACA')
item('pintu','G.1','Pintu (kamar, KM, utama; rata-rata)','unit',Q['bukaan']['pintu'],2200000,'Jumlah dari model; harga rata-rata asumsi (pintu engineering mulai Rp800rb)')
item('jendela','G.2','Jendela & pintu geser kaca (alumunium + kaca 5 mm)','m²',round(Q['bukaan']['luas_kaca_dan_jendela'],1),1400000,'Luas dari model')
sub('G','Pintu & jendela',s)
s=div('H','LANTAI, KERAMIK, CAT, WATERPROOF')
item('keramik','H.1','Keramik/granit tile lantai','m²',up(Q['keramik_m2']),300000,'Rujukan keramik Rp60–250rb + pasang Rp40–60rb/m² (Tricipta); kelas menengah')
item('keramikkm','H.2','Keramik dinding KM & wudhu (h=2,4 m)','m²',up(Q['keramik_dinding_km_m2']),320000,'Dari model (3 ruang basah)')
item('cat','H.3','Pengecatan dinding & plafon','m²',up(Q['cat_m2']),45000,'Jasa Rp20–35rb + material (Tricipta)')
item('wp','H.4','Waterproofing KM, dek, dan talang beton','m²',90,120000,'Asumsi')
item('dek','H.5','Finishing dek teras (decking/keramik outdoor)','m²',Q['dek'],450000,'Dek 32 m²')
item('carportlt','H.6','Lantai carport (cor rabat/paving)','m²',Q['carport'],350000,'Carport 44 m²')
sub('H','Lantai & finishing',s)
s=div('I','MEKANIKAL, ELEKTRIKAL, PLUMBING (MEP)')
item('listrik','I.1','Instalasi listrik (titik lampu/stop kontak)','titik',Q['titik_listrik'],400000,'1 titik/4 m²; Rp250–400rb/titik (Tricipta)')
item('panel','I.2','Panel, grounding, daya tambahan, mesin Fathforce & kabel jaringan','ls',1,40000000,'Asumsi — ruang kerja & mesin menyala 24 jam')
item('plumb','I.3','Instalasi air bersih & kotor, tandon, pompa','ls',1,60000000,'Acuan 3–5% biaya konstruksi (Tricipta)')
item('sanitair','I.4','Sanitair (kloset, wastafel, shower, kran wudhu)','set',Q['kamar_mandi'],9000000,'3 ruang basah; asumsi kelas menengah')
item('septic','I.5','Septic tank/biofilter + resapan','unit',1,18000000,'Asumsi; bio-septic mulai Rp1,5jt (Tricipta) tapi kapasitas rumah besar')
sub('I','MEP',s)
s=div('J','LAIN-LAIN')
item('railing','J.1','Railing dek & pagar tangga (stainless/besi)','m¹',up(Q['railing_m']),1200000,'Dari model')
item('lansekap','J.2','Lansekap dasar, pembersihan akhir','ls',1,15000000,'Asumsi')
sub('J','Lain-lain',s)
s=div('K','HALAMAN BELAKANG: TERAS TAMAN, KOLAM, KAMAR TAMU/ART (dulu fase 2)')
item('teras','K.1','Teras taman bawah: pelat beton t=15 cm + pondasi',"m³",round(Q['taman']['teras_beton_m3'],1),4500000,'Teras taman bawah di y −7,95 (model)')
item('dptteras','K.2','Dinding penahan sisi teras taman','m²',up(Q['taman']['dpt_teras_m2']),1500000,'Muka dinding ±1,2 m (sisi hulu) + 2 sisi 0,8 m; asumsi')
item('kolam','K.3','Kolam mini 2,4×2,6×0,5 m (beton kedap; dipakai kolam ikan & kolam renang kecil)','m²',round(Q['taman']['kolam_m2'],1),2800000,'Asumsi per m² kolam')
item('art','K.4','Kamar tamu/ART 3,2×3,2 m (struktur, dinding, atap, KM sederhana)','m²',round(Q['taman']['art_m2'],1),7000000,'Asumsi per m² bangunan kecil dengan KM')
item('tamanlsk','K.5','Taman bertingkat: tangga/jalan setapak, tanaman, lampu taman','ls',1,35000000,'Allowance')
sub('K','Halaman belakang',s)
s=div('L','ROOFTOP: JEMURAN, KEBUN SAYUR, KANDANG AYAM, GAZEBO, TOREN AIR (menggantikan atap pelana lantai 1)')
rf_area=(24.1-1.9)*(9.1-.9)
item('rfslab','L.1','Dak beton rooftop t=12 cm (beban taman) + balok pengaku','m²',round(rf_area,1),1350000,'Rooftop 22,2×8,2 m di +3,30; perlu cek struktur untuk beban tanah/air; asumsi all-in')
item('rfwp','L.2','Waterproofing membran + screed kemiringan + drainase','m²',round(rf_area,1),180000,'Asumsi')
item('rfpar','L.3','Pagar pengaman rooftop tinggi 1,1 m (besi hollow + kawat)','m¹',round(2*(22.2+8.2)),950000,'Keliling rooftop; wajib kuat untuk anak-anak')
item('rfstair','L.4','Tangga beton ke rooftop (2 bordes) + railing','ls',1,18000000,'Dari pantry L1; asumsi')
item('rfgaz','L.5','Gazebo kayu 3,4×3,4 m atap limasan genteng','ls',1,28000000,'Asumsi')
item('rftoren','L.6','Menara baja + 2 tangki air 1000 L + pipa & pompa','ls',1,22000000,'Asumsi')
item('rfjemur','L.7','Area jemuran (tiang & tali/rak stainless)','ls',1,6000000,'Asumsi')
item('rfkebun','L.8','Kebun sayur mini: bedeng, media tanam, irigasi tetes','ls',1,12000000,'Asumsi')
item('rfayam','L.9','Kandang ayam mini 5 ekor (rangka, atap, kawat, tempat bertelur)','ls',1,7000000,'Asumsi')
sub('L','Rooftop',s)
s=div('M','PRIVASI & KEAMANAN: PAGAR KELILING, GERBANG, LAYAR ROOFTOP')
item('pgr','M.1','Pagar privasi tinggi 2 m (bata plester + kisi kayu/ulin) utara, selatan, belakang, depan','m¹',round(2*35+10+10-7),1450000,'Keliling lahan kecuali bukaan gerbang 7 m; mengikuti lereng; asumsi')
item('gbg','M.2','Gerbang garasi roller/gulung 7 m + penggerak elektrik + 2 pilar lampu','ls',1,32000000,'Asumsi')
item('lyr','M.3','Layar privasi kisi kayu rooftop tinggi 0,85 m di atas pagar','m¹',round(2*(22.2+8.2)),850000,'Keliling rooftop; asumsi')
sub('M','Privasi & keamanan',s)
s=div('N','PEMBARUAN MODEL v4: TANGGA LUAR, GERBANG KECIL, BENGKEL, SASARAN LATIHAN, KOLAM RENANG')
item('nstair','N.1','Tangga beton luar samping sisi utara DAN selatan dari halaman depan ke Lantai 2 dan teras Lantai 3 (2 tangga × 2 flight + bordes, lebar 0,75 m)','m³',13,5500000,'Perkiraan volume dari model: 2 tangga @ 6,5 m³ (2 flight @ 6 m naik 3,3 m + bordes); asumsi')
item('nrail','N.2','Pegangan tangga luar stainless + lampu tangga (8 titik, 2 tangga)','m¹',28,850000,'2 flight @ ±6,7 m; lampu termasuk; asumsi')
item('ncut','N.3','Galian & dinding penahan sisi tangga luar (muka dinding, 2 sisi)','m²',36,1500000,'Tangga dipotong ke lereng sisi utara; asumsi 22 m × ±0,8 m')
item('ndoor','N.4','Pintu luar Lantai 2 (kusen + daun + kunci) pada tangga luar','unit',1,3500000,'Pintu 0,9 m di as x=8,9; asumsi')
item('ngate','N.5','Gerbang kecil pejalan kaki (swing) + pilar, engsel, kunci/interkom','ls',1,9500000,'Di samping gerbang garasi roller (M.2); asumsi')
item('nfence','N.6','Pondasi menerus & apron pagar samping (tanpa celah terlihat di bawah pagar)','m¹',70,300000,'Sisi utara & selatan mengikuti lereng; asumsi')
item('nbike','N.7','Penyimpanan sepeda gantung dinding + rak perkakas, pegboard & meja kerja 1,2 m (gudang)','ls',1,6500000,'Gudang L1; termasuk 2 stopkontak; asumsi')
item('narch','N.8','Sasaran memanah/senapan angin (3 sasaran + tripod) di rooftop','ls',1,4500000,'Asumsi; gunakan sasaran bantalan, bukan permukaan keras')
item('nnet','N.9','Jaring/backstop pengaman jalur latihan rooftop (tinggi 2,5 m)','m²',25,180000,'Asumsi; wajib ada bila senapan angin benar-benar dipakai; patuhi aturan setempat')
item('npool','N.10','Peningkatan kolam menjadi kolam renang kecil: finishing keramik/epoksi, waterproofing, filter & pompa sirkulasi, tangga kolam, lampu bawah air','ls',1,28000000,'Asumsi; kolam hanya 2,4×2,6 m: cocok untuk berendam/berlatih, bukan berenang jarak jauh')
item('nlamp','N.11','Pencahayaan ruangan tambahan (downlight dimmer ±40 titik, lampu dinding)','titik',40,350000,'Sesuai pencahayaan realistis di simulasi; asumsi')
item('nwin','N.12','Penyesuaian bukaan Lantai 2: jendela kaca 3,4 m menggantikan pintu geser (kredit selisih)','ls',1,-3000000,'Perkiraan selisih harga; negatif = penghematan')
item('nrail2','N.13','Pegangan tangga dalam (pipa baja + handrail kayu + baluster, 2 tangga, kedua sisi flight dan bordes)','m¹',32,450000,'Estimasi dari model: 2 tangga × (4 flight sisi + 2 bordes sisi) ≈ 32 m; asumsi')
sub('N','Pembaruan model v4',s)
for col,w in zip('ABCDEFG',[7,62,7,11,18,20,85]): R.column_dimensions[col].width=w
R.freeze_panes='A5'

# ---------- Rekap ----------
K=wb.create_sheet('Rekap')
K['A1']='REKAPITULASI BIAYA (SEMUA DIBANGUN SEKALIGUS)'; K['A1'].font=f(True,s=13)
for j,h in enumerate(['Komponen','Rp','Rp/m² tertutup','Catatan'],1):
    c=K.cell(3,j,h); c.font=f(True,'FFFFFF'); c.fill=HDR
r=4
for code,name,sr in subs:
    K.cell(r,1,f'{code}. {name}').font=f(); K.cell(r,2,f'=RAB!F{sr}').font=f(c='008000'); r+=1
first,last=4,r-1
def line(label,formula,note='',bold=False):
    global r
    K.cell(r,1,label).font=f(bold); c=K.cell(r,2,formula); c.font=f(bold); K.cell(r,4,note).font=f(s=9); r+=1; return r-1
dl=line('Biaya konstruksi langsung',f'=SUM(B{first}:B{last})','',True)
oh=line('Overhead & profit kontraktor',f"=B{dl}*{P['oh']}")
sb=line('Subtotal konstruksi',f'=B{dl}+B{oh}','',True)
ct=line('Dana tak terduga',f"=B{sb}*{P['cont']}")
ds=line('Desain / DED',f"=B{sb}*{P['des']}")
mk=line('Pengawasan',f"=B{sb}*{P['mk']}")
pbg=line('PBG (retribusi + administrasi)',f"={P['ret']}*{P['luasPBG']}+{P['adm']}+{P['ukur']}+{P['kons']}",'Perkiraan; tarif resmi mengikuti Perda/DPMPTSP Kab. Bandung')
sv=line('Survei & uji tanah (sudah termasuk di A.1, tidak dihitung ganda)','=0','Info saja')
tot=line('TOTAL BIAYA BANGUN',f'=B{sb}+B{ct}+B{ds}+B{mk}+B{pbg}','',True)
ln=line('Harga tanah',f"={P['tanah']}*{P['luastanah']}",'Dari pengguna')
gt=line('TOTAL TANAH + RUMAH',f'=B{tot}+B{ln}','',True)
for rr in range(4,r):
    if K.cell(rr,2).value is not None: K.cell(rr,2).number_format=IDR
    if rr<=gt and rr!=ln and rr!=gt and rr!=sv: 
        c=K.cell(rr,3,f"=B{rr}/{P['luas']}"); c.number_format=IDR; c.font=f()
    for j in range(1,5): K.cell(rr,j).border=BD
for rr in (dl,sb,tot,gt):
    for j in range(1,4): K.cell(rr,j).fill=SUB
r+=1
K.cell(r,1,'Skenario (total biaya bangun)').font=f(True); r+=1
for lab,fac in (('Hemat',P['hemat']),('Realistis (dasar)',None),('Konservatif',P['kons2'])):
    K.cell(r,1,lab).font=f(); c=K.cell(r,2,f'=B{tot}*{fac}' if fac else f'=B{tot}'); c.number_format=IDR; c.font=f()
    c=K.cell(r,3,f"=B{r}/{P['luas']}"); c.number_format=IDR; c.font=f(); r+=1
r+=1
K.cell(r,1,'Uji kewajaran (pembanding publik, konstruksi saja)').font=f(True); r+=1
K.cell(r,1,'Biaya konstruksi langsung + overhead per m²').font=f(); c=K.cell(r,2,f"=B{sb}/{P['luas']}"); c.number_format=IDR; c.font=f()
K.cell(r,4,'Pembanding: Rp4,8–5 jt/m² rumah 2 lantai (Detik 2025); menengah Rp4,8–6,5 jt/m² (Tricipta Karya, Bandung). Rumah lereng 3 lantai biasanya di atas ini.').font=f(s=9); r+=1
K.cell(r,1,'Selisih terhadap batas atas Rp6,5 jt/m²').font=f(); c=K.cell(r,2,f"=B{r-1}-6500000"); c.number_format=IDR;c.font=f()
for col,w in zip('ABCD',[58,20,18,95]): K.column_dimensions[col].width=w

# ---------- Bahan ----------
B=wb.create_sheet('Bahan')
B['A1']='DAFTAR KEBUTUHAN BAHAN (PERKIRAAN DARI VOLUME RAB)'; B['A1'].font=f(True,s=13)
B['A2']='Koefisien (biru) = perkiraan praktik umum, BUKAN koefisien AHSP resmi. Verifikasi dengan konsultan struktur/QS. Termasuk waste ±5–10% sesuai kolom.'; B['A2'].font=f(i=True)
for j,h in enumerate(['Material','Sat','Basis volume','Koefisien /satuan basis','Waste','Kebutuhan','Catatan'],1):
    c=B.cell(4,j,h); c.font=f(True,'FFFFFF'); c.fill=HDR
beton=f"({vol['kolom']}+{vol['balok']}+{vol['pelat']}+{vol['tangga']}+{vol['poer']}+{vol['nstair']})"
mats=[
('Semen (struktur K-250)','sak 50kg',f'={beton}',8.0,0.05,'beton ±94 m³ × ±8 sak/m³'),
('Pasir beton','m³',f'={beton}',0.5,0.08,''),
('Batu split/kerikil','m³',f'={beton}',0.75,0.08,''),
('Besi beton (campuran Ø8–Ø16)','kg',f'={beton}',130,0.05,'±130 kg/m³ (pelat/balok lebih berat; hitung dari gambar struktur)'),
('Kawat bendrat','kg',f'={beton}',2.0,0.0,''),
('Kayu/multiplek bekisting','lembar',f'={beton}',3.5,0.0,'dipakai ulang'),
('Bata ringan 10 cm (60×20×10)','m³',f"={vol['hebel']}",0.10,0.05,'0,10 m³ per m² dinding'),
('Perekat bata ringan (mortar instan)','sak 40kg',f"={vol['hebel']}",0.25,0.05,'perkiraan'),
('Semen plester','sak 50kg',f"={vol['plester']}",0.12,0.05,'plester 1,5 cm'),
('Pasir pasang/plester','m³',f"={vol['plester']}",0.03,0.10,''),
('Baja ringan (rangka atap) ','m²',f"={vol['atap']}",1.0,0.05,''),
('Penutup atap (genteng/metal)','m²',f"={vol['atap']}",1.0,0.05,'sesuai pilihan'),
('Gypsum/rangka plafon','m²',f"={vol['plafon']}",1.0,0.05,''),
('Keramik/granit lantai','m²',f"={vol['keramik']}",1.0,0.07,''),
('Keramik dinding KM','m²',f"={vol['keramikkm']}",1.0,0.07,''),
('Cat tembok (interior+eksterior)','liter',f"={vol['cat']}",0.28,0.0,'2 lapis + plamir/cat dasar (perkiraan)'),
('Pipa PVC air bersih/kotor + fitting','ls',f"=1",1,0,'sesuai gambar MEP'),
('Kabel & MCB','titik',f"={vol['listrik']}",1,0,'sesuai gambar listrik'),
('Kusen alumunium + kaca','m²',f"={vol['jendela']}",1.0,0.03,''),
('Daun pintu + kusen','unit',f"={vol['pintu']}",1,0,''),
('Sanitair','set',f"={vol['sanitair']}",1,0,''),
]
for i,(m,s_,bs,k,w,n) in enumerate(mats,5):
    B.cell(i,1,m).font=f(); B.cell(i,2,s_).font=f(); c=B.cell(i,3,bs); c.font=f(c='008000'); c.number_format='#,##0.0'
    c=B.cell(i,4,k); c.font=f(c=BLUE); c.number_format='0.00'
    c=B.cell(i,5,w); c.font=f(c=BLUE); c.number_format='0%'
    c=B.cell(i,6,f'=ROUNDUP(C{i}*D{i}*(1+E{i}),0)'); c.font=f(True); c.number_format='#,##0'
    B.cell(i,7,n).font=f(s=9)
    for j in range(1,8): B.cell(i,j).border=BD
for col,w in zip('ABCDEFG',[40,11,16,22,8,14,70]): B.column_dimensions[col].width=w
# fix mixed-unit rows with basis=1 (pipa ls)
# ---------- Jadwal ----------
J=wb.create_sheet('Jadwal')
J['A1']='JADWAL PERKIRAAN (MINGGU) — dari mulai survei sampai serah terima'; J['A1'].font=f(True,s=13)
J['A2']='Mulai & Durasi (biru) = asumsi, ubah sesuai kontraktor. Pembanding: rumah 2 lantai 6–12 bulan (Medcom 2025). Musim hujan memperlambat galian & pengecoran.'; J['A2'].font=f(i=True)
heads=['Tahap','Mulai (mgg)','Durasi (mgg)','Selesai (mgg)']
tasks=[('PRA-KONSTRUKSI',None,None),
('Survei topografi & uji tanah',1,3),('Geoteknik & analisis lereng',4,4),('Desain arsitektur + DED struktur/MEP',3,10),
('Pengajuan KKPR/KRK & PBG (SIMBG)',12,8),('Finalisasi RAB, tender & kontrak kontraktor',11,5),
('KONSTRUKSI',None,None),
('Persiapan lahan, bouwplank, direksi keet',20,2),('Galian & dinding penahan tanah',22,8),('Bore pile, poer & sloof',24,6),
('Struktur L3 (pelat −6,60, kolom, dek)',30,8),('Struktur L2 (pelat −3,30)',38,8),('Struktur L1 + podium carport',46,6),
('Pasang dinding bata ringan',40,14),('Rangka & penutup atap',52,6),('Rough-in MEP (listrik, pipa)',46,12),
('Plesteran & aci',50,8),('Kusen, pintu, jendela & kaca',54,6),('Plafon',56,5),('Lantai & keramik KM',58,8),
('Pengecatan',64,6),('Sanitair & finishing MEP',66,4),('Railing, carport, lansekap dasar',68,4),('Rooftop: dak, gazebo, toren, kebun & kandang',58,14),('Pagar keliling & gerbang',62,6),('Teras taman, kolam & kamar tamu/ART',60,12),
('PENYELESAIAN',None,None),('Pembersihan, uji fungsi, serah terima, SLF',71,4)]
W=78
for j,h in enumerate(heads,1):
    c=J.cell(4,j,h); c.font=f(True,'FFFFFF'); c.fill=HDR
for w in range(1,W+1):
    c=J.cell(4,4+w,w); c.font=f(True,'FFFFFF',8); c.fill=HDR; c.alignment=Alignment(horizontal='center')
    J.column_dimensions[L(4+w)].width=2.6
rr=5
for t,s_,d in tasks:
    J.cell(rr,1,t).font=f(s_ is None)
    if s_ is None:
        for j in range(1,5): J.cell(rr,j).fill=SUB
    else:
        c=J.cell(rr,2,s_); c.font=f(c=BLUE); c=J.cell(rr,3,d); c.font=f(c=BLUE)
        J.cell(rr,4,f'=B{rr}+C{rr}-1').font=f()
        for w in range(1,W+1):
            J.cell(rr,4+w,f'=IF(AND({w}>=$B{rr},{w}<=$D{rr}),1,"")').font=f(s=6,c='FFFFFF')
    rr+=1
last=rr-1
J.conditional_formatting.add(f'E5:{L(4+W)}{last}',FormulaRule(formula=['E5=1'],fill=PatternFill('solid',bgColor='3E7C59',fgColor='3E7C59')))
J.cell(rr+1,1,'Total durasi (minggu)').font=f(True); J.cell(rr+1,4,f'=MAX(D5:D{last})').font=f(True)
J.cell(rr+2,1,'Total durasi (bulan, ÷4,33)').font=f(True); c=J.cell(rr+2,4,f'=D{rr+1}/4.33'); c.number_format='0.0'; c.font=f(True)
J.cell(rr+3,1,'Durasi konstruksi saja (mgg, tahap 20 s/d akhir)').font=f(); J.cell(rr+3,4,f'=D{rr+1}-B12+1').font=f()
J.column_dimensions['A'].width=46
for col in 'BCD': J.column_dimensions[col].width=11
J.freeze_panes='E5'
wb.save('/mnt/user-data/outputs/rumah/RAB-Rumah-350m2.xlsx')
