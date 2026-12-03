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
await ev(()=>{ const H=window.__house,c=window.city16; H.SET.era='awal'; c.force(true); c.reset(); c.loan(); });
console.log('legacy awal',JSON.stringify(await ev(()=>{ const L=window.__leg16; const [a,b,c0,c1]=L.M.sd; let vis=0; for(let i=a;i<b;i++) if(L.G.children[i].visible) vis++; return {sdVisible:vis,of:b-a}; })));
console.log('build',JSON.stringify(await ev(()=>{ const c=window.city16; return [c.build('c2','musholla'),c.build('c0','warung'),c.build('b1','pasar')]; })));
await ev(()=>{ const H=window.__house; H.rig.position.set(-7,0,-12); H.setYaw(Math.PI/2); H.GC.paused=false; H.GC.speed=3; });
await sl(1500); await pg.screenshot({path:'/tmp/c1.png'});
await ev(()=>{ window.__house.GC.min+=60*30; }); await sl(3500);
await ev(()=>{ window.__house.GC.min+=60*30; }); await sl(3500);
console.log('state',JSON.stringify(await ev(()=>{ const c=window.city16,C=c.C(); return {t:C.t, pl:Object.entries(C.pl).map(([k,b])=>k+':'+b.t+':'+b.st+':'+b.stg), cit:c.CIT().length, workers:c.WORKERS().length}; })));
await pg.screenshot({path:'/tmp/c2.png'});
// jalan real-time 25 detik
await ev(()=>{ const H=window.__house; H.GC.speed=6; H.GC.min=Math.floor(H.GC.min/1440)*1440+8*60; });
const v0=await ev(()=>{ const C=window.city16.C(); return [C.vis,Math.round(C.paid/1000),window.__house.RES.koin/1000]; });
await sl(25000);
console.log('realtime',JSON.stringify(v0),JSON.stringify(await ev(()=>{ const c=window.city16,C=c.C(),H=window.__house; return {vis:C.vis,paid:Math.round(C.paid/1000),cash:H.RES.koin/1000,cit:c.CIT().length,pops:c.pops().length,last:c.pops().slice(-4),hr:H.GC.min/60%24}; })));
await pg.screenshot({path:'/tmp/c3.png'});
// kas minus
await ev(()=>{ const H=window.__house,c=window.city16; H.RES.koin=0; c.dailyStep(); });
console.log('lowcash',JSON.stringify(await ev(()=>{ const C=window.city16.C(); return Object.entries(C.pl).map(([k,b])=>k+':'+b.st); })));
await ev(()=>{ const H=window.__house,c=window.city16; H.RES.koin=500000000; c.dailyStep(); });
console.log('reopen',JSON.stringify(await ev(()=>{ const C=window.city16.C(); return Object.entries(C.pl).map(([k,b])=>k+':'+b.st); })));
// panel
await ev(()=>{ window.city16.open(); }); await sl(500); await pg.screenshot({path:'/tmp/c4.png'});
console.log('panel',JSON.stringify(await ev(()=>({len:document.getElementById('ctyP').innerText.length, btn:document.querySelectorAll('#ctyP button').length}))));
console.log('errs',JSON.stringify(errs.slice(0,5)));
await b.close(); srv.close(); process.exit(0);
