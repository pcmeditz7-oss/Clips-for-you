// node cast.js outdir id... -> body + face test picture of each character
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');const root=__dirname,out=process.argv[2];
(async()=>{const s=http.createServer((q,r)=>fs.readFile(path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0]))),(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':q.url.endsWith('.html')?'text/html':q.url.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d)})).listen(0,'127.0.0.1');await new Promise(r=>s.once('listening',r));
const b=await chromium.launch({args:['--no-sandbox','--no-proxy-server']}),g=await b.newPage();g.on('pageerror',e=>console.log('ERR',e.message));await g.goto(`http://127.0.0.1:${s.address().port}/engine/cast3.html`);await g.evaluate(()=>document.fonts.load('40px Baloo','32'));
await g.addScriptTag({path:root+'/sheet_in_page.js'});for(const i of process.argv.slice(3)){const x=await g.evaluate(i=>sheet3(+i),i);fs.writeFileSync(out+'/sheet_'+i+'.jpg',Buffer.from(x.split(',')[1],'base64'))}
await b.close();s.close()})();
