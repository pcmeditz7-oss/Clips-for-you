let TCAPS=[],TP,TT=0;const cap0=caption;
caption=(g,T)=>{if(TP.film)return cap0(g,T);const k=CAPS;CAPS=TCAPS;cap0(g,TT);CAPS=k};
const TN=TABLE.length;                                                       // the end card of the teaser
TABLE.push(()=>I('dial13',KA,{k:.8,y:470,nomid:1,title:1,tr:'flash',shake:t=>26*Math.exp(-t*4),over:clock(1,1,{sh:.5}),fg:(g,t)=>{g.fillStyle='rgba(0,0,0,.45)';g.fillRect(0,0,1920,1080)}}));SHT.push([2000,2004.1]);
const t0=title;title=(g,t)=>{t0(g,t,0);g.save();g.textAlign='center';g.shadowColor='#000';g.shadowBlur=24;g.globalAlpha=ss(.7,1.2,t);g.font='92px Baloo';g.lineJoin='round';g.lineWidth=16;g.strokeStyle='#120204';g.strokeText('पूरी कहानी · 31 दिसंबर को',960,872);g.fillStyle='#ffe9b8';g.fillText('पूरी कहानी · 31 दिसंबर को',960,872);g.globalAlpha=ss(1.5,2.1,t);g.font='50px Tiro,TiroL';g.fillStyle='#f0e4cc';g.fillText('आज रात अपने phone की तारीख़ ज़रूर देखना...',960,968);g.globalAlpha=ss(3.65,4.05,t);g.fillStyle='#000';g.shadowBlur=0;g.fillRect(0,0,1920,1080);g.restore()};
async function openT(p){TP=p;await openS(p.id<0?TN:p.id)}
function frameT(j,T){TT=T;return frameS((TP.id<0?0:TP.T-CUR.t0)+j/24)}
