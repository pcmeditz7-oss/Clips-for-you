// Dance: keyframed poses that land exactly on a beat, plus looping grooves that ride on top.
// cast entry: keys:[[time,{pose},seconds to get there]], grooves:[[from,to,'name',amount]], beat:[first beat, seconds per beat]
import {POSES,EMOTIONS} from './puppet.js';
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k,TAU=6.283185,ss=(x,a,b)=>{const k=cl((x-a)/(b-a),0,1);return k*k*(3-2*k)};
export const REST={lh:[.262,.80,.06],rh:[-.262,.80,.06],lp:[-1,0,.2],rp:[1,0,.2],lf:[0,-1,.12],rf:[0,-1,.12],lpole:[.8,-.7,-.6],rpole:[-.8,-.7,-.6],fl:[0,0,0],fr:[0,0,0],curlL:.18,curlR:.18,emo:EMOTIONS.neutral,gaze:[0,0],zip:1,pop:0,stance:.075};
const flat=c=>Array.isArray(c)?c:[c,c,c,c];
// mirror a pose left <-> right
export const flip=p=>{const m=v=>[-v[0],v[1],v[2]],o={};for(const[k,v]of Object.entries(p)){const n=/^l(h|p|f|pole)$/.test(k)?'r'+k.slice(1):/^r(h|p|f|pole)$/.test(k)?'l'+k.slice(1):{fl:'fr',fr:'fl',curlL:'curlR',curlR:'curlL'}[k]||k;o[n]=/^[lr](h|p|f|pole)$/.test(k)||k==='fl'||k==='fr'?m(v):/^(hipX|hipTw|chTw|chTilt|hy|hr|px|face)$/.test(k)?-v:k==='gaze'?[-v[0],v[1]]:v}return o};
const H={ // hands: one side each, named; use as {...}
  hipL:{lh:[.235,.955,.045],lf:[-.55,-.45,.70],lp:[-.7,.1,-.6],lpole:[1,.05,-.35],curlL:.15},
  collarL:{lh:[.205,1.235,.165],lf:[-.30,.92,.02],lp:[-.55,.1,-.8],lpole:[1,-.30,-.05],curlL:.78},
  upL:{lh:[.34,1.66,.14],lf:[.15,1,.05],lp:[0,0,1],lpole:[1,.1,-.2],curlL:.12},
  outL:{lh:[.50,1.08,.20],lf:[.85,-.10,.40],lp:[.1,.5,.85],lpole:[.7,-.7,-.4],curlL:.06},
  foldL:{lh:[-.005,1.100,.232],lf:[-1,.14,-.10],lp:[0,.1,-1],lpole:[1,-.35,.10],curlL:.25},
  snapL:{lh:[.31,1.20,.27],lf:[-.05,1,.25],lp:[-.6,0,.8],lpole:[1,-.6,-.2],curlL:[.1,.75,.9,.9]},
  chestL:{lh:[.075,1.16,.215],lf:[-.85,.45,.1],lp:[0,.1,-1],lpole:[1,-.35,.05],curlL:.2},
  pointL:{lh:[.13,1.22,.50],lf:[-.10,.06,1],lp:[0,-1,0],lpole:[.9,-.5,.1],curlL:[.02,.95,.95,.95]},
  lowL:{lh:[.30,.90,.22],lf:[.25,-.75,.6],lp:[-.2,-.5,-.8],lpole:[1,-.2,-.3],curlL:.2},
};
for(const k of Object.keys(H))H[k.replace(/L$/,'R')]=flip(H[k]);
const both=n=>({...H[n+'L'],...H[n+'R']});
export const DANCE={...H,rest:{},hips:both('hip'),collar:both('collar'),up:both('up'),out:both('out'),fold:{...H.foldL,...H.foldR,rh:[.005,1.055,.250]},snaps:both('snap'),chest:both('chest'),low:both('low'),
  skirt:{lh:[.42,.88,.15],rh:[-.42,.88,.15],lf:[.35,-.85,.25],rf:[-.35,-.85,.25],lp:[-.9,-.2,.1],rp:[.9,-.2,.1],lpole:[1,-.2,-.5],rpole:[-1,-.2,-.5],curl:.72,hold:1}, // both hands pinch the skirt and pull it wide
  thumb:{rh:[-.20,1.27,.43],rf:[.25,.10,1],rp:[1,.1,-.2],rpole:[-.9,-.6,.1],curlR:[.95,.95,.95,.95]},
  heart:{lh:[.105,1.215,.30],rh:[-.105,1.215,.30],lf:[-.62,.70,-.05],rf:[.62,.70,-.05],lp:[-.5,-.4,-.7],rp:[.5,-.4,-.7],lpole:[1,-.5,-.1],rpole:[-1,-.5,-.1],curl:.38},
  crown:{lh:[.095,1.80,.04],rh:[-.095,1.80,.04],lf:[-.45,.9,0],rf:[.45,.9,0],lp:[-.6,-.6,.2],rp:[.6,-.6,.2],lpole:[1,.1,-.2],rpole:[-1,.1,-.2],curl:.2}, // hands meet over the head
  veil:{rh:[-.155,1.485,.255],rf:[.93,.30,.05],rp:[0,.1,1],rpole:[-1,-.5,.2],curlR:.06}, // back of the hand across the lower face
  swoon:{rh:[-.090,1.700,.190],rf:[.90,.30,.05],rp:[0,-.2,1],rpole:[-1,.2,.2],curlR:.22,chLean:-12,hp:-14,hr:12},
  claws:{lh:[.30,1.40,.36],rh:[-.30,1.40,.36],lf:[-.1,.75,.65],rf:[.1,.75,.65],lp:[0,-.6,.8],rp:[0,-.6,.8],lpole:[1,-.4,-.2],rpole:[-1,-.4,-.2],curl:.48},
  crouch:{hipY:-.30,chLean:34,hipZ:-.06,lh:[.10,.74,.36],rh:[-.10,.74,.36],lf:[-.5,-.6,.5],rf:[.5,-.6,.5],lpole:[1,-.1,-.2],rpole:[-1,-.1,-.2],curl:.4,hp:-16},
  swag:{...H.hipR,...H.collarL,hipX:.055,hipTw:-9,chTilt:-6,chTw:9,hr:-7,pop:1,fl:[.05,0,.05]}, // the hero pose: one hand on the hip, one on the popped collar
  hunch:{chLean:44,hipZ:-.04,hipY:-.04,lh:[.23,.80,.30],rh:[-.23,.80,.30],lf:[0,-1,.1],rf:[0,-1,.1],curlL:.45,curlR:.45,hp:-6}};
const emo=e=>Array.isArray(e)?e:EMOTIONS[e]||EMOTIONS.neutral;
const norm=(p,base)=>{let o={...(base||REST)};const one=x=>{if(typeof x==='string'){const d=DANCE[x]||POSES[x];if(!d)throw Error('unknown dance pose '+x+' — use one of '+[...Object.keys(DANCE),...Object.keys(POSES)]);o=x==='rest'?{...REST,px:o.px,pz:o.pz,face:o.face,zip:o.zip,pop:o.pop,emo:o.emo}:{...o,...d}}else Object.assign(o,x)};(Array.isArray(p)?p:[p]).forEach(one);if(typeof o.emo==='string')o.emo=emo(o.emo);if(o.curl!==undefined){o.curlL=o.curlR=o.curl;delete o.curl}return o};
const mixv=(a,b,k)=>{if(a===undefined)a=Array.isArray(b)?b.map(()=>0):0;if(b===undefined)b=Array.isArray(a)?a.map(()=>0):0;if(Array.isArray(a)||Array.isArray(b)){a=flat(a);b=flat(b);return b.map((x,i)=>lerp(a[i]??x,x,k))}return typeof b==='number'?lerp(a,b,k):k<.5?a:b};
const mixp=(a,b,k)=>{const o={},arc=Math.sin(Math.PI*cl(k,0,1));for(const n of new Set([...Object.keys(a),...Object.keys(b)]))o[n]=mixv(a[n],b[n],k);for(const h of['lh','rh']){const d=Math.hypot(...b[h].map((x,i)=>x-a[h][i]));o[h][2]+=arc*Math.min(.10,d*.22)}return o};
// grooves return what they add. b = beat number (whole = on the beat), a = amount
const sq=x=>Math.sign(x)*Math.pow(Math.abs(x),.55),dip=b=>.5+.5*Math.cos(TAU*b);
export const GROOVES={
  bounce:(b,a)=>({hipY:-.034*a*dip(b),hp:5*a*dip(b),chLean:2*a*dip(b)}),
  nod:(b,a)=>({hp:9*a*dip(b)-3*a}),
  sway:(b,a)=>{const f=Math.cos(Math.PI*b);return{hipX:.045*a*f,chTilt:-4*a*f,hr:5*a*f,hipTw:5*a*f}},
  thumka:(b,a)=>{const f=sq(Math.cos(Math.PI*b));return{hipX:.072*a*f,hipY:-.018*a*dip(b),hipTw:11*a*f,chTilt:-7*a*f,chTw:-5*a*f,hr:6*a*f}},
  shoulders:(b,a)=>{const f=sq(Math.cos(TAU*b));return{chTw:8*a*f,chTilt:4*a*Math.sin(TAU*b),hipTw:-4*a*f}},
  shimmy:(b,a)=>({chTw:7*a*Math.sin(TAU*2*b),hipX:.012*a*Math.sin(TAU*b)}),
  pump:(b,a)=>({lh:[0,.085*a*dip(b),0],rh:[0,.085*a*dip(b+.5),0]}),
  pumpBoth:(b,a)=>({lh:[0,.075*a*dip(b),.02*a*dip(b)],rh:[0,.075*a*dip(b),.02*a*dip(b)]}),
  wave:(b,a)=>{const s=Math.cos(Math.PI*b);return{lh:[.085*a*s,0,0],rh:[.085*a*s,0,0]}},
  strut:(b,a)=>{const f=Math.cos(Math.PI*b),u=((b%2)+2)%2,ft=(q,s)=>{const w=((q%2)+2)%2;return w<1?[-.045*s,.075*a*Math.sin(Math.PI*w),lerp(-.15,.15,ss(w,0,1))*a]:[-.045*s,0,lerp(.15,-.15,w-1)*a]};return{hipX:.048*a*f,hipY:-.020*a*dip(b),hipTw:9*a*Math.sin(Math.PI*b),chTw:-9*a*Math.sin(Math.PI*b),chTilt:-5*a*f,hr:4*a*f,fl:ft(u,1),fr:ft(u+1,-1)}},
  steps:(b,a)=>{const f=Math.cos(Math.PI*b);return{hipX:.05*a*f,hipY:-.022*a*dip(b),fl:[0,.055*a*Math.max(0,-Math.sin(Math.PI*b+1.57)),.02],fr:[0,.055*a*Math.max(0,Math.sin(Math.PI*b+1.57)),.02]}},
  swish:(b,a)=>{const s=Math.cos(Math.PI*b);return{lh:[.05*a*s,.07*a*Math.max(0,s),.06*a*s],rh:[.05*a*s,.07*a*Math.max(0,-s),-.06*a*s],hipTw:7*a*s}},
  side:(b,a)=>{const f=Math.sin(Math.PI*b/2+.785);return{px:.15*a*f,chTilt:-2*a*f}}, // travels: one side for a bar, back the next
  turn:(b,a)=>({face:20*a*Math.sin(Math.PI*b/2+.785)}),
  roll:(b,a)=>({hipX:.055*a*Math.cos(Math.PI*b),hipZ:.03*a*Math.sin(Math.PI*b),chTilt:-6*a*Math.cos(Math.PI*b),chLean:4*a*Math.sin(Math.PI*b),hipY:-.03*a}),
  kick:(b,a)=>{const s=Math.sin(Math.PI*b);return{hipY:-.02*a*dip(b),chTilt:5*a*s,fl:[.03,.15*a*Math.max(0,s),.10*a*Math.max(0,s)],fr:[-.03,.15*a*Math.max(0,-s),.10*a*Math.max(0,-s)]}},
  tremble:(b,a,t)=>({hy:1.6*a*Math.sin(t*47),px:.004*a*Math.sin(t*61),lh:[0,.006*a*Math.sin(t*53),0],rh:[0,.006*a*Math.sin(t*57+1),0]}),
};
const add=(o,x,w)=>{for(const[k,v]of Object.entries(x))o[k]=Array.isArray(v)?v.map((y,i)=>(o[k]?.[i]||0)+y*w):(o[k]||0)+v*w};
export function choreo(c,t){
  if(!c._k){let q=norm(c.keys[0][1]);c._k=[[c.keys[0][0],q,0]];for(const[a,p,d=.24]of c.keys.slice(1)){q=norm(p,q);c._k.push([a,q,d])}}
  const K=c._k;let v=K[0][1];for(let i=1;i<K.length;i++){const[a,p,d]=K[i];if(t<=a-d)break;const u=cl((t-a+d)/d,0,1),tau=Math.max(0,t-a),e=u*u*(3-2*u)+(d<.5&&!p.soft?.075*Math.exp(-9*tau)*Math.sin(19*tau):0);v=mixp(v,p,e)}
  v={...v};if(c.hop)for(let i=0;i<c.hop.length;i++){const[a,q,d]=c.hop[i],h0=i?c.hop[i-1][1].py:0;if(t<=a-d)break;const u=cl((t-a+d)/d,0,1);v.py=lerp(h0,q.py,q.py>h0?1-(1-u)*(1-u):u*u)}if(c.move){const[a,z0,b,z1]=c.move;v.pz=lerp(z0,z1,cl((t-a)/(b-a),0,1))}const[b0,T]=c.beat||[0,.5],b=(t-b0)/T;for(const[t0,t1,n,a=1,off=0,m=1]of c.grooves||[]){const w=ss(t,t0-.08,t0+.10)*(1-ss(t,t1-.10,t1+.08));if(w<=0)continue;if(!GROOVES[n])throw Error('unknown groove '+n+' — use one of '+Object.keys(GROOVES));add(v,GROOVES[n](b*m+off,a,t),w)}
  return v}
