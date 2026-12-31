// Very dark, bloody thumbnails for all three 2D videos: hair + red threads behind, monster close-up, crying victims, rough serif title
caption=()=>{};
Object.assign(LOOK,{weep:{open:1.02,lo:1.35,ir:.8,by:-4,bt:10,cv:1.9,wet:1,noblush:1,weep:1},scream:{open:1.4,lo:1.35,ir:.66,by:-5,bt:9,m:'open',mh:11,wet:1,noblush:1,weep:1}});
// a hanging drop: thin neck, round end
const dropP=(x,y,l,w)=>P([[x-w*.42,y],[x-w*.2,y+l*.45],[x-w*.26,y+l*.72],[x-w*.5,y+l*.9],[x,y+l+w*.35],[x+w*.5,y+l*.9],[x+w*.26,y+l*.72],[x+w*.2,y+l*.45],[x+w*.42,y]]);
const dropsOn=(F,n,o={})=>{for(let i=0;i<n;i++){const q=F(R(-(o.u||.8),o.u||.8)),l=R(6,o.len||26),w=R(2.4,o.w||5);const p=dropP(q[0],q[1]-2,l,w);c.save();c.fillStyle=o.col||'#8a0810';c.fill(p);c.restore();ink([[q[0]-w*.12,q[1]+l*.3],[q[0]-w*.16,q[1]+l*.92]],w*.2,'#ff8a80',.7)}};
// tears for every victim
const tearsOn=()=>[-1,1].forEach(s=>{[[s*11,s*11.6,42,4.6],[s*18.5,s*20.6,31,3.6]].forEach(a=>{const p=WP([[a[0],5],[(a[0]+a[1])/2+.8,18],[a[1],a[2]]],-1);ink(p,a[3],'#7fb0cc',.42,'out');ink(p.map(q=>[q[0]-.5,q[1]]),a[3]*.32,'#fff',.8,'out');const q=p[2];c.save();c.fillStyle='rgba(176,214,234,.9)';c.beginPath();c.ellipse(q[0],q[1],a[3]*.5,a[3]*.72,0,0,7);c.fill();c.restore();dot([q[0]-.6,q[1]-.8],.8,'#fff')});soft(P(WP([[s*8,5],[s*15,7],[s*24,4],[s*22,10],[s*10,10]],-2)),'#b8323c',1.6,.5)});
const wrapV=id=>{const p=CAST[id],f0=p.front;CAST[id+'V']=Object.assign(Object.create(p),{head(x){p.head.call(this,x);if(x.weep)tearsOn()},front:f0})};
['neha','aman','munni','kishan','sarla','zara','veer','pihu','kartik','myra','dcosta'].forEach(wrapV);
// streaks of black running from the eyes
const black=(n,len,w=3,y0=0,col='#050204')=>[-1,1].forEach(s=>{for(let i=0;i<n;i++){const a=s*15.3+R(-8,8),l=R(len*.35,len);ink(WP([[a,y0-3],[a+R(-1.5,1.5),y0+4+l*.5],[a+R(-2.5,2.5),y0+5+l]],-1),R(w*.4,w),col,.95)}});
const redEye=(s,y,r=3,o={})=>{const q=W(s*15.3,y,-4);soft(poly([...Array(14)].map((_,i)=>[q[0]+Math.cos(i*.449)*r*1.9,q[1]+Math.sin(i*.449)*r*1.9])),'#ff1208',r*1.05,.8,'screen');dot(q,r,'#ff2a14');dot(q,r*.62,'#ffb43a');dot(q,r*.3,'#fff6d8')};
const vein2=n=>{for(let i=0;i<n;i++){const s=R()<.5?-1:1;let x=s*R(16,33),y=R(-42,40),a=R(0,6.3);const p=[[x,y]];for(let j=0;j<4;j++){a+=R(-.8,.8);x+=Math.cos(a)*R(3,7);y+=Math.sin(a)*R(3,7);p.push([x,y])}ink(WP(p),R(.6,1.3),R()<.5?'#5a1a2c':'#3a3a58',.65,'in')}};
// the joker, as he really is
CAST.jokerX=Object.assign(Object.create(CAST.banke),{bk:['#1a1024'],f:{...CAST.banke.f,sk:{b:'#cfd0cc',s:'#565a70',h:'#ffffff',d:'#2a2230',l:'#5a0c12'}},
 back(){for(let i=0;i<340;i++){const s=i%2?1:-1,a=R(-1.5,1.5),l=R(16,52),x0=s*R(30,38),y0=R(-30,16),e=[x0+s*Math.cos(a)*l,y0+Math.sin(a)*l+R(0,20)];ink([[x0,y0],[(x0+e[0])/2+R(-7,7),(y0+e[1])/2+R(-7,7)],e],R(.9,2.4),['#2c1a44','#4a2c70','#150c22','#6a48a0'][i%4],.95,'in')}},
 head(x){const f=this.f;const O=headBase(f);c.save();c.clip(O);grime(O,[-36,-50,36,50],30,'#4a4a50',.55);cracks([-34,-46,34,44],15,'#17101a',.8);c.restore();vein2(18);clownFace(f,x);
  [-1,1].forEach(s=>soft(P(WP([[s*15,-34],[s*21,-14],[s*29,-1],[s*21,10],[s*15,34],[s*10,10],[s*3,-1],[s*10,-14]],-3)),'#0a0508',1.2,.9));
  voids(f,{r:11.5,y:-1});black(9,46,4.2);[-1,1].forEach(s=>redEye(s,-1,3.5));
  const mm=maw({y:25,w:37,h:x.big||25,n:15,tl:10,cu:-20,t:2,sharp:1,col:'#dccfa4',lip:0});
  // torn, bloody lips running up the cheeks
  const us=[...Array(13)].map((_,i)=>i/6-1);[[mm.T,-1],[mm.B,1]].forEach(([F,d])=>{ink(us.map(u=>{const q=F(u);return[q[0],q[1]+d*1.4]}),7,'#a00c14',.95);ink(us.map(u=>{const q=F(u);return[q[0]-.5,q[1]+d*1.4-1]}),2,'#ff5a50',.5)});
  for(let i=0;i<13;i++){const s=i%2?1:-1,q=mm.T(s*R(.74,.98));ink([[q[0]-R(2,6),q[1]-R(3,8)],[q[0]+R(2,7),q[1]+R(3,8)]],1.6,'#1c0408',.95)}
  dropsOn(mm.T,8,{len:15,w:4,u:.8});
  const n=W(0,12,9),b=new Path2D();b.arc(n[0],n[1],8.4,0,7);part(b,{f:'#b01018',d:6,ln:1.2,ha:1});dot([n[0]-3,n[1]-3.2],1.9,'#fff');dropsOn(u=>[n[0]+u*4,n[1]+6],3,{len:12,w:4})},
 front(){CAST.banke.front();soft(P([[-40,-36],[0,-44],[40,-36],[40,-26],[0,-32],[-40,-26]]),'#050206',4,.55,'multiply');for(let i=0;i<16;i++){const s=i%2?1:-1;ink([[s*R(24,36),-34],[s*R(26,40),-6],[s*R(20,44),R(14,56)]],R(.8,1.9),['#1a1024','#3a2458','#0c0712'][i%3],.92,'in')}}});
