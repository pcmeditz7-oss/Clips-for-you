const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
await p.goto('file://'+process.cwd()+'/t2.html');await p.waitForTimeout(800);await p.screenshot({path:'thumb2.png'});await b.close()})();
