// Plays timeline.json. window.frame(i) draws one finished frame (3D + grade + subtitle) and returns a JPEG data URL.
import * as T from 'three';
import {Puppet,POSES,PRESETS} from './puppet.js';
import {SETS,PROPS} from './sets.js';
import {rng} from './textures.js';
const q=new URLSearchParams(location.search),TL=await (await fetch(q.get('tl')||'/timeline.json')).json();
const W=+(q.get('w')||TL.size[0]),H=+(q.get('h')||TL.size[1]),D2=Math.PI/180;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=TL.exposure||.80;
const out=document.getElementById('out');out.width=W;out.height=H;const g=out.getContext('2d',{willReadFrequently:false});
await document.fonts.load('40px Anton');await document.fonts.ready;
const V=(...a)=>new T.Vector3(...a),lerp=T.MathUtils.lerp,ease=x=>x*x*(3-2*x),cl=T.MathUtils.clamp;
// half-real faces: cast "mask" is a built-in name, a path made by face_rig.py ("faces/zoya"), or false for the sculpted clay face
{const L={},preset=c=>c.mask===undefined?(PRESETS[c.preset||'girl']||{}).mask:c.mask;for(const[k,c]of Object.entries(TL.cast)){const m=preset(c);if(!m||c.faceTex)continue;const u=m.includes('/')?'/'+m.replace(/^\/+/,''):'/engine/faces/'+m;L[u]??=(async()=>{const r=await fetch(u+'.json');if(!r.ok)throw Error(`cast ${k}: no face called "${m}"`);const map=await new T.TextureLoader().loadAsync(u+'.jpg');map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;return{rig:await r.json(),map}})();c.maskData=await L[u]}}
for(const[k,c]of Object.entries(TL.cast))if(c.faceTex){try{c.faceMap=await new T.TextureLoader().loadAsync('/'+c.faceTex.replace(/^\/+/,''));c.faceMap.colorSpace=T.SRGBColorSpace}catch{throw Error(`cast ${k}: cannot load faceTex ${c.faceTex}`)}}
// scene cache per set variant
const worlds={};function world(sh){const key=sh.set+JSON.stringify(sh.setOpts||{});if(worlds[key])return worlds[key];if(!SETS[sh.set])throw Error('unknown set '+sh.set+' — use one of '+Object.keys(SETS));
  const d=SETS[sh.set](sh.setOpts||{}),s=new T.Scene();s.background=new T.Color(d.bg);s.fog=new T.Fog(...d.fog);s.add(d.g);const L=d.light;const hemi=new T.HemisphereLight(L.hemi[0],L.hemi[1],L.hemi[2]*1.5);const key_=new T.SpotLight(L.key[0],L.key[1]*2.1,12,.75,.7,1.6);key_.position.set(...L.key[2]);key_.target.position.set(0,.9,0);key_.castShadow=true;key_.shadow.mapSize.set(1024,1024);key_.shadow.bias=-.0006;key_.shadow.normalBias=.012;key_.shadow.radius=5;
  const rim=new T.PointLight(L.rim[0],L.rim[1],7,1.5);rim.position.set(...L.rim[2]);const fl=new T.PointLight(L.face[0],L.face[1],5,1.4);s.add(hemi,key_,key_.target,rim,fl);(d.pts||[]).forEach(([c,i,p])=>{const l=new T.PointLight(c,i,4.2,1.6);l.position.set(...p);s.add(l)});
  let rain=null;if(d.rain){const n=420,r=rng(3),p=new Float32Array(n*6);rain=new T.LineSegments(new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(p,3)),new T.LineBasicMaterial({color:'#a9c4ea',transparent:true,opacity:.34}));rain.userData=Array.from({length:n},()=>[(r()-.5)*7,r()*3.4,d.rainBack?-1.9-r()*2.5:(r()*5-1.6),2.4+r()*2]);rain.frustumCulled=false;s.add(rain)}
  return worlds[key]={s,d,hemi,key:key_,rim,fl,rain,base:[hemi.intensity,key_.intensity,rim.intensity,fl.intensity]}}
