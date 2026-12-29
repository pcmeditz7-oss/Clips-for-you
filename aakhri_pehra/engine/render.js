const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const [root,files,js,out]=process.argv.slice(2);
(async()=>{
 const b=await chromium.launch({args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-proxy-server']});
 const g=await b.newPage();g.setDefaultTimeout(0);g.on('pageerror',e=>console.log('ERROR',e.message));
 let s;
 if(files==='3d'){s=http.createServer((q,r)=>{const f=path.join(root,path.normalize(decodeURIComponent(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.png':'image/png','.jpg':'image/jpeg'}[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>s.once('listening',r));await g.goto(`http://127.0.0.1:${s.address().port}/engine/index.html`)}
 else{await g.setContent('<body>');for(const f of files.split(','))await g.addScriptTag({path:path.join(root,'engine',f)})}
 const d=await g.evaluate(`(async()=>(await ${js}).toDataURL('image/png'))()`);
 fs.writeFileSync(out,Buffer.from(d.split(',')[1],'base64'));console.log('saved',out);await b.close();s&&s.close();process.exit(0)
})().catch(e=>{console.error(e);process.exit(1)});
