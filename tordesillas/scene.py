"""How the US was made - Vox-style collage explainer. Storyboard + per-frame renderer."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, math, sys, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import *
import figures as fg

VO_START = 4
T = json.load(open(os.path.join(HERE, "timing.json")))
WORDS, SPANS_B = T["words"], T["beats"]
DUR = int(math.ceil((T["duration"] + 1.3) * FPS)) + VO_START


def beat_words(b):
    lo = SPANS_B[b]; hi = SPANS_B[b + 1] if b + 1 < len(SPANS_B) else 10 ** 9
    return [w for w in WORDS if lo <= w["span"] < hi]


def cue(b, word, off=0, nth=0):
    ws = [w for w in beat_words(b) if w["w"].startswith(word.lower())]
    if not ws: raise SystemExit(f"cue word not found in beat {b}: {word}")
    return ws[nth]["f"] + VO_START + off


STARTS = [0] + [beat_words(b)[0]["f"] + VO_START - 6 for b in range(1, len(SPANS_B))]
ENDS = STARTS[1:] + [DUR]
SFX = []   # (name, frame, volume)


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), vol))


# ------------------------------------------------------------------ pieces (built once)
def piece_from(pic, scale, ht=True, tint=None, seed=1, edge=7):
    g, m, pts = pic
    c = cutout(g, m, edge=edge if ht else 0, ht=ht, tint=tint, seed=seed, shadow=True)
    pad = (edge if ht else 0) + 24
    if scale != 1: c = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return {"img": c, "pts": {k: ((x + pad) * scale, (y + pad) * scale) for k, (x, y) in pts.items()}}


P = {}


def build_pieces():
    P["king"] = piece_from(fg.king("smug"), 1.0, seed=2)
    P["king_sad"] = piece_from(fg.king("sad"), 0.98, seed=3)
    P["fish"] = piece_from(fg.fish(), 1.22, seed=4)
    P["chest"] = piece_from(fg.tea_chest(), 0.62, seed=5)
    P["chest_big"] = piece_from(fg.tea_chest(), 0.85, seed=6)
    P["cup"] = piece_from(fg.teacup(), 0.72, seed=7)
    P["quill"] = piece_from(fg.quill(), 0.8, seed=8)
    P["drum"] = piece_from(fg.drum(), 0.6, seed=9)
    P["map"] = piece_from(fg.colonies_map(), 0.84, ht=False, tint=CREAM, seed=10)
    P["decl"] = piece_from(fg.declaration(), 0.9, ht=False, tint=CREAM, seed=11)


def pt(name, cx, cy, ang, key):
    """Screen position of a named point on a placed piece."""
    pc = P[name]; h, w = pc["img"].shape[:2]; x, y = pc["pts"][key]
    vx, vy = x - w / 2, y - h / 2; a = math.radians(ang)
    return (cx + vx * math.cos(a) + vy * math.sin(a), cy - vx * math.sin(a) + vy * math.cos(a))


@functools.lru_cache(None)
def block(w, h, seed, shape="rect"):
    return paint_block(w, h, seed, shape=shape)


@functools.lru_cache(None)
def grid(w, h, seed):
    return grid_panel(w, h, seed)


@functools.lru_cache(None)
def plain_sheet(w, h, seed, color="beige"):
    return sheet(w, h, {"beige": BEIGE, "paper": PAPERW, "news": np.array([232, 227, 214], np.float32)}[color], seed)


def wrap(text, fnt, size, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(t, fnt, size) <= width: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines


@functools.lru_cache(None)
def clipping(headline, dek, body, w=400, seed=1):
    pad = 26; hsz, dsz, bsz = 27, 17, 13.5
    hl = wrap(headline.upper(), "serifb", hsz, w - 40); dl = wrap(dek, "italic", dsz, w - 40)
    colw = (w - 40 - 16) / 2
    bl = wrap(body, "serif", int(bsz), colw)
    half = (len(bl) + 1) // 2
    h = int(22 + len(hl) * hsz * 1.08 + 10 + len(dl) * dsz * 1.25 + 14 + half * bsz * 1.4 + 26)
    s = sheet(w, h, np.array([232, 226, 212], np.float32), seed)
    im = Image.new("L", s.shape[1::-1], 0); d = ImageDraw.Draw(im)
    y = pad + 18
    d.line([(pad + 20, pad + 10), (pad + w - 20, pad + 10)], fill=200, width=2)
    for l in hl: d.text((pad + 20, y), l, font=font("serifb", hsz), fill=255); y += hsz * 1.08
    y += 8
    for l in dl: d.text((pad + 20, y), l, font=font("italic", dsz), fill=230); y += dsz * 1.25
    y += 10; d.line([(pad + 20, y - 4), (pad + w - 20, y - 4)], fill=160, width=1)
    for ci in range(2):
        yy = y; x0 = pad + 20 + ci * (colw + 16)
        lines = bl[ci * half:(ci + 1) * half]
        for li, l in enumerate(lines):
            ws = l.split(); last = (li == len(lines) - 1 and ci == 1)
            if len(ws) > 1 and not last:   # justify
                tw = sum(font("serif", int(bsz)).getlength(x) for x in ws); gap = (colw - tw) / (len(ws) - 1); xx = x0
                for x in ws: d.text((xx, yy), x, font=font("serif", int(bsz)), fill=215); xx += font("serif", int(bsz)).getlength(x) + gap
            else:
                d.text((x0, yy), l, font=font("serif", int(bsz)), fill=215)
            yy += bsz * 1.4
    a = np.asarray(im, np.float32) / 255
    s[..., :3] = s[..., :3] * (1 - a[..., None]) + INK * a[..., None]
    return s


@functools.lru_cache(None)
def fig_tag(text, size=24):
    t = text_img(text, "elite", size, (29, 28, 32), 3, False)
    th, tw = t.shape[:2]
    s = sheet(tw + 10, th - 4, YEL, len(text) * 7, shadow=False, deckle=1.2)
    blend_local(s, t, 26 + 5 - 6, 26 - 2 - 6 + 2)
    return s


# ------------------------------------------------------------------ elements
# Every element: dict(kind, at, until?, ...). draw(el, canvas, f) handles appearance + boil.
def E(kind, at, **k):
    k.update(kind=kind, at=int(at)); return k


def draw_el(el, cv, f, b):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9): return
    t = f - at; key = (b, el.get("id", id(el)))
    bx, by, br = boil(key, f, el.get("boil", 1.5))
    k = el["kind"]
    if k in ("block", "grid", "sheet", "clip", "piece", "fig"):
        if k == "block": img = block(el["w"], el["h"], el.get("seed", 1), el.get("shape", "rect"))
        elif k == "grid": img = grid(el["w"], el["h"], el.get("seed", 2))
        elif k == "sheet": img = plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        elif k == "fig": img = fig_tag(el["text"], el.get("size", 24))
        else: img = P[el["name"]]["img"]
        sc = slap(t) if el.get("slap", True) else 1.0
        dx = el.get("slide_from", 0) * (1 - ease_out(t / el.get("slide_len", 10))) if el.get("slide_from") else 0
        place(cv, img, el["x"] + bx + dx, el["y"] + by, el.get("ang", 0) + br, sc)
    elif k == "title":     # typed serif line(s)
        n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], el["x"] + bx * 0.4, el["y"] + by * 0.4, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":      # marker handwriting, written on fast
        lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, el["x"] + bx * 0.5, el["y"] + i * el["size"] * 1.05 + by * 0.5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12)
        frac = min(1.0, (t + 1) / dur)
        ink(cv, el["strokes"], frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"),
            dashed=el.get("dashed", False))
    elif k == "ransom":
        ransom(cv, el["text"], el["x"], el["y"], el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))
    elif k == "func":
        el["fn"](cv, f, t)


def add_sfx_for(els):
    for el in els:
        k, at = el["kind"], el["at"]
        if el.get("silent"): continue
        if k in ("block",): sfx("slap", at, 0.55)
        elif k in ("piece", "clip", "grid", "sheet", "fig") and el.get("slap", True): sfx("slap", at, 0.45)
        elif k == "title": sfx("type", at, 0.5)
        elif k == "note": sfx("marker", at, 0.6)
        elif k == "ink": sfx("marker" if el.get("style") != "highlight" else "scribble", at, 0.45 if el.get("style") != "highlight" else 0.35)
        elif k == "ransom":
            for i, c in enumerate(el["text"]):
                if c != " ": sfx("slap", at + i * el.get("every", 3), 0.4)


def circle(cx, cy, rx, ry, seed=1, rot=-6):
    return [ellipse_pts(cx, cy, rx, ry, rot=rot, seed=seed)]


def arrow(ctrl, head=28):
    return arrow_strokes(spline(ctrl, 18), head)


# ------------------------------------------------------------------ beats
def beat1():
    b = 0; s = STARTS[0]
    kx, ky = 880, 1090 - P["king"]["img"].shape[0] / 2 + 20
    face = pt("king", kx, ky, 0, "face"); crown = pt("king", kx, ky, 0, "crown")
    els = [
        E("block", s, x=870, y=560, w=700, h=620, seed=11, ang=-2),
        E("grid", s + 2, x=250, y=235, w=400, h=300, seed=12, ang=-3),
        E("clip", s + 6, x=245, y=790, ang=2.5, seed=13, w=390,
          head="Thirteen colonies, one landlord",
          dek="Ruled from London, an ocean away",
          body="By 1732 Britain had thirteen colonies on the Atlantic coast of North America, from New Hampshire down to Georgia. "
               "They were governed from London, more than three thousand miles away, by a Parliament in which the colonists held no seats. "
               "That last detail would become a problem."),
        E("piece", s + 4, name="king", x=kx, y=ky, boil=1.0),
        E("piece", s + 10, name="cup", x=300, y=215, ang=-8),
        E("fig", s + 12, text="FIG. 01", x=1480, y=170),
        E("title", cue(b, "thirteen", -6), text="13 colonies,", x=1420, y=225, size=82),
        E("title", cue(b, "landlord", -8), text="1 landlord:", x=1420, y=330, size=82),
        E("ink", cue(b, "long", 0), strokes=[spline([(1415, 405), (1640, 400), (1830, 408)], 20)], w=34, color=YEL, style="highlight", dur=10),
        E("title", cue(b, "king", -4), text="the King.", x=1420, y=435, size=82),
        E("ink", cue(b, "king", -2), strokes=circle(crown[0], crown[1] + 10, 150, 82, seed=3), w=6, dur=12),
        E("note", cue(b, "britain", 2), text="rent's due.", x=1440, y=640, size=66, ang=3),
        E("ink", cue(b, "britain", 12), strokes=arrow([(1430, 700), (1300, 720), (1150, 560), (face[0] + 110, face[1] + 10)]), w=5, dur=12),
    ]
    return els


def beat2():
    b = 1; s = STARTS[1]
    mx, my, ma = 690, 545, -2
    bos = pt("map", mx, my, ma, "boston"); ny = pt("map", mx, my, ma, "newyork"); ph = pt("map", mx, my, ma, "philly")
    els = [
        E("block", s, x=690, y=540, w=820, h=760, seed=21, shape="disc", silent=True),
        E("piece", s, name="map", x=mx, y=my, ang=ma, boil=1.0, silent=True),
        E("grid", s, x=1590, y=520, w=520, h=760, seed=22, ang=1.5, silent=True),
        E("fig", s + 4, text="FIG. 02", x=1420, y=190),
        E("title", s + 6, text="Tax on", x=1360, y=240, size=86),
        E("title", cue(b, "taxing", -4), text="tax on tax.", x=1360, y=345, size=86),
        # three acts sail in from Britain (off the right of the map)
        E("ink", cue(b, "kept", -2), strokes=arrow([(1255, 640), (1110, 600), (900, 560), (ph[0] + 14, ph[1] + 4)]), w=5, dur=12),
        E("title", cue(b, "kept", 2), text="SUGAR ACT 1764", x=1060, y=655, size=24, font="elite", sp=2, cps=2),
        E("ink", cue(b, "taxing", 2), strokes=arrow([(1255, 470), (1100, 430), (900, 420), (ny[0] + 14, ny[1] - 2)]), w=5, dur=12),
        E("title", cue(b, "taxing", 6), text="STAMP ACT 1765", x=1060, y=482, size=24, font="elite", sp=2, cps=2),
        E("ink", cue(b, "came", -2), strokes=arrow([(1255, 255), (1120, 240), (bos[0] + 120, bos[1] + 20), (bos[0] + 16, bos[1] + 4)]), w=6, dur=12),
        E("title", cue(b, "came", 4), text="TEA ACT 1773", x=1080, y=268, size=24, font="elite", sp=2, cps=2),
        E("ink", cue(b, "tea", -4), strokes=circle(bos[0], bos[1], 48, 36, seed=7), w=6, dur=10),
        E("note", cue(b, "tea", 0), text="not the\ntea!!", x=1380, y=520, size=78, ang=-3),
        E("piece", s + 10, name="chest", x=1720, y=950, ang=8),
    ]
    return els


def beat3():
    b = 2; s = STARTS[2]
    els = [
        E("fig", s + 3, text="FIG. 03", x=300, y=120),
        E("title", s + 4, text="BOSTON", x=960, y=230, size=34, font="elite", sp=6, cps=2, anchor="mt"),
        E("title", cue(b, "1773", -4), text="Dec. 16, 1773", x=960, y=300, size=130, anchor="mt", cps=1.2, until=cue(b, "342", -8)),
        E("ink", cue(b, "colonists", 0), strokes=[spline([(610, 470), (960, 462), (1310, 472)], 20)], w=34, color=YEL, style="highlight", dur=10, until=cue(b, "342", -8)),
        E("block", cue(b, "342", -8), x=960, y=385, w=1040, h=400, seed=31, ang=-1),
        E("grid", s + 4, x=1600, y=860, w=430, h=300, seed=32, ang=2),
        E("piece", cue(b, "dumped", -2), name="chest_big", x=330, y=840, ang=-10),
        E("ransom", cue(b, "342", -3), text="342", x=960, y=385, size=250, seed=4, every=4),
        E("title", cue(b, "chests", -2), text="chests of tea, into", x=960, y=640, size=58, anchor="mt", cps=1.6),
        E("title", cue(b, "boston", -4), text="Boston Harbor, 1773", x=960, y=718, size=58, anchor="mt", cps=1.6),
        E("ink", cue(b, "boston", 4), strokes=[spline([(700, 792), (960, 786), (1225, 794)], 20)], w=30, color=YEL, style="highlight", dur=10),
        E("note", cue(b, "harbor", 2), text="splash!", x=1480, y=800, size=84, ang=-5),
    ]
    return els


def beat4():
    b = 3; s = STARTS[3]
    fx, fy, fa = 880, 520, 3
    face = pt("fish", fx, fy, fa, "face")
    waves = [spline([(560 + i * 55, 800 + (10 if i % 2 else -10)) for i in range(13)], 10)]
    els = [
        E("block", s, x=870, y=520, w=820, h=600, seed=41, ang=2),
        E("grid", s + 2, x=245, y=230, w=380, h=290, seed=42, ang=-3),
        E("piece", s + 6, name="chest", x=270, y=235, ang=14),
        E("clip", s + 4, x=250, y=780, ang=-2, seed=43, w=390,
          head="Tea destroyed at Boston",
          dek="Colonists empty a cargo into the harbor",
          body="On the night of December 16, 1773, colonists boarded three ships in Boston Harbor and threw 342 chests of East India Company "
               "tea into the water. They were protesting a tax on tea set by Parliament, where the colonies had no vote. "
               "Britain answered by closing the port."),
        E("piece", s + 2, name="fish", x=fx, y=fy, ang=fa, boil=1.2),
        E("ink", s + 8, strokes=waves, w=5, dur=14, silent=True),
        E("fig", s + 6, text="FIG. 04", x=1480, y=170),
        E("title", s + 6, text="Tea party", x=1420, y=225, size=82),
        E("title", cue(b, "worst", -2), text="review:", x=1420, y=330, size=82),
        E("note", cue(b, "ever", -4), text="0/10", x=1440, y=440, size=110, ang=-4),
        E("note", cue(b, "fish", -2), text="fish: 10/10", x=1430, y=640, size=66, ang=3),
        E("ink", cue(b, "great", -2), strokes=circle(face[0] + 10, face[1] - 10, 110, 95, seed=9), w=6, dur=10),
        E("ink", cue(b, "night", 0), strokes=arrow([(1420, 700), (1250, 760), (1080, 640), (face[0] + 120, face[1] + 10)]), w=5, dur=10),
    ]
    return els


def beat5():
    b = 4; s = STARTS[4]
    dx, dy, da = 680, 545, 2
    sig = pt("decl", dx, dy, da, "sig"); head = pt("decl", dx, dy, da, "head")
    els = [
        E("block", s, x=680, y=540, w=720, h=880, seed=51, shape="disc", silent=True),
        E("piece", s, name="decl", x=dx, y=dy, ang=da, boil=1.0, silent=True),
        E("grid", s, x=1590, y=520, w=520, h=760, seed=52, ang=-1.5, silent=True),
        E("fig", s + 4, text="FIG. 05", x=1420, y=190),
        E("title", cue(b, "1776", -4), text="JULY 4, 1776", x=head[0] - 150, y=head[1] - 120, size=30, font="elite", sp=3, cps=2),
        E("ink", cue(b, "1776", 6), strokes=[spline([(head[0] - 160, head[1] - 72), (head[0] + 80, head[1] - 76)], 12)], w=26, color=YEL, style="highlight", dur=8),
        E("title", s + 10, text="The breakup", x=1340, y=240, size=84),
        E("title", cue(b, "letter", -2), text="letter.", x=1340, y=345, size=84),
        E("ink", cue(b, "mailed", -2), strokes=arrow([(dx + 300, dy - 180), (1100, 160), (1250, 90), (1330, 40)]), w=5, dur=12, dashed=True),
        E("title", cue(b, "mailed", 2), text="TO: THE KING", x=1080, y=70, size=24, font="elite", sp=2, cps=2),
        E("note", cue(b, "called", 0), text="it's not me,\nit's you.", x=1370, y=520, size=66, ang=-3),
        E("ink", cue(b, "declaration", 0), strokes=circle(sig[0], sig[1], 150, 50, seed=11, rot=-4), w=6, dur=10),
        E("fig", cue(b, "independence", 0), text="56 SIGNATURES", x=sig[0] + 60, y=sig[1] + 95, size=24, ang=-3),
        E("piece", cue(b, "independence", 4), name="quill", x=1700, y=960, ang=10),
    ]
    return els


def beat6():
    b = 5; s = STARTS[5]
    X0, X1, Y0, Y1 = 230, 1660, 380, 820
    mood = [9.2, 8.8, 7.6, 7.9, 6.3, 5.1, 5.5, 3.0, 1.0]
    plan = [9.2, 9.4, 9.5]
    def series(vals, n_total=9):
        return [(X0 + (X1 - X0) * i / (n_total - 1), Y1 - (Y1 - Y0) * v / 10) for i, v in enumerate(vals)]
    mpts = series(mood); ppts = series(plan)
    def axes(cv, f, t):
        ink(cv, [[(X0, Y0 - 20), (X0, Y1 + 10), (X1 + 30, Y1 + 10)]], 1.0, f, weight=4, key=("ax", 6))
        for i, yr in enumerate(["1775", "1777", "1779", "1781", "1783"]):
            draw_text(cv, yr, X0 + (X1 - X0) * i / 4, Y1 + 30, "elite", 26, spacing=2, anchor="mt")
    els = [
        E("sheet", s, x=960, y=540, w=1820, h=1040, seed=61, color="paper", slide_from=1500, slide_len=10, ang=-0.6, silent=True),
        E("func", s + 4, fn=lambda cv, f, t: None),
        E("func", s + 6, fn=axes),
        E("fig", s + 6, text="FIG. 06", x=300, y=130),
        E("title", s + 6, text="The king's mood", x=230, y=180, size=80, cps=1.6),
        E("ink", cue(b, "took", -4), strokes=[spline(ppts, 12)], w=30, color=YEL, style="highlight", dur=8),
        E("title", cue(b, "took", 0), text="THE PLAN: QUICK WIN", x=ppts[1][0] - 40, y=ppts[1][1] - 70, size=22, font="elite", sp=2, cps=3),
        E("ink", cue(b, "took", 2), strokes=[spline(mpts, 10)], w=5, dur=60),
        E("note", cue(b, "badly", -2), text="badly.", x=1300, y=250, size=84, ang=-3),
        E("ink", cue(b, "badly", 8), strokes=arrow([(1420, 350), (1520, 560), (mpts[-1][0] - 10, mpts[-1][1] - 30)]), w=5, dur=10),
        E("ink", cue(b, "eight", -4), strokes=[[(X0, Y1 + 82), (X0, Y1 + 100), (X1, Y1 + 100), (X1, Y1 + 82)]], w=5, dur=10),
        E("fig", cue(b, "eight", 2), text="8 YEARS OF WAR", x=(X0 + X1) / 2, y=Y1 + 100, size=26),
        E("piece", s + 12, name="drum", x=1740, y=175, ang=-8),
    ]
    return els


def beat7():
    b = 6; s = STARTS[6]
    kx, ky = 470, 1090 - P["king_sad"]["img"].shape[0] / 2 + 30
    face = pt("king_sad", kx, ky, 0, "face")
    sx = 1390
    els = [
        E("block", s, x=470, y=600, w=700, h=660, seed=71, ang=1.5),
        E("piece", s + 2, name="king_sad", x=kx, y=ky, boil=1.0),
        E("sheet", s + 4, x=sx, y=545, w=820, h=900, seed=72, ang=1.2),
        E("fig", s + 6, text="FIG. 07", x=1080, y=150),
        E("title", cue(b, "won", -4), text="1783: THEY WON.", x=1030, y=200, size=30, font="elite", sp=3, cps=2),
        E("title", cue(b, "rulebook", -4), text="1787: NEW RULEBOOK.", x=1030, y=250, size=30, font="elite", sp=3, cps=2),
        E("piece", cue(b, "constitution", 0), name="quill", x=1640, y=270, ang=-20),
        E("ink", cue(b, "won", 2), strokes=circle(face[0], face[1] + 20, 135, 165, seed=13), w=6, dur=12),
        E("note", cue(b, "rulebook", 0), text="still salty.", x=60, y=110, size=64, ang=-4),
        E("ink", cue(b, "called", 0), strokes=arrow([(250, 200), (300, 260), (face[0] - 130, face[1] - 60)]), w=5, dur=10),
        E("title", cue(b, "rest", -6), text="THE REST", x=1030, y=360, size=118, font="serifb", cps=1.4),
        E("title", cue(b, "is", -4), text="IS", x=1030, y=490, size=118, font="serifb", cps=1.4),
        E("ransom", cue(b, "history", -2), text="HISTORY.", x=sx, y=715, size=96, seed=6, every=3),
        E("ink", cue(b, "history", 16), strokes=[spline([(1050, 805), (1390, 798), (1730, 808)], 20)], w=30, color=YEL, style="highlight", dur=10),
        E("title", cue(b, "constitution", 0), text="SOURCES: DECLARATION OF INDEPENDENCE (1776);", x=1030, y=900, size=19, font="elite", sp=1, cps=4),
        E("title", cue(b, "constitution", 6), text="TREATY OF PARIS (1783); U.S. CONSTITUTION (1787)", x=1030, y=930, size=19, font="elite", sp=1, cps=4),
    ]
    return els


BEATS = []


def build():
    build_pieces()
    global BEATS
    BEATS = [beat1(), beat2(), beat3(), beat4(), beat5(), beat6(), beat7()]
    for i, els in enumerate(BEATS):
        for j, el in enumerate(els): el["id"] = j
        add_sfx_for(els)
    # transitions
    for bi in (1, 4): sfx("scribble", STARTS[bi] - 10, 0.5)
    sfx("slide", STARTS[5], 0.6)


# ------------------------------------------------------------------ transitions
WIPE = {1: "wipe", 4: "wipe", 5: "slide"}
WIPE_STROKES = [spline([(-100, 80 + i * 150), (500, 20 + i * 150 + 60), (1100, 120 + i * 150), (1700, 40 + i * 150), (2050, 110 + i * 150)], 14) for i in range(8)]


def render_beat(cv, bi, f):
    for el in BEATS[bi]: draw_el(el, cv, f, bi)


PAPER = None; SPECKS = None


def frame(f):
    global PAPER, SPECKS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    cv = np.empty((H, W, 3), np.float32); cv[:] = BOARD
    bi = max(i for i in range(7) if STARTS[i] <= sf)
    nxt = bi + 1
    # slide: the previous beat stays frozen under the incoming sheet
    if WIPE.get(bi) == "slide" and sf < STARTS[bi] + 12:
        render_beat(cv, bi - 1, STARTS[bi] - 1)
    render_beat(cv, bi, sf)
    # wipe: yellow scribbles cover the frame before the cut, linger 2 frames after
    if nxt < 7 and WIPE.get(nxt) == "wipe" and sf >= STARTS[nxt] - 10:
        frac = (sf - (STARTS[nxt] - 10) + 2) / 9
        ink(cv, WIPE_STROKES, min(1, frac), sf, weight=200, key=("wipe", nxt), color=YEL, solid=True)
    if WIPE.get(bi) == "wipe" and sf < STARTS[bi] + 4:
        ink(cv, WIPE_STROKES, 1.0, sf, weight=200, key=("wipe", bi), color=YEL, solid=True)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    build()
    print("starts", STARTS, "dur", DUR)
