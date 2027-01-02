# join.py out.mp4 module[,module…] : puts finished shots and the sound together (frame exact)
import sys,os,subprocess,json
sys.path.insert(0,'/tmp/film3d/pylib')
import importlib,film
out=sys.argv[1];mods=sys.argv[2].split(',');F=film.FPS;L=[];t0=t1=None
for m in mods:
    film.SHOTS.clear();importlib.import_module(m);S=film.SHOTS
    if t0 is None:t0=round(S[0]['t']*F)
    e=t1
    if e is not None and e!=round(S[0]['t']*F):print('GAP before',m,e,round(S[0]['t']*F))
    t1=round(S[-1]['end']*F);n=0
    for i in range(len(S)):
        p=f'{film.F3}{m}/out/{i:03d}.mp4'
        if not os.path.exists(p):print('MISSING',m,i);sys.exit(1)
        a=round(S[i]['t']*F);b=round((S[i+1]['t'] if i+1<len(S) else S[i]['end'])*F);n=json.load(open(f'{film.F3}{m}/{i:03d}/meta.json'))['n']
        if n!=b-a:print('LENGTH',m,i,n,b-a)
        L.append(p)
open('/tmp/film3d/b3/o/list.txt','w').write(''.join(f"file '{p}'\n" for p in L))
crf=sys.argv[3] if len(sys.argv)>3 else 'copy'
v=['-c:v','copy'] if crf=='copy' else ['-c:v','libx264','-crf',crf,'-preset','medium','-pix_fmt','yuv420p']
subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/film3d/b3/o/list.txt','-ss',f'{t0/F:.6f}','-t',f'{(t1-t0)/F:.6f}','-i','/home/user/Clips-for-you/32_december/audio/32_december_full_audio.mp3','-map','0:v','-map','1:a',*v,'-c:a','aac','-b:a','192k','-movflags','+faststart',out]);print(len(L),'shots',(t1-t0)/F,'s ->',out)
