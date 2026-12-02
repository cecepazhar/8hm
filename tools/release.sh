#!/bin/bash
# salin index.html ke paket online & lokal
set -e
cp /home/claude/rumah/index.html /mnt/user-data/outputs/rumah/index.html
python3 - <<'PY'
s=open('/home/claude/rumah/index.html').read()
s=s.replace('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','./vendor/three/build/three.module.js').replace('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/','./vendor/three/examples/jsm/')
open('/mnt/user-data/outputs/rumah-lokal/index.html','w').write(s)
PY
echo released
