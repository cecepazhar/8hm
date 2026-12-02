import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>{ const h=document.querySelector('#spHour'); h.value=10; h.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('.sp-chips[data-k="speed"] button[data-v="10"]').click(); });
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(2000);
const info=()=>pg.evaluate(()=>{const H=window.__house; const n=H.NPCS.putri5; return JSON.stringify({h:+(H.GC.min/60).toFixed(1),sick:n.sick,st:n.state,tk:n.taken,off:n.off,car:n.carried,sch:n.sch,pl:H.PL.id,hid:n.hidden,kl:n._kl,stw:H.STW.map(w=>[+w.x.toFixed(1),+w.z.toFixed(1)])});});
await pg.evaluate(()=>{ window.dispatchEvent(new KeyboardEvent('keydown',{code:'Digit1',key:'1'})); }); await sl(500);
await pg.evaluate(()=>{const H=window.__house; H.autoplay16end&&H.autoplay16end(); const n=H.NPCS.putri5; n.sick=2000; n.P.sick=true; n.state='rest'; n.restT=50;});
await pg.evaluate(()=>{const H=window.__house; const n=H.NPCS.putri5; n.route=[]; n.goal=null; n.state='rest'; n.restT=999;});
for(let i=0;i<3;i++){ await sl(3000); console.log(await info()); }
await pg.evaluate(()=>{const H=window.__house; const w=H.STW[0]; w.i=w.pts.length-1; w.x=w.pts[w.i][0]+.2; w.z=w.pts[w.i][1];});
for(let i=0;i<4;i++){ await sl(5000); console.log('after',await info()); await pg.evaluate(()=>{const H=window.__house; const w=H.STW[0]; if(w){ w.i=w.pts.length-1; w.x=w.pts[w.i][0]+.2; w.z=w.pts[w.i][1]; }}); }
console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); srv.close();
