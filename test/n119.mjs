import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
await sl(6000); console.log("pre",JSON.stringify(errs).slice(0,600)); await pg.waitForFunction(()=>{const b=document.querySelector("#spStart");return b&&!b.disabled;},{timeout:20000});
const g=await pg.evaluate(()=>{const N=window.story16.STORY.nodes; const bad=[],seen=new Set(); const q=['n1']; while(q.length){const id=q.pop(); if(seen.has(id)) continue; seen.add(id); const n=N[id]; if(!n){bad.push('missing '+id); continue;} const nx=[]; if(n.next) nx.push(n.next); if(n.ch2) n.ch2.forEach(c=>nx.push(c.next)); for(const x of nx){ if(x!=='end') q.push(x); } if(!n.t||!n.t.id||!n.t.en) bad.push('text '+id); } const unreached=Object.keys(N).filter(k=>!seen.has(k)); return {total:Object.keys(N).length,reached:seen.size,bad,unreached}; });
console.log('graph',JSON.stringify(g));
await pg.evaluate(()=>document.querySelector('#spStart').click()); await sl(1500);
// pilih era awal lewat story16 langsung
const run=async(pick)=>{ return await pg.evaluate(async(pick)=>{ const S=window.story16; S.S16.skip=true; S.sOpen(false); const path=[]; let guard=0; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); while(S.S16.id!=='end'&&guard++<80){ const nd=S.STORY.nodes[S.S16.id]; path.push(S.S16.id); await sleep(30); if(!S.S16.done){ S.sGo('next'); await sleep(10);} const i=nd.ch2?Math.min(pick,nd.ch2.length-1):'next'; S.sGo(i); await sleep(20); } return {path:path.join('>'),end:S.S16.id,flags:S.S16.flags,stat:S.S16.stat,cap:document.getElementById('s16cap').textContent,txt:document.getElementById('s16txt').innerText.slice(0,160)}; },pick); };
const a=await run(0); console.log('A',JSON.stringify(a));

await pg.screenshot({path:'/tmp/st_end.png'});
console.log('errs',JSON.stringify(errs));
await b.close(); srv.close();
