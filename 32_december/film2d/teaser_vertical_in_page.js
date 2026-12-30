// 9:16 version of the teaser: the same drawn world, painted straight into a 1080x1920 frame (added after teaser_in_page.js)
const VZ=1920/1080;let FX=960,VK=1,VT=0;
K=mk(1080,1920);const KP=K.getContext('2d'),pST=KP.setTransform,pDI=KP.drawImage;
const vb=()=>[VZ*VK,540-FX*VZ*VK,960-540*VZ*VK];                               // scale, left, top of the virtual 1920x1080 picture
KP.setTransform=function(...a){const[z,x,y]=vb();return a.length==6&&a[0]==1&&!a[1]&&!a[4]&&!a[5]?pST.call(this,z,0,0,z,x,y):pST.apply(this,a)};
CanvasRenderingContext2D.prototype.drawImage=function(im,...a){if(im._q&&a.length==2)a=[...a,im.width/im._q,im.height/im._q];
 if(im===K&&this===KP){const[z,x,y]=vb();if(a.length==2)a=[0,0,1920,1080,a[0],a[1],1920,1080];else if(a.length==4)a=[0,0,1920,1080,...a];a=[a[0]*z+x,a[1]*z+y,a[2]*z,a[3]*z,...a.slice(4)]}return pDI.call(this,im,...a)};
// sharper drawings, because everything is shown 1.78 times bigger
Pers=(P=>class extends P{constructor(i,o,sc,lt,cr){super(i,o,sc*1.6,lt,cr)}})(Pers);
stat=(f=>(key,w,h,s,ox,oy,fn,lt)=>{if(key[0]!='P'||w!=2240||!lt)return f(key,w,h,s,ox,oy,fn,lt);const im=f(key,w*1.6,h*1.6,s*1.6,ox*1.6,oy*1.6,fn,lt);im._q=1.6;return im})(stat);
// ---- captions: bigger, up to two lines, above the Instagram buttons ----
caption=(g,T)=>{if(TP.id>43&&TP.id<49)return;const L=TP.film?CAPS:TCAPS,X=TP.film?T:TT,e=L.find(q=>q[2]=='Cap'&&X>=q[0]&&X<q[1]);if(!e)return;const a=Math.min(1,(X-e[0])/.12,(e[1]-X)/.08+.3),F=r=>`${r?'italic ':''}${r?92:86}px Tiro,TiroL`,sp=24;
 g.save();pST.call(g,1,0,0,1,0,0);g.globalAlpha=a;g.textAlign='left';g.textBaseline='alphabetic';g.lineJoin='round';const W=e[3].split(' ').map(w=>{const r=DAR.test(w+' ');g.font=F(r);return{w,r,l:g.measureText(w).width}});
 const len=q=>q.reduce((s,z)=>s+z.l+sp,-sp);let R=[W];if(len(W)>880){let b=1,m=1e9;for(let i=1;i<W.length;i++){const v=Math.max(len(W.slice(0,i)),len(W.slice(i)));if(v<m)m=v,b=i}R=[W.slice(0,b),W.slice(b)]}
 R.forEach((q,i)=>{let x=540-len(q)/2;const y=1455+(i-(R.length-1)/2)*112;q.forEach(z=>{g.font=F(z.r);g.lineWidth=15;g.strokeStyle='rgba(0,0,0,.78)';g.strokeText(z.w,x,y);g.shadowColor=z.r?'rgba(255,30,20,.6)':'rgba(0,0,0,.9)';g.shadowBlur=z.r?34:20;g.fillStyle=z.r?'#ff4a3c':'#fbf6ea';g.fillText(z.w,x,y);g.shadowBlur=0;x+=z.l+sp})});g.restore()};
