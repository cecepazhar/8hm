import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
const key=(c)=>pg.evaluate((c)=>window.dispatchEvent(new KeyboardEvent('keydown',{code:c,key:c})),c);
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>{ document.querySelector('#spStart').click(); }); await sl(1500);
await key('Digit2'); await sl(800); await pg.evaluate(()=>window.__house.autoplay16end()); // Umi
const toastT=()=>pg.evaluate(()=>{ const t=document.querySelector('#toast,.toast'); return t&&t.textContent; });
await pg.evaluate(()=>window.__house.mesra16()); await sl(300); console.log('mesra siang:',await toastT());
await pg.evaluate(()=>{ const H=window.__house; H.F16.preg={start:Date.now()-0}; }); // belly test w/ game date
console.log('parked',await pg.evaluate(()=>window.__house.PARKED.length));
await pg.evaluate(()=>{ const H=window.__house; H.birth16&&0; });
// birth
await pg.evaluate(()=>{ window.__house.F16.preg=null; window.__house.birth16(); }); await sl(12000);
console.log('modal', await pg.evaluate(()=>!!document.getElementById('babyN')));
await pg.evaluate(()=>{ document.getElementById('babyN').value='Zaid'; document.querySelector('[data-g^="baby:"]').click(); }); await sl(500);
console.log('kids', await pg.evaluate(()=>JSON.stringify(window.__house.F16.kids.map(k=>k.n))), await toastT());
// theft
await pg.evaluate(()=>{ const H=window.__house; const v=H.PARKED[0]; H.rig.position.set(v.x+2.5,0,v.z); });
await pg.evaluate(()=>window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE',key:'e'}))); await sl(1500);
console.log('theft dosa', await pg.evaluate(()=>JSON.stringify({dosa:window.__house.F16.dosa,drive:!!window.__house.PL.drive})), await toastT());
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
