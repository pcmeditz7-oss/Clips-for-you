// Procedural canvas textures. Everything is hand-painted here so the film needs no image assets.
import * as T from 'three';
export function rng(seed){let a=seed>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const cache={};
function make(key,w,h,draw,rep){
  if(cache[key])return cache[key];
  const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw(g,w,h,rng(key.length*7919+key.charCodeAt(0)*31));
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(rep)t.repeat.set(...rep);
  return cache[key]=t;
}
const col=(c)=>new T.Color(c);
export const shade=(c,k)=>{const o=col(c);k<0?o.multiplyScalar(1+k):o.lerp(new T.Color('#fff'),k);return '#'+o.getHexString()};
function speckle(g,w,h,r,n,a,cols,s=[1,6]){for(let i=0;i<n;i++){g.globalAlpha=a*r();g.fillStyle=cols[r()*cols.length|0];const z=s[0]+r()*(s[1]-s[0]);g.beginPath();g.ellipse(r()*w,r()*h,z*(1+r()*2),z,r()*3,0,7);g.fill()}g.globalAlpha=1}
function cracks(g,w,h,r,n,c,a=.5){g.strokeStyle=c;for(let i=0;i<n;i++){g.globalAlpha=a*r();g.lineWidth=.5+r()*1.6;let x=r()*w,y=r()*h,d=r()*6.3;g.beginPath();g.moveTo(x,y);for(let k=0;k<8+r()*14;k++){d+=(r()-.5)*1.3;x+=Math.cos(d)*9;y+=Math.sin(d)*9;g.lineTo(x,y)}g.stroke()}g.globalAlpha=1}

// Two-tone village wall: ochre plaster above, painted dado below, brick showing through.
export const wall=(top='#a8623a',dado='#1f5a4a',dadoH=.36)=>make('wall'+top+dado+dadoH,1024,1024,(g,w,h,r)=>{
  g.fillStyle=top;g.fillRect(0,0,w,h);speckle(g,w,h,r,900,.22,[shade(top,-.35),shade(top,.18),shade(top,-.55)],[4,34]);
  for(let i=0;i<7;i++){const x=r()*w,y=r()*h*(1-dadoH);g.save();g.beginPath();for(let k=0;k<11;k++){const a=k/11*6.28,q=40+r()*70;g.lineTo(x+Math.cos(a)*q*1.5,y+Math.sin(a)*q*.8)}g.clip();
    for(let yy=y-120;yy<y+120;yy+=22)for(let xx=x-190+((yy/22|0)%2)*26;xx<x+190;xx+=52){g.fillStyle=shade(top,-.28-.25*r());g.fillRect(xx,yy,49,19)}g.restore()}
  const y0=h*(1-dadoH);g.fillStyle=dado;g.fillRect(0,y0,w,h);speckle(g,w,h*1,r,1,0,['#000']);
  g.save();g.beginPath();g.rect(0,y0,w,h);g.clip();speckle(g,w,h*2,r,900,.3,[shade(dado,-.45),shade(dado,.12),'#3b2a1c'],[4,28]);g.restore();
  g.fillStyle='rgba(20,10,5,.55)';g.fillRect(0,y0-3,w,6);cracks(g,w,h,r,40,'#1a0c06',.6);
  const gr=g.createLinearGradient(0,h*.82,0,h);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(6,4,4,.7)');g.fillStyle=gr;g.fillRect(0,0,w,h)});
export const planks=(c='#5a2413',n=8,key='')=>make('planks'+c+n+key,1024,1024,(g,w,h,r)=>{for(let i=0;i<n;i++){const x=i*w/n;g.fillStyle=shade(c,(r()-.6)*.45);g.fillRect(x,0,w/n,h);
  for(let k=0;k<70;k++){g.globalAlpha=.16*r();g.strokeStyle=r()>.5?'#000':shade(c,.25);g.lineWidth=.6+r()*2;const xx=x+r()*w/n;g.beginPath();g.moveTo(xx,0);g.bezierCurveTo(xx+(r()-.5)*24,h*.3,xx+(r()-.5)*24,h*.6,xx,h);g.stroke()}
  g.globalAlpha=1;g.fillStyle='rgba(8,3,2,.9)';g.fillRect(x-2,0,4,h)}});
export const stripeRug=(a='#4a1710',b='#1e1a20')=>make('rug'+a+b,512,512,(g,w,h,r)=>{for(let i=0;i<10;i++){g.fillStyle=i%2?a:b;g.fillRect(i*w/10,0,w/10+1,h);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(i*w/10,0,2,h)}for(let y=0;y<h;y+=4){g.fillStyle='rgba(0,0,0,.10)';g.fillRect(0,y,w,1.5)}speckle(g,w,h,r,200,.2,['#000','#7a4a30'],[2,10])});
export const cobble=(c='#4b4a58')=>make('cobble'+c,1024,1024,(g,w,h,r)=>{g.fillStyle=shade(c,-.3);g.fillRect(0,0,w,h);const pts=[];for(let i=0;i<14;i++)for(let k=0;k<14;k++)pts.push([(i+.5+(r()-.5)*.8)*w/14,(k+.5+(r()-.5)*.8)*h/14]);
  for(const[x,y]of pts){g.fillStyle=shade(c,(r()-.45)*.4);g.beginPath();const n=7;for(let k=0;k<n;k++){const a=k/n*6.28,q=33+r()*11;g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath();g.fill();g.strokeStyle='rgba(12,12,20,.45)';g.lineWidth=3;g.stroke()}speckle(g,w,h,r,900,.16,['#0a0a12','#8a90a8'],[2,14]);cracks(g,w,h,r,30,'#0c0c14')});
export const rock=(c='#39403f')=>make('rock'+c,512,512,(g,w,h,r)=>{g.fillStyle=c;g.fillRect(0,0,w,h);speckle(g,w,h,r,900,.3,[shade(c,-.5),shade(c,.2)],[3,22]);cracks(g,w,h,r,26,'#080a0a')});
// Cloth: woven base, tiny embroidered buti motifs, optional gota/stripe border along v=0 (hem).
export const cloth=(c,trim,{border=0,band=null,key=''}={})=>make('cloth'+c+trim+border+band+key,1024,1024,(g,w,h,r)=>{
  g.fillStyle=c;g.fillRect(0,0,w,h);for(let i=0;i<w;i+=4){g.fillStyle=`rgba(0,0,0,${.05+.07*r()})`;g.fillRect(i,0,2,h)}for(let i=0;i<h;i+=4){g.fillStyle=`rgba(255,255,255,${.02+.03*r()})`;g.fillRect(0,i,w,2)}
  g.strokeStyle=shade(trim,.05);g.globalAlpha=.30;g.lineWidth=2;for(let y=60;y<h*(1-border);y+=128)for(let x=40+((y/128|0)%2)*64;x<w;x+=128){for(let k=0;k<6;k++){const a=k/6*6.28;g.beginPath();g.ellipse(x+Math.cos(a)*9,y+Math.sin(a)*9,7,3.4,a,0,7);g.stroke()}}
  g.globalAlpha=1;speckle(g,w,h,r,260,.14,['#000',shade(c,.25)],[4,26]);
  if(band){g.fillStyle=band;g.fillRect(0,h*(1-border-.16),w,h*.2)}
  if(border){const y=h*(1-border);g.fillStyle=trim;g.fillRect(0,y,w,h*border);g.fillStyle=shade(trim,-.45);for(let x=0;x<w;x+=16)g.fillRect(x,y,6,h*border);g.fillStyle=shade(trim,.35);g.fillRect(0,y,w,8);g.fillRect(0,h-10,w,10);g.fillStyle=shade(c,-.4);g.fillRect(0,y-22,w,7)}
});
// Dupatta: u runs front-left edge -> back -> front-right edge, so both face-framing edges get the wide striped trim.
export const veil=(c,trim)=>make('veil'+c+trim,1024,1024,(g,w,h,r)=>{g.drawImage(cloth(c,trim).image,0,0);const b=w*.085;for(const x of[0,w-b]){g.fillStyle=trim;g.fillRect(x,0,b,h);g.fillStyle=shade(trim,-.32);for(let y=0;y<h;y+=30)g.fillRect(x,y,b,13);g.fillStyle=shade(trim,.35);g.fillRect(x+(x?0:b-6),0,6,h)}
  g.fillStyle=trim;g.fillRect(0,h-46,w,46);g.fillStyle=shade(trim,-.5);for(let x=0;x<w;x+=12)g.fillRect(x,h-34,5,34)});
export const skin=(c,{age=0,dead=0,bruise=0,hair=0,stubble=0}={})=>make('skin'+c+age+dead+bruise+hair+stubble,1024,1024,(g,w,h,r)=>{ // front of face = centre of texture
  g.fillStyle=c;g.fillRect(0,0,w,h);speckle(g,w,h,r,1500,.13,[shade(c,-.38),shade(c,.18),'#a84a34'],[2,16]);
  const X=u=>w*(.5+u*.5),Y=v=>h*(.5-v*.5);const blob=(x,y,rx,ry,cc,a)=>{g.save();g.translate(X(x),Y(y));g.scale(rx*w/2,ry*h/2);const q=g.createRadialGradient(0,0,0,0,0,1);const k=col(cc);const s=`${k.r*255|0},${k.g*255|0},${k.b*255|0}`;const K=col(cc).convertLinearToSRGB();const z=`${K.r*255|0},${K.g*255|0},${K.b*255|0}`;q.addColorStop(0,`rgba(${z},${a})`);q.addColorStop(1,`rgba(${z},0)`);g.fillStyle=q;g.beginPath();g.arc(0,0,1,0,7);g.fill();g.restore()};
  const dk=k=>shade(c,-k),red=dead?'#1b1c20':'#a8402c';
  for(const s of[-1,1]){blob(s*.98,-.1,.42,1.0,dk(.78),.80);blob(s*.375,.05,.24,.17,dead?'#0a0809':'#4a2014',dead?.96:.58+bruise*.4);blob(s*.375,-.085,.20,.06,dead?'#0a0809':'#6a2a1c',.35+.3*age);blob(s*.17,.05,.07,.12,dk(.6),.42);blob(s*.52,-.25,.20,.17,red,dead?.5:.32);blob(s*.58,-.52,.22,.26,dk(.66),.50);blob(s*.125,-.335,.040,.022,'#1a0805',.85);blob(s*.13,-.20,.045,.13,dk(.5),.34);blob(s*.33,-.53,.05,.05,dk(.7),.42)}
  blob(0,-.345,.07,.03,dk(.75),.55);blob(0,-.70,.22,.05,dk(.65),.42);blob(0,.80,.75,.34,dk(.8),.75);blob(0,.30,.26,.15,dk(-.22),.22);blob(0,-.10,.045,.20,dk(-.30),.30);blob(0,-.86,.14,.08,dk(-.2),.20);
  g.lineCap='round';if(age){g.strokeStyle=dk(.62);g.lineWidth=2.6;g.globalAlpha=.42*age;for(let k=0;k<4;k++){g.beginPath();g.moveTo(X(-.34),Y(.33+k*.055));g.bezierCurveTo(X(-.12),Y(.36+k*.055),X(.1),Y(.32+k*.055),X(.34),Y(.35+k*.055));g.stroke()}
    for(const s of[-1,1]){g.lineWidth=5;g.beginPath();g.moveTo(X(s*.17),Y(-.25));g.quadraticCurveTo(X(s*.33),Y(-.36),X(s*.40),Y(-.56));g.stroke();g.lineWidth=2;for(let k=0;k<4;k++){g.beginPath();g.moveTo(X(s*.60),Y(.05-k*.03));g.lineTo(X(s*.72),Y(.10-k*.055));g.stroke()}for(let k=0;k<2;k++){g.beginPath();g.ellipse(X(s*.375),Y(-.03-k*.045),w*.09,h*.045,0,.35,2.8);g.stroke()}}g.globalAlpha=1}
  if(stubble){g.save();g.beginPath();g.ellipse(X(0),Y(-.62),w*.27,h*.17,0,0,7);g.clip();speckle(g,w,h,r,9000,.5,['#1a120e'],[.8,1.6]);g.restore();blob(0,-.66,.55,.34,'#2a1c16',.28)}
  if(hair){g.strokeStyle='#080504';for(let i=0;i<420;i++){const u=r()*2-1,y=.60-.30*Math.pow(Math.abs(u),2.4)+(r()-.5)*.018;g.globalAlpha=.85;g.lineWidth=2+r()*3;g.beginPath();g.moveTo(X(u),Y(y));g.quadraticCurveTo(X(u*.8),Y(y+.18),X(u*.35),Y(1.02));g.stroke()}g.globalAlpha=1;g.fillStyle='#080504';g.beginPath();g.moveTo(0,0);for(let k=0;k<=40;k++){const u=k/20-1;g.lineTo(X(u),Y(.635-.30*Math.pow(Math.abs(u),2.4)))}g.lineTo(w,0);g.fill()}
  if(dead){speckle(g,w,h,r,2600,.30,['#0e1013','#30343a','#a9b3ba'],[1,5]);speckle(g,w,h,r,60,.35,['#0e1318','#1c2a38'],[20,60]);cracks(g,w,h,r,130,'#0b0c0f',.85);cracks(g,w,h,r,40,'#c7d0d6',.35)}});
export const door=(c='#0f3f86')=>make('door'+c,1024,1024,(g,w,h,r)=>{g.drawImage(planks(c,4,'d').image,0,0);speckle(g,w,h,r,400,.18,[shade(c,-.5),shade(c,.2)],[3,18]);for(const y of[.16,.5,.84]){g.fillStyle='#0c1413';g.fillRect(0,h*y-24,w,48);g.fillStyle='rgba(255,255,255,.07)';g.fillRect(0,h*y-24,w,4);for(let x=50;x<w;x+=118){const q=g.createRadialGradient(x-3,h*y-3,1,x,h*y,12);q.addColorStop(0,'#d98a5a');q.addColorStop(1,'#4a1c10');g.fillStyle=q;g.beginPath();g.arc(x,h*y,11,0,7);g.fill()}}});
export const paper=(c='#ffd58a')=>make('paper'+c,128,128,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#c98436');q.addColorStop(.5,'#fff0c4');q.addColorStop(1,'#d18a3a');g.fillStyle=q;g.fillRect(0,0,w,h)});