// the liftman: button eye, empty eye, needle and thread
CAST.girdX=Object.assign(Object.create(CAST.girdhari),{hole:1,f:{...CAST.girdhari.f,sk:{b:'#b4b0a4',s:'#52506a',h:'#ffffff',d:'#241a26',l:'#5a1a24'}},
 head(x){noDrip(0,()=>CAST.girdhari.head.call(this,x));vein2(30);cracks([-34,-50,34,10],8,'#2a1420',.6);black(4,26,3);redEye(1,0,3.4)},front(){CAST.girdhari.front.call(this);soft(P([[-40,-34],[0,-43],[40,-34],[40,-22],[0,-30],[-40,-22]]),'#050206',4,.6,'multiply')}});
CAST.battX=Object.assign(Object.create(CAST.battisi),{f:{...CAST.battisi.f,sk:{b:'#b9b4a6',s:'#4c4a62',h:'#ffffff',d:'#241a26',l:'#5a1a24'}},
 back(){for(let i=0;i<150;i++){const s=i%2?1:-1;ink([[s*R(0,34),-52],[s*R(40,54),-10],[s*R(42,74),R(90,180)]],R(3,7),BLACK[i%3],.95,'in')}},
 head(x){noDrip(0,()=>CAST.battisi.head.call(this,x));const f=this.f;vein2(26);[-1,1].forEach(s=>{ink(WP([[s*4,-7],[s*10,-12],[s*18,-12],[s*27,-5]],-3),3,'#0a0406',.95);ink(WP([[s*4,-7],[s*12,-3],[s*20,-2],[s*27,-5]],-3),2.2,'#0a0406',.9);soft(P(WP([[s*4,-7],[s*10,-12],[s*18,-12],[s*27,-5],[s*19,-2],[s*11,-3]],-3)),'#0a0306',.8,.96);redEye(s,-6.5,2.8)});black(7,34,2.8,1)},
 front(){for(let i=0;i<110;i++){const s=i%2?1:-1;ink([[s*R(0,10),-63],[s*R(27,39),-46],[s*R(37,46),R(-6,40)]],R(2,4.4),BLACK[i%3],1,'in')}for(let i=0;i<64;i++){const s=i%2?1:-1;ink([[s*R(0,8),-60],[s*R(20,34),-36],[s*R(30,50),R(10,60)]],R(1,2.6),BLACK[i%3],.95,'in')}}});
