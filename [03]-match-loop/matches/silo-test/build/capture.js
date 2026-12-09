// node capture.js params.json out.png  (locked camera.json size)
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const [pj,out]=process.argv.slice(2); const P=JSON.parse(fs.readFileSync(pj)); const cam=JSON.parse(fs.readFileSync('camera.json'));
P.cam=cam;
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end();}s.writeHead(200,{'Content-Type':f.endsWith('.js')?'text/javascript':'text/html'});s.end(d);});}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader']}); const p=await b.newPage({viewport:{width:cam.res[0],height:cam.res[1]}});
 p.on('pageerror',e=>console.error('PAGE ERROR',e.message));
 await p.addInitScript(`window.PARAMS=${JSON.stringify(P)}`);
 await p.goto(`http://localhost:${srv.address().port}/scene.html`); await p.waitForFunction('window.DONE',null,{timeout:30000});
 await p.screenshot({path:out}); await b.close(); srv.close(); console.log('captured',out);
});
