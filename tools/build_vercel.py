#!/usr/bin/env python3
"""Bangun paket Vercel: index.html (skrip di-minify, tanpa CDN) + vendor three min + ikon + manifest + vercel.json"""
import re,os,shutil,subprocess,gzip,json
SRC='/home/claude/rumah/index.html'; OUT='/mnt/user-data/outputs/8hm/vercel'; ES='/tmp/bt/node_modules/.bin/esbuild'
AS='/mnt/user-data/uploads/Product/8hm/assets/8house-logo'; TH='/home/claude/test/node_modules/three'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/vendor/addons'); os.makedirs(OUT+'/icons')
def mini(code,loader='js'):
    r=subprocess.run([ES,'--minify-whitespace','--minify-syntax','--target=esnext','--loader='+loader],input=code.encode(),capture_output=True)
    if r.returncode: raise SystemExit('esbuild gagal: '+r.stderr.decode()[:600])
    return r.stdout.decode()
s=open(SRC).read()
# skrip modul/inline
def sub(m):
    attrs,body=m.group(1),m.group(2)
    if 'src=' in attrs or not body.strip() or not (attrs.strip()=='' or 'module' in attrs): return m.group(0)
    return '<script%s>%s</script>'%(attrs,mini(body))
s=re.sub(r'<script([^>]*)>(.*?)</script>',sub,s,flags=re.S)
# css inline
s=re.sub(r'<style>(.*?)</style>',lambda m:'<style>'+mini(m.group(1),'css')+'</style>',s,flags=re.S)
# importmap -> vendor lokal
s=re.sub(r'<script type="importmap">.*?</script>','<script type="importmap">{"imports":{"three":"./vendor/three.module.min.js","three/addons/":"./vendor/addons/"}}</script>',s,flags=re.S)
used=set(re.findall(r'three/addons/([\w/\.]+)',s))
for f in used:
    src=TH+'/examples/jsm/'+f; dst=OUT+'/vendor/addons/'+f; os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'w').write(mini(open(src).read()))
shutil.copy(TH+'/build/three.module.min.js',OUT+'/vendor/three.module.min.js')
# ikon & manifest
for n,d in [('8house-ikon-warna-512.png','icon-512.png'),('8house-ikon-warna-192.png','icon-192.png'),('8house-ikon-warna-32.png','favicon-32.png'),('8house-ikon-warna.svg','icon.svg')]: shutil.copy(AS+'/'+n,OUT+'/icons/'+d)
s=re.sub(r'<link rel="icon"[^>]*>','<link rel="icon" type="image/svg+xml" href="/icons/icon.svg"><link rel="alternate icon" type="image/png" href="/icons/favicon-32.png"><link rel="apple-touch-icon" href="/icons/icon-192.png"><link rel="manifest" href="/manifest.webmanifest">',s,count=1)
open(OUT+'/manifest.webmanifest','w').write(json.dumps({"name":"8 House Manglayang","short_name":"8 House","description":"Delapan jiwa, satu atap, di lereng Manglayang.","start_url":"/","display":"standalone","background_color":"#1F3A2E","theme_color":"#1F3A2E","icons":[{"src":"/icons/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/icons/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},indent=1))
open(OUT+'/vercel.json','w').write(json.dumps({"cleanUrls":True,"headers":[{"source":"/vendor/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=31536000, immutable"}]},{"source":"/icons/(.*)","headers":[{"key":"Cache-Control","value":"public, max-age=31536000, immutable"}]},{"source":"/","headers":[{"key":"Cache-Control","value":"public, max-age=0, must-revalidate"}]}]},indent=1))
s=s.replace('<script type="importmap">','<link rel="modulepreload" href="./vendor/three.module.min.js"><script type="importmap">',1)
open(OUT+'/index.html','w').write(s)
# ukuran
import brotli
def sz(p):
    b=open(p,'rb').read(); return len(b),len(gzip.compress(b,9)),len(brotli.compress(b,quality=11))
tot=[0,0,0]; rows=[]
for r,_,fs in os.walk(OUT):
    for f in sorted(fs):
        p=os.path.join(r,f); a=sz(p); rows.append((os.path.relpath(p,OUT),)+a); tot=[x+y for x,y in zip(tot,a)]
for r in rows: print('%-44s %9d %9d %9d'%r)
print('%-44s %9d %9d %9d'%(('TOTAL',)+tuple(tot)))
