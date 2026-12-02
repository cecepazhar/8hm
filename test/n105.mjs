import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>{ const h=document.querySelector('#spHour'); h.value=9; h.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('.sp-chips[data-k="speed"] button[data-v="1"]').click(); });
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(2000);
await pg.evaluate(()=>{ window.dispatchEvent(new KeyboardEvent('keydown',{code:'Digit1',key:'1'})); }); await sl(800); await pg.evaluate(()=>window.__house.autoplay16end());
console.log(await pg.evaluate(()=>{ const H=window.__house; H.cmd16('olahraga'); return JSON.stringify(Object.values(H.NPCS).filter(n=>n.cmd).map(n=>n.id+':'+(n.cmd.spot||n.cmd.kind))); }));
for(let i=0;i<10;i++){ await sl(8000); console.log(i*8+8,'s',await pg.evaluate(()=>{ const H=window.__house; return Object.values(H.NPCS).filter(n=>n.cmd).map(n=>{const sp=H.SPOTS[n.cmd.spot]; return n.id+' '+n.state+' d='+(sp?Math.hypot(n.x-sp.p[0],n.z-sp.p[1]).toFixed(1):'?')+' pose='+n.pose+' z='+n.zone;}).join(' | ');})); }
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
