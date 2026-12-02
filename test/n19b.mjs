import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8814);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); await pg.goto('http://localhost:8814/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const out=await pg.evaluate(()=>{ const H=window.__house; for(const k in H.NPCS) H.NPCS[k].hidden=true; const res=[]; let ok=0,bad=0;
 for(const d of H.DOORS){ if(d.type==='win'||d.name==='gerbang') continue; const y=d.L?d.L.y:d.y0; const hor=d.o==='h'; const offs=d.type==='slide'?[-d.w/4,d.w/4]:[0]; const along=hor?[0,1]:[1,0]; 
  for(const dir of [1,-1]){ let any=false; for(const of_ of offs){ for(const d2 of H.DOORS){ if(d2.coll) d2.coll.off=true; }
   const p=H.rig.position; const cxx=d.cx+(hor?of_:0), czz=d.cz+(hor?0:of_); const sx=cxx-(hor?0:dir*1.1), sz=czz-(hor?dir*1.1:0); let sy=H.surfaceAt(sx,sz,y+.05); if(sy===null||Math.abs(sy-y)>1.2) sy=H.surfaceAt(sx,sz,y+2); p.set(sx,sy===null?y:sy,sz);
   const tx=cxx+(hor?0:dir*1.1), tz=czz+(hor?dir*1.1:0); let ok2=false;
   for(let i=0;i<500;i++){ const dx=tx-p.x,dz=tz-p.z; const L=Math.hypot(dx,dz); const prog=hor?(p.z-d.cz)*dir:(p.x-d.cx)*dir; if(prog>.45){ok2=true;break;} if(L<.05) break; const st=Math.min(.05,L); H.stepMove(dx/L*st,dz/L*st,.016); }
   if(ok2) any=true; } if(any) ok++; else { bad++; res.push({door:[d.cx,d.cz,d.w,y],dir}); } } }
 return {ok,bad,res}; });
console.log(JSON.stringify(out)); await b.close(); srv.close();
