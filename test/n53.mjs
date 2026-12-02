import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.evaluate(()=>{ document.querySelector('#spStart').click(); }); await new Promise(r=>setTimeout(r,1500));
await pg.evaluate(()=>{ const H=window.__house; H.chooseChar('abi'); H.setMode('walk'); });
console.log('nodes', await pg.evaluate(()=>{ const H=window.__house; const c={}; H.RS13.forEach(n=>c[n.kind]=(c[n.kind]||0)+1); return JSON.stringify(c); }));
// jalan keluar lewat gerbang belakang
console.log('walk', await pg.evaluate(()=>{ const H=window.__house; const out=[]; for(const [x0,z0] of [[30,3.7],[30,4.4]]){ H.rig.position.set(x0,H.surfaceAt(x0,z0,-6)??-8,z0); for(let i=0;i<700;i++) H.stepMove(.08,0,.05); out.push(H.rig.position.x.toFixed(1)+','+H.rig.position.y.toFixed(1)+','+H.rig.position.z.toFixed(1)); } return out.join(' | '); }));
await b.close(); srv.close();
