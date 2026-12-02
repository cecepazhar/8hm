import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>{ document.querySelector('.sp-chips[data-k="era"] button[data-v="awal"]').click(); });
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(2500);
const st=()=>pg.evaluate(()=>({id:window.story16.S16.id,cap:document.getElementById('s16cap').textContent,who:document.getElementById('s16who').textContent,txt:document.getElementById('s16txt').textContent.slice(0,90),btns:[...document.querySelectorAll('#s16ch button')].map(b=>b.textContent),skip:document.getElementById('s16skip').textContent}));
console.log('EN',JSON.stringify(await st()));
const nx=async()=>{ await pg.waitForFunction(()=>window.story16.S16.done,{timeout:8000}); await pg.evaluate(()=>window.story16.sGo('next')); await sl(150); };
await nx(); await nx(); await pg.waitForFunction(()=>window.story16.S16.done,{timeout:8000});
console.log('n3',JSON.stringify(await st())); await pg.screenshot({path:'/tmp/st5.png'});
// keyboard: press digit 1 must NOT switch character
await pg.keyboard.press('Digit2'); await sl(400);
console.log('after key1',(await st()).id, 'PL', await pg.evaluate(()=>window.__house.PL.id));
// reload to test resume
await pg.reload(); await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(1500);
console.log('resume ask',JSON.stringify(await st()));
await pg.evaluate(()=>document.querySelector('#s16ch button[data-i="resume"]').click()); await sl(2500);
await pg.waitForFunction(()=>window.story16.S16.done,{timeout:8000});
console.log('resumed',JSON.stringify(await st()));
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
