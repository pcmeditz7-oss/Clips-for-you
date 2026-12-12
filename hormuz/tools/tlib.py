"""Helpers for authoring the shot timeline against narration word timings."""
import json, os, re, unicodedata

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = json.load(open(os.path.join(H, "build", "timeline_audio.json")))
BLOCKS = {b["id"]: b for b in AUD["blocks"]}
WORDS = AUD["words"]


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("़", "")  # nukta
    s = re.sub(r"[\"'“”‘’,।?.!:;…]", "", s)
    return s.lower()


def W(seg, word, n=1, end=False):
    """Absolute start time of the n-th word in segment `seg` that starts with `word`."""
    key = norm(word)
    hits = [w for w in WORDS if w["seg"] == seg and norm(w["w"]).startswith(key)]
    if len(hits) < n:
        raise KeyError(f"{seg}: '{word}' #{n} not found (have {len(hits)})")
    return hits[n - 1]["e" if end else "s"]


def B(bid):
    return BLOCKS[bid]


class Timeline:
    def __init__(self):
        self.shots = []

    def add(self, t0, type_, **kw):
        kw.update(t0=round(t0, 3), type=type_)
        self.shots.append(kw)
        return kw

    def finish(self, total):
        self.shots.sort(key=lambda s: s["t0"])
        for a, b in zip(self.shots, self.shots[1:]):
            a["t1"] = b["t0"]
        self.shots[-1]["t1"] = total
        for s in self.shots:
            assert s["t1"] - s["t0"] > 0.3, f"shot too short at {s['t0']}: {s.get('id')}"
        return {"total": total, "shots": self.shots}

    def write(self, total, path=None):
        data = self.finish(total)
        path = path or os.path.join(H, "build", "timeline.js")
        with open(path, "w") as f:
            f.write("window.TIMELINE = " + json.dumps(data, ensure_ascii=False) + ";")
        print(f"{len(self.shots)} shots, total {total:.2f}s, avg {total/len(self.shots):.2f}s/shot")
        return data
