function calPage(g,x,y,r,k){g.save();g.translate(x,y);g.rotate(r);g.scale(k,k);g.save();g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=70;g.shadowOffsetX=18;g.shadowOffsetY=26;g.fillStyle='#efe6d2';const PG=new Path2D();PG.moveTo(-375,-385);PG.lineTo(375,-385);PG.lineTo(375,300);for(let i=0;i<=26;i++)PG.lineTo(375-i*750/26,378+(i%2?20:-14)*hsh(i+3)-(i<7?(7-i)*12:0));PG.closePath();g.fill(PG);g.restore();
 g.save();g.clip(PG);const q=g.createRadialGradient(-20,60,120,0,60,560);q.addColorStop(0,'rgba(120,70,30,0)');q.addColorStop(1,'rgba(90,40,10,.42)');g.globalCompositeOperation='source-atop';g.fillStyle=q;g.fillRect(-375,-385,750,800);g.restore();
 g.fillStyle='#b01018';g.fillRect(-375,-385,750,205);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(-375,-200,750,20);[-250,-85,85,250].forEach(X=>{g.fillStyle='#160606';g.beginPath();g.arc(X,-352,15,0,7);g.fill();g.strokeStyle='#c8c8d0';g.lineWidth=11;g.lineCap='round';g.beginPath();g.moveTo(X,-352);g.lineTo(X,-418);g.stroke()});
 g.textAlign='center';g.font='152px Baloo';g.fillStyle='#fff6e2';g.fillText('दिसंबर',0,-222);g.font='590px Baloo';g.lineJoin='round';g.lineWidth=20;g.strokeStyle='#3a0205';g.strokeText('32',0,258);const w=g.createLinearGradient(0,-160,0,280);w.addColorStop(0,'#ff2a20');w.addColorStop(1,'#8a0408');g.fillStyle=w;g.fillText('32',0,258);
 [[-250,60],[-170,130],[-60,80],[70,150],[150,70],[240,110]].forEach(p=>{g.fillStyle='#8a0408';g.beginPath();g.moveTo(p[0]-9,250);g.lineTo(p[0]+9,250);g.lineTo(p[0]+6,250+p[1]);g.arc(p[0],250+p[1],10,0,3.14);g.closePath();g.fill()});g.restore()}
caption=()=>{};
const THM=[
 // 1: the calendar page with the impossible date, the lift man beside it
 {t:.5,sd:0,sh:()=>C('girdhari',LI,'X',{x:415,dy:75,k:1.16,mute:1,still:1,as:'x',tn:-.12},{red:.1,fog:0}),top:g=>calPage(g,470,425,-.06,1),
  tx:[['भागना मत!',70,1015,240,'y']]},
 // 2: the tooth collector
 {t:.5,sh:()=>C('battisi',GA,'X',{x:400,dy:-10,k:1.16,mute:1,still:1,as:'x',tn:-.1},{fog:0,g:'none',light:{mul:'#e8e4e8'}}),
  tx:[['आवाज़',55,340,310,'w'],['मत',55,665,320,'r'],['करना!',55,985,310,'y']]},
 // 3: clock face + scared Veer
 {t:.5,sh:()=>C('ghadi',GH,'X',{x:470,dy:60,k:.86,mute:1,still:1,as:'x'},{fog:0,w:[]}),
  tx:[['13',60,470,520,'r'],['बजने से',60,720,210,'w'],['पहले भागो!',60,950,220,'y']]},
];
async function thumb(i){const h=THM[i],n=TABLE.length;await document.fonts.load('200px Baloo','अ');TABLE.push(h.sh);SHT.push([2000,2004]);await openS(n);CUR.va=.3;frameS(h.t*CUR.d);
 const k=document.createElement('canvas');k.width=1920;k.height=1080;const g=k.getContext('2d');g.filter='brightness(1.42) contrast(1.12) saturate(1.3)';g.drawImage(K,0,0);g.filter='none';
 if(h.sd!==0){const q=g.createLinearGradient(0,0,1150,0);q.addColorStop(0,'rgba(0,0,0,.6)');q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(0,0,1920,1080)}h.top&&h.top(g);
 g.lineJoin='round';g.textAlign='left';for(const[s,x,y,z,c]of h.tx){g.font=`${z}px Baloo`;g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=30;g.shadowOffsetY=10;g.lineWidth=z*(c=='r'?.13:.2);g.strokeStyle=c=='r'?'#fff':'#0a0508';g.strokeText(s,x,y);g.shadowColor='transparent';g.fillStyle=c=='r'?'#e0151a':c=='y'?'#ffd21e':'#fff';g.fillText(s,x,y)}
 const o=document.createElement('canvas');o.width=1280;o.height=720;const w=o.getContext('2d');w.imageSmoothingQuality='high';w.drawImage(k,0,0,1280,720);return o.toDataURL('image/jpeg',.93)}
