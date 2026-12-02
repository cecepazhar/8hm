import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const root='/home/claude/test';
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]); if(p==='/')p='/index.test.html'; const f=path.join(root,p); if(!fs.existsSync(f)){r.writeHead(404);r.end();return;} const ext=path.extname(f); r.writeHead(200,{'content-type':ext==='.js'||ext==='.mjs'?'text/javascript':ext==='.html'?'text/html':'application/octet-stream'}); fs.createReadStream(f).pipe(r);}).listen(8823);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push('PE '+e.message)); pg.on('console',m=>{ if(m.type()==='error'&&!/Failed to load/.test(m.text())) {errs.push(m.text()); Promise.all(m.args().map(a=>a.evaluate(x=>x&&x.stack||String(x)))).then(v=>console.log('CE',v.join(' ').slice(0,500)));}; });
await pg.setViewport({width:1200,height:760}); await pg.goto('http://localhost:8823/',{waitUntil:'domcontentloaded'}); await new Promise(r=>setTimeout(r,9000));
const sl=ms=>new Promise(r=>setTimeout(r,ms));
await pg.screenshot({path:'/tmp/s0.png'});
pg.on("pageerror",e=>console.log("PE",e.message)); console.log("early",errs.length); await sl(100);
await pg.evaluate(()=>{ document.querySelector('#spStart').click(); }); await sl(1500);
await pg.evaluate(()=>{ const H=window.__house; H.chooseChar('putra13'); H.PL.view='fps'; H.setMode('walk'); });
// lompat
await pg.evaluate(()=>{ const H=window.__house; H.rig.position.set(14,H.surfaceAt(14,5,1)??0,5); });
await sl(500);
console.log('jump', await pg.evaluate(async()=>{ const H=window.__house; const y0=H.rig.position.y; window.dispatchEvent(new KeyboardEvent('keydown',{code:'Space'})); let mx=0; for(let i=0;i<30;i++){ await new Promise(r=>setTimeout(r,40)); mx=Math.max(mx,H.rig.position.y-y0); } await new Promise(r=>setTimeout(r,800)); return JSON.stringify({peak:+mx.toFixed(2),after:+(H.rig.position.y-y0).toFixed(3)}); }));
// jendela
console.log('wins', await pg.evaluate(()=>{ const H=window.__house; const W=H.DOORS.filter(d=>d.type==='win'); return W.length+' sample '+(W[0]?W[0].name+' '+W[0].cx.toFixed(1)+','+W[0].cz.toFixed(1)+' y0='+W[0].y0:''); }));
console.log('winopen', await pg.evaluate(async()=>{ const H=window.__house; const d=H.DOORS.find(d=>d.type==='win'); const before=d.coll.off; d.player=1; d.target=1; d.coll.off=true; for(let i=0;i<40;i++){ H.animDoors(.05); } const o=d.cur; const pos=d.o==='h'?d.pg.position.x:d.pg.position.z; d.player=0; d.target=0; d.coll.off=false; for(let i=0;i<60;i++){ H.animDoors(.05);} return JSON.stringify({before,cur:+o.toFixed(2),pos:+pos.toFixed(2),closed:d.cur}); }));
// pintu tangga atap
console.log('roof', await pg.evaluate(async()=>{ const H=window.__house; const d=H.DOORS.find(d=>d.name==='pintu tangga atap'); if(!d) return 'NO DOOR'; H.rig.position.set(19.8,3.3,7.4); await new Promise(r=>setTimeout(r,1200)); const a=d.target; return JSON.stringify({auto:d.auto,target:a,cx:d.cx,cz:d.cz}); }));
await pg.evaluate(()=>{ const H=window.__house; H.setYaw(-Math.PI/2,0); H.PL.view='fps'; });
const r=await pg.evaluate(async()=>{ const H=window.__house; const k=window.__keys; return 'keys '+!!k; });
console.log(r);
await pg.screenshot({path:'/tmp/r1.png'});

console.log('walkroof', await pg.evaluate(async()=>{ const H=window.__house; H.rig.position.set(19.0,3.3,7.4); const out=[]; for(let i=0;i<300;i++){ H.stepMove(1.6*.03,0,.03); H.animDoors(.03); const d=H.DOORS.find(d=>d.name==='pintu tangga atap'); const dx=d.cx-H.rig.position.x; d.auto=(Math.abs(dx)<1.7)?1:0; if(d.target!==d.auto){ d.target=d.auto; d.coll.off=!!d.target; } if(i%60==0) out.push(H.rig.position.x.toFixed(2)+','+H.rig.position.y.toFixed(2)); } out.push(H.rig.position.x.toFixed(2)+','+H.rig.position.y.toFixed(2)); return out.join(' | '); }));
console.log('errs',JSON.stringify(errs.slice(0,6))); await b.close(); srv.close();