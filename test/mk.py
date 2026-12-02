import re
s=open('/home/claude/rumah/index.html').read()
s=re.sub(r'<script type="importmap">.*?</script>','<script type="importmap">\n{"imports":{\n "three":"/node_modules/three/build/three.module.js",\n "three/addons/":"/node_modules/three/examples/jsm/"}}\n</script>',s,count=1,flags=re.S)
open('/home/claude/test/index.test.html','w').write(s)
