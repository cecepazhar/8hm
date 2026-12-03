import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; }); pg.on("pageerror",e=>console.log("PE",e.message)); pg.on("console",m=>{ if(m.type()==="error") Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)).catch(()=>"?"))).then(v=>console.log("CE",v.join(" ").slice(0,400))); });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
const ev=(f,a)=>pg.evaluate(f,a); await pg.evaluate(()=>{window.__ERA='awal';});
const out=await ev(()=>{ const c=window.city16, H=window.__house; H.SET.era=window.__ERA||'modern'; c.force(true); c.reset(); const era=H.SET.era; c.loan();
  const plan=[["c2","musholla"],["c0","warung"],["b1","pasar"],["b2","masjid"],["c0","toko"],["a4","kafe"],["b3","perumahan"],["b4","konveksi"],["c3","kampus"],["c1","rs"],["b3x","x"]];
  const res=[]; let pi=0; const opSum=()=>Object.values(c.C().pl).filter(b=>b.st!=='build').reduce((s,b)=>s+c.TY[b.t].op,0);
  for(let d=0; d<120; d++){ const C=c.C(); const pl=plan[pi]; if(pl&&!c.canBuild(pl[0],pl[1])&&H.RES.koin/1000-c.TY[pl[1]].p>=2*opSum()){ c.build(pl[0],pl[1]); pi++; }
    const r=c.simDays(1)[0]; if(d%8===7||d<2) res.push([d+1,r.cash,r.pop,r.berkah,r.inc,r.vis,Object.values(C.pl).filter(b=>b.st==='closed').length, pi, opSum(), Math.round(C.loan/1000)]); }
  return {era,res,pl:Object.entries(c.C().pl).map(([k,b])=>k+':'+b.t+':'+b.st)}; });
console.log(JSON.stringify(out.era), out.pl.join(' ')); for(const r of out.res) console.log(r.join('\t'));
await b.close(); srv.close(); process.exit(0);
