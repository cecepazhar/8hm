import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await pg.waitForFunction(()=>{const b=document.querySelector('#spStart');return b&&!b.disabled;},{timeout:20000});
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(3000);
await pg.evaluate(()=>{const s=document.querySelector('#story16'); if(s&&s.classList.contains('on')) document.querySelector('#story16 [data-s=free],#story16 button')?.click();});
await pg.click('#camBtn'); await sl(500);
console.log('on',await pg.evaluate(()=>document.querySelector('#ph16').classList.contains('on')));
const out={};
for(const [ar,fmt,filt,hq] of [['0','png','none',false],['9:16','jpg','warm',false],['1:1','png','bw',true],['16:9','jpg','vivid',false]]){
  await pg.evaluate((ar,fmt,filt,hq)=>{Object.assign(window.photo16.P,{ar,fmt,filt,hq});},ar,fmt,filt,hq);
  await pg.evaluate(()=>window.photo16.shoot()); await sl(800);
  out[ar+'/'+fmt+'/'+filt+(hq?'/hq':'')]=await pg.evaluate(()=>window.__photoLast);
  if(ar==='9:16'){ const d=await pg.evaluate(async()=>{const c=window.photo16.capture(); return c.toDataURL('image/jpeg',.9);}); (await import('fs')).writeFileSync('/tmp/ph_916.jpg',Buffer.from(d.split(',')[1],'base64')); }
}
console.log(JSON.stringify(out,null,1));
console.log('prev',await pg.evaluate(()=>document.querySelector('#phPrev').classList.contains('on')+' '+document.querySelector('#phPrev .card').innerText.slice(0,120).replace(/\n/g,'|')));
await pg.evaluate(()=>window.photo16.gallery()); await sl(500);
console.log('gal',await pg.evaluate(()=>document.querySelector('#phPrev .card h3').innerText+' imgs='+document.querySelectorAll('#phPrev .grid img').length));
await pg.screenshot({path:'/tmp/ph_ui.png'});
console.log('errs',JSON.stringify(errs));
await b.close(); srv.close();
