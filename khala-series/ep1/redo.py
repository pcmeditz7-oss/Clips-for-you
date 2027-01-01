# redo.py FILE.json  ({"shot": [frames]}) -> Blender renders these single frames, they replace the ones that were made between others
import sys, os, json, subprocess, shutil, time; sys.path.insert(0, '.'); from concurrent.futures import ThreadPoolExecutor; import post; from smart import save
R = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}; O = 'ep1/out'; os.environ.setdefault('PUPPET_NM', os.getcwd() + '/node_modules')
def shot(i):
    F = sorted(set(R[i]) & set(json.load(open(f'{O}/frames/made{i:03d}.json')))); d = f'{O}/redo/{i:03d}'; o = d + '/o'; t = time.time(); os.makedirs(o, exist_ok=True)
    if not F: return
    subprocess.run(['node', 'export.cjs', f'{O}/work/timeline.json', d, str(i), str(i)], check=True, stdout=subprocess.DEVNULL)
    x = subprocess.run(['nice', '-n', '5', sys.executable, 'bl.py', d, o, '--shot', str(i), '--frames', ','.join(map(str, F)), '--res', '1', '--size', '1280x720', '--spp', '2', '--threads', '2', '--quick'], capture_output=True, text=True)
    n = [f for f in F if os.path.exists(f'{o}/f{f:05d}.exr')]
    for f in n: save(f'{O}/frames/f{f:05d}.exr', post.read(f'{o}/f{f:05d}.exr')[0], None)
    p = f'{O}/frames/made{i:03d}.json'; M = [f for f in json.load(open(p)) if f not in n]; json.dump(M, open(p, 'w')); print('shot', i, len(n), 'of', len(F), 'frames', f'{time.time() - t:.0f}s', '' if len(n) == len(F) else (x.stdout + x.stderr)[-300:], flush=True)
    if len(n) == len(F): shutil.rmtree(d)
if __name__ == '__main__':
    with ThreadPoolExecutor(int(os.environ.get('J', 3))) as q: list(q.map(shot, sorted(R)))
