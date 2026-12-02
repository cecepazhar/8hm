import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(1500);
const H=()=>pg.evaluate(()=>{const h=window.__house;return {on:h.MIS16.on&&h.MIS16.on.nm,i:h.MIS16.on&&h.MIS16.on.i,done:h.MIS16.done};});
await pg.evaluate(()=>{window.__house.autoplay16end&&window.__house.autoplay16end(); window.__house.misNew16();}); await sl(300); console.log('mulai',JSON.stringify(await H()));
for(let k=0;k<3;k++){ const st=await pg.evaluate(()=>{const h=window.__house;const m=h.MIS16.on; if(!m) return null; const p=h.MPLACE[m.st[m.i]]; h.rig.position.set(p.x,p.y,p.z); return p.n;}); if(!st) break; await sl(2500); console.log("ke",st,JSON.stringify(await H())); }
console.log('RES.koin',await pg.evaluate(()=>window.__house.RES.koin));
await pg.evaluate(()=>window.__buy16('motor')); console.log('veh',await pg.evaluate(()=>window.__house.BOUGHT16.length));
// night mesra
await pg.evaluate(()=>{const h=window.__house; h.F16.lastDay='';});
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