// ---- where the frame looks in each shot (number or function of time) and the shots arranged again for the tall frame ----
const VF={48:1215,49:1262,181:t=>mixn(935,1585,ss(.45,1,t)),207:905};
const big=(tx,X,Y=300,k=.66)=>(g,t)=>{const a=cl(t/.08),z=(1+.9*(1-ss(0,.16,t))+t*.08)*k;g.save();g.translate(X,Y);g.scale(z,z);g.globalAlpha=a*.97;g.textAlign='center';g.font='620px Rozha,RozhaL';g.shadowColor='#ff8a2a';g.shadowBlur=90;g.lineWidth=20;g.strokeStyle='#2a0a10';g.strokeText(tx,0,210);g.fillStyle='#ffe9b0';g.fillText(tx,0,210);g.restore()};
const vc=(tx,D,X,Y,k)=>({...D,fg:mk2(D.fg,big(tx,X,Y,k))});
Object.assign(TABLE,{
 // the phone a little lower, so that the wrist runs out of the frame
 2:()=>I('ph31',ST,{k:.84,y:535,r:t=>.02*osc(t,.8),back(g){glowG(g,0,-60,900,'#8a6ad8',.4)}}),
 3:()=>I('ph1',ST,{k:.84,y:535,g:'party',tr:'flash',r:t=>.03*osc(t,1.2),back(g){glowG(g,0,-60,1000,'#ffb04a',.6)},fg(g,t){conf(g,t+3,60,1,1.3)}}),
 5:()=>I('phoff',ST,{k:.84,y:535,r:t=>.02*osc(t,.8)}),
 6:()=>I('ph32',ST,{k:.84,y:535,g:'red',tr:'glitch',gl:t=>hsh(Math.floor(t*5))>.8?.5:0,z:[1,1.16],back(g,t){glowG(g,0,-60,1100,'#ff1a10',.65*fl(t,11,.3))}}),
 65:()=>I('phk',CR,{lo:JAM,k:.84,y:535,mn:0,tr:'glitch',gl:t=>hsh(Math.floor(t*6))>.8?.6:0,z:[1,1.14]}),
 4:()=>narr({cam:[960,610,1.22,960,590,1.34]}),
 45:()=>vc('4',C('pihu',CR,'C',{dy:215,k:.82,look:'grin',band:1,sing:1,gape:.4},{}),960,215,.6),
 46:()=>vc('3',C('kartik',CR,'M',{x:150,dy:215,k:.86,look:'grin',pose:['cheer','selfie'],hold:'cam',band:1,gape:.4},{w:[cc('veer',800,625,1.7,{look:'grin',band:1,gape:.4,pose:['cheer','down']})]}),960,215,.6),
 47:()=>vc('2',C('myra',CR,'M',{x:0,dy:215,k:1.15,look:'smile',pose:['cheer','mic'],hold:'mic',band:1,gape:.4},{}),1040,215,.6),
 48:()=>vc('1',W1(CR,[],{sky:fwL(7),pre:(g,t)=>crowd(g,t,{rows:[[726,19],[766,15],[820,11]]}),post:fgC(1),cam:[1100,540,1.1,1240,470,1.4],shake:3}),1215,560,.8),
 88:()=>C('girdhari',LI,'X',{dy:-45,k:1.12,mute:1,still:1},{fg:bulb(.4)}),
 315:()=>C('ghadi',GH,'X',{dy:-75,k:.86,rot:[-.05,.05],zm:[.95,1.1]},{gs:4,shake:3,red:[.1,.35]}),
 316:()=>W1(GA,run([['zara',1135,880],['pihu',972,930],['veer',800,900]],70),{tr:'fade',cam:[960,600,1.25,960,600,1.1],shake:6,fg:fast()}),
 320:()=>C('battisi',GA,'X',{gape:.9,k:.92,zm:[.85,1.12],dy:-95},{tr:'whip',shake:11,fg:fast()})});
// ---- end card ----
title=(g,t)=>{g.save();pST.call(g,1,0,0,1,0,0);const a=ss(.02,.16,t),F=z=>`${z}px Rozha,RozhaL`;g.globalAlpha=a;g.textAlign='center';g.lineJoin='round';const z=(1+.014*t)*(1+.5*(1-ss(0,.22,t)));g.save();g.translate(540,720);g.scale(z,z);g.translate(-540,-720);
 [['32',540,710,560],['दिसंबर',540,1020,340]].forEach(([tx,x,y,s])=>{g.font=F(s);g.shadowColor='#ff1a10';g.shadowBlur=90;g.fillStyle='#b80f12';g.fillText(tx,x,y);g.shadowBlur=0;const q=g.createLinearGradient(0,y-s*.77,0,y+s*.17);q.addColorStop(0,'#fff0d8');q.addColorStop(.45,'#ff5a40');q.addColorStop(.75,'#c81418');q.addColorStop(1,'#5a0408');g.lineWidth=13;g.strokeStyle='#1a0204';g.strokeText(tx,x,y);g.fillStyle=q;g.fillText(tx,x,y)});
 [[175,60],[300,120],[455,70],[610,130],[770,75],[905,110]].forEach((p,i)=>{const y=1020,l=p[1]*ss(.3+i*.1,3,t);g.fillStyle='#a80c10';g.beginPath();g.moveTo(p[0]-6,y+4);g.lineTo(p[0]+6,y+4);g.lineTo(p[0]+4,y+l);g.arc(p[0],y+l,7,0,3.14);g.lineTo(p[0]-4,y+4);g.fill()});g.restore();
 g.shadowColor='#000';g.shadowBlur=26;g.globalAlpha=ss(.7,1.2,t);g.font='112px Baloo';g.lineWidth=20;g.strokeStyle='#120204';g.fillStyle='#ffe9b8';[['पूरी कहानी',1245],['31 दिसंबर को',1375]].forEach(q=>{g.strokeText(q[0],540,q[1]);g.fillText(q[0],540,q[1])});
 g.globalAlpha=ss(1.5,2.1,t);g.font='60px Tiro,TiroL';g.fillStyle='#f0e4cc';g.fillText('आज रात अपने phone की',540,1478);g.fillText('तारीख़ ज़रूर देखना...',540,1552);g.shadowBlur=0;g.globalAlpha=ss(3.65,4.05,t);g.fillStyle='#000';g.fillRect(0,0,1080,1920);g.restore()};
frameT=(f=>(j,T)=>{const v=VF[TP.id]??960;FX=typeof v=='function'?v(j/24):v;return f(j,T)})(frameT);
