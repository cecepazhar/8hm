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
await pg.evaluate(()=>{ document.querySelector('.sp-chips[data-k="speed"] button[data-v="10"]').click(); const h=document.querySelector('#spHour'); h.value=22.5; h.dispatchEvent(new Event('input',{bubbles:true})); });
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(2000);
await key('Digit2'); await sl(500); await pg.evaluate(()=>window.__house.autoplay16end());
const T=()=>pg.evaluate(()=>{const t=document.querySelector('#toast');return t&&t.textContent;});
console.log('hour',await pg.evaluate(()=>window.__house.GC.min/60), 'pl',await pg.evaluate(()=>window.__house.PL.id));
await sl(3000); console.log('kids',await pg.evaluate(()=>{const H=window.__house;return Object.values(H.NPCS).filter(n=>!['abi','umi','bayi'].includes(n.id)).map(n=>n.id+':'+n.state+':'+n.pose+':'+n.spot+':'+(n.zone)+':'+(n.sick?'sick':'')).join(' | ');}));
await pg.evaluate(()=>{const H=window.__house; H.GC.speed=0; H.GC.min=22.5*60; for(const n of Object.values(H.NPCS)){ if(['abi','umi','bayi'].includes(n.id)) continue; n.state='rest'; n.pose='sleep'; n.restT=999; n.route=[]; n.spot=H.BEDS[n.c.id]; const sp=H.SPOTS[n.spot]; if(sp){ const y={L1:0,L2:-3.3,L3:-6.6}[sp.z]; n.x=sp.p[0]; n.z=sp.p[1]; n.y=y; n.zone=sp.z; n.mesh.position.set(n.x,y,n.z); } } });
console.log('pos',await pg.evaluate(()=>Object.values(window.__house.NPCS).filter(n=>!['abi','umi','bayi'].includes(n.id)).map(n=>n.id+' '+[n.x,n.z,n.y].map(v=>v&&v.toFixed(1)).join(',')).join(' | ')));
await pg.evaluate(()=>{ Math.random=()=>0.1; }); await pg.evaluate(()=>window.__house.mesra16()); await sl(500); console.log('toast1',await T()); await sl(9000);
console.log('after',JSON.stringify(await pg.evaluate(()=>{const H=window.__house;return {lastDay:H.F16.lastDay,preg:H.F16.preg,fadeShown:getComputedStyle(document.getElementById('f16t').parentNode).display,umiNd:H.NPCS.umi.nd}})), await T());
await sl(3000); console.log('belly',await pg.evaluate(()=>{const H=window.__house;return JSON.stringify({preg:H.F16.preg&&1});}));
// lawan jenis: ganti ke Abi
await pg.evaluate(()=>{ window.dispatchEvent(new KeyboardEvent('keydown',{code:'Digit1',key:'1'})); }); await sl(800); await pg.evaluate(()=>window.__house.autoplay16end());
const w=await pg.evaluate(()=>{const H=window.__house; const f=H.WALK.find(w=>w.fem); if(!f) return null; H.GC.paused=false; return {n:H.WALK.length,fem:H.WALK.filter(w=>w.fem).length,pl:H.PL.id,x:f.P.root.position.x,z:f.P.root.position.z,vis:f.P.root.visible};});
console.log('walker',JSON.stringify(w));
for(let i=0;i<14;i++){ await pg.evaluate(()=>{const H=window.__house; const f=H.WALK.find(w=>w.fem&&w.P.root.visible)||H.WALK.find(w=>w.fem); H.rig.position.set(f.P.root.position.x+.6,f.P.root.position.y,f.P.root.position.z); H.PL.drive=null; }); await sl(1000); }
console.log('dosa',await pg.evaluate(()=>window.__house.F16.dosa), await T());
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
