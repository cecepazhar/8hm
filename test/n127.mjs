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
await ev(()=>{ const H=window.__house,c=window.city16; H.SET.era='modern'; c.force(true); c.reset(); c.loan(); H.RES.koin=900000000; c.build('c2','musholla'); c.build('c0','pasar'); c.build('b1','toko'); c.build('b2','masjid'); c.build('b3','sd'); c.build('b4','pombensin'); c.build('c1','rs'); c.build('c3','kampus'); c.build('a4','kafe'); H.GC.paused=false; H.GC.min+=60*24*3; });
await sl(4000);
await ev(()=>{ const c=window.city16; c.build; });
await ev(()=>{ const H=window.__house; H.GC.min+=60*24*3; }); await sl(4000);
await ev(()=>{ const c=window.city16,H=window.__house; H.GC.paused=true; H.rig.position.set(-8,0,-2); const ctl=document.querySelector('#walkBtn')||[...document.querySelectorAll('button')].find(b=>/Walk around/.test(b.textContent)); ctl&&ctl.click(); });
for(const [i,y] of [[1,Math.PI/2],[2,-Math.PI/2],[3,0],[4,Math.PI]]){ await ev((y)=>{ window.__house.setYaw(y); },y); await sl(800); await pg.screenshot({path:'/tmp/d'+i+'.png'}); }
console.log(JSON.stringify(await ev(()=>{ const c=window.city16,C=c.C(); return Object.entries(C.pl).map(([k,b])=>k+':'+b.t+':'+b.st); })));
console.log('errs',JSON.stringify(errs.slice(0,5)));
await b.close(); srv.close(); process.exit(0);