const pups={};function pup(id,n=''){const k=id+n;if(!pups[k]){const c=TL.cast[id];if(!c)throw Error('unknown cast member '+id);pups[k]=new Puppet({name:k,...c})}return pups[k]}
const mix=(a,b,k)=>{if(a===undefined)return b;if(b===undefined)return a;if(typeof a==='number'&&typeof b==='number')return lerp(a,b,k);if(Array.isArray(a)&&Array.isArray(b))return a.map((x,i)=>mix(x,b[i],k));return k<.5?a:b};
const REST={lh:[.215,.80,.05],rh:[-.215,.80,.05],lp:[-1,0,.2],rp:[1,0,.2],lf:[0,-1,.12],rf:[0,-1,.12],lean:0,lift:0,curl:.18};
const poseOf=p=>{if(!p)return{};const a=typeof p==='string'?[p]:Array.isArray(p)?p:[p];return Object.assign({},...a.map(x=>{if(typeof x==='string'&&!POSES[x])throw Error('unknown pose '+x+' — use one of '+Object.keys(POSES));return typeof x==='string'?POSES[x]:x}))};
function blend(a,b,k){const o={};for(const n of new Set([...Object.keys(a),...Object.keys(b)]))o[n]=mix(a[n]??REST[n],b[n]??REST[n],k);return o}
const FR={ECU:.29,CU:.43,MCU:.70,MS:1.12,MWS:1.66,WS:2.35,EWS:4.6,INSERT:.60};
const AN={ECU:'head',CU:'head',MCU:'head',MS:'chest',MWS:'upper',WS:'body',EWS:'body',INSERT:'feet'};
const noise=(t,s)=>Math.sin(t*1.13+s)*.5+Math.sin(t*2.31+s*2.7)*.3+Math.sin(t*3.97+s*1.3)*.2;
const cam=new T.PerspectiveCamera(36,W/H,.03,60);let cur=-1,live=[],propsLive=[];
function target(spec,frame,sh){if(Array.isArray(spec)&&typeof spec[0]==='number')return V(...spec);const l=Array.isArray(spec)?spec:[spec||sh.cast?.[0]?.who];const v=V();for(const s of l){const[w,a]=String(s).split('.');const c=live.find(x=>x.k===w||x.who===w);if(!c)throw Error(`shot ${sh.id}: camera looks at "${w}" who is not in the shot`);v.add(c.p.anchor(a||AN[frame]||'head'))}return v.multiplyScalar(1/l.length)}
function enter(i){const sh=TL.shots[i],w=world(sh);live.forEach(c=>c.p.root.removeFromParent());propsLive.forEach(o=>o.o.removeFromParent());live=[];propsLive=[];const seen={};
  for(const c of sh.cast||[]){const n=seen[c.who]=(seen[c.who]??-1)+1;const p=pup(c.who,n?'#'+n:'');w.s.add(p.root);live.push({who:c.who,k:c.as||c.who,c,p})}
  for(const o of sh.props||[]){if(!PROPS[o.type])throw Error('unknown prop '+o.type+' — use one of '+Object.keys(PROPS));const m=PROPS[o.type](o);m.scale.multiplyScalar(o.scale&&o.type!=='lantern'?o.scale:1);if(!o.held)m.position.set(...(o.pos||[0,0,0]));m.rotation.set(...(o.rot||[0,0,0]).map(x=>x*D2));w.s.add(m);propsLive.push({o:m,d:o})}cur=i;return w}