CAST.rosyX=Object.assign(Object.create(CAST.rosy),{f:{...CAST.rosy.f,sk:{b:'#b8bcc0',s:'#4a4c6a',h:'#ffffff',d:'#1c1626',l:'#5a1a24'}},
 back(){CAST.rosy.back.call(this);for(let i=0;i<150;i++){const s=i%2?1:-1;ink([[s*R(0,34),-50],[s*R(40,56),0],[s*R(44,84),R(90,190)]],R(3,7),BLACK[i%3],.95,'in')}},
 head(x){CAST.rosy.head.call(this,x);vein2(26);black(6,40,3.4,3);[-1,1].forEach(s=>redEye(s,0,3.2))},
 front(){for(let i=0;i<70;i++){const s=i%2?1:-1;if(i<44)ink([[s*R(0,8),-56],[s*R(22,34),-24],[s*R(28,38),R(30,90)]],R(1.4,3),BLACK[i%3],.95,'in')}}});
CAST.ghadiX=Object.assign(Object.create(CAST.ghadi),{head(x){noDrip(0,()=>CAST.ghadi.head.call(this,x));const cx=W(0,0,4)[0]*.6;soft(P([[cx-52,-30],[cx,-58],[cx+52,-30],[cx+50,-14],[cx,-40],[cx-50,-14]]),'#0a0408',4,.6,'multiply');redEye(-1,-8,3.6);cracks([cx-40,-40,cx+40,40],16,'#14080a',1.1);dropsOn(u=>[cx-16+u*9,3],7,{len:20,w:4})}});
const noDrip=(id,fn)=>{const a=dripsOn,b=drips;dripsOn=drips=()=>{};fn();dripsOn=a;drips=b};
// ---------- picture tools ----------
const rnd=(a=0,b=1)=>R(a,b);
function bgT(g,cx,cy,o={}){g.fillStyle='#020304';g.fillRect(0,0,1920,1080);let q=g.createRadialGradient(cx,cy,60,cx,cy,o.r||1150);(o.col||['#5f9a9a','#275456','#0d2022','#020506']).forEach((k,i)=>q.addColorStop([0,.32,.68,1][i],k));g.fillStyle=q;g.fillRect(0,0,1920,1080);
 seed=o.seed||41;g.save();for(let i=0;i<90;i++){const x=rnd(0,1920),y=rnd(0,1080),r=rnd(60,260),z=g.createRadialGradient(x,y,0,x,y,r);z.addColorStop(0,i%4?'rgba(0,0,0,.34)':'rgba(120,20,24,.2)');z.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=z;g.fillRect(x-r,y-r,2*r,2*r)}g.restore()}
