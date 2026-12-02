import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8767);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const logs=[]; pg.on('pageerror',e=>logs.push('PAGEERROR: '+e.message));
await pg.goto('http://localhost:8767/',{waitUntil:'domcontentloaded',timeout:60000}); await new Promise(r=>setTimeout(r,10000));
const out=await pg.evaluate(()=>{ const H=window.__house; const N=H.NPCS; const st={}; const zones={}; const stuck=[]; let t=0; const dt=.05;
 for(const k in N){ st[k]={last:[N[k].x,N[k].z],still:0,goals:new Set(),walk:0}; zones[k]=new Set(); }
 for(let i=0;i<24000;i++){ t+=dt; H.animDoors&&H.animDoors(dt); H.npcUpdate(dt,t+1000);
  for(const k in N){ const n=N[k], s=st[k]; zones[k].add(n.zone); if(n.goal) s.goals.add(n.goal);
   if(n.state==='walk'){ s.walk+=dt; const d=Math.hypot(n.x-s.last[0],n.z-s.last[1]); if(d<.004){ s.still+=dt; s.max=Math.max(s.max||0,s.still); if(s.still>4&&!s.rep){ s.rep=1; stuck.push(k+' macet di ('+n.x.toFixed(2)+','+n.z.toFixed(2)+',y'+n.y.toFixed(2)+') zona '+n.zone+' ke '+n.goal+' route '+JSON.stringify(n.route.slice(0,2).map(p=>p.map(v=>+v.toFixed(2))))); } } else s.still=0; } else s.still=0;
   s.last=[n.x,n.z]; } }
 return {mx:Object.fromEntries(Object.keys(N).map(k=>[k,+(st[k].max||0).toFixed(1)])),stuck,sum:Object.fromEntries(Object.keys(N).map(k=>[k,{goals:[...st[k].goals].length,zones:[...zones[k]].join(','),jalan_s:Math.round(st[k].walk)}]))}; });
console.log(JSON.stringify(out,null,1)); console.log(logs.join('\n')||'tanpa galat'); await b.close(); srv.close();
