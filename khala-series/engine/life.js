// Nobody stands still: what the people of the reference video do all the time, in every shot. Measured there and copied in amount and speed:
// heads turn, nod and tilt without a stop, the nods follow the voice, the chest sways, the eyes jump from point to point, people blink every two seconds.
// Film option "life": 1 (0 = off). Per shot or per person "life": .4 makes it less (hands that touch somebody, sleepers).
import {EMOTIONS} from './puppet.js';
const h=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)},TAU=6.28318,cl=(x,a,b)=>Math.min(b,Math.max(a,x)),sm=x=>{x=cl(x,0,1);return x*x*(3-2*x)};
const wave=(t,s,f)=>Math.sin(TAU*(t*f*(.86+.28*h(s))+h(s+1)))*.62+Math.sin(TAU*(t*f*1.79*(.9+.2*h(s+2))+h(s+3)))*.38;   // soft, never repeats, about -1..1
const str=s=>{let x=7;for(const c of String(s))x=(x*31+c.charCodeAt(0))%9973;return x};
let cum=null;const loud=(TL,a,b)=>{if(!cum){cum=[0];for(const v of TL.env)cum.push(cum.at(-1)+v)}a=cl(a,0,cum.length-1);b=cl(b,0,cum.length-1);return b>a?(cum[b]-cum[a])/(b-a):0};
// eyes: they rest on a point for .5 - 1.3 s, then jump
function look(s,lt){let T0=-h(s)*.9,n=0,p=[0,0],q=[0,0];for(;;){const d=.50+.85*h(s+n*3.1);if(T0+d>lt||n>60)break;T0+=d;n++}const at=k=>k%3===0?[(h(s+k*5.7)-.5)*.10,(h(s+k*7.9)-.5)*.06]:[(h(s+k*5.7)-.5)*1.02,(h(s+k*7.9)-.5)*.40];p=at(Math.max(0,n-1));q=at(n);const u=sm((lt-T0)/.075);return[p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u]}
// blinks: when is the next one (seconds from the start of the shot), three frames down and up
function blink(s,t){const P=1.5+.5*h(s),n=Math.floor(t/P),j=k=>(k+.25+.5*h(s+k*1.7))*P;return Math.min(Math.abs(t-j(n)),Math.abs(t-j(n-1)),Math.abs(t-j(n+1)))}
export const emo=e=>Array.isArray(e)?e:(EMOTIONS[e]||EMOTIONS.neutral);
export function life(TL,sh,i,c,n,{t,lt,s2,ln,f}){
  const fps=TL.fps,E0=emo(c.emotion),shut=E0[2]<.3&&!(c.emotion2&&emo(c.emotion2)[2]>.3),S=str(c.who)+n*17,J=i*7.3+S*.37,frame=sh.cam?.frame,K=TL.life*(c.life??sh.life??1)*(frame==='INSERT'?.5:1)*(shut?.45:1),H=K*(c.noblink?.80:1),B=K*(frame==='ECU'?.55:frame==='CU'?.8:1);
  const me=ln&&!ln.vo&&!c.mute&&ln.who===c.who,a=me?Math.round(ln.t0*fps):0,b=me?Math.round(ln.t1*fps):0,z=x=>Math.round(x*fps),e1=me?loud(TL,Math.max(a,f-z(.07)),Math.min(b,f+z(.10))):0,e2=me?loud(TL,Math.max(a,f-z(.45)),Math.min(b,f+z(.45))):0,hit=e1-e2;
  const side=h(J)<.5?-1:1,turn=c.yaw2!==undefined||c.face2!==undefined?0:1,talk=me?1:.72;
  return{yaw:H*(side*3.1*s2*turn+(7.4*wave(t,S+1,.36)+1.8*wave(t,S+2,1.0))*talk),pitch:H*(3.9*wave(t,S+3,.36)*talk+1.2*wave(t,S+4,1.05)*talk-6.5*hit+(c.pitch2===undefined?1.8*(h(J+2)<.5?-1:1)*s2:0)),roll:H*(2.7*wave(t,S+5,.42)+1.1*wave(t,S+6,1.05)+side*.9*s2),
    gaze:c.gaze&&c.noblink?[0,0]:look(J+3,lt).map(v=>v*(c.noblink?.35:1)*Math.min(1,K*1.2)),brow:K*(1.25*Math.max(0,hit)+.58*wave(t,S+7,.50)+(me?.12:0)),smile:K*.05*wave(t,S+8,.5),
    chTw:B*(2.3*wave(t,S+9,.24)+1.0*side*s2),chTilt:B*3.0*wave(t,S+10,.30),chLean:B*(1.3*wave(t,S+11,.26)+(me?-2.0*hit:0)),x:B*.026*wave(t,S+12,.33),z:B*.014*wave(t,S+13,.24),lid:c.noblink?0:Math.max(0,1-blink(S,t)*fps/3.2)}}
// the camera breathes: always a little on its way
export const drift=(t,s)=>[.0210*wave(t,s+.3,.31),.0175*wave(t,s+2.3,.35),.45*wave(t,s+4.3,.27)];
export const blendEmo=(a,b,m)=>{const A=emo(a),B=emo(b),u=sm((m-.22)/.56);return A.map((x,j)=>x+(B[j]-x)*u)};
