caption=()=>{};
const THM=[
 {t:.6,sh:()=>({...C('banke',M_,'M',{look:'evil',mute:1,x:500,dy:50,k:1.62,eyes:.5,tn:-.1,shut:0}),va:.35,fog:0,w:0}),
  add:['neha',890,700,{cs:2.9,look:'dread',wound:1,tn:-.15,shut:0,mute:1}],
  tx:[['सोना',60,330,300,'y'],['मना है!',50,660,255,'r']]},
 {t:.6,sh:()=>({...C('banke',S_,'C',{look:'grin',mute:1,x:450,dy:70,k:1.42,eyes:.35,tn:-.1,shut:0}),va:.35,fog:0}),
  tx:[['13वीं',70,310,270,'w'],['सीट',70,600,270,'w'],['ख़ाली है',55,900,260,'r']]},
 {t:.9,sh:()=>cabin([['neha',600,440,1.75,'L',{pose:'hold',look:'fear',tn:.1,shut:0}],bB({x:0,look:'evil',lean:-.1,mute:1,shut:0,eyes:.35})],{still:1,z:[1.6,1.65],fx:575,fy:440},{va:.35}),tx:[['पीछे',60,300,250,'w'],['मत',60,570,250,'w'],['देखना!',50,860,235,'r']]}];
async function thumb(i){const h=THM[i],n=TABLE.length;await document.fonts.load('200px Baloo','अ');
 TABLE.push(h.src!==undefined?TABLE[h.src]:()=>{const d=h.sh();if(h.add)d.ch.push(h.add);return d});SHT.push(h.src!==undefined?SHT[h.src]:[2000,2004]);
 await openS(n);frameS(h.t*CUR.d);
 const k=document.createElement('canvas');k.width=1920;k.height=1080;const g=k.getContext('2d');g.filter='brightness(1.28) contrast(1.12) saturate(1.25)';g.drawImage(K,0,0);g.filter='none';
 const q=g.createLinearGradient(0,0,1150,0);q.addColorStop(0,'rgba(0,0,0,.6)');q.addColorStop(1,'rgba(0,0,0,0)');{g.fillStyle=q;g.fillRect(0,0,1920,1080)}
 g.lineJoin='round';g.textAlign='left';for(const[s,x,y,z,c]of h.tx){g.font=`${z}px Baloo`;g.shadowColor='rgba(0,0,0,.9)';g.shadowBlur=30;g.shadowOffsetY=10;g.lineWidth=z*.2;g.strokeStyle=c=='r'?'#fff':'#0a0508';g.strokeText(s,x,y);g.shadowColor='transparent';g.fillStyle=c=='r'?'#e0151a':c=='y'?'#ffd21e':'#fff';if(c!='r'){g.lineWidth=4}g.fillText(s,x,y)}
 const o=document.createElement('canvas');o.width=1280;o.height=720;const w=o.getContext('2d');w.imageSmoothingQuality='high';w.drawImage(k,0,0,1280,720);return o.toDataURL('image/jpeg',.93)}
