const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
await p.goto('file://'+process.cwd()+'/t.html');await p.waitForTimeout(800);await p.screenshot({path:'thumb.png'});await b.close()})();