function frame(f){
  const t=f/TL.fps;let i=TL.shots.findIndex(s=>t<s.t1-1e-6);if(i<0)i=TL.shots.length-1;const sh=TL.shots[i],w=i!==cur?enter(i):world(sh),lt=t-sh.t0,k=cl(lt/Math.max(.01,sh.t1-sh.t0-1/TL.fps),0,1),e=ease(k);
  const ln=(TL.lines||[]).find(l=>t>=l.t0&&t<l.t1);
  for(const a of live){const c=a.c,m=ease(cl((k-(c.from??.15))/((c.to??.8)-(c.from??.15)),0,1));const talk=(ln&&ln.who===a.who&&!ln.vo&&!c.mute)?(TL.env[Math.round(t*TL.fps)]||0):0;const em=c.emotion2&&m>.5?c.emotion2:c.emotion;
    a.p.update({t:t+(c.phase||0),pos:c.pos2?mix(c.pos||[0,0,0],c.pos2,m):c.pos,face:c.face2!==undefined?lerp(c.face||0,c.face2,m):c.face,yaw:mix(c.yaw||0,c.yaw2??c.yaw??0,m),pitch:mix(c.pitch||0,c.pitch2??c.pitch??0,m),roll:c.roll,gaze:c.gaze,emotion:em,tears:c.tears,noblink:c.noblink,talk,pose:c.pose2?blend(poseOf(c.pose),poseOf(c.pose2),m):poseOf(c.pose)})}
  for(const{o,d}of propsLive){o.userData.tick?.(t);if(d.held){const c=live.find(x=>x.k===d.held);const h=c.p.arms[d.hand==='L'?1:0].h.g;h.updateWorldMatrix(true,false);const off=V(...(d.off||[0,.06,.03]));o.position.copy(h.localToWorld(off));if(d.pos2)o.position.lerp(V(...d.pos2),e)}else if(d.pos2)o.position.lerpVectors(V(...(d.pos||[0,0,0])),V(...d.pos2),e)}
  // camera
  const c=sh.cam||{},F=c.frame||'MCU',seed=i*3.7;let hgt=FR[F]*(c.scale||1)*(W<H?1.3:1),y=(c.yaw??0),p=(c.pitch??0),dx=c.dx||0,dy=c.dy||0;const mv=c.move||'push',am=c.amt??1,s2=(e-.5)*2; // s2 runs -1..1
  let tg=target(c.on,F,sh);if(c.to)tg.lerp(target(c.to,c.frame2||F,sh),ease(cl((k-.1)/.75,0,1)));if(c.frame2)hgt=lerp(hgt,FR[c.frame2]*(W<H?1.3:1),e);
  if(mv==='push')hgt*=1-.13*am*s2;else if(mv==='pull')hgt*=1+.13*am*s2;else if(mv==='orbit')y+=9*am*s2,hgt*=1-.05*s2;else if(mv==='craneUp')p+=9*am*s2;else if(mv==='craneDown')p-=9*am*s2;else if(mv==='truck')dx+=.10*am*s2;else if(mv==='tilt')hgt*=1-.05*s2;else if(mv==='snap')hgt*=lerp(1.35,.92,ease(cl(k*3.2,0,1)))*(1-.05*k);else if(mv!=='static')throw Error('unknown move '+mv);
  const ro=Array.isArray(c.roll)?lerp(c.roll[0],c.roll[1],e):(c.roll??(i%2?1:-1)*2.6*s2);cam.fov=c.fov||(F==='ECU'||F==='CU'?33:38);cam.aspect=W/H;const dist=hgt/(2*Math.tan(cam.fov*D2/2));
  const hh=(c.shake??.35)*.012*hgt;tg.x+=noise(t,seed)*hh;tg.y+=noise(t*1.1,seed+5)*hh-(F==='MCU'?.060:F==='CU'?.012:F==='ECU'?.016:0);const Y=y*D2,P=p*D2,off=V(Math.sin(Y)*Math.cos(P),Math.sin(P),Math.cos(Y)*Math.cos(P));const right=V(Math.cos(Y),0,-Math.sin(Y));tg.addScaledVector(right,dx*hgt).y+=dy*hgt;
  cam.position.copy(tg).addScaledVector(off,dist);cam.position.y=Math.max(cam.position.y,c.minY??.05);cam.up.set(0,1,0);if(Math.abs(p)>80)cam.up.set(-Math.sin(Y),0,-Math.cos(Y));cam.lookAt(tg);cam.rotateZ(ro*D2);cam.updateProjectionMatrix();
  // light: face light rides with the camera; lightning lifts everything for ~8 frames
  let fl=0;for(const x of sh.flash||[]){const u=lt-(x<=1&&x>=0?x*(sh.t1-sh.t0):x);if(u>=0&&u<.5)fl=Math.max(fl,Math.exp(-u*9)*(u<.05?1:.8+.2*Math.sin(u*90)))}
  const Lx=sh.light||{};w.hemi.intensity=w.base[0]*(Lx.hemi??1)*(1+fl*4.2);w.key.intensity=w.base[1]*(Lx.key??1);w.rim.intensity=w.base[2]*(Lx.rim??1)*(1+fl*5);w.fl.intensity=w.base[3]*(Lx.face??1)*cl(dist,.5,2.2)**1.4;w.fl.position.copy(cam.position).add(V(.35,.35,0).multiplyScalar(hgt));
  if(w.rain){const a=w.rain.geometry.attributes.position,u=w.rain.userData;for(let n=0;n<u.length;n++){const[x,y0,z,v]=u[n];const yy=((y0-t*v*2.2)%3.4+3.4)%3.4;a.setXYZ(n*2,x,yy,z);a.setXYZ(n*2+1,x+.012,yy+.085*v/2.4,z)}a.needsUpdate=true}
  if(w.d.door){const o=sh.doorOpen?1.15*lerp(sh.doorOpen[0],sh.doorOpen[1],e):(w.d.open||0),hit=(sh.rattle||0)*Math.pow(Math.abs(Math.sin(lt*10.5)),6)*.05;w.d.door.userData.leaves.forEach((p,i)=>p.rotation.y=(i?1:-1)*(o+hit*(i?1:.6)))}
  if(w.d.water)w.d.water.position.y=.42+Math.sin(t*1.2)*.008;
  R.render(w.s,cam);
  // finish
  g.globalCompositeOperation='source-over';g.globalAlpha=1;g.filter=sh.grade||TL.grade||'saturate(.84) contrast(1.06) brightness(.93)';g.drawImage(R.domElement,0,0,W,H);g.filter='none';g.drawImage(vig,0,0);if(fl>.02){g.globalCompositeOperation='screen';g.globalAlpha=fl*.30;g.fillStyle='#b9cdf5';g.fillRect(0,0,W,H)}
  g.globalCompositeOperation='overlay';g.globalAlpha=.08;const ox=(f*97)%256,oy=(f*53)%256;g.fillStyle=grain;g.save();g.translate(-ox,-oy);g.fillRect(0,0,W+256,H+256);g.restore();g.globalCompositeOperation='source-over';g.globalAlpha=1;
  if(TL.subtitles!==false)for(const s of TL.subs)if(t>=s.t0&&t<s.t1){const a=Math.min(1,(t-s.t0)/.10,(s.t1-t)/.12);text(s.text,a)}
  for(const l of TL.labels||[])if(t>=l.t0&&t<l.t1)label(l.text,Math.min(1,(t-l.t0)/.25,(l.t1-t)/.25));
  return out}