function strandsG(g,cx,cy,n,o={}){g.save();g.lineCap='round';for(let i=0;i<n;i++){const a=rnd(0,6.283),L=rnd(900,1500),r0=rnd(o.r0||120,(o.r0||120)*1.5),x0=cx+Math.cos(a)*r0,y0=cy+Math.sin(a)*r0,x1=cx+Math.cos(a+rnd(-.16,.16))*L,y1=cy+Math.sin(a+rnd(-.16,.16))*L,m=[(x0+x1)/2+rnd(-120,120),(y0+y1)/2+rnd(-120,120)];const w=rnd(2,o.w||9);g.strokeStyle=o.col||'#010202';g.globalAlpha=rnd(.6,1);g.lineWidth=w;g.beginPath();g.moveTo(x0,y0);g.quadraticCurveTo(m[0],m[1],x1,y1);g.stroke();if(!o.col&&w>5){g.strokeStyle='#4a7478';g.globalAlpha=.28;g.lineWidth=1.2;g.beginPath();g.moveTo(x0-1,y0-w*.3);g.quadraticCurveTo(m[0],m[1]-w*.35,x1,y1-w*.3);g.stroke()}}g.restore()}
function threadT(g,p,w=5){g.save();g.lineCap='round';g.lineJoin='round';const go=()=>{g.beginPath();g.moveTo(...p[0]);p.length==2?g.lineTo(...p[1]):g.quadraticCurveTo(...p[1],...p[2]);g.stroke()};g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=10;g.shadowOffsetY=7;g.strokeStyle='#5a0408';g.lineWidth=w+3;go();g.shadowColor='transparent';g.strokeStyle='#d0121c';g.lineWidth=w;go();g.strokeStyle='#ff7a70';g.globalAlpha=.75;g.lineWidth=w*.28;g.translate(-w*.15,-w*.2);go();g.restore()}
function threads(g,cx,cy,n,o={}){for(let i=0;i<n;i++){const a=i/n*6.283+rnd(-.2,.2),L=1500,b=a+rnd(-.1,.1);threadT(g,[[cx+Math.cos(a)*(o.r0||0),cy+Math.sin(a)*(o.r0||0)],[cx+Math.cos(b)*L*.5+rnd(-60,60),cy+Math.sin(b)*L*.5+rnd(0,70)],[cx+Math.cos(b)*L,cy+Math.sin(b)*L]],rnd(3,o.w||6))}}
function bloodT(g,x,y,r,n=26,col='#8a0810'){g.save();g.fillStyle=col;g.beginPath();for(let i=0;i<=26;i++){const a=i/26*6.283,q=r*rnd(.62,1.15);g[i?'lineTo':'moveTo'](x+Math.cos(a)*q,y+Math.sin(a)*q)}g.fill();for(let i=0;i<n;i++){const a=rnd(0,6.283),d=r*rnd(1.1,2.9),q=r*rnd(.03,.2);g.beginPath();g.ellipse(x+Math.cos(a)*d,y+Math.sin(a)*d,q*rnd(1,2.4),q,a,0,7);g.fill()}g.restore()}
function bdrips(g,n,o={}){g.save();for(let i=0;i<n;i++){const x=rnd(o.x0??0,o.x1??1920),l=rnd(30,o.len||230),w=rnd(5,17);const q=g.createLinearGradient(x-w,0,x+w,0);q.addColorStop(0,'#3a0206');q.addColorStop(.4,'#a80c14');q.addColorStop(1,'#4a0408');g.fillStyle=q;g.beginPath();g.moveTo(x-w*1.8,-4);g.quadraticCurveTo(x-w*.5,18,x-w*.42,l*.6);g.lineTo(x-w*.5,l);g.arc(x,l,w*.55,3.14,0,true);g.lineTo(x+w*.42,l*.6);g.quadraticCurveTo(x+w*.5,18,x+w*1.8,-4);g.fill();g.fillStyle='rgba(255,150,140,.6)';g.beginPath();g.ellipse(x-w*.15,l-2,w*.12,w*.3,0,0,7);g.fill()}g.restore()}
const LTX={mon:{warm:'#ff3a24',cool:'#6ad0d8',mul:'#d4dede',dark:.5},vic:{warm:'#ff5a3a',cool:'#7ac8d4',mul:'#c8ced2',dark:.35},vil:{warm:'#ff5a3a',cool:'#7ac8d4',mul:'#c4ccd0',dark:.4}};
// one person: x,y = head centre, s = size
function manT(g,id,x,y,s,o={},lt='vic'){const h={id,x,y,s,i:3,o:{mute:1,still:1,shut:0,...o}};h.P=new Pers(id,h.o,s,{...LTX[lt],...(o.lt||{})});CUR=CUR||{};CUR.t0=0;CUR.d=4;g.save();if(o.tilt){g.translate(x,y);g.rotate(o.tilt);g.translate(-x,-y)}if(o.shd!==0){g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=60}drawCh(g,h,0);g.restore();
 return(u,v,d=1)=>{const t=TH;TH=Math.round((o.tn??.2)/.14)*.14;const q=W(u,v,d);TH=t;const b=h.P.b*s,X=q[0]*b,Y=v*b,a=o.tilt||0;return[x+X*Math.cos(a)-Y*Math.sin(a),y+X*Math.sin(a)+Y*Math.cos(a)]}}
