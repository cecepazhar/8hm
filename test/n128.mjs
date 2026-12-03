import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
const ev=(f,a)=>pg.evaluate(f,a);
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000}); await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(2500);
console.log(JSON.stringify(await ev(()=>{ const H=window.__house,c=window.city16; H.SET.era='modern'; c.force(true); c.reset(); H.RES.koin=2000000000; const o={};
  // pasar beli sayur kebun
  c.build('c0','pasar'); c.simDays(3); H.RES.sayur=30; const c0=H.RES.koin; c.simDays(1); o.sayurLeft=H.RES.sayur; o.sayurPaidApprox=Math.round((H.RES.koin-c0)/1000);
  // perumahan: sewa
  c.build('b3','perumahan'); c.simDays(4); const C=c.C(); o.pop=C.pop; o.target=c.popTarget(); const pb=C.pl.b3; o.rentInc=Math.round((pb.incY||0)/1000);
  // berkah/penduduk
  const p0=C.pop, bk=C.berkah; c.build('b2','masjid'); c.simDays(10); o.pop_after_masjid=[p0,C.pop,bk,C.berkah];
  // angkot
  c.buyAngkot(); o.angkot=C.angkot; c.simDays(3); o.angInc=Math.round(C.ang.inc/1000)+'/'+Math.round(C.ang.cost/1000);
  // konveksi sinergi
  const toko=(k)=>{ c.build('b1','toko'); c.simDays(2); return Math.round(C.pl.b1.incY/1000); }; o.tokoSebelum=toko(); c.build('b4','konveksi'); c.simDays(4); o.tokoSesudah=Math.round(C.pl.b1.incY/1000);
  // tarif murah vs mahal pasar
  const seg=t=>{ c.tarif('c0',t); c.simDays(2); const b=C.pl.c0; return [b.vd||0,Math.round(b.incY/1000)]; }; o.tarif={murah:seg(0),standar:seg(1),mahal:seg(2)};
  // modul tahap
  c.build('c2','warung'); const b2=C.pl.c2; o.stage=[b2.st,b2.stg]; return o; })));
await ev(()=>{ window.city16.reset(); });
console.log('errs',JSON.stringify(errs.slice(0,5)));
await b.close(); srv.close(); process.exit(0);
