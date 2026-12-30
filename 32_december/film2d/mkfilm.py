# film3.js = last film's player with this film's cast, captions, colours, effects
s=open('engine/film.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80];s=s.replace(a,b,n)
r(s[s.index("const WHO="):s.index("const cl=")],"const WHO={'वीर':'veer','पहला वीर':'veer1','असली वीर':'veer1','दूसरा वीर':'veer2','नक़ली वीर':'veer2','कार्तिक':'kartik','कार्तिक (video)':'kartik','मायरा':'myra','ज़ारा':'zara','पीहू':'pihu','डिकॉस्टा':'dcosta','डिकॉस्टा (video)':'dcosta','आतिश':'aatish','बत्तीसी':'battisi','तारीख़न':'tareekh','कम्पाउंडर':'compounder','घड़ीमुँहा':'ghadi','गिन्नी':'ginni','भीड़':'crowd'};\n")
r("[TL,LIP,SHT,CAPS]=await Promise.all(['tl','lip','shots','cap'].map(n=>fetch(`/data/${n}.json`).then(r=>r.json())))}","[TL,LIP,CAPS]=await Promise.all(['tl3','lip3','cap3'].map(n=>fetch(`/data/${n}.json`).then(r=>r.json())));SHT=TIMES.map((f,i)=>[i?f():0,0]);SHT.forEach((q,i)=>q[1]=i<SHT.length-1?SHT[i+1][0]:TL.duration)}")
i=s.index("const BAKE=");j=s.index("\n",i);s=s[:i]+"const TIMES=[];"+s[j:]
r("PL_LIGHT.gaanv","PL_LIGHT.kaal")
r("if(w!=id||(id=='aman'&&!o.say))return 0;","if(w!=(o.as||id)&&!(w=='crowd'&&o.sing))return 0;")
r("const lk=o.look2&&t>=o.look2[1]?o.look2[0]:(o.look||'calm');","const lk=o.lookf?o.lookf(t,d):o.look2&&t>=o.look2[1]?o.look2[0]:(o.look||'calm');")
r("if(o.flip)g.scale(-1,1);","if(o.flip)g.scale(-1,1);o.under&&o.under(g,t,s,P0);")
r("const TABLE=[];","const TABLE=[];const SH=(f,d)=>{TIMES.push(typeof f=='number'?()=>f:f);TABLE.push(d)};")
r("BAND","BAND") if "BAND" in s else None
r("CUR={i,t0,d:t1-t0,...D};","CUR={i,t0,d:t1-t0,...D};BAND=t0>95&&t0<873;")
# colours
i=s.index("const GR={");j=s.index("\n",s.index("const GCOL="));s=s[:i]+"""const ov=(g,op,a,col)=>{g.globalCompositeOperation=op;g.globalAlpha=a;g.fillStyle=col;g.fillRect(0,0,1920,1080)};
const GR={party(g){ov(g,'soft-light',.3,'#b8409a')},frozen(g){ov(g,'saturation',.42,'#808080');ov(g,'soft-light',.42,'#3a8ac8')},steel(g){ov(g,'soft-light',.34,'#7a9a5a')},cold(g){ov(g,'soft-light',.34,'#2a6aa8')},stair(g){ov(g,'soft-light',.34,'#2a7a70')},red(g){ov(g,'soft-light',.5,'#c81820')},mirror(g){ov(g,'soft-light',.36,'#6a4ac0')},morgue(g){ov(g,'saturation',.25,'#808080');ov(g,'soft-light',.42,'#2a9ab8')},dial(g){ov(g,'soft-light',.38,'#c08a30')},studio(g){ov(g,'soft-light',.26,'#7a2a4a')},past(g){ov(g,'color',.55,'#a8702c');ov(g,'soft-light',.35,'#ffb050')},dead(g){ov(g,'saturation',.6,'#808080');ov(g,'multiply',.3,'#8aa4b4')},fire(g){ov(g,'soft-light',.45,'#ff6a1a')},dawn(g){ov(g,'soft-light',.3,'#ffb060')},none(){}};
const GCOL={party:'#ffd0a0',frozen:'#cfe8ff',steel:'#d8e0b0',cold:'#a8d0f0',stair:'#a0d8c8',red:'#ff7a60',mirror:'#d0c0ff',morgue:'#a8e0f0',dial:'#ffd890',studio:'#ff9a90',past:'#ffd890',dead:'#b8c8d0',fire:'#ffb050',dawn:'#ffe0a8',none:'#fff'};"""+s[j:]
# captions: frightening words
i=s.index("const DAR=");j=s.index("\n",i);s=s[:i]+"const DAR=/(बत्तीस|32|तेरह|^13|भागना|भागो|भूल|जमी|जमे|जम |साँस|आँखें|आँसू|घूम रही|जाग|चिपक|राख|जला|आग|धागे|सिला|बटन|थे ही|नहीं थीं|मिट|था\\\\?|फाड़|ग़ायब|अँधेर|ठंड|पहचानता|दाँत|मुँह|झूठ|छुप|चीख़|शादी|मेरे ही|मुस्कुरा|शीशे|छोड़ा नहीं|मुर्दाघर|लाश|नाम|अस्पताल|छोटे|मौत|दराज़|घड़ीमुँहा|मालिक|सौदा|अकेला|हिसाब|पसंद|घसीट|कौन|उल्टा|इंसान नहीं|मैं नहीं हूँ|मत देखना|अभी रात|चेहरा|कभी|पानी|पत्थर|ख़ाली|मरीज़|पीछे)/;"+s[j:]
r("lineTo(1100,1006)","lineTo(1100,1006)")
# title
i=s.index("function title(");j=s.index("\n",i);s=s[:i]+"""function title(g,t,end){const a=ss(end?.3:.02,end?1.1:.16,t);g.save();g.fillStyle=`rgba(0,0,0,${(end?.8:.45)*a})`;g.fillRect(0,0,1920,1080);g.globalAlpha=a;g.textAlign='center';const z=(1+.02*t)*(end?1:1+.5*(1-ss(0,.22,t)));g.translate(960,540);g.scale(z,z);g.translate(-960,-540);const y=end?500:610,F1='300px Rozha,RozhaL',tx='32 दिसंबर';g.font=F1;g.shadowColor='#ff1a10';g.shadowBlur=80;g.fillStyle='#b80f12';g.fillText(tx,960,y);g.shadowBlur=0;const q=g.createLinearGradient(0,y-230,0,y+50);q.addColorStop(0,'#fff0d8');q.addColorStop(.45,'#ff5a40');q.addColorStop(.75,'#c81418');q.addColorStop(1,'#5a0408');g.lineWidth=10;g.strokeStyle='#1a0204';g.strokeText(tx,960,y);g.fillStyle=q;g.fillText(tx,960,y);[[430,60],[560,150],[700,80],[930,170],[1120,90],[1290,150],[1430,70]].forEach((p,i)=>{const l=p[1]*ss(.3+i*.1,3,t);g.fillStyle='#a80c10';g.beginPath();g.moveTo(p[0]-5,y+6);g.lineTo(p[0]+5,y+6);g.lineTo(p[0]+3,y+l);g.arc(p[0],y+l,6,0,3.14);g.lineTo(p[0]-3,y+6);g.fill()});if(end){g.font='54px Tiro,TiroL';g.fillStyle='#f0e4cc';g.globalAlpha=ss(1.2,2,t);g.fillText('आज रात अपने phone की तारीख़ ज़रूर देखना...',960,730);g.font='50px Tiro,TiroL';g.fillStyle='#ff5a4a';g.globalAlpha=ss(2,2.8,t);g.fillText('लाइक   ·   शेयर   ·   सब्सक्राइब',960,850)}g.restore()}"""+s[j:]
# breaking-signal effect
r("if(s.out){","if(s.gl||tr=='glitch'){const a=Math.max(tr=='glitch'?1-t/.28:0,s.gl?val(s.gl,t,d):0);if(a>.02)glitch(g,a,t)}if(s.out){")
r("async function openS(","""function glitch(g,a,t){const f=Math.floor(t*15);g.save();for(let i=0;i<9;i++){const y=hsh(f*7+i)*1080,h=14+hsh(f+i*3)*110,dx=(hsh(f*3+i*5)-.5)*260*a;g.globalAlpha=1;g.drawImage(K,0,y,1920,h,dx,y,1920,h)}g.globalCompositeOperation='screen';g.globalAlpha=.32*a;g.fillStyle=f%2?'#ff1020':'#10b0ff';for(let i=0;i<4;i++){const y=hsh(f*11+i)*1080;g.fillRect(0,y,1920,4+hsh(f+i)*40)}g.restore()}
let BAND=0;
async function openS(""")
r("s.g=='fair'||s.pl=='shmashan'","s.fgsoft",2)
r("s.pl=s.pl||'sadak';s.g=s.g||'cold'","s.pl=s.pl||'kaal';s.g=s.g||'cold'")
open('engine/film3.js','w').write(s)
import re
s=open('engine/film3.js').read();s=re.sub(r'\bHS\b','HSC',s);s=s.replace("const TIMES=[];","const TIMES=[];const BAKE=[];",1);open('engine/film3.js','w').write(s)
s=open('engine/film3.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80];s=s.replace(a,b,n)
r("headBack(this.id,this.p.f);return}","headBack3(this.id,this.p.f,this.o);return}")
r("s.L=await LY('sadak',s.day);","s.L=await LY('sadak',s.day);if(s.pl2)s.L2=await LY(s.pl2,0,s.lo2);")
r("layersG(g,q,'gr');g.save();W1();s.pre&&s.pre(g,t,d);[...s.ch].sort(","{const FR=s.ch.filter(h=>h.o.far);if(FR.length||s.mid2){g.save();W1();s.mid2&&s.mid2(g,t,d);FR.forEach(h=>drawCh(g,h,t));s.mid3&&s.mid3(g,t,d);g.restore()}}layersG(g,q,'gr');g.save();W1();s.pre&&s.pre(g,t,d);s.ch.filter(h=>!h.o.far).sort(")
r("g.globalAlpha*=al;g.translate(x,OY);","if(o.clip)g.clip(o.clip(t,d));if(o.dim)g.filter=`brightness(${o.dim})`;g.globalAlpha*=al;g.translate(x,OY);")
r("function HSclear()","function lay2(g,x,y,w,h,z=1){const L=CUR.L2;if(!L)return;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();const k=Math.max(w/1920,h/1080)*1.12*z;L.forEach(l=>g.drawImage(l.im,x+w/2-960*k,y+h/2-540*k,1920*k,1080*k));g.restore()}\nfunction HSclear()")
open('engine/film3.js','w').write(s)
s=open('engine/film3.js').read()
r("headT(this.b);this.p.back()}","this.p.back()}");r("this.mk(this.hy-80*this.b,this.hy+240*this.b,110*this.b","this.mk(this.hy-100*this.b,this.hy+240*this.b,110*this.b")
r("const br=1+.0055*osc(","const br=o.still?1:1+.0055*osc(");r("const hd=val(o.rot||0,t,d)+.016*osc(t,.9,h.i*2)","const hd=val(o.rot||0,t,d)+(o.still?0:.016)*osc(t,.9,h.i*2)");r("hdy=(osc(t,o.breath?4.2:2.1,h.i)*1.3","hdy=(osc(t,o.breath?4.2:2.1,h.i)*(o.still?0:1.3)")
r("if(o.shut===undefined&&!o.nob","if(o.shut===undefined&&!o.nob&&!o.still")
r("if(n.length>60)","if(n.length>40)")
open('engine/film3.js','w').write(s)
s=open('engine/film3.js').read()
r("s.ch.filter(h=>h.o.bl).forEach(h=>{g.save();g.filter=`blur(${h.o.bl}px)`;drawCh(g,h,t);g.restore()});s.ch.filter(h=>!h.o.bl).forEach(h=>drawCh(g,h,t));","const BLR=h=>{g.save();g.filter=`blur(${h.o.bl}px)`;drawCh(g,h,t);g.restore()};s.ch.filter(h=>h.o.bl&&!h.o.fr).forEach(BLR);s.ch.filter(h=>!h.o.bl&&!h.o.fr).forEach(h=>drawCh(g,h,t));s.ch.filter(h=>h.o.fr).forEach(BLR);")
r("if(o.dim)g.filter=`brightness(${o.dim})`","if(o.dim)g.filter=(o.bl?`blur(${o.bl}px) `:'')+`brightness(${o.dim})`")
open('engine/film3.js','w').write(s)
s=open('engine/film3.js').read()
r("which==='sky'?l.d>=1:","which==='sky'?l.d>=1:which==='s0'?l.d>=.5:which==='s1'?l.d>=1||l.d<.5:")
r("layersG(g,q,'sky');if(s.sky){","layersG(g,q,'s0');if(s.sky){");r("s.sky(g,t,d);g.restore()}{const FR","s.sky(g,t,d);g.restore()}layersG(g,q,'s1');{const FR")
open('engine/film3.js','w').write(s)
s=open('engine/film3.js').read()
r("Math.max(...[].concat(o.zm)","Math.max(typeof o.zm=='function'?1.06:0,...[].concat(o.zm)")
open('engine/film3.js','w').write(s)
