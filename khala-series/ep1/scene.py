# scene.py OUT.mp4 FIRST LAST -> the finished film from shot FIRST to shot LAST, with sound
import sys, os; sys.argv, a = ['run.py', 'ep1/film.json', 'ep1/out', '--prep'], sys.argv[1:]
import subprocess; from multiprocessing import Pool
sys.path.insert(0, os.getcwd()); import run
if __name__ == '__main__':
    out, i, j = a[0], int(a[1]), int(a[2]); p, q = run.SH[i][0], run.SH[j][1]; miss = [f for f in range(p, q) if not os.path.exists(f'{run.O}/frames/f{f:05d}.exr') and not any(run.dark(k) and x <= f < y for k, (x, y) in enumerate(run.SH))]
    if miss: sys.exit(f'{len(miss)} frames missing, first {miss[0]}')
    c = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-', '-ss', str(p / 24), '-t', str((q - p) / 24), '-i', f'{run.O}/work/mix.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    w = subprocess.Popen(c, stdin=subprocess.PIPE)
    with Pool(3) as P:
        for x in P.imap(run.one, range(p, q), chunksize=2): w.stdin.write(x)
    w.stdin.close(); assert w.wait() == 0; print('wrote', out, q - p, 'frames')
