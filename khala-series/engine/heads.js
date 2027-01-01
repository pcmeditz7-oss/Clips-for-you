// Where is everybody in the picture? heads and hands on the screen (0..1), frame by frame.
import * as T from 'three';
const X=window.__x;X.R.render=()=>{};X.R.shadowMap.autoUpdate=false;const V=new T.Vector3();
window.headsOf=async i=>{const s=X.TL.shots[i],a=Math.round(s.t0*X.TL.fps),b=Math.round(s.t1*X.TL.fps),F=[];
  for(let f=a;f<b;f++){X.__t=f/X.TL.fps;window.frame(f,.1);const w=X.world(s);w.s.updateMatrixWorld(true);X.cam.updateMatrixWorld(true);X.cam.matrixWorldInverse.copy(X.cam.matrixWorld).invert();X.cam.aspect=16/9;X.cam.updateProjectionMatrix();
    const P=v=>{V.fromArray(v).project(X.cam);return[+(V.x*.5+.5).toFixed(4),+(.5-V.y*.5).toFixed(4),+V.z.toFixed(5)]},o=[];
    for(const l of X.live){if(!l.p)continue;const h=l.p.anchor('head').toArray(),c=l.p.anchor('chest').toArray(),q=P(h),r=P([h[0],h[1]+.13,h[2]]);o.push([l.k,...q,+Math.abs(q[1]-r[1]).toFixed(4),...P(c).slice(0,2),...P(l.p.anchor('handR').toArray()).slice(0,2),...P(l.p.anchor('handL').toArray()).slice(0,2)])}
    F.push(o)}
  return JSON.stringify({i,a,b,F})};
window.headsReady=true;
