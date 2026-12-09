"""Splice audio/take1..7.mp3 into vo.mp3 with a 0.9 s gap between takes, and merge their word timings into words.json."""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
GAP, N = 0.9, 7
A = lambda f: os.path.join(HERE, "audio", f)
def decoded(f):  # true decoded length (ffprobe's container duration includes encoder padding)
    return len(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "44100", "-f", "s16le", "-"])) / 2 / 44100
durs = [decoded(A(f"take{i}.mp3")) for i in range(1, N + 1)]
inp, flt = [], ""
for i in range(N):
    inp += ["-i", A(f"take{i+1}.mp3")]
for i in range(N):
    pad = f",apad=pad_dur={GAP}" if i < N - 1 else ""
    flt += f"[{i}:a]aresample=44100,aformat=channel_layouts=mono{pad}[a{i}];"
flt += "".join(f"[a{i}]" for i in range(N)) + f"concat=n={N}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", flt, "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(HERE, "vo.mp3")], check=True)
words, off = [], 0.0
for i in range(N):
    for w in json.load(open(A(f"take{i+1}_words.json")))["words"]:
        words.append({"w": w["w"], "s": round(w["s"] + off, 3), "e": round(w["e"] + off, 3)})
    off += durs[i] + GAP
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, "vo.mp3")]))
json.dump({"duration": round(dur, 3), "words": words}, open(os.path.join(HERE, "words.json"), "w"))
print(f"{len(words)} words, vo.mp3 {dur:.2f}s (takes sum {sum(durs):.2f}s + gaps)")
