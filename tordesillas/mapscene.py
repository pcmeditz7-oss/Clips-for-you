"""How America bought Alaska - map animation. One engraved Pacific-centred map, a keyframed camera, collage pieces pinned to places."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base     # timing, cue(), pieces, cards, sfx helpers

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
SFX = []


def sfx(name, at, vol=1.0): SFX.append((name, int(at), vol))


A = atlas
MIPS = YA = YS = None
PAPER = SPECKS = None
P = base.P

# places
SPB = (30.32, 59.94); SEV = (33.52, 44.6); WAS = (-77.04, 38.9); SIT = (-135.34, 57.05)
JUN = (-134.42, 58.30); NOME = (-165.41, 64.50); PRU = (-148.34, 70.26); VIC = (-123.37, 48.43)


# ------------------------------------------------------------------ camera
def C(lon, lat, z):
    x, y = A.M(lon, lat); return (x, y, z)


AK0 = C(-157, 61.5, 0.62); AK = C(-156, 61.8, 0.72)
WIDE = C(128, 48, 0.25); WIDE2 = C(128, 48, 0.262)
RUS = C(42, 52, 0.6); BC = C(-150, 57, 0.62); MID1 = C(-108, 50, 0.42)
WASH = C(-80, 39.5, 1.35); WASH2 = C(-80, 39.5, 1.48); WASH3 = C(-80.6, 39.7, 1.3)
MID2 = C(-106, 52, 0.36); SITKA = C(-138, 57.5, 1.15); SITKA2 = C(-138, 57.5, 1.22)
GOLD = C(-152, 62.3, 0.72); OIL = C(-153, 65.2, 0.74)

KEYS = [(0, AK0), (STARTS[1] + 4, AK), (STARTS[1] + 40, WIDE), (STARTS[2], WIDE), (STARTS[2] + 20, RUS),
        (cue(2, "war", 8), RUS), (cue(2, "war", 26), C(-160, 56, 0.3)), (STARTS[3] + 34, BC),
        (STARTS[4], BC), (STARTS[4] + 14, MID1), (STARTS[4] + 30, WASH), (STARTS[7], WASH2), (STARTS[8], WASH3),
        (STARTS[8] + 16, MID2), (STARTS[8] + 22, MID2), (cue(8, "russian", -2), SITKA), (STARTS[9], SITKA2),
        (STARTS[9] + 20, GOLD), (STARTS[10], GOLD), (STARTS[10] + 18, OIL), (STARTS[11], OIL), (STARTS[11] + 26, WIDE), (DUR, WIDE2)]


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            # move in "zoom-corrected" space so long pans don't swing
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
    return KEYS[-1][1]


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat)
    return ((x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L; Az = z / sL
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    # Alaska paints yellow, south -> north, on the word "Alaska"
    t0 = cue(0, "alaska", -4)
    if f >= t0:
        My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
        a = cv2.warpAffine(YA, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        if a.max() > 0:
            sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
            p = min(1, (f - t0) / 16)
            if p < 1:
                y_lo = A.M(-150, 51.0)[1]; y_hi = A.M(-150, 71.6)[1]; thr = y_lo + (y_hi - y_lo) * p
                ys = (np.arange(H, dtype=np.float32) - H / 2) / z + cy
                a = a * np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
            a = (a * 0.9)[..., None]
            col = YEL[None, None] / 255 * sh[..., None]
            cv[:] = cv * (1 - a) + cv * col * a


# ------------------------------------------------------------------ elements
def E(kind, at, **k):
    k.update(kind=kind, at=int(at)); return k


def anchor(el, c):
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]; return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9): return
    t = f - at; key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip"):
        x, y = anchor(el, c)
        if x < -500 or x > W + 500 or y < -500 or y > H + 500: return
        if k == "piece": img = P[el["name"]]["img"]
        elif k == "sheet": img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else: img = base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc)
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / (el["end"] - at)); pos, ang = bez_point(pts, min(1, p))
        img = P[el["name"]]["img"]
        place(cv, img, pos[0] + bx, pos[1] + by, el.get("ang", 0) + math.sin(t / 3) * 4, slap(t))
    elif k == "title":
        x, y = anchor(el, c); n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c); lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12); frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c); r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "splash" in el:
            x, y = anchor(el, c); st = []
            for a_ in (-150, -110, -70, -30):
                a = math.radians(a_); st.append(np.array([(x + math.cos(a) * 28, y + math.sin(a) * 22), (x + math.cos(a) * 52, y + math.sin(a) * 40)]))
        else:
            st = [spline(el["pts"], 20)]
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))


def card(b, lines, until, h=None, note=None, fig=None):
    """Title card, top-left: a beige sheet with typed serif lines."""
    s = STARTS[b]
    h = h or (90 + len(lines) * 78 + (100 if note else 0))
    els = [E("sheet", s, x=330, y=40 + h / 2, w=560, h=h, seed=80 + b, ang=-1.2, until=until),
           E("fig", s + 2, x=110, y=72, text=fig or f"FIG. {b + 1:02d}", until=until)]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=78, y=100 + i * 78, text=text, size=68, until=until))
    if note:
        els.append(E("note", note[1], x=90, y=100 + len(lines) * 78 + 4, text=note[0], size=74, ang=-3, until=until))
    return els


def build():
    global MIPS, YA, YS
    base.build_pieces()
    for name, pic, sc, kw in [("tsar_m", fg.king("smug"), 0.34, {}), ("tsar_sad_m", fg.king("sad"), 0.4, {}),
                              ("crown_m", fg.crown(), 0.5, {}), ("bag_m", fg.money_bag(), 0.55, {}),
                              ("treaty_m", fg.declaration(), 0.3, dict(ht=False, tint=CREAM)), ("treaty_xs", fg.declaration(), 0.17, dict(ht=False, tint=CREAM)),
                              ("quill_m", fg.quill(), 0.42, {}), ("clock_m", fg.clock(), 0.6, {}), ("coin_m", fg.coin(), 0.62, {}),
                              ("flag_up", fg.flag(), 0.42, {}), ("flag_down", fg.flag(True), 0.42, {}),
                              ("pan_m", fg.gold_pan(), 0.5, {}), ("derrick_m", fg.derrick(), 0.42, {})]:
        P[name] = base.piece_from(pic, sc, **kw)
    MIPS, YA, YS = atlas.build()
    els = []
    AKC = (-152.5, 63.5)
    # ---- beat 1: in 1867 America bought Alaska
    e1 = STARTS[1]
    els += card(0, [("America buys", 4), ("Alaska.", cue(0, "alaska", -4))], e1)
    els += [
        E("ransom", cue(0, "1867", -4), ll=(-150, 55.2), text="1867", size=130, seed=5, every=4, until=e1 + 8),
        E("ink", cue(0, "alaska", 14), pts=[(72, 250), (300, 245), (330, 252)], w=30, color=YEL, style="highlight", dur=8, until=e1),
        E("note", cue(0, "bought", 4), ll=(-128, 66.5), text="sold!", size=80, ang=-6, until=e1),
    ]
    # ---- beat 2: the seller was Russia, half a world away
    e2 = STARTS[2]; s2 = STARTS[1]
    arc = [SPB, (60, 66.5), (100, 70.5), (150, 70.0), (-172, 66.5), (-150, 61.5), (-136.5, 57.6)]
    els += card(1, [("The seller:", s2 + 6), ("Russia.", cue(1, "russia", -4))], e2)
    els += [
        E("ink", cue(1, "russia", 6), circle=SPB, r=(44, 34), seed=3, w=5, dur=10, until=e2 + 20),
        E("fig", cue(1, "russia", 10), ll=SPB, dx=40, dy=48, text="ST. PETERSBURG", size=22, until=STARTS[3]),
        E("piece", cue(1, "russia", 2), name="tsar_m", ll=SPB, dx=170, dy=170, ang=-3, until=STARTS[3]),
        E("ink", cue(1, "half", -4), path=arc, dashed=True, w=5, dur=cue(1, "away", 4) - cue(1, "half", -4), arrow=True, until=STARTS[3]),
        E("fig", cue(1, "world", 0), ll=(128, 70.3), dy=-46, text="6,900 KM AWAY", size=26, until=e2 + 10),
        E("note", cue(1, "away", 6), ll=(150, 70.0), dx=-40, dy=40, text="far, far away.", size=56, ang=3, until=e2),
    ]
    # ---- beat 3: broke after losing the Crimean War
    e3 = STARTS[3]; s3 = STARTS[2]
    els += card(2, [("Russia:", s3 + 6), ("broke.", cue(2, "broke", -4))], e3)
    els += [
        E("ink", cue(2, "losing", -2), cross=SEV, r=22, w=7, dur=6, until=e3),
        E("fig", cue(2, "crimean", -4), ll=SEV, dx=170, dy=70, text="CRIMEAN WAR 1853-1856", size=24, until=e3),
        E("ink", cue(2, "losing", 6), path=[(SEV[0] - 1.5, SEV[1] + 1.6), (27.5, 50.5), (28.5, 56.0), (29.8, 58.5)], arrow=True, w=5, dur=14, until=e3),
        E("piece", cue(2, "broke", -2), name="bag_m", ll=SPB, dx=380, dy=40, ang=6, until=e3),
        E("note", cue(2, "broke", 6), ll=SPB, dx=470, dy=-40, text="$0", size=96, ang=-6, until=e3),
        E("note", cue(2, "war", -2), ll=SEV, dx=60, dy=110, text="lost.", size=74, ang=-4, until=e3),
    ]
    # ---- beat 4: feared Britain would take Alaska anyway
    e4 = STARTS[4]; s4 = STARTS[3]
    grab = [(VIC[0] - 0.6, VIC[1] + 1.0), (-128.5, 55.5), (-136, 60.5), (-146.5, 63.2)]
    els += card(3, [("Next door:", s4 + 6), ("Britain.", cue(3, "britain", -4))], e4)
    els += [
        E("piece", cue(3, "britain", -2), name="crown_m", ll=VIC, dx=150, dy=-20, ang=-8, until=e4),
        E("fig", cue(3, "britain", 6), ll=VIC, dx=150, dy=80, text="BRITISH COLUMBIA", size=24, until=e4),
        E("ink", cue(3, "take", -4), path=grab, arrow=True, w=6, dur=14, until=e4),
        E("note", cue(3, "anyway", -2), ll=(-132, 62), dx=60, dy=-40, text="dibs?", size=84, ang=-5, until=e4),
    ]
    # ---- beat 5: Washington, 4 a.m., they signed
    e5 = STARTS[5]; s5 = STARTS[4]
    els += card(4, [("Washington,", cue(4, "washington", -4)), ("March 30, 1867.", cue(4, "four", -10))], e5)
    els += [
        E("ink", cue(4, "washington", 4), circle=WAS, r=(52, 40), seed=11, w=5, dur=10, until=e5),
        E("fig", cue(4, "washington", 8), ll=WAS, dx=0, dy=70, text="WASHINGTON", size=24, until=STARTS[8]),
        E("piece", cue(4, "four", -4), name="clock_m", ll=WAS, dx=330, dy=-200, ang=-6, until=STARTS[6]),
        E("fig", cue(4, "morning", -6), ll=WAS, dx=330, dy=-40, text="4 A.M.", size=34, until=STARTS[6]),
        E("piece", cue(4, "signed", -6), name="treaty_m", ll=WAS, dx=-330, dy=110, ang=-5, until=STARTS[8] + 2),
        E("piece", cue(4, "signed", -2), name="quill_m", ll=WAS, dx=-240, dy=200, ang=18, until=STARTS[8]),
        E("ink", cue(4, "signed", 2), ll=WAS, pts=None, until=0),
        E("note", cue(4, "signed", 6), ll=WAS, dx=-560, dy=290, text="signed.", size=70, ang=-4, until=cue(5, "seven", -6)),
    ]
    # ---- beat 6: the price, $7,200,000
    e6 = STARTS[6]; s6 = STARTS[5]
    els += card(5, [("The price:", s6 + 6)], e6)
    els += [
        E("sheet", cue(5, "seven", -6), x=1290, y=860, w=1000, h=250, seed=55, ang=1.2, until=STARTS[8]),
        E("ransom", cue(5, "seven", -2), x=1290, y=860, text="$7,200,000", size=120, seed=4, every=3, until=STARTS[8]),
        E("ink", cue(5, "dollars", 4), pts=[(830, 950), (1290, 944), (1750, 952)], w=26, color=YEL, style="highlight", dur=10, until=STARTS[8]),
    ]
    # ---- beat 7: about two cents an acre
    e7 = STARTS[7]; s7 = STARTS[6]
    els += card(6, [("About 2¢", cue(6, "two", -6)), ("an acre.", cue(6, "acre", -6))], e7)
    for i, (x, y, a) in enumerate([(1580, 300, -8), (1700, 380, 12), (1570, 470, 4)]):
        els.append(E("piece", cue(6, "cents", -2 + i * 4), name="coin_m", x=x, y=y, ang=a, until=e7))
    els += [E("note", cue(6, "acre", 4), x=1250, y=560, text="a steal.", size=76, ang=-5, until=e7)]
    # ---- beat 8: newspapers mocked it as Seward's Folly
    e8 = STARTS[8]; s8 = STARTS[7]
    FX, FY, FS = 1010, 400, 1.45
    cimg = base.clipping("Seward's Folly", "Opponents mock the purchase", "The treaty with Russia was signed in Washington before dawn on March 30, 1867. Opponents of the purchase "
                         "mocked it as a waste of money on a far-off land few Americans had seen.", 440, 72)
    ch, cw = cimg.shape[:2]
    hw = text_w("SEWARD'S FOLLY", "serifb", 27) * FS + 20
    hx0 = FX - cw * FS / 2 + 44 * FS; hy = FY - ch * FS / 2 + (26 + 18 + 27) * FS
    els += card(7, [("The papers:", s8 + 4)], e8, h=340, note=("not impressed.", cue(7, "mocked", 2)))
    els += [
        E("clip", cue(7, "newspapers", -2), x=1530, y=330, w=420, seed=71, ang=3, scale=1.45,
          head="Seward's Icebox", dek="Critics scoff at the Alaska deal",
          body="Secretary of State William Seward agreed to buy Russian America for $7.2 million. Critics called the land a frozen waste "
               "and gave it nicknames. The Senate approved the treaty on April 9, 1867.", until=e8),
        E("clip", cue(7, "mocked", -2), x=FX, y=FY, w=440, seed=72, ang=0, scale=1.45,
          head="Seward's Folly", dek="Opponents mock the purchase",
          body="The treaty with Russia was signed in Washington before dawn on March 30, 1867. Opponents of the purchase "
               "mocked it as a waste of money on a far-off land few Americans had seen.", until=e8),
        E("ink", cue(7, "folly", 0), circle=(0, 0), r=(1, 1), until=0),
        E("ink", cue(7, "folly", 2), pts=[(hx0, hy), (hx0 + hw / 2, hy - 6), (hx0 + hw, hy + 2)], w=34, color=YEL, style="highlight", dur=8, until=e8),
        E("ink", cue(7, "folly", 10), ll=None, x=0, pts=None, until=0),
    ]
    # ---- beat 9: in Sitka the flag came down (the treaty flies across first)
    e9 = STARTS[9]; s9 = STARTS[8]
    tpath = [WAS, (-98, 50.5), (-120, 57.5), SIT]
    els += card(8, [("Sitka,", cue(8, "sitka", -4)), ("Oct. 18, 1867.", cue(8, "russian", -6))], e9)
    els += [
        E("mover", s9 + 4, end=s9 + 36, name="treaty_xs", path=tpath, until=s9 + 36),
        E("ink", s9 + 6, path=tpath, dashed=True, w=4, dur=30, until=cue(8, "russian", 6)),
        E("ink", cue(8, "russian", 0), circle=SIT, r=(46, 36), seed=13, w=5, dur=10, until=e9),
        E("fig", cue(8, "russian", 4), ll=SIT, dx=0, dy=70, text="SITKA", size=24, until=e9),
        E("piece", cue(8, "russian", 4), name="flag_up", ll=SIT, dx=230, dy=-170, until=cue(8, "came", 2)),
        E("piece", cue(8, "came", 2), name="flag_down", ll=SIT, dx=230, dy=-170, slap=False, until=e9),
        E("ink", cue(8, "down", -2), ll=SIT, pts=None, until=0),
        E("ink", cue(8, "came", 0), path=[(SIT[0] + 7.6, SIT[1] + 3.2), (SIT[0] + 7.7, SIT[1] + 1.4)], arrow=True, head=20, w=5, dur=8, until=e9),
        E("note", cue(8, "down", 4), ll=SIT, dx=-420, dy=-160, text="bye!", size=84, ang=-5, until=e9),
    ]
    # ---- beat 10: then came gold
    e10 = STARTS[10]; s10 = STARTS[9]
    els += card(9, [("Then:", s10 + 6), ("gold.", cue(9, "gold", -4))], e10)
    els += [E("piece", cue(9, "gold", -2), name="pan_m", ll=(-151, 66.4), ang=-6, until=STARTS[11])]
    for (name, ll, at, dx, dy) in [("JUNEAU 1880", JUN, cue(9, "juneau", -2), 34, -14), ("NOME 1899", NOME, cue(9, "nome", -2), -210, -64)]:
        els += [E("ink", at, cross=ll, r=20, w=7, dur=6, until=STARTS[11]),
                E("fig", at + 4, ll=ll, dx=dx + (110 if dx > 0 else 80), dy=dy + 14, text=name, size=26, until=STARTS[11])]
    # ---- beat 11: then oil
    e11 = STARTS[11]; s11 = STARTS[10]
    els += card(10, [("Then:", s11 + 6), ("oil.", cue(10, "oil", -4))], e11)
    els += [E("piece", cue(10, "oil", -2), name="derrick_m", ll=PRU, dx=-200, dy=70, ang=3, until=e11),
            E("ink", cue(10, "prudhoe", -2), cross=PRU, r=20, w=7, dur=6, until=e11),
            E("fig", cue(10, "prudhoe", 4), ll=PRU, dx=170, dy=0, text="PRUDHOE BAY 1968", size=26, until=e11),
            E("note", cue(10, "1968", 10), ll=PRU, dx=60, dy=60, text="jackpot.", size=70, ang=-4, until=e11)]
    # ---- beat 12: the folly became the deal of the century
    s12 = STARTS[11]
    els += card(11, [("The \"folly\"", s12 + 6), ("became...", cue(11, "became", -4))], DUR + 1)
    els += [
        E("ink", cue(11, "deal", 0), circle=AKC, r=(150, 100), seed=21, w=6, dur=12),
        E("ransom", cue(11, "deal", -2), x=1300, y=600, text="DEAL OF THE", size=64, seed=8, every=2),
        E("ransom", cue(11, "century", -4), x=1300, y=715, text="CENTURY.", size=84, seed=9, every=3),
    ]
    # ---- beat 13: and Russia? sold for pocket change
    s13 = STARTS[12]
    els += [
        E("piece", cue(12, "russia", -4), name="tsar_sad_m", ll=SPB, dx=170, dy=190),
        E("note", cue(12, "russia", 6), ll=SPB, dx=330, dy=40, text="oops.", size=72, ang=-6),
        E("sheet", cue(12, "sold", -10), x=1020, y=920, w=900, h=250, seed=90, ang=0.8),
        E("title", cue(12, "sold", -6), x=660, y=820, text="IT SOLD FOR", size=60, font="serifb", cps=1.4),
        E("ransom", cue(12, "pocket", -2), x=1020, y=945, text="POCKET CHANGE.", size=78, seed=6, every=2),
        E("ink", cue(12, "change", 14), pts=[(640, 1010), (1020, 1004), (1400, 1012)], w=24, color=YEL, style="highlight", dur=10),
    ]
    els = [e for e in els if e.get("until", 1) > 0 and not (e["kind"] == "ink" and "path" not in e and "circle" not in e and "cross" not in e and "splash" not in e and not e.get("pts"))]
    for i, e in enumerate(els): e["id"] = ("m", i)
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"): continue
        if k in ("piece", "clip") and e.get("slap", True): sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"): sfx("slap", at, 0.35)
        elif k == "title": sfx("type", at, 0.45)
        elif k == "note": sfx("marker", at, 0.55)
        elif k == "ink": sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.35 if e.get("style") == "highlight" else 0.45)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,": sfx("slap", at + i * e.get("every", 3), 0.38)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40: sfx("slide", f0, 0.35)
    sfx("scribble", cue(0, "alaska", -4), 0.4)
    return els


ELS = []


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS: draw_el(el, cv, sf, c)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
