// Scanned props and photographed surfaces (Poly Haven, CC0). Only what the film's sets need is loaded.
import * as T from 'three';
import {GLTFLoader} from '/nm/three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from '/nm/three/examples/jsm/libs/meshopt_decoder.module.js';
const TX={},GL={},U=p=>new URL('./scan/'+p,import.meta.url).href,tl=new T.TextureLoader();
export async function preload(need){const t=new Set,m=new Set;for(const n of need){n?.t?.forEach(x=>t.add(x));n?.m?.forEach(x=>m.add(x))}
  await Promise.all([...[...t].filter(n=>!TX[n]).map(async n=>{const[d,k]=await Promise.all(['d','n'].map(s=>tl.loadAsync(U(`t/${n}_${s}.webp`))));d.colorSpace=T.SRGBColorSpace;for(const x of[d,k]){x.wrapS=x.wrapT=T.RepeatWrapping;x.anisotropy=8}TX[n]={d,n:k}}),
    ...[...m].filter(n=>!GL[n]).map(async n=>{GL[n]=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(U(`m/${n}.glb`))).scene})])}
const MC={};// a photographed surface; tile sizes are handled by the geometry (uv in metres / tile)
export function ph(name,o={}){const k=name+JSON.stringify(o);if(MC[k])return MC[k];const t=TX[name];if(!t)throw Error('surface not loaded: '+name);const{rough=.9,norm=1,color='#ffffff',metal=0,side,env}=o;return MC[k]=new T.MeshStandardMaterial({map:t.d,normalMap:t.n,normalScale:new T.Vector2(norm,norm),roughness:rough,metalness:metal,color,side:side?T.DoubleSide:T.FrontSide,...(o.emis?{emissive:o.emis,emissiveMap:t.d,emissiveIntensity:o.ek||.3}:{})})}
export const photo=n=>TX[n];
// scan(name,{s:size,p:[x,y,z],r:[deg],tint}) places a scanned object standing on y
export function scan(name,{s=1,p=[0,0,0],r=[0,0,0],tint='#ffffff',keep,rough=0,part}={}){const src=GL[name];if(!src)throw Error('prop not loaded: '+name);let o=src.clone(true);if(part){const q=o.getObjectByName(part);if(!q)throw Error(name+' has no part '+part);q.position.set(0,0,0);o=q}const g=new T.Group(),mc=new Map(),c=new T.Color(tint);o.traverse(q=>{if(!q.isMesh)return;if(keep&&!keep(q))q.visible=false;q.castShadow=q.receiveShadow=true;let m=mc.get(q.material);if(!m){m=q.material.clone();m.color.multiply(c);if(rough)m.roughness=rough;if(m.transparent){m.transparent=false;m.alphaTest=.45}mc.set(q.material,m)}q.material=m});g.add(o);const D=Math.PI/180;g.scale.set(...(Array.isArray(s)?s:[s,s,s]));g.position.set(...p);g.rotation.set(r[0]*D,r[1]*D,r[2]*D);g.userData.o=o;return g}
