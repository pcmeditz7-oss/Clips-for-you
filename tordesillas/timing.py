"""Word timings from pause detection: each speech span gets its words, spread by syllable weight."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, re

FPS = 30
# speech spans (seconds) from ffmpeg silencedetect, paired with the words spoken in each
SPANS = [
    (0.04, 1.45, "In 1867,"),                                   # 0
    (1.64, 3.27, "America bought Alaska."),                     # 1
    (3.77, 5.01, "The seller was Russia,"),                     # 2
    (5.25, 6.35, "half a world away."),                         # 3
    (6.87, 9.55, "Russia was broke after losing the Crimean War."),   # 4
    (9.87, 12.37, "And it feared Britain would just take Alaska anyway."),  # 5
    (12.84, 15.26, "So in Washington, at four in the morning,"),  # 6
    (15.53, 16.19, "they signed."),                             # 7
    (16.68, 17.25, "The price:"),                               # 8
    (17.47, 19.53, "seven point two million dollars."),         # 9
    (19.86, 21.22, "About two cents an acre."),                 # 10
    (21.75, 24.27, "Newspapers mocked it as Seward's Folly."),  # 11
    (24.81, 25.48, "In Sitka,"),                                # 12
    (25.70, 27.29, "the Russian flag came down."),              # 13
    (27.89, 29.30, "Then came gold."),                          # 14
    (29.62, 30.99, "Juneau, 1880."),                            # 15
    (31.36, 33.02, "Nome, 1899."),                              # 16
    (33.44, 33.80, "Then"),                                     # 17
    (33.95, 34.38, "oil."),                                     # 18
    (34.71, 36.66, "Prudhoe Bay, 1968."),                       # 19
    (37.10, 39.60, "The folly became the deal of the century."),  # 20
    (40.01, 40.54, "And Russia?"),                              # 21
    (40.93, 42.40, "It sold for pocket change."),               # 22
]
# span index where each beat (one script line) starts
BEATS = [0, 2, 4, 5, 6, 8, 10, 11, 12, 14, 17, 20, 21]
SYL = {"1867": 7, "1880": 5, "1899": 7, "1968": 7, "america": 4, "alaska": 3, "russia": 2, "crimean": 3, "britain": 2,
       "washington": 3, "morning": 2, "million": 2, "dollars": 2, "newspapers": 3, "sewards": 2, "folly": 2, "sitka": 2,
       "juneau": 3, "nome": 1, "prudhoe": 2, "century": 3, "anyway": 3, "seller": 2, "became": 2, "pocket": 2, "change": 1,
       "acre": 2, "signed": 1, "price": 1, "mocked": 1, "russian": 2}


def syl(w):
    w = re.sub(r"[^a-z0-9\-]", "", w.lower())
    if w in SYL: return SYL[w]
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))


words = []
for i, (a, b, text) in enumerate(SPANS):
    ws = text.split(); wt = [syl(w) for w in ws]; tot = sum(wt); t = a
    for w, k in zip(ws, wt):
        words.append({"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w, "t": round(t, 3), "f": round(t * FPS), "span": i})
        t += (b - a) * k / tot

json.dump({"words": words, "beats": BEATS, "spans": SPANS, "duration": 42.45}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
if __name__ == "__main__":
    for w in words: print(f'{w["f"]:4d} {w["raw"]}')