// rough serif title
let RSVG=0;function rough(){if(RSVG)return;RSVG=1;document.body.insertAdjacentHTML('beforeend','<svg width=0 height=0><filter id=rgh x=-5% y=-5% width=110% height=110%><feTurbulence type=fractalNoise baseFrequency=.045 numOctaves=3 seed=4 result=n /><feDisplacementMap in=SourceGraphic in2=n scale=11 xChannelSelector=R yChannelSelector=G /></filter></svg>')}
function titleT(g,s,x,y,z,col,o={}){const L=mk(1920,1080),q=L.getContext('2d');q.textAlign=o.al||'left';q.lineJoin='round';q.font=`${z}px ${o.font||'Rozha, RozhaL'}`;const [c1,c2,ol]=col=='r'?['#ff2a22','#b0060e','#120002']:col=='y'?['#ffd84a','#d88a10','#120802']:['#fffaf0','#cfc6b8','#070304'];
 const G1=q.createLinearGradient(0,y-z*.75,0,y+z*.2);G1.addColorStop(0,c1);G1.addColorStop(1,c2);q.strokeStyle=ol;q.lineWidth=z*.19;q.strokeText(s,x,y);q.fillStyle=G1;q.strokeStyle=G1;q.lineWidth=z*.035;q.strokeText(s,x,y);q.fillText(s,x,y);
 // scratches and worn spots inside the letters
 q.globalCompositeOperation='source-atop';for(let i=0;i<260;i++){q.fillStyle=col=='r'?'rgba(60,0,4,.55)':'rgba(70,56,50,.4)';q.beginPath();q.arc(rnd(0,1920),rnd(y-z,y+z*.4),rnd(.8,4.6),0,7);q.fill()}
 g.save();rough();const M=mk(1920,1080),m=M.getContext('2d');m.filter='url(#rgh)';m.drawImage(L,0,0);m.filter='none';g.shadowColor='rgba(0,0,0,.95)';g.shadowBlur=34;g.shadowOffsetY=8;if(o.rot){g.translate(x,y);g.rotate(o.rot);g.translate(-x,-y)}g.drawImage(M,0,0);g.shadowColor='transparent';g.restore()}