const vig=document.createElement('canvas');vig.width=W;vig.height=H;{const v=vig.getContext('2d');const M=Math.max(W,H),r=v.createRadialGradient(W/2,H*.48,M*.236,W/2,H/2,M*.62);r.addColorStop(0,'rgba(2,2,6,0)');r.addColorStop(.6,'rgba(2,2,6,.30)');r.addColorStop(1,'rgba(2,2,6,.82)');v.fillStyle=r;v.fillRect(0,0,W,H)}
const nt=document.createElement('canvas');nt.width=nt.height=256;{const n=nt.getContext('2d'),d=n.createImageData(256,256),r=rng(11);for(let i=0;i<d.data.length;i+=4){const v=r()*255|0;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}n.putImageData(d,0,0)}const grain=g.createPattern(nt,'repeat');
function text(s,a){const z=Math.round(H*.041);g.font=`400 ${z}px Anton`;g.textAlign='center';g.textBaseline='alphabetic';let lines=[s];if(g.measureText(s).width>W*.86){const w=s.split(' '),m=Math.ceil(w.length/2);lines=[w.slice(0,m).join(' '),w.slice(m).join(' ')]}g.globalAlpha=a;g.letterSpacing=(z*.012)+'px';lines.forEach((l,i)=>{const y=H*(W<H?.80:.918)-(lines.length-1-i)*z*1.25;g.shadowColor='rgba(0,0,0,.85)';g.shadowBlur=z*.22;g.shadowOffsetY=z*.05;g.lineWidth=z*.09;g.strokeStyle='rgba(0,0,0,.75)';g.lineJoin='round';g.strokeText(l,W/2,y);g.shadowBlur=0;g.shadowOffsetY=0;g.fillStyle='#f6f4ee';g.fillText(l,W/2,y)});g.globalAlpha=1;g.letterSpacing='0px'}
function label(s,a){const z=Math.round(Math.min(W,H)*.026*(W<H?1.5:1)),x=W*.068,y=H*.082;g.font=`400 ${z}px Anton`;g.textAlign='left';g.textBaseline='middle';g.letterSpacing=(z*.12)+'px';const w=g.measureText(s).width;g.globalAlpha=a*.55;g.fillStyle='#08080a';g.fillRect(x,y-z*.95,w+z*2.2,z*1.9);g.globalAlpha=a;g.fillStyle='#d9a24a';g.fillRect(x,y-z*.95,Math.max(2,z*.16),z*1.9);g.fillStyle='#efece4';g.fillText(s,x+z*.9,y+z*.06);g.globalAlpha=1;g.letterSpacing='0px'}
window.frame=(f,qual=.93)=>frame(f).toDataURL('image/jpeg',qual);window.total=Math.round(TL.shots.at(-1).t1*TL.fps);window.ready=true;
if(q.get('play')){const a=TL.audioUrl?new Audio(TL.audioUrl):null,t0=performance.now();a?.play();const lp=()=>{frame(Math.floor((performance.now()-t0)/1000*TL.fps)%window.total);requestAnimationFrame(lp)};lp()}
