// puts big Devanagari text over the two rendered scenes -> YouTube thumbnails
const {chromium}=require('playwright'),fs=require('fs');const d=process.argv[2],o=process.argv[3],font=process.argv[4];
const b64=f=>fs.readFileSync(f).toString('base64');
const T=[['257','thumbnail_1.jpg','सोना','मना है!','','#ffd21f','#ff2a1a','rgba(14,0,14,.93)'],['260','thumbnail_2.jpg','13वीं','सीट','ख़ाली है','#ffffff','#ff2a1a','rgba(0,5,18,.9)']];
(async()=>{const b=await chromium.launch();for(const[i,n,a,c,e,k1,k2,sh]of T){const g=await b.newPage({viewport:{width:1920,height:1080}});
const z=e?285:330;
await g.setContent(`<style>@font-face{font-family:B;src:url(data:font/ttf;base64,${b64(font)})}*{margin:0}body{width:1920px;height:1080px;overflow:hidden;position:relative;font-family:B;font-weight:800}img,.s{position:absolute;inset:0;width:100%;height:100%}img{filter:contrast(1.14) saturate(1.22) brightness(1.06)}
.s{background:linear-gradient(90deg,${sh} 0%,${sh} 24%,transparent 56%),radial-gradient(ellipse at 60% 50%,transparent 60%,rgba(0,0,0,.6))}
.t{position:absolute;left:62px;top:0;height:${e?1080:1000}px;display:flex;flex-direction:column;justify-content:center;font-size:${z}px;line-height:${e?1.1:1.14};white-space:nowrap}
.t div{-webkit-text-stroke:30px #000;paint-order:stroke fill;filter:drop-shadow(0 12px 14px rgba(0,0,0,.8))}</style>
<img src="data:image/jpeg;base64,${b64(`${d}/${i}_0.jpg`)}"><div class=s></div><div class=t><div style="color:${k1}">${a}</div><div style="color:${k2};-webkit-text-stroke-color:#fff;${e?'color:'+k1+';-webkit-text-stroke-color:#000':''}">${c}</div>${e?`<div style="color:${k2};-webkit-text-stroke-color:#fff">${e}</div>`:''}</div>`);
await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(300);await g.screenshot({path:`${o}/${n}`,type:'jpeg',quality:92})}await b.close()})();