function tagT(g,s,x=46,y=44,o={}){g.save();g.font='58px Rozha, RozhaL';const w=g.measureText(s).width+56;g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=20;const q=g.createLinearGradient(0,y,0,y+86);q.addColorStop(0,'#c80e16');q.addColorStop(1,'#7a040a');g.fillStyle=q;g.fillRect(x,y,w,86);g.shadowColor='transparent';g.strokeStyle='rgba(255,190,180,.55)';g.lineWidth=2.5;g.strokeRect(x+5,y+5,w-10,76);g.fillStyle='#fff6ec';g.fillText(s,x+28,y+(o.dy||62));g.restore()}
function boxT(g,lines,x,y,w,z=66,lh=84){const h=lines.length*lh+40;g.save();g.shadowColor='#000';g.shadowBlur=30;g.fillStyle='rgba(4,3,5,.92)';g.fillRect(x,y,w,h);g.shadowColor='transparent';g.strokeStyle='#d0121c';g.lineWidth=5;g.strokeRect(x,y,w,h);g.fillStyle='#f6eee0';g.strokeStyle='#f6eee0';g.lineWidth=1.6;g.font=`${z}px Rozha, RozhaL`;g.textAlign='center';lines.forEach((s,i)=>{g.fillText(s,x+w/2,y+lh*(i+1)-lh*.12+6);g.strokeText(s,x+w/2,y+lh*(i+1)-lh*.12+6)});g.restore()}
function vigT(g,a=.9,cx=960,cy=480,r=1250){const q=g.createRadialGradient(cx,cy,r*.34,cx,cy,r);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,`rgba(0,0,0,${a})`);g.fillStyle=q;g.fillRect(0,0,1920,1080)}
function lowT(g,y=560,a=.95){const q=g.createLinearGradient(0,y,0,1080);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(.6,`rgba(0,0,0,${a*.8})`);q.addColorStop(1,`rgba(0,0,0,${a})`);g.fillStyle=q;g.fillRect(0,0,1920,1080)}
function grainT(g){g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.34;const p=g.createPattern(tex('n'),'repeat');p.setTransform(new DOMMatrix().scale(1.6));g.fillStyle=p;g.fillRect(0,0,1920,1080);g.restore()}
const pop=(k,b=1.12,c1=1.2,s=1.18)=>{const o=mk(1920,1080),g=o.getContext('2d');g.filter=`brightness(${b}) contrast(${c1}) saturate(${s})`;g.drawImage(k,0,0);return o};
// bright phone with the wrong date
function phoneT(g,x,y,rot,k){g.save();g.translate(x,y);g.rotate(rot);g.scale(k,k);glowG(g,0,0,520,'#ff1a10',.55);g.shadowColor='#000';g.shadowBlur=40;g.fillStyle='#0b0b0f';g.beginPath();g.roundRect(-165,-310,330,620,46);g.fill();g.shadowColor='transparent';g.strokeStyle='#5a5c66';g.lineWidth=5;g.stroke();const q=g.createLinearGradient(0,-290,0,290);q.addColorStop(0,'#ff2a1c');q.addColorStop(.6,'#a80a10');q.addColorStop(1,'#3a0206');g.fillStyle=q;g.beginPath();g.roundRect(-147,-292,294,584,32);g.fill();g.textAlign='center';g.fillStyle='#fff';g.font='118px Rozha, RozhaL';g.fillText('12:00',0,-120);g.font='96px Rozha, RozhaL';g.fillText('32',0,40);g.font='76px Rozha, RozhaL';g.fillText('दिसंबर',0,130);g.restore();
 // cracked glass
 g.save();g.translate(x,y);g.rotate(rot);g.scale(k,k);g.beginPath();g.roundRect(-147,-292,294,584,32);g.clip();g.strokeStyle='rgba(255,235,230,.75)';for(let i=0;i<11;i++){let a=i*.571+rnd(-.2,.2),X=70,Y=-215;g.lineWidth=rnd(1.2,3);g.beginPath();g.moveTo(X,Y);for(let j=0;j<7;j++){a+=rnd(-.3,.3);X+=Math.cos(a)*rnd(26,70);Y+=Math.sin(a)*rnd(26,70);g.lineTo(X,Y)}g.stroke()}g.restore()}
