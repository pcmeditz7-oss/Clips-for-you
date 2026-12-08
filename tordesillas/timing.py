"""Word timings from the Animate Cloud transcript (words.json), split into beats = script lines (script.txt).
Each script line is one beat. Transcript words are matched to script words with difflib, so numbers spoken as
digits in the transcript ("370") still land in the right beat. Writes timing.json for scene.py."""
import os, re, json, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower().replace("á", "a").replace("ã", "a").replace("ç", "c").replace("é", "e")
                  .replace("ó", "o").replace("ú", "u").replace("í", "i").replace("ê", "e"))


lines, chapters = [], []
for l in open(os.path.join(HERE, "script.txt"), encoding="utf8"):
    l = l.strip()
    if not l: continue
    if l.startswith("##"): chapters.append((len(lines), l[3:])); continue
    lines.append(l)

W = json.load(open(os.path.join(HERE, "words.json")))
tw = W["words"]
ttok = [norm(w["w"]) for w in tw]
stok, sline = [], []
for i, l in enumerate(lines):
    for w in l.replace("-", " ").split():
        n = norm(w)
        if n: stok.append(n); sline.append(i)
# transcript also splits hyphens ("forty-two" -> "42") so compare on a hyphen-free version
sm = difflib.SequenceMatcher(None, stok, ttok, autojunk=False)
s2t = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): s2t[a + k] = b + k
# first transcript index of each line: from its first matched script token, minus the tokens before it in that line
first = [None] * len(lines)
for si, li in enumerate(sline):
    if si in s2t and first[li] is None:
        before = sum(1 for sj in range(si) if sline[sj] == li)
        first[li] = max(0, s2t[si] - before)
last = [None] * len(lines)
for si, li in enumerate(sline):
    if si in s2t: last[li] = s2t[si]
for i in range(len(lines)):
    if first[i] is None: raise SystemExit(f"line {i} unmatched: {lines[i]}")
    if i and last[i - 1] is not None: first[i] = max(first[i], last[i - 1] + 1)
for i in range(1, len(lines)):
    if first[i] <= first[i - 1]: raise SystemExit(f"line order broken at {i}: {lines[i]}")
span_of = []
for j in range(len(tw)):
    span_of.append(max(i for i in range(len(lines)) if first[i] <= j))
words = [{"w": norm(w["w"]), "raw": w["w"], "t": w["s"], "e": w["e"], "f": round(w["s"] * FPS), "span": span_of[j]} for j, w in enumerate(tw)]
spans = []
for i, l in enumerate(lines):
    ws = [w for w in words if w["span"] == i]
    spans.append((ws[0]["t"], ws[-1]["e"], l))
json.dump({"words": words, "beats": list(range(len(lines))), "spans": spans, "chapters": chapters, "duration": W["duration"]},
          open(os.path.join(HERE, "timing.json"), "w"), indent=0)
if __name__ == "__main__":
    for ci, (li, name) in enumerate(chapters):
        print(f"== {name}  (beat {li})")
        nxt = chapters[ci + 1][0] if ci + 1 < len(chapters) else len(lines)
        for i in range(li, nxt):
            ws = [w["raw"] for w in words if w["span"] == i]
            print(f"  {i:3d} {spans[i][0]:7.2f}  {' '.join(ws)}")
