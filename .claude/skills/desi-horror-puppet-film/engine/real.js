// Photographed CC0 materials (Poly Haven): real cloth, plaster, wood, stone. Colours stay ours, the surface is real.
import * as T from 'three';
const NAMES=['linen','crepe','plaster','planks','floor','grain','paint','cobble','rock','clay','rug','leather'],IMG={},NT={};
const load=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(Error('missing texture '+u));i.src=u});
await Promise.all(NAMES.map(async n=>{const b=new URL('./real/'+n,import.meta.url).href,[d,m]=await Promise.all([load(b+'_d.webp'),load(b+'_n.webp')]);const c=document.createElement('canvas');c.width=c.height=d.width;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(d,0,0);const p=g.getImageData(0,0,c.width,c.width).data,s=[0,0,0],k=p.length/4;for(let i=0;i<p.length;i+=4)for(let j=0;j<3;j++)s[j]+=p[i+j];
  const t=new T.Texture(m);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.needsUpdate=true;NT[n]=t;IMG[n]={p,w:c.width,m:s.map(x=>x/k)}}));
// multiply a painted canvas by the real surface: reps = tiles across the canvas, k = strength, hue = how much of the real colour variation to keep
export function weather(g,w,h,name,reps=[1,1],k=1,hue=.6,rot=false){const{p,w:W,m}=IMG[name],d=g.getImageData(0,0,w,h),o=d.data,ml=(m[0]+m[1]+m[2])/3;for(let y=0;y<h;y++)for(let x=0;x<w;x++){let u=(x/w*reps[0]%1)*W|0,v=(y/h*reps[1]%1)*W|0;if(rot)[u,v]=[v,u];const i=(v*W+u)*4,q=(y*w+x)*4,l=(p[i]+p[i+1]+p[i+2])/3/ml;for(let c=0;c<3;c++){const r=l+(p[i+c]/m[c]-l)*hue;o[q+c]=o[q+c]*(1+(r-1)*k)}}g.putImageData(d,0,0)}
export function normalMap(name,rx=1,ry=1,rot=0){const t=NT[name].clone();t.repeat.set(rx,ry);t.rotation=rot;t.needsUpdate=true;return t}
// a material whose map was made with a real surface gets the matching relief automatically
export function relief(m,s=1){const u=m.map?.userData;if(u?.n&&!m.normalMap){const r=m.map.repeat;m.normalMap=normalMap(u.n,r.x*u.r[0],r.y*u.r[1]);m.normalScale=new T.Vector2(s*(u.s||1),s*(u.s||1))}return m}