function hang(g,x,y,l,w){g.save();const q=g.createLinearGradient(x-w,0,x+w,0);q.addColorStop(0,'#3a0206');q.addColorStop(.4,'#b00e16');q.addColorStop(1,'#4a0408');g.fillStyle=q;g.fill(P([[x-w*.36,y],[x-w*.27,y+l*.3],[x-w*.2,y+l*.66],[x-w*.42,y+l*.9],[x,y+l+w*.4],[x+w*.42,y+l*.9],[x+w*.2,y+l*.66],[x+w*.27,y+l*.3],[x+w*.36,y],[x,y-w*.3]]));g.fillStyle='rgba(255,160,150,.7)';g.beginPath();g.ellipse(x-w*.18,y+l*.9,w*.11,w*.28,0,0,7);g.fill();g.restore()}
const jaw=(g,f,o,n,L=90,w=17,d=2)=>{// wet blood along the lower lip, then the drops
 const lp=u=>f(u*o.w,o.y+o.cu*u*u+o.h*(1-Math.pow(Math.abs(u),2.4))+d);g.save();g.lineCap='round';for(let i=0;i<46;i++){const u=rnd(-.84,.8),a=lp(u),b=lp(u+.05);g.strokeStyle=['#7a060e','#a80e16','#c4161e'][i%3];g.lineWidth=rnd(w*.3,w*.8);g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}g.restore();
 for(let i=0;i<n;i++){const u=((i+rnd(.1,.9))/n*2-1)*.82,q=f(u*o.w,o.y+o.cu*u*u+o.h*(1-Math.pow(Math.abs(u),2.4))+d);hang(g,q[0],q[1],rnd(L*.25,L),rnd(w*.5,w))}};
