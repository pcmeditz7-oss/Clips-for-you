function calPage(g,x,y,r,k){g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);g.save();g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=70;g.shadowOffsetX=18;g.shadowOffsetY=26;g.fillStyle='#efe6d2';const PG=new Path2D();PG.moveTo(-375,-385);PG.lineTo(375,-385);PG.lineTo(375,300);for(let i=0;i<=26;i++)PG.lineTo(375-i*750/26,378+(i%2?20:-14)*hsh(i+3)-(i<7?(7-i)*12:0));PG.closePath();g.fill(PG);g.restore();
 g.save();g.clip(PG);const q=g.createRadialGradient(-20,60,120,0,60,560);q.addColorStop(0,'rgba(120,70,30,0)');q.addColorStop(1,'rgba(90,40,10,.42)');g.globalCompositeOperation='source-atop';g.fillStyle=q;g.fillRect(-375,-385,750,800);g.restore();
 g.fillStyle='#b01018';g.fillRect(-375,-385,750,205);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(-375,-200,750,20);[-250,-85,85,250].forEach(X=>{g.fillStyle='#160606';g.beginPath();g.arc(X,-352,15,0,7);g.fill();g.strokeStyle='#c8c8d0';g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(X,-352);g.lineTo(X,-418);g.stroke()});
 g.textAlign='center';g.font='152px Baloo';g.fillStyle='#fff6e2';g.fillText('दिसंबर',0,-222);g.font='590px Baloo';g.lineJoin='round';g.lineWidth=20;g.strokeStyle='#3a0205';g.strokeText('32',0,258);const w=g.createLinearGradient(0,-160,0,280);w.addColorStop(0,'#ff2a20');w.addColorStop(1,'#8a0408');g.fillStyle=w;g.fillText('32',0,258);
 [[-250,60],[-170,130],[-60,80],[70,150],[150,70],[240,110]].forEach(p=>{g.fillStyle='#8a0408';g.beginPath();g.moveTo(p[0]-9,250);g.lineTo(p[0]+9,250);g.lineTo(p[0]+6,250+p[1]);g.arc(p[0],250+p[1],10,0,3.14);g.closePath();g.fill()});g.restore()}
caption=()=>{};
function phoneB(g,x,y,r,k){const R=(a,b,w,h,q)=>{g.beginPath();g.roundRect(a,b,w,h,q)};g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);
 g.save();g.globalCompositeOperation='lighter';const h=g.createRadialGradient(0,0,200,0,0,820);h.addColorStop(0,'rgba(255,40,20,.6)');h.addColorStop(1,'rgba(255,20,10,0)');g.fillStyle=h;g.fillRect(-900,-900,1800,1800);g.restore();
 g.save();g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=60;g.shadowOffsetX=16;g.shadowOffsetY=22;g.fillStyle='#0a0a10';R(-330,-560,660,1120,80);g.fill();g.restore();g.lineWidth=8;g.strokeStyle='#8a8a98';R(-328,-558,656,1116,78);g.stroke();
 g.save();R(-298,-528,596,1056,54);g.clip();const q=g.createRadialGradient(0,-60,60,0,-60,700);q.addColorStop(0,'#8a0a10');q.addColorStop(.55,'#3a0206');q.addColorStop(1,'#0a0002');g.fillStyle=q;g.fillRect(-300,-530,600,1060);
 for(let i=0;i<26;i++){g.fillStyle=`rgba(255,40,30,${.05+.13*hsh(i)})`;g.fillRect(-300,-530+hsh(i*3+1)*1060,600,3+hsh(i+7)*16)}
 g.textAlign='center';g.lineJoin='round';g.font='225px Baloo';g.shadowColor='#ff2010';g.shadowBlur=40;g.fillStyle='#fff';g.fillText('12:00',0,-250);
 g.font='420px Baloo';g.lineWidth=16;g.strokeStyle='#fff';g.strokeText('32',0,130);g.shadowBlur=0;g.fillStyle='#e0151a';g.fillText('32',0,130);g.font='178px Baloo';g.lineWidth=14;g.strokeStyle='#120002';g.strokeText('दिसंबर',0,340);g.fillStyle='#ffd21e';g.fillText('दिसंबर',0,340);
 g.globalAlpha=.1;g.fillStyle='#fff';g.beginPath();g.moveTo(-300,-530);g.lineTo(60,-530);g.lineTo(-300,250);g.fill();g.restore();g.fillStyle='#000';R(-70,-506,140,30,15);g.fill();g.restore()}
const badge=(g,x,y)=>{g.save();g.translate(x,y);g.rotate(-.03);g.fillStyle='#e0151a';g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=24;g.beginPath();g.roundRect(0,0,390,122,22);g.fill();g.shadowBlur=0;g.fillStyle='#fff';g.font='100px Baloo';g.textAlign='center';g.fillText('TEASER',195,96);g.restore()};
const THM=[
 {t:.5,sd:0,sh:()=>C('aatish',CR,'X',{x:610,dy:20,k:1.1,mute:1,still:1,as:'x',tn:-.12},{fog:0,lo:JAM}),top:g=>{phoneB(g,365,550,-.05,.97);badge(g,745,70)},
  tx:[['आज',735,500,285,'w'],['रात!',735,800,285,'y']]},
 {t:.5,sd:0,sh:()=>C('battisi',GA,'X',{x:610,dy:0,k:1.12,mute:1,still:1,as:'x',tn:-.14},{fog:0,g:'none',light:{mul:'#e8e4e8'}}),top:g=>{phoneB(g,365,550,-.05,.97);badge(g,745,70)},
  tx:[['आज',735,500,285,'w'],['रात!',735,800,285,'y']]},
];
async function thumb(i){const h=THM[i],n=TABLE.length;await document.fonts.load('200px Baloo','अ');TABLE.push(h.sh);SHT.push([2000,2004]);await openS(n);CUR.va=.3;frameS(h.t*CUR.d);
 const k=document.createElement('canvas');k.width=1920;k.height=1080;const g=k.getContext('2d');g.filter='brightness(1.42) contrast(1.12) saturate(1.3)';g.drawImage(K,0,0);g.filter='none';
 if(h.sd!==0){const q=g.createLinearGradient(0,0,1150,0);q.addColorStop(0,'rgba(0,0,0,.6)');q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(0,0,1920,1080)}h.top&&h.top(g);
 g.lineJoin='round';g.textAlign='left';for(const[s,x,y,z,c]of h.tx){g.font=`${z}px Baloo`;g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=30;g.shadowOffsetY=10;g.lineWidth=z*(c=='r'?.13:.2);g.strokeStyle=c=='r'?'#fff':'#0a0508';g.strokeText(s,x,y);g.shadowColor='transparent';g.fillStyle=c=='r'?'#e0151a':c=='y'?'#ffd21e':'#fff';g.fillText(s,x,y)}
 const o=document.createElement('canvas');o.width=1280;o.height=720;const w=o.getContext('2d');w.imageSmoothingQuality='high';w.drawImage(k,0,0,1280,720);return o.toDataURL('image/jpeg',.93)}