const widthT=(g,s,z)=>{g.save();g.font=`${z}px Rozha, RozhaL`;const w=g.measureText(s).width;g.restore();return w};
const fitT=(g,s,x,y,w,col,max=400)=>{const z=Math.min(max,100*w/widthT(g,s,100));titleT(g,s,x,y,z,col);return z};
const rowT=(g,a,b,x,y,w)=>{const gap=44,z=100*(w-gap)/(widthT(g,a,100)+widthT(g,b,106)),wa=widthT(g,a,z);titleT(g,a,x,y,z,'w');titleT(g,b,x+wa+gap,y,z*1.06,'r')};
const G2=(k,g,b,c1,s1)=>{const o=pop(k,b,c1,s1);g.drawImage(o,0,0)};
// ---------- the pictures ----------
const trio=(g,k,L,M,Rr,o={})=>{bgT(g,960,420,o.bg);strandsG(g,960,360,190,{w:12});o.behind&&o.behind();let f;if(o.mid){f=manT(g,...M);o.mid(f);manT(g,...L);manT(g,...Rr)}else{manT(g,...L);manT(g,...Rr);f=manT(g,...M)}o.over&&o.over(f);G2(k,g,1.16,1.2,1.2);lowT(g,620,.95);vigT(g,.7,960,430,1400)};
const giant=(g,k,M,o={})=>{bgT(g,700,480,{seed:77,r:1300,...o.bg});strandsG(g,620,470,210,{r0:300,w:12});o.behind&&o.behind();const f=manT(g,...M);o.over&&o.over(f);G2(k,g,1.14,1.2,1.2);vigT(g,.7,700,470,1600);const q=g.createLinearGradient(820,0,1400,0);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(0,0,0,.5)');g.fillStyle=q;g.fillRect(0,0,1920,1080)};
const three=(g,a,y=905,s=1.2)=>a.forEach((q,i)=>manT(g,q[0],1130+i*(170+s*70),y+(q[2]||0),s*(q[3]||1),{look:'weep',tn:.28,g:[-2.6,-1.4],...q[1]},'vil'));
const JM={y:26,w:37,h:25,cu:-20},GM={y:28,w:31,h:9,cu:-15},BM={y:20,w:37,h:22,cu:-19};
const PIC={
 // Aakhri Pehra
 ap1(g,k){trio(g,k,['nehaV',335,440,2.6,{look:'weep',tn:-.14,g:[2.4,-1.6],wound:1,tilt:.05}],['jokerX',960,395,3.75,{tn:.14,tilt:-.07},'mon'],['amanV',1590,440,2.6,{look:'scream',tn:.28,g:[-2.4,-1.6],tilt:-.05}],{behind:()=>threads(g,960,450,11,{r0:60,w:8}),over:f=>jaw(g,f,JM,15,80,15)});
  bdrips(g,15,{x0:0,x1:1920,len:120});rowT(g,'जो सोया...','वो गया!',60,955,1800);tagT(g,'पूरी कहानी')},
 ap2(g,k){giant(g,k,['jokerX',540,560,6.2,{tn:.14,tilt:-.09,big:26},'mon'],{behind:()=>threads(g,560,560,9,{r0:200,w:8}),over:f=>jaw(g,f,JM,14,150,27)});
  bdrips(g,12,{x0:900,x1:1900,len:90});three(g,[['nehaV',{wound:1}],['kishanV',{look:'scream'},30,1.05],['amanV',{}]]);fitT(g,'रात को सोना',1030,240,800,'w');fitT(g,'मना है!',1020,520,830,'r');boxT(g,['13वीं सीट ख़ाली है...'],1040,585,800,92,106)},
 // 32 December
 d1(g,k){trio(g,k,['zaraV',335,460,2.6,{look:'weep',tn:-.14,g:[2.4,-1.6],tilt:.05}],['girdX',960,400,3.95,{tn:.14,tilt:-.05},'mon'],['pihuV',1590,480,2.4,{look:'scream',tn:.28,g:[-2.4,-1.6],tilt:-.05}],{mid:f=>{const m=u=>f(u*31,28-15*u*u);[[-.95,[420,640],[-60,420]],[-.8,[420,860],[-40,760]],[-.4,[660,900],[300,1200]],[.45,[1240,930],[1640,1200]],[.8,[1480,850],[1980,800]],[.95,[1500,640],[1980,380]],[-.9,[640,330],[250,-60]],[.9,[1280,330],[1700,-60]],[-.6,[560,480],[-60,40]],[.6,[1400,480],[1980,60]]].forEach(a=>threadT(g,[m(a[0]),a[1],a[2]],8));jaw(g,f,GM,13,80,15,5)}});
  bdrips(g,15,{x0:0,x1:1920,len:120});rowT(g,'31 के बाद...','32 दिसंबर!',50,955,1800);tagT(g,'पूरी कहानी')},
 d2(g,k){giant(g,k,['battX',540,480,6.1,{tn:.14,tilt:-.07},'mon'],{over:f=>jaw(g,f,BM,17,210,30)});
  bdrips(g,12,{x0:900,x1:1900,len:90});three(g,[['zaraV',{}],['kartikV',{look:'scream'}],['pihuV',{},25]],850,1.4);boxT(g,['फ़ोन पर 32 दिसंबर दिखे तो'],1000,75,880,82,104);rowT(g,'भागना','मत!',990,470,890)},
 // teaser
 t1(g,k){giant(g,k,['rosyX',540,400,5.4,{tn:.14,tilt:-.06},'mon']);phoneT(g,1185,810,-.1,.84);
  bdrips(g,12,{x0:900,x1:1900,len:80});fitT(g,'आज रात',1010,240,620,'w',230);fitT(g,'12 बजे...',1000,500,830,'r');boxT(g,['अपना फ़ोन','ज़रूर देखना!'],1385,610,475,84,104);tagT(g,'TEASER',46,44,{dy:62})},
 t2(g,k){giant(g,k,['ghadiX',540,590,6.2,{tn:.14,tilt:-.08},'mon'],{over:f=>{for(let i=0;i<11;i++){const q=f(-14+rnd(-21,21)*.62,27+rnd(-1,2),4);hang(g,q[0],q[1],rnd(60,200),rnd(16,30))}}});
  bdrips(g,12,{x0:900,x1:1900,len:90});fitT(g,'आज 12 के बाद',1010,240,830,'w');fitT(g,'13 बजेंगे!',1000,500,850,'r');three(g,[['pihuV',{},25],['veerV',{look:'scream'}],['myraV',{}]]);boxT(g,['अपना फ़ोन ज़रूर देखना'],1030,580,820,80,100);tagT(g,'TEASER',46,44,{dy:62})}
};
async function pic(n){await document.fonts.load('100px Rozha','अ');CUR={t0:0,d:4,i:3};const k=mk(1920,1080),g=k.getContext('2d');PIC[n](g,k);grainT(g);
 const o=mk(1280,720),w=o.getContext('2d');w.imageSmoothingQuality='high';w.drawImage(k,0,0,1280,720);return o.toDataURL('image/jpeg',.94)}
