#!/usr/bin/env python3
"""Author the Hormuz shot list. Every cut, stamp, pin and word box is anchored to a narration word (W)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import W, B, Timeline, AUD, H

T = Timeline()
PH_DIR = "./assets/photos/"

CREDIT = {}  # filled from assets/photos/credits.json if present
try:
    import json
    CREDIT = json.load(open(os.path.join(H, "assets", "photos", "credits.json")))
except FileNotFoundError:
    pass


def photo(key):
    return dict(photo=PH_DIR + key + ".jpg", credit=CREDIT.get(key, {}).get("credit", "Wikimedia Commons"))


def cam(lon, lat, span, tilt=0, yaw=0):
    return dict(lon=lon, lat=lat, span=span, tilt=tilt, yaw=yaw)


def mv(a, b, t0=None, t1=None):
    d = {"from": a, "to": b}
    if t0 is not None: d["t0"] = t0
    if t1 is not None: d["t1"] = t1
    return d


def pcam(lon, lat, zoom):
    return dict(lon=lon, lat=lat, zoom=zoom)


def tok(text, t, k="kw"):
    return {"w": text, "t": round(t, 3), "k": k}


# ---------- map filters ----------
F_SAT = "saturate(1.06) contrast(1.06)"
F_NIGHT = "saturate(.6) brightness(.74) contrast(1.12) hue-rotate(-8deg)"
F_MONO = "grayscale(.92) contrast(1.28) brightness(.74)"
F_DARK = "grayscale(.6) contrast(1.2) brightness(.55)"
F_SEPIA = "sepia(.55) saturate(.8) contrast(1.15) brightness(.78)"
F_BG = "grayscale(1) contrast(1.25) brightness(.62)"

# ---------- geography ----------
BANDAR = (56.27, 27.18); QESHM = (55.95, 26.78); HORMUZ_I = (56.46, 27.06); LARAK = (56.36, 26.86)
ABU_MUSA = (55.03, 25.88); G_TUNB = (55.30, 26.26); L_TUNB = (55.14, 26.24); DIDAMAR = (56.29, 26.49)
KHASAB = (56.25, 26.18); FUJAIRAH = (56.34, 25.13); RAS_LAFFAN = (51.55, 25.92); BASRA = (48.80, 29.68)
KUWAIT = (47.98, 29.37); DOHA = (51.53, 25.29); MANAMA = (50.58, 26.22); ABQAIQ = (49.67, 25.94); YANBU = (38.06, 24.09)
HABSHAN = (53.78, 23.83); RAS_TANURA = (50.16, 26.64); KHARG = (50.32, 29.25); JAMNAGAR = (69.9, 22.45); MUMBAI = (72.85, 19.0)
TEHRAN = (51.39, 35.69); DUBAI = (55.30, 25.25)
# shipping lanes (traffic separation scheme, approximate) - inbound (north) and outbound (south)
LANE_IN = [[57.05, 25.95], [56.78, 26.30], [56.52, 26.62], [56.25, 26.68], [55.95, 26.58], [55.62, 26.42]]
LANE_OUT = [[55.62, 26.32], [55.95, 26.48], [56.25, 26.58], [56.45, 26.54], [56.68, 26.24], [56.95, 25.88]]
LANE_MID = [[57.0, 25.92], [56.73, 26.27], [56.49, 26.58], [56.25, 26.63], [55.95, 26.53], [55.62, 26.37]]
GULF_EXIT = [[51.0, 27.2], [53.0, 26.9], [54.6, 26.5], [55.6, 26.37], [56.25, 26.63], [56.52, 26.55], [56.8, 26.2], [57.3, 25.6], [58.6, 24.6]]
TO_CHINA = [[56.5, 26.4], [58.5, 24.4], [62, 21], [70, 12], [79, 5.5], [92, 5.8], [98, 5], [103.5, 1.4], [108, 6], [113, 14], [118, 22], [122, 30.5]]
TO_JAPAN = [[118, 22], [124, 27], [131, 31.5], [139.6, 35.0]]
TO_KOREA = [[118, 22], [124, 28], [129.1, 35.1]]
TO_INDIA = [[56.5, 26.4], [58.8, 24.2], [63.5, 23.0], [69.6, 22.4]]
TO_MUMBAI = [[56.5, 26.4], [59.0, 24.0], [65, 21], [72.6, 18.9]]
TO_EUROPE = [[56.5, 26.4], [58.6, 22.5], [52, 13.5], [43.4, 12.6], [38.5, 20], [33.5, 27.5], [32.5, 30.2], [30, 33.5], [20, 36.5], [12, 39]]
EW_PIPE = [list(ABQAIQ), [47.5, 25.0], [45.0, 24.6], [42.0, 24.4], list(YANBU)]
ADCOP = [list(HABSHAN), [54.6, 24.2], [55.6, 24.75], list(FUJAIRAH)]


def ships_lanes(n=6, speed=0.012, t=None, t1=None, color=None, size=18):
    a = dict(pts=LANE_IN, n=n, speed=speed, size=size)
    b = dict(pts=LANE_OUT, n=n, speed=speed * 1.1, off=0.37, size=size)
    for s in (a, b):
        if t is not None: s["t"] = t
        if t1 is not None: s["t1"] = t1
        if color: s["color"] = color
    return [a, b]


def lanes(t, d=1.6, w=3.2, t1=None):
    out = [dict(pts=LANE_IN, t=t, d=d, color="blue", w=w, glow=10), dict(pts=LANE_OUT, t=t + .25, d=d, color="amber", w=w, glow=10)]
    if t1: [o.update(t1=t1) for o in out]
    return out


def chapter(bid, num, title, mapk, c, filt="saturate(.85) brightness(.72)"):
    b = B(bid)
    T.add(b["start"], "card", kind="chapter", num=num, title=title, map=mapk, filter=filt, cam=c, id=bid, sfx="chapter")


# =====================================================================================
# S01 — HOOK
# =====================================================================================
s = "s01"
T.add(0, "sat", map="musandam", filter=F_NIGHT, cam=mv(cam(56.35, 26.45, 1.3, 38, -8), cam(56.38, 26.5, 1.0, 46, 4)),
      ships=ships_lanes(6, .010), caption=dict(k="28 फ़रवरी 2026", text="Strait of Hormuz", t=.6), id="hook_open")
T.add(W(s, "Persian"), "sat", map="hormuz", filter=F_NIGHT, cam=mv(cam(55.6, 26.4, 4.2, 40, -6), cam(56.0, 26.5, 3.4, 44, 2)),
      labels=[dict(text="PERSIAN GULF", lon=54.2, lat=26.5, t=W(s, "Persian"), cls="ghost", size=40),
              dict(text="GULF OF OMAN", lon=57.9, lat=25.2, t=W(s, "मुहाने"), cls="ghost", size=36)],
      rings=[dict(lon=56.27, lat=27.05, r=40, t=W(s, "radio"), pulse=True, color="red", dashed=False, w=4)],
      ships=ships_lanes(5, .012, size=11), id="hook_mouth")
T.add(W(s, "कोई"), "climax", map="musandam", filter=F_DARK, cam=cam(56.35, 26.6, 1.2, 30), wash="climax",
      top="IRGC · VHF radio", big="“कोई जहाज़ नहीं गुज़रेगा”", bigHi=True, tBig=W(s, "कोई") + .15, id="hook_quote", sfx="boom_small")
T.add(W(s, "उस"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.3, 26.55, 1.15, 44, -12), cam(56.4, 26.55, .95, 48, 0)),
      ships=ships_lanes(9, .014), lines=lanes(W(s, "उस") + .2, 1.4, 2.6),
      labels=[dict(text="रोज़ 125+ जहाज़", x=960, y=180, t=W(s, "125"), cls="light", size=52)], id="hook_busy")
T.add(W(s, "कुछ", 1), "sat", map="musandam", filter=F_DARK, cam=mv(cam(56.4, 26.55, .95, 48, 0), cam(56.42, 26.55, 1.1, 40, 8)),
      ships=[dict(pts=LANE_OUT, n=1, speed=.01, size=9, color="#fca5a5")], lines=lanes(0, .1, 2.6),
      labels=[dict(text="हाथ की उँगलियों पर", x=960, y=180, t=W(s, "हाथ"), cls="red", size=52)], id="hook_empty")
T.add(W(s, "दुनिया", 1), "climax", map="asia", filter=F_DARK, cam=cam(60, 22, 40, 20), top="दुनिया के तेल का",
      big="हर 5वाँ barrel", bigHi=True, tBig=W(s, "पांचवां"), red="एक झटके में अटका", tRed=W(s, "झटके"), src="EIA (2024)", id="hook_fifth", sfx="boom_small")
T.add(W(s, "तेल", 2), "climax", map="gulf", filter=F_DARK, cam=cam(52, 26, 14, 30), top="तेल की कीमतें", big="↑ आसमान पर", bigHi=True,
      tBig=W(s, "आसमान"), id="hook_price")
T.add(W(s, "हजारों"), "sat", map="india", filter=F_SAT, cam=mv(cam(63, 23, 26, 25, 0), cam(68, 22, 20, 34, 6)),
      lines=[dict(pts=TO_MUMBAI, t=W(s, "हजारों"), d=1.6, color="white", w=4)],
      fills=[dict(name="India", color="#f59e0b", alpha=.25, t=W(s, "भारत"))],
      pins=[dict(lon=56.4, lat=26.6, label="Hormuz", cls="dark", t=W(s, "हजारों")),
            dict(lon=78.5, lat=23.5, label="भारत", icon="gas", cls="red", t=W(s, "भारत")),
            dict(lon=74.5, lat=18.6, label="LPG cylinder महँगा", cls="amber", t=W(s, "cylinder"))], id="hook_india")
T.add(W(s, "सवाल"), "paper", relief="relief_world", cam=mv(pcam(56.4, 26.5, 2.6), pcam(60, 22, .95), W(s, "पूरी"), W(s, "चलिए")),
      highlights=[dict(name="Iran", color="#c96c4c", t=W(s, "सवाल")), dict(name="Oman", color="#91ad61", t=W(s, "सवाल"))],
      rings=[dict(lon=56.4, lat=26.5, r=34, t=W(s, "पतली"), pulse=True, color="red", w=5)],
      labels=[dict(text="एक पतली पट्टी", x=960, y=200, t=W(s, "पतली"), size=50)], id="hook_question")
T.add(W(s, "चलिए"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(53, 26.5, 30, 0, 0), cam(54.5, 26.3, 16, 40, 0)), dof=.6, id="hook_dive")

# title + chapter 1
b = B("title")
T.add(b["start"], "card", kind="title", kicker="FINN · VOX MAPS", big="HORMUZ", title="39 किलोमीटर जिसने दुनिया रोक दी",
      map="hormuz", filter="saturate(.9) brightness(.62)", cam=mv(cam(56.2, 26.5, 3.0, 46, -14), cam(56.4, 26.5, 2.6, 48, 10)), id="title", sfx="title")
chapter("ch1", 1, "सबसे पतली नस", "gulf", mv(cam(52, 26.6, 15, 38, -6), cam(52.4, 26.6, 13, 40, 4)))

# =====================================================================================
# S02 — GEOGRAPHY
# =====================================================================================
s = "s02"
T.add(W(s, "यह") - .05, "paper", relief="relief_me", cam=mv(pcam(52.0, 27.2, 2.0), pcam(51.8, 27.0, 2.4)),
      labels=[dict(text="PERSIAN GULF", lon=51.6, lat=27.0, t=W(s, "Persian"), angle=-28, size=40, cls="ink"),
              dict(text="एक बंद खाड़ी", x=960, y=150, t=W(s, "लंबी"), size=50)], id="gulf_paper")
T.add(W(s, "जिसके"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(49.5, 27.5, 13, 40, -8), cam(50.2, 27.2, 10, 46, 6)),
      pins=[dict(lon=49.3, lat=25.4, icon="oil", label="Ghawar", t=W(s, "सबसे")), dict(lon=47.4, lat=30.4, icon="oil", label="Rumaila", t=W(s, "बड़े")),
            dict(lon=47.9, lat=28.9, icon="oil", label="Burgan", t=W(s, "तेल", 1)), dict(lon=52.6, lat=27.0, icon="oil", label="South Pars", t=W(s, "भंडार")),
            dict(lon=48.7, lat=31.3, icon="oil", label="Ahvaz", t=W(s, "भंडार") + .3)], id="gulf_fields")
T.add(W(s, "सऊदी"), "paper", relief="relief_me", cam=mv(pcam(50.5, 27.4, 1.15), pcam(51.5, 27.6, 1.05)),
      highlights=[dict(name="Saudi Arabia", color="#d9b86a", t=W(s, "सऊदी")), dict(name="Iraq", color="#b99a6b", t=W(s, "इराक")),
                  dict(name="Kuwait", color="#4d67ba", t=W(s, "कुवैत")), dict(name="Qatar", color="#8a4f7d", t=W(s, "कतर")),
                  dict(name="United Arab Emirates", color="#91ad61", t=W(s, "UAE")), dict(name="Bahrain", color="#c53636", t=W(s, "बहरीन")),
                  dict(name="Iran", color="#c96c4c", t=W(s, "ईरान", 1))],
      labels=[dict(text="सऊदी अरब", lon=45.5, lat=24.0, t=W(s, "सऊदी"), angle=-3), dict(text="इराक", lon=44.0, lat=32.6, t=W(s, "इराक"), angle=4),
              dict(text="कुवैत", lon=47.6, lat=29.4, t=W(s, "कुवैत"), size=34), dict(text="क़तर", lon=51.2, lat=25.2, t=W(s, "कतर"), size=34),
              dict(text="UAE", lon=54.4, lat=23.6, t=W(s, "UAE"), size=36), dict(text="बहरीन", lon=50.3, lat=26.3, t=W(s, "बहरीन"), size=30, cls="red"),
              dict(text="ईरान", lon=54.5, lat=31.0, t=W(s, "ईरान", 1), size=60, angle=3)], id="gulf_states")
T.add(W(s, "इस", 1), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(55.0, 26.2, 7.0, 0, 0), cam(56.2, 26.4, 4.2, 40, 0)),
      lines=[dict(pts=GULF_EXIT, t=W(s, "निकलने"), d=2.2, color="amber", w=5)],
      labels=[dict(text="सिर्फ़ एक रास्ता", x=960, y=170, t=W(s, "सिर्फ"), cls="light", size=52)], id="one_exit")
T.add(W(s, "Strait", 1), "card", kind="plain", title="Strait of Hormuz", map="musandam", filter="saturate(.9) brightness(.7)",
      cam=mv(cam(56.3, 26.55, 1.3, 44, -6), cam(56.35, 26.55, 1.15, 46, 2)), wash="soft", delay=.05, id="name_card", sfx="hit")
T.add(W(s, "उत्तर", 2), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.3, 26.6, 1.25, 42, -10), cam(56.35, 26.5, 1.1, 46, 6)),
      fills=[dict(name="Iran", color="#c96c4c", alpha=.28, t=W(s, "ईरान", 2)), dict(name="Oman", color="#91ad61", alpha=.3, t=W(s, "ओमान"))],
      labels=[dict(text="ईरान", lon=56.5, lat=26.95, t=W(s, "ईरान", 2), size=54, angle=-3),
              dict(text="ओमान · Musandam", lon=56.3, lat=26.25, t=W(s, "मुसंदम"), size=46, cls="light", angle=2)], id="iran_oman")
T.add(W(s, "जो", 1), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.22, 25.95, .7, 55, 170), cam(56.25, 26.05, .55, 58, 190)),
      labels=[dict(text="पहाड़ों की उँगली", x=960, y=170, t=W(s, "पहाड़ों"), size=50)], dof=1, id="musandam_mtns")
T.add(W(s, "इस", 2), "paper", relief="relief_hz", cam=mv(pcam(56.3, 26.5, 1.6), pcam(56.3, 26.5, 1.9)),
      highlights=[dict(name="Iran", color="#c96c4c", t=W(s, "इस", 2)), dict(name="Oman", color="#91ad61", t=W(s, "इस", 2)),
                  dict(name="United Arab Emirates", color="#b8c79a", t=W(s, "इस", 2))],
      lines=[dict(pts=[[55.25, 26.22]] + LANE_MID[::-1] + [[57.3, 25.55]], t=W(s, "लंबाई"), d=1.4, color="ink", w=4, dashed=True)],
      labels=[dict(text="≈ 167 किमी लंबा", x=960, y=160, t=W(s, "167"), size=54)], id="length_167")
T.add(W(s, "और", 2), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.32, 26.62, 1.0, 40, -4), cam(56.32, 26.65, .85, 44, 2)),
      lines=[dict(pts=[list(DIDAMAR), list(LARAK)], t=W(s, "चौड़ाई"), d=.9, color="white", w=4, dashed=True)],
      pins=[dict(lon=56.33, lat=26.67, label="39 किमी", cls="amber", t=W(s, "39"), scale=1.3)], id="width_39")
T.add(W(s, "लेकिन"), "climax", map="musandam", filter=F_DARK, cam=cam(56.35, 26.6, 1.1, 36), wash="climax",
      top="सबसे पतली जगह", big="39 किमी", bigHi=True, tBig=W(s, "लेकिन") + .05, sub="असली कहानी इससे भी पतली…", tSub=W(s, "इससे"), id="width_climax", sfx="boom_small")

# =====================================================================================
# S03 — LANES & ISLANDS
# =====================================================================================
s = "s03"
T.add(W(s, "विशाल"), "split", **photo("tanker"), cap="VLCC · कच्चे तेल का विशाल tanker", map="hormuz", filter=F_BG, cam=cam(56.4, 26.4, 3, 30), wash="navy",
      copy=[[tok("विशाल", W(s, "विशाल")), tok("tankers", W(s, "tankers"), "box")], [tok("हर जगह से", W(s, "हर")), tok("नहीं गुज़र सकते", W(s, "नहीं"))],
            [tok("चाहिए", W(s, "उनके")), tok("गहरा पानी", W(s, "गहरा"), "box")]], id="deep_water")
T.add(W(s, "इसलिए"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.4, 26.45, 1.2, 42, -6), cam(56.42, 26.5, 1.0, 46, 4)),
      lines=lanes(W(s, "दो", 1), 1.3, 3.4), ships=ships_lanes(5, .012, t=W(s, "lanes")),
      labels=[dict(text="→ अंदर आने की lane", x=620, y=250, t=W(s, "अंदर"), cls="blue", size=44),
              dict(text="बाहर जाने की lane →", x=1300, y=850, t=W(s, "बाहर"), cls="amber", size=44)], id="two_lanes")
T.add(W(s, "हर", 2), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.4, 26.6, .55, 30, -2), cam(56.4, 26.6, .45, 34, 2)),
      lines=lanes(0, .1, 5.0) + [dict(pts=LANE_MID, t=W(s, "बीच"), d=1.0, color="white", w=2.5, dashed=True)],
      ships=ships_lanes(4, .006, size=12),
      labels=[dict(text="lane ≈ 3.7 किमी", x=700, y=300, t=W(s, "पौने"), cls="amber", size=48),
              dict(text="बीच में ≈ 3.7 किमी buffer", x=1220, y=820, t=W(s, "खाली"), cls="light", size=44)], id="lane_width")
T.add(W(s, "यानी"), "split", **photo("iss_hormuz"), cap="Strait of Hormuz · अंतरिक्ष से (NASA)", map="musandam", filter=F_BG, cam=cam(56.4, 26.5, 1, 30), wash="charcoal",
      copy=[[tok("दुनिया का", W(s, "दुनिया")), tok("सबसे ज़रूरी", W(s, "जरूरी"), "box")], [tok("समुद्री रास्ता", W(s, "समुद्री"))],
            [tok("=", W(s, "असल")), tok("दो पगडंडियाँ", W(s, "पगडंडियां"), "big")]], id="two_paths")
T.add(W(s, "और", 2), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(56.0, 26.5, 2.4, 40, -6), cam(55.6, 26.35, 2.6, 44, 4)),
      lines=lanes(0, .1, 3.0), ships=ships_lanes(4, .01),
      pins=[dict(lon=QESHM[0], lat=QESHM[1], label="क़िश्म", cls="dark", t=W(s, "केशव")), dict(lon=HORMUZ_I[0], lat=HORMUZ_I[1], label="होर्मुज़", cls="dark", t=W(s, "हुरमुज")),
            dict(lon=LARAK[0], lat=LARAK[1], label="लारक", cls="dark", t=W(s, "लारक")), dict(lon=ABU_MUSA[0], lat=ABU_MUSA[1], label="अबू मूसा", cls="red", t=W(s, "अबू")),
            dict(lon=G_TUNB[0], lat=G_TUNB[1], label="तुंब द्वीप", cls="red", t=W(s, "तुम"))], id="islands")
T.add(W(s, "जिन", 1), "paper", relief="relief_hz", cam=mv(pcam(55.2, 26.1, 2.2), pcam(55.2, 26.05, 2.6)),
      highlights=[dict(name="Iran", color="#c96c4c", t=W(s, "ईरान", 2)), dict(name="United Arab Emirates", color="#91ad61", t=W(s, "UAE"))],
      rings=[dict(lon=ABU_MUSA[0], lat=ABU_MUSA[1], r=46, t=W(s, "1971"), color="red", pulse=True), dict(lon=55.22, lat=26.25, r=60, t=W(s, "1971") + .2, color="red")],
      labels=[dict(text="1971: ईरान का कब्ज़ा", x=960, y=150, t=W(s, "1971"), cls="red", size=50),
              dict(text="UAE: “ये हमारे हैं”", x=960, y=930, t=W(s, "UAE"), cls="", size=46)], id="islands_1971")
T.add(W(s, "इन", 2), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(56.2, 26.7, 1.6, 52, 200), cam(56.25, 26.7, 1.4, 56, 185)),
      lines=lanes(0, .1, 3.0) + [dict(pts=[list(LARAK), [56.35, 26.64]], t=W(s, "गुजरने"), d=.6, color="red", w=2, dashed=True),
                                 dict(pts=[list(HORMUZ_I), [56.55, 26.6]], t=W(s, "गुजरने") + .3, d=.6, color="red", w=2, dashed=True),
                                 dict(pts=[[56.05, 26.82], [56.05, 26.6]], t=W(s, "गुजरने") + .6, d=.6, color="red", w=2, dashed=True)],
      ships=ships_lanes(5, .01), labels=[dict(text="हर जहाज़ नज़रों के सामने", x=960, y=170, t=W(s, "नजरों"), cls="red", size=48)], id="in_sight")
chapter("ch2", 2, "दुनिया का तेल", "asia", mv(cam(70, 20, 50, 25, -4), cam(72, 20, 44, 28, 4)))

# =====================================================================================
# S04 — WHAT PASSES
# =====================================================================================
s = "s04"
T.add(W(s, "अब"), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(56.7, 26.2, 2.8, 46, -20), cam(56.6, 26.3, 2.3, 50, -4)),
      lines=lanes(0, .1, 3.0), ships=ships_lanes(8, .016), id="what_passes")
T.add(W(s, "2024"), "climax", map="hormuz", filter=F_DARK, cam=cam(56.4, 26.4, 3.2, 30), wash="climax", top="2024 · हर दिन",
      big="2 करोड़ barrel", bigHi=True, tBig=W(s, "दो"), red="तेल, रोज़", tRed=W(s, "तेल", 1), src="EIA", id="twenty_m", sfx="boom_small")
T.add(W(s, "यह"), "donut", map="asia", filter=F_BG, cam=cam(65, 22, 40, 20), src="EIA (2024)",
      items=[dict(pct=20, color="#c53636", t=W(s, "20"))],
      copy=[[tok("दुनिया की", W(s, "दुनिया", 1)), tok("रोज़ की", W(s, "रोज", 2))], [tok("तेल खपत", W(s, "खपत"), "box")], [tok("का ≈ 20%", W(s, "20"), "dbox")]], id="donut_20")
T.add(W(s, "समंदर"), "donut", map="asia", filter=F_BG, cam=cam(65, 22, 40, 20), src="EIA (2024 · Q1 2025)",
      items=[dict(pct=26, color="#f5d142", t=W(s, "एक", 1))],
      copy=[[tok("समुद्री", W(s, "समंदर")), tok("तेल व्यापार", W(s, "व्यापार"), "box")], [tok("का", W(s, "का", 2)), tok("¼ से ज़्यादा", W(s, "चौथाई"), "dbox")]], id="donut_25")
T.add(W(s, "कतर", 1), "sat", map="gulf", filter=F_SAT, cam=mv(cam(52.5, 26.3, 7.5, 40, -4), cam(53.5, 26.2, 6.5, 44, 6)),
      fills=[dict(name="Qatar", color="#8a4f7d", alpha=.4, t=W(s, "कतर", 1))],
      pins=[dict(lon=RAS_LAFFAN[0], lat=RAS_LAFFAN[1], icon="gas", label="Ras Laffan · Qatar LNG", cls="dark", t=W(s, "LNG", 1))],
      lines=[dict(pts=[list(RAS_LAFFAN), [52.8, 26.4], [54.6, 26.5], [55.6, 26.37], [56.25, 26.63], [56.52, 26.55], [56.8, 26.2], [57.5, 25.4]], t=W(s, "इसी"), d=1.6, color="blue", w=4)], id="qatar_lng")
T.add(W(s, "दुनिया", 2), "split", **photo("iss_night"), cap="Gulf of Oman और Hormuz · रात में अंतरिक्ष से (NASA)", map="gulf", filter=F_BG, cam=cam(53, 26, 8, 30), wash="navy",
      copy=[[tok("दुनिया की", W(s, "दुनिया", 2)), tok("LNG", W(s, "LNG", 2), "dbox")], [tok("≈ 1/5", W(s, "करीब", 2), "big")], [tok("हिस्सा", W(s, "हिस्सा"))]], src="EIA", id="lng_fifth")
T.add(W(s, "कुवैत"), "paper", relief="relief_me", cam=mv(pcam(51.5, 27.4, 1.3), pcam(52.5, 27.0, 1.45)),
      highlights=[dict(name="Kuwait", color="#c53636", t=W(s, "कुवैत")), dict(name="Qatar", color="#c53636", t=W(s, "कतर", 2)), dict(name="Bahrain", color="#c53636", t=W(s, "बहरीन")),
                  dict(name="Iran", color="#e7dccb", t=W(s, "कुवैत")), dict(name="Oman", color="#e7dccb", t=W(s, "कुवैत"))],
      labels=[dict(text="कुवैत", lon=47.4, lat=29.6, t=W(s, "कुवैत"), size=36), dict(text="क़तर", lon=51.1, lat=25.1, t=W(s, "कतर", 2), size=36),
              dict(text="बहरीन", lon=50.1, lat=26.5, t=W(s, "बहरीन"), size=30), dict(text="कोई दूसरा समुद्री रास्ता नहीं", x=960, y=150, t=W(s, "दूसरा"), cls="red", size=48)],
      rings=[dict(lon=56.4, lat=26.5, r=55, t=W(s, "समुद्री"), color="red", pulse=True)], id="no_other_way")
T.add(W(s, "इराक"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(50.5, 28.0, 9, 42, -10), cam(52.5, 27.0, 9, 46, 4)),
      pins=[dict(lon=BASRA[0], lat=BASRA[1], icon="oil", label="Basra", cls="dark", t=W(s, "बसरा"))],
      lines=[dict(pts=[list(BASRA), [49.8, 28.6], [51.0, 27.3], [53.0, 26.9], [54.6, 26.5], [55.6, 26.37], [56.25, 26.63], [56.6, 26.4]], t=W(s, "निकलकर"), d=1.8, color="amber", w=5)], id="basra")

# =====================================================================================
# S05 — WHERE IT GOES
# =====================================================================================
s = "s05"
T.add(W(s, "तो"), "sat", map="asia", filter=F_SAT, cam=mv(cam(75, 22, 70, 0, 0), cam(75, 22, 60, 18, 0)),
      header=dict(text="ये तेल जाता कहाँ है?", t=W(s, "तेल")), id="where_goes")
T.add(W(s, "अमेरिका"), "paper", relief="relief_world", cam=mv(pcam(45, 30, 1.1), pcam(40, 32, 1.0)),
      lines=[dict(pts=TO_EUROPE, t=W(s, "यूरोप"), d=1.2, color="ink", w=3, dashed=True)],
      labels=[dict(text="← America? नहीं", x=250, y=600, t=W(s, "अमेरिका"), cls="red", size=46),
              dict(text="Europe? ज़्यादा नहीं", lon=14, lat=50, t=W(s, "यूरोप"), cls="", size=42)],
      rings=[dict(lon=56.4, lat=26.5, r=26, t=W(s, "अमेरिका"), color="red")], id="not_us_eu")
T.add(W(s, "US"), "donut", map="asia", filter=F_BG, cam=cam(85, 22, 50, 20), src="EIA (2024)",
      items=[dict(pct=84, color="#c53636", t=W(s, "84"))],
      copy=[[tok("Hormuz से निकला", W(s, "Hormuz")), tok("कच्चा तेल", W(s, "कच्चे"), "box")], [tok("84%", W(s, "84"), "big")], [tok("→ Asia", W(s, "एशिया"), "dbox")]], id="donut_84")
T.add(W(s, "और", 1), "sat", map="asia", filter=F_MONO, cam=mv(cam(90, 22, 100, 6, 0), cam(92, 23, 94, 12, 0)),
      header=dict(text="चार सबसे बड़े ख़रीदार", t=W(s, "सबसे")),
      lines=[dict(pts=TO_CHINA, t=W(s, "China") - .4, d=1.4, color="white", w=3), dict(pts=TO_INDIA, t=W(s, "भारत") - .3, d=.8, color="yellow", w=3.4),
             dict(pts=TO_JAPAN, t=W(s, "Japan") - .3, d=.8, color="white", w=3), dict(pts=TO_KOREA, t=W(s, "South") - .3, d=.8, color="white", w=3)],
      pins=[dict(lon=121.5, lat=31.2, label="China", icon="city", cls="red", t=W(s, "China")), dict(lon=77.2, lat=28.6, label="भारत", icon="city", cls="amber", t=W(s, "भारत")),
            dict(lon=139.7, lat=35.7, label="Japan", icon="city", t=W(s, "Japan")), dict(lon=127.0, lat=37.5, label="South Korea", icon="city", t=W(s, "South")),
            dict(lon=56.4, lat=26.5, label="Hormuz", cls="dark", t=W(s, "और", 1))], id="four_buyers")
T.add(W(s, "अकेले"), "climax", map="asia", filter=F_DARK, cam=cam(95, 22, 55, 22), wash="climax", top="China · भारत · Japan · South Korea",
      big="69%", tBig=W(s, "69"), sub="Hormuz के कच्चे तेल का", tSub=W(s, "कच्चे", 2), src="EIA (2024)", id="sixty_nine", sfx="boom_small")
T.add(W(s, "यानी"), "split", **photo("refinery"), cap="Asia: factories, गाड़ियाँ, रसोई", map="asia", filter=F_BG, cam=cam(100, 25, 40, 25), wash="crimson",
      copy=[[tok("झटका:", W(s, "झटका"))], [tok("Asia की factories", W(s, "factories"), "box")], [tok("Asia की गाड़ियाँ", W(s, "गाड़ियों"), "box")],
            [tok("Asia की रसोई", W(s, "रसोई"), "box")]], id="asia_shock")
T.add(W(s, "और", 4), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(56.5, 27.0, 3.5, 44, -10), cam(56.4, 27.1, 3.0, 50, 6)),
      fills=[dict(name="Iran", color="#c53636", alpha=.3, t=W(s, "ईरान"))],
      labels=[dict(text="ईरान भी ये जानता है", x=960, y=170, t=W(s, "ईरान"), cls="red", size=50)], id="iran_knows")
chapter("ch3", 3, "पुरानी आग", "gulf", mv(cam(51, 27.5, 14, 38, -4), cam(51.5, 27.5, 12, 42, 4)), filt=F_SEPIA)

# =====================================================================================
# S06 — TANKER WAR
# =====================================================================================
s = "s06"
T.add(W(s, "होरमुज"), "sat", map="gulf", filter=F_SEPIA, cam=mv(cam(52, 27.5, 12, 40, -6), cam(52.5, 27.3, 10, 44, 4)),
      caption=dict(k="1980 के दशक", text="Hormuz पर तनाव नया नहीं", t=W(s, "होरमुज") + .3), id="old_fire")
T.add(W(s, "1980"), "paper", relief="relief_me", cam=mv(pcam(49, 30.5, 1.25), pcam(49.5, 30.2, 1.4)), ocean="#d6dbd8", land="#efe6d2",
      highlights=[dict(name="Iran", color="#c96c4c", t=W(s, "ईरान")), dict(name="Iraq", color="#6b7f9e", t=W(s, "इराक"))],
      labels=[dict(text="ईरान", lon=54, lat=32.5, t=W(s, "ईरान"), size=60), dict(text="इराक", lon=43.8, lat=33.0, t=W(s, "इराक"), size=56),
              dict(text="1980 – 1988", x=960, y=150, t=W(s, "1980"), cls="red", size=56), dict(text="8 साल की जंग", x=960, y=940, t=W(s, "आठ"), size=46)], id="iran_iraq")
T.add(W(s, "दोनों"), "sat", map="gulf", filter=F_SEPIA, cam=mv(cam(49.5, 29.0, 5.5, 46, -6), cam(49.8, 28.9, 4.8, 50, 6)),
      pins=[dict(lon=KHARG[0], lat=KHARG[1], icon="oil", label="Kharg (ईरान)", cls="dark", t=W(s, "कमाई", 1)),
            dict(lon=BASRA[0], lat=BASRA[1], icon="oil", label="Basra (इराक)", cls="dark", t=W(s, "कमाई", 1) + .3)],
      labels=[dict(text="कमाई = तेल", x=960, y=170, t=W(s, "तेल"), cls="red", size=58)], id="income_oil")
T.add(W(s, "नतीजा"), "photo", **photo("tankerwar"), wash="dim", filter="sepia(.25) contrast(1.1)",
      copy=[[tok("TANKER WAR", W(s, "Tanker"), "big")], [tok("सैकड़ों जहाज़ों पर हमले", W(s, "सैकड़ों"), "box")],
            [tok("missiles", W(s, "missiles"), "dbox"), tok("rockets", W(s, "rocket"), "dbox"), tok("mines", W(s, "mines"), "dbox")]], copyX=0, id="tanker_war", sfx="boom_small")
T.add(W(s, "1987"), "sat", map="gulf", filter=F_SEPIA, cam=mv(cam(50.6, 28.0, 10, 40, -8), cam(52.6, 27.0, 9.5, 46, 6)),
      ships=[dict(pts=[list(KUWAIT), [49.6, 28.5], [51.0, 27.3], [53.0, 26.9], [54.6, 26.5], [55.6, 26.37], [56.25, 26.63]], n=3, speed=.03, size=15, color="#93c5fd", t=W(s, "कुवैत"))],
      lines=[dict(pts=[list(KUWAIT), [49.6, 28.5], [51.0, 27.3], [53.0, 26.9], [54.6, 26.5], [55.6, 26.37], [56.25, 26.63]], t=W(s, "कुवैत"), d=2, color="blue", w=4, dashed=True)],
      caption=dict(k="1987", text="Kuwait के tankers पर अमेरिकी झंडा", t=W(s, "झंडा")),
      pins=[dict(lon=KUWAIT[0], lat=KUWAIT[1], label="Kuwait", cls="dark", t=W(s, "कुवैत"))], id="reflag")
T.add(W(s, "अप्रैल"), "split", **photo("roberts"), cap="USS Samuel B. Roberts · mine से टक्कर के बाद, 1988", map="gulf", filter=F_BG, cam=cam(52, 26.8, 6, 30), wash="crimson",
      copy=[[tok("अप्रैल 1988", W(s, "अप्रैल"), "box")], [tok("USS Samuel B. Roberts", W(s, "USS"))], [tok("mine से टकराया", W(s, "mine", 2), "box")]], id="roberts")
T.add(W(s, "जवाब"), "photo", **photo("sahand"), wash="soft", caption=dict(k="18 अप्रैल 1988", text="Operation Praying Mantis", t=W(s, "Operation")),
      kb=[1.02, 1.12], id="praying_mantis")

# =====================================================================================
# S07 — IRAN AIR 655 & 2019
# =====================================================================================
s = "s07"
T.add(W(s, "फिर", 1), "climax", map="hormuz", filter=F_SEPIA, cam=cam(56.0, 26.8, 2.6, 30), wash="charcoal", big="3 जुलाई 1988", bigHi=True,
      tBig=W(s, "3"), id="july_1988", sfx="hit")
T.add(W(s, "Hormuz", 1), "sat", map="hormuz", filter=F_SEPIA, cam=mv(cam(56.0, 26.6, 2.8, 42, -6), cam(55.95, 26.55, 2.3, 48, 6)),
      lines=[dict(pts=[[56.37, 27.22], [55.36, 25.25]], t=W(s, "Hormuz", 1), d=3.5, color="white", w=3, dashed=True)],
      pins=[dict(lon=56.37, lat=27.22, label="Bandar Abbas", cls="dark", t=W(s, "Hormuz", 1)),
            dict(lon=56.06, lat=26.68, icon="plane", label="Iran Air 655", cls="dark", t=W(s, "Flight")),
            dict(lon=56.05, lat=26.48, icon="ship", label="USS Vincennes", cls="", t=W(s, "USS"))],
      rings=[dict(lon=56.06, lat=26.68, r=40, t=W(s, "गिरा"), color="red", pulse=True)], id="ia655_map")
T.add(W(s, "290"), "photo", **photo("ia655"), wash="dim", filter="grayscale(1) contrast(1.1)",
      caption=dict(k="3 जुलाई 1988", text="Iran Air 655 का मलबा", t=W(s, "290") + .3),
      copy=[[tok("290", W(s, "290"), "big")], [tok("लोग मारे गए", W(s, "लोग"), "box")]], copyX=0, id="ia655_290", sfx="boom_small")
T.add(W(s, "अमेरिका", 1), "split", **photo("vincennes"), cap="USS Vincennes (CG-49)", map="hormuz", filter=F_BG, cam=cam(56.1, 26.6, 2.5, 30), wash="charcoal",
      copy=[[tok("America:", W(s, "अमेरिका", 1)), tok("“एक भूल”", W(s, "भूल"), "dbox")], [tok("ईरान:", W(s, "ईरान", 1)), tok("कभी नहीं भुलाया", W(s, "भुलाया"), "box")]], id="mistake")
T.add(W(s, "इसके"), "split", **photo("altair"), cap="जून 2019 · Gulf of Oman में जलता tanker", map="hormuz", filter=F_BG, cam=cam(57, 25.8, 3, 30), wash="charcoal",
      copy=[[tok("फिर", W(s, "इसके"))], [tok("2019", W(s, "2019"), "big")], [tok("Hormuz फिर सुलगा", W(s, "2019") + .6, "box")]], id="y2019")
T.add(W(s, "Gulf", 1), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(57.1, 25.4, 3.0, 44, -6), cam(57.0, 25.5, 2.6, 48, 6)),
      pins=[dict(lon=56.45, lat=25.2, icon="fire", label="मई: Fujairah के पास", cls="red", t=W(s, "रहस्यमय")),
            dict(lon=57.6, lat=25.5, icon="fire", label="जून: Gulf of Oman", cls="red", t=W(s, "धमाके"))],
      labels=[dict(text="America: “ईरान ज़िम्मेदार”", x=560, y=170, t=W(s, "आरोप"), cls="light", size=42),
              dict(text="ईरान: “हम नहीं”", x=1400, y=170, t=W(s, "इनकार"), cls="", size=42)], id="tanker_attacks_2019")
T.add(W(s, "फिर", 3), "split", **photo("drone"), cap="RQ-4 Global Hawk जैसा अमेरिकी surveillance drone", map="hormuz", filter=F_BG, cam=cam(57, 26, 3, 30), wash="charcoal",
      copy=[[tok("जून 2019", W(s, "फिर", 3), "box")], [tok("ईरान ने गिराया", W(s, "मार"))], [tok("अमेरिकी drone", W(s, "drone"), "dbox")]], id="drone")
T.add(W(s, "जुलाई", 2), "split", **photo("stena"), cap="Stena Impero · British-flagged tanker", map="hormuz", filter=F_BG, cam=cam(56, 26.6, 3, 30), wash="crimson",
      copy=[[tok("जुलाई 2019", W(s, "जुलाई", 2), "box")], [tok("British tanker", W(s, "ब्रिटिश"))], [tok("Stena Impero", W(s, "Stena"), "dbox")], [tok("ज़ब्त", W(s, "जब्त"), "box")]], id="stena")
T.add(W(s, "हर", 1), "sat", map="gulf", filter=F_MONO, cam=mv(cam(54, 26.5, 12, 30, -4), cam(55, 26.4, 9, 40, 4)),
      labels=[dict(text="हर बार: धमकी", x=960, y=170, t=W(s, "हर", 1), size=52), dict(text="असल बंदी? नहीं", x=960, y=910, t=W(s, "धमकी"), cls="light", size=48)], id="every_time")
T.add(W(s, "2026"), "climax", map="musandam", filter=F_DARK, cam=cam(56.35, 26.55, 1.3, 36), wash="climax", big="2026 तक", bigHi=True, tBig=W(s, "2026"), id="until_2026", sfx="boom")
chapter("ch4", 4, "28 फ़रवरी", "musandam", mv(cam(56.35, 26.5, 1.3, 42, -6), cam(56.38, 26.5, 1.15, 46, 4)), filt=F_NIGHT)

# =====================================================================================
# S08 — WAR BEGINS
# =====================================================================================
s = "s08"
T.add(W(s, "28"), "climax", map="gulf", filter=F_DARK, cam=cam(52, 30, 12, 30), wash="climax", top="America + Israel",
      big="28.02.2026", tBig=W(s, "28") + .05, red="ईरान पर हवाई हमले", tRed=W(s, "हमले"), id="feb28", sfx="boom")
T.add(W(s, "इन"), "paper", relief="relief_me", cam=mv(pcam(53, 32, 1.3), pcam(52, 33, 1.5)),
      highlights=[dict(name="Iran", color="#8f2a2a", t=W(s, "इन"))],
      pins=[dict(lon=TEHRAN[0], lat=TEHRAN[1], label="तेहरान", icon="city", cls="dark", t=W(s, "सर्वोच्च"))],
      caption=dict(k="28 फ़रवरी", text="सर्वोच्च नेता Ali Khamenei मारे गए", t=W(s, "अली")), id="khamenei")
T.add(W(s, "उसी"), "sat", map="musandam", filter=F_NIGHT, cam=mv(cam(56.3, 26.7, 1.25, 44, -8), cam(56.32, 26.65, 1.1, 48, 4)),
      rings=[dict(lon=56.27, lat=27.08, r=50, t=W(s, "VHF"), color="red", pulse=True, dashed=False, w=4),
             dict(lon=56.27, lat=27.08, r=110, t=W(s, "VHF") + .4, color="red", pulse=True, w=3)],
      header=dict(text="“कोई जहाज़ नहीं गुज़रेगा”", t=W(s, "कोई")), caption=dict(k="IRGC", text="VHF radio पर एलान", t=W(s, "VHF")), id="vhf")
T.add(W(s, "2", 3), "sat", map="musandam", filter=F_DARK, cam=mv(cam(56.38, 26.55, 1.1, 42, 0), cam(56.38, 26.58, 1.0, 46, 6)),
      lines=lanes(0, .1, 3.0) + [dict(pts=[[56.12, 26.95], [56.42, 26.25]], t=W(s, "बंद"), d=.6, color="red", w=9)],
      caption=dict(k="2 मार्च", text="“दुश्मन” देशों के लिए बंद", t=W(s, "दुश्मन")), id="closed_enemies")
T.add(W(s, "जिन"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.38, 26.55, 1.05, 44, 6), cam(56.4, 26.55, .95, 48, 12)),
      lines=lanes(0, .1, 3.0), ships=[dict(pts=LANE_OUT, n=2, speed=.012, size=11, color="#86efac", t=W(s, "इजाजत", 2))],
      labels=[dict(text="ईरान की इजाज़त = रास्ता", x=960, y=170, t=W(s, "इजाजत", 1), cls="", size=48)], id="permission")
T.add(W(s, "China"), "sat", map="asia", filter=F_MONO, cam=mv(cam(88, 22, 92, 6, 0), cam(90, 22, 86, 12, 0)),
      lines=[dict(pts=TO_CHINA, t=W(s, "China"), d=1.2, color="red", w=3.4), dict(pts=TO_INDIA, t=W(s, "भारत"), d=.7, color="yellow", w=3.4)],
      ships=[dict(pts=TO_CHINA, n=3, speed=.02, size=10, t=W(s, "China")), dict(pts=TO_INDIA, n=2, speed=.05, size=10, t=W(s, "भारत"))],
      pins=[dict(lon=121.5, lat=31.2, label="China", cls="red", t=W(s, "China")), dict(lon=78.5, lat=23.5, label="भारत", cls="amber", t=W(s, "भारत"))], id="china_india")
T.add(W(s, "यानी"), "split", **photo("tanker2"), cap="2026: झंडा ही पासपोर्ट", pos="18% 50%", map="musandam", filter=F_BG, cam=cam(56.4, 26.5, 1.2, 30), wash="charcoal",
      copy=[[tok("सवाल ये नहीं", W(s, "सिर्फ")), tok("जहाज़ कितना बड़ा", W(s, "कितना"), "dbox")], [tok("सवाल ये", W(s, "मायने", 2))],
            [tok("जहाज़ किसका है", W(s, "किसका"), "big")]], id="whose_ship")

# =====================================================================================
# S09 — SHOCK
# =====================================================================================
s = "s09"
T.add(W(s, "असर"), "sat", map="musandam", filter=F_DARK, cam=mv(cam(56.4, 26.55, 1.0, 46, -4), cam(56.4, 26.55, .9, 48, 4)),
      lines=lanes(0, .1, 2.6), labels=[dict(text="असर: तुरंत", x=960, y=170, t=W(s, "तुरंत"), cls="red", size=52)], id="effect")
T.add(W(s, "युद्ध"), "split", **photo("tanker"), cap="बिना बीमे के tanker नहीं चलता", map="musandam", filter=F_BG, cam=cam(56.4, 26.5, 1.2, 30), wash="crimson", pos="40% 50%",
      copy=[[tok("War-risk", W(s, "खतरे")), tok("बीमा", W(s, "बीमा", 1), "box")], [tok("कंपनियों ने", W(s, "कंपनियों")), tok("हाथ खींचे", W(s, "हाथ"), "box")],
            [tok("बिना बीमे", W(s, "बिना"), "dbox"), tok("= tanker नहीं", W(s, "तैयार"), "box")]], id="insurance")
T.add(W(s, "फरवरी"), "bars", map="musandam", filter=F_BG, cam=cam(56.4, 26.5, 1.2, 25), src="S&P Global Platts",
      header=dict(text="Hormuz से रोज़ गुज़रने वाले जहाज़", t=W(s, "फरवरी")),
      items=[dict(name="फ़रवरी (औसत)", v=135, t=W(s, "135"), color="#f6f2e8"), dict(name="3 मार्च", v=7, t=W(s, "सात"), color="#c53636")], id="bars_135_7", sfx="boom_small")
T.add(W(s, "गल्फ"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(52, 27, 9, 44, -6), cam(52.6, 26.9, 8, 48, 6)), src="IMO",
      pins=[dict(lon=lo, lat=la, icon="anchor", t=W(s, "1,000") + i * .12, scale=.7) for i, (lo, la) in enumerate(
          [(50.6, 26.9), (51.4, 25.9), (52.2, 25.4), (53.3, 25.6), (54.5, 25.4), (55.1, 25.9), (49.9, 27.5), (51.2, 27.4), (52.8, 26.6), (54.0, 26.3)])],
      labels=[dict(text="≈ 1,000 जहाज़ फँसे", x=700, y=170, t=W(s, "1,000"), cls="light", size=50), dict(text="≈ 20,000 नाविक", x=1300, y=170, t=W(s, "20,000"), cls="red", size=50)], id="stranded")
T.add(W(s, "ब्रेंट"), "climax", map="gulf", filter=F_DARK, cam=cam(52, 27, 10, 30), wash="charcoal", top="Brent · युद्ध से ठीक पहले",
      big="$71", tBig=W(s, "71"), src="EIA", id="brent71")
T.add(W(s, "अप्रैल"), "climax", map="gulf", filter=F_DARK, cam=cam(52, 27, 9, 34), wash="climax", top="अप्रैल की शुरुआत",
      big="$138", tBig=W(s, "138"), red="2008 के बाद सबसे ऊँचा", tRed=W(s, "2008"), src="EIA (Brent spot, 7 अप्रैल 2026)", id="brent138", sfx="boom")
T.add(W(s, "कई"), "split", **photo("reserves"), cap="तेल भंडार · storage tanks", map="gulf", filter=F_BG, cam=cam(52, 27, 9, 30), wash="navy", pos="50% 60%",
      copy=[[tok("कई देशों ने खोले", W(s, "देशों"))], [tok("आपातकालीन", W(s, "आपातकालीन"), "box")], [tok("तेल भंडार", W(s, "भंडार"), "dbox")]], id="reserves")
chapter("ch5", 5, "बंद दरवाज़ा", "musandam", mv(cam(56.35, 26.55, 1.2, 44, -6), cam(56.38, 26.55, 1.05, 48, 4)), filt=F_DARK)

# =====================================================================================
# S10 — MINES, CEASEFIRE, BLOCKADES
# =====================================================================================
s = "s10"
MINES = [(56.55, 26.5), (56.7, 26.3), (56.35, 26.62), (56.1, 26.6), (56.85, 26.1), (56.45, 26.45), (56.62, 26.2), (56.2, 26.7)]
T.add(W(s, "मार्च"), "sat", map="musandam", filter=F_DARK, cam=mv(cam(56.45, 26.45, 1.0, 46, -6), cam(56.45, 26.45, .85, 50, 6)),
      lines=lanes(0, .1, 2.6), caption=dict(k="मार्च 2026", text="strait में समुद्री mines", t=W(s, "समुद्री")),
      pins=[dict(lon=lo, lat=la, icon="mine", t=W(s, "माइंस") + i * .15, scale=.75) for i, (lo, la) in enumerate(MINES[:6])], id="mines")
T.add(W(s, "19"), "timeline", d0=14, d1=48, ticks=[dict(d=d, label=l) for d, l in [(15, "15 मार्च"), (22, "22 मार्च"), (29, "29 मार्च"), (36, "5 अप्रैल"), (43, "12 अप्रैल")]],
      events=[dict(d=19, date="19 MAR", label="US हवाई अभियान", t=W(s, "19"), up=True),
              dict(d=39, date="8 APR", label="युद्धविराम", t=W(s, "8"), color="#3f7d4e", up=True),
              dict(d=42.5, date="11–12 APR", label="Pakistan में बातचीत नाकाम", t=W(s, "पाकिस्तान"), up=False, len=120),
              dict(d=44, date="13 APR", label="US नौसैनिक नाकेबंदी", t=W(s, "13"), up=True, len=300)], id="tl_spring")
T.add(W(s, "अब"), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(56.6, 26.3, 3.2, 44, -6), cam(56.7, 26.2, 2.8, 48, 6)),
      lines=lanes(0, .1, 3.0) + [dict(pts=[[56.12, 26.95], [56.42, 26.25]], t=W(s, "दो", 1), d=.5, color="red", w=8),
                                 dict(pts=[[57.2, 27.0], [57.6, 26.0], [58.2, 25.0], [59.2, 24.3]], t=W(s, "अमेरिका", 3), d=1.0, color="blue", w=7, dashed=True)],
      labels=[dict(text="ईरान रोकता: बाहर के जहाज़", x=560, y=330, t=W(s, "ईरान", 4), cls="red", size=42),
              dict(text="America रोकता: ईरान के जहाज़", x=1400, y=860, t=W(s, "अमेरिका", 3), cls="blue", size=42)],
      header=dict(text="एक strait, दो नाकेबंदियाँ", t=W(s, "दो", 1)), id="two_blockades")
T.add(W(s, "17"), "timeline", d0=104, d1=140, ticks=[dict(d=d, label=l) for d, l in [(106, "15 जून"), (113, "22 जून"), (120, "29 जून"), (127, "6 जुलाई"), (134, "13 जुलाई")]],
      events=[dict(d=109, date="17 JUN", label="US–ईरान समझौता", t=W(s, "17"), color="#3f7d4e", up=True),
              dict(d=110, date="18 JUN", label="नाकेबंदी हटी", t=W(s, "नाकेबंदी", 3), color="#3f7d4e", up=False, len=120),
              dict(d=130, date="8 JUL", label="जहाज़ों पर फिर हमले", t=W(s, "8", 2), up=True),
              dict(d=136, date="14 JUL", label="US नाकेबंदी लौटी", t=W(s, "14"), up=False, len=120)], id="tl_summer")

# =====================================================================================
# S11 — GRINDING MONTHS
# =====================================================================================
s = "s11"
import random
random.seed(7)
MINE_DOTS = [dict(lon=lo + random.uniform(-.05, .05), lat=la + random.uniform(-.05, .05), r=7, t=W(s, "100") + random.uniform(0, 1.2), color="red", dashed=False, w=3)
             for lo, la in [p for p in LANE_MID for _ in range(3)] + [(56.6, 26.5), (56.3, 26.7), (56.8, 26.15), (56.1, 26.55), (56.5, 26.35), (56.9, 25.95)] * 2]
T.add(W(s, "अगस्त"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.45, 26.45, 1.05, 42, -6), cam(56.45, 26.45, .9, 46, 6)),
      lines=lanes(W(s, "lens") - .2, 1.0, 3.0), rings=MINE_DOTS, src="अमेरिकी अधिकारी (25 अगस्त 2026)",
      caption=dict(k="अगस्त", text="drones ने ढूँढीं 100+ संदिग्ध mines", t=W(s, "100")), id="mines100")
T.add(W(s, "सितंबर"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(44, 25.5, 14, 40, -4), cam(45, 25.2, 12, 44, 6)),
      lines=[dict(pts=EW_PIPE, t=W(s, "pipeline") - .3, d=1.2, color="yellow", w=4)],
      pins=[dict(lon=45.0, lat=24.6, icon="fire", label="drone हमला", cls="red", t=W(s, "drone", 2))],
      caption=dict(k="सितंबर", text="लड़ाई फिर तेज़", t=W(s, "सितंबर") + .2), id="sept_pipeline")
T.add(W(s, "अक्टूबर"), "climax", map="gulf", filter=F_DARK, cam=cam(52, 27, 10, 30), wash="climax", top="अक्टूबर · तुरंत डिलीवरी वाला तेल (Dated Brent)",
      big="$150+", tBig=W(s, "150"), red="प्रति barrel", tRed=W(s, "barrel"), src="LSEG डेटा, Seoul Economic Daily (13 अक्टूबर 2026)", id="dated150", sfx="boom")
T.add(W(s, "अब"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.45, 26.45, 1.1, 44, -6), cam(56.45, 26.45, .95, 48, 6)),
      lines=lanes(0, .1, 3.0), ships=ships_lanes(5, .012, color="#bfdbfe"),
      pins=[dict(lon=56.6, lat=26.35, icon="ship", label="US Navy escort", cls="", t=W(s, "Navy", 2))],
      caption=dict(k="दिसंबर 2026", text="US Navy की निगरानी में आवाजाही", t=W(s, "दिसंबर")),
      labels=[dict(text="नवंबर: Gulf निर्यात ≈ 2025 का 88%", x=960, y=170, t=W(s, "निर्यात"), cls="light", size=42)], src="CENTCOM · Goldman Sachs via Reuters", id="escorts")
T.add(W(s, "लेकिन"), "sat", map="hormuz", filter=F_DARK, cam=mv(cam(57.3, 25.9, 2.6, 44, -8), cam(57.2, 26.0, 2.2, 48, 4)),
      pins=[dict(lon=57.35, lat=26.05, icon="fire", label="tanker", cls="red", t=W(s, "दो", 1)), dict(lon=57.55, lat=25.8, icon="fire", label="tanker", cls="red", t=W(s, "दो", 1) + .3),
            dict(lon=57.45, lat=25.95, icon="mine", t=W(s, "mines", 2), scale=.8)],
      caption=dict(k="दिसंबर", text="strait के पूर्व में mines से टक्कर (IRGC का दावा)", t=W(s, "पूर्व")), id="dec_mines")
T.add(W(s, "रास्ता"), "climax", map="musandam", filter=F_DARK, cam=cam(56.4, 26.5, 1.1, 36), wash="climax", top="रास्ता खुला है…",
      big="पर सुरक्षित नहीं", bigHi=True, tBig=W(s, "पर") - .05, id="open_unsafe", sfx="boom_small")
chapter("ch6", 6, "भारत पर असर", "india", mv(cam(72, 20, 22, 36, -6), cam(73, 20, 19, 40, 4)))

# =====================================================================================
# S12 — INDIA
# =====================================================================================
s = "s12"
T.add(W(s, "अब"), "sat", map="india", filter=F_SAT, cam=mv(cam(74, 21, 26, 20, 0), cam(74, 21, 22, 28, 0)),
      fills=[dict(name="India", color="#f97316", alpha=.42, t=W(s, "भारत", 1))], labels=[dict(text="भारत", lon=79, lat=23, t=W(s, "भारत", 1), size=60)], id="india_open")
T.add(W(s, "भारत", 2), "donut", map="india", filter=F_BG, cam=cam(74, 21, 24, 20), src="PPAC (भारत सरकार)",
      items=[dict(pct=85, color="#f59e0b", t=W(s, "85"))],
      copy=[[tok("भारत का", W(s, "भारत", 2)), tok("कच्चा तेल", W(s, "कच्चा"), "box")], [tok("85%", W(s, "85"), "big")], [tok("आयात", W(s, "बाहर"), "dbox")]], id="donut_85")
T.add(W(s, "उसका"), "sat", map="india", filter=F_MONO, cam=mv(cam(59, 24.5, 28, 26, -6), cam(61, 24, 26, 30, 4)),
      lines=[dict(pts=[list(BASRA), [50.5, 28.0], [53, 26.9], [55.6, 26.37], [56.5, 26.5]] + TO_INDIA[1:], t=W(s, "इराक"), d=1.6, color="white", w=3),
             dict(pts=[list(RAS_TANURA), [52.5, 26.7], [55.6, 26.37], [56.5, 26.5]] + TO_MUMBAI[1:], t=W(s, "सऊदी"), d=1.6, color="white", w=3),
             dict(pts=[[54.4, 24.6], [55.6, 26.2], [56.5, 26.5]] + TO_INDIA[1:], t=W(s, "UAE"), d=1.4, color="white", w=3),
             dict(pts=[list(KUWAIT), [50.0, 28.3], [53, 26.9], [55.6, 26.37], [56.5, 26.5]] + TO_MUMBAI[1:], t=W(s, "कुवैत"), d=1.6, color="white", w=3)],
      pins=[dict(lon=BASRA[0], lat=BASRA[1], label="इराक", cls="dark", t=W(s, "इराक")), dict(lon=RAS_TANURA[0], lat=RAS_TANURA[1], label="सऊदी", cls="dark", t=W(s, "सऊदी")),
            dict(lon=54.4, lat=24.4, label="UAE", cls="dark", t=W(s, "UAE")), dict(lon=KUWAIT[0], lat=KUWAIT[1], label="कुवैत", cls="dark", t=W(s, "कुवैत")),
            dict(lon=JAMNAGAR[0], lat=JAMNAGAR[1], label="Jamnagar", icon="oil", cls="amber", t=W(s, "इसी")), dict(lon=MUMBAI[0], lat=MUMBAI[1], label="Mumbai", icon="city", cls="amber", t=W(s, "इसी") + .2)],
      rings=[dict(lon=56.4, lat=26.5, r=40, t=W(s, "रास्ते"), color="red", pulse=True)], id="india_routes")
T.add(W(s, "लेकिन", 1), "split", **photo("lpg2"), cap="LPG cylinders · रसोई गैस", pos="62% 80%", kb=[1.25, 1.4], map="india", filter=F_BG, cam=cam(76, 22, 20, 25), wash="crimson",
      copy=[[tok("सबसे नाज़ुक कड़ी", W(s, "नाजुक"))], [tok("रसोई गैस", W(s, "रसोई"), "big")]], id="lpg_weak")
T.add(W(s, "भारत", 3), "donut", map="india", filter=F_BG, cam=cam(76, 22, 20, 20), src="उद्योग आँकड़े (2025-26)",
      items=[dict(pct=60, color="#c53636", t=W(s, "60", 1))],
      copy=[[tok("LPG का", W(s, "LPG")), tok("≈ 60%", W(s, "60", 1), "box")], [tok("आयात", W(s, "आयात", 1), "dbox")]], id="donut_lpg60")
T.add(W(s, "और", 3), "donut", map="hormuz", filter=F_BG, cam=cam(56.4, 26.4, 3, 20), src="Business Today / Wikipedia",
      items=[dict(pct=90, color="#f5d142", t=W(s, "90"))],
      copy=[[tok("युद्ध से पहले", W(s, "युद्ध"))], [tok("उस आयात का", W(s, "उस", 2))], [tok("≈ 90%", W(s, "90"), "big")], [tok("Hormuz से", W(s, "Hormuz"), "box")]], id="donut_lpg90", sfx="boom_small")
T.add(W(s, "7"), "climax", map="india", filter=F_DARK, cam=cam(77, 28, 10, 30), wash="climax", top="7 मार्च · दिल्ली · घरेलू cylinder (14.2 kg)",
      big="₹913", tBig=W(s, "913"), sub="+₹60", tSub=W(s, "60", 2), src="Business Today", id="rs913", sfx="boom_small")
T.add(W(s, "कई"), "split", **photo("lpg2"), cap="Mehsana, Gujarat · 2026", map="india", filter=F_BG, cam=cam(77, 28, 10, 30), wash="charcoal", pos="50% 40%",
      copy=[[tok("कई जगह", W(s, "कई"))], [tok("cylinder की कमी", W(s, "कमी"), "box")], [tok("लंबी कतारें", W(s, "कतारें"), "dbox")]], id="queues")
T.add(W(s, "अप्रैल"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.4, 26.55, 1.05, 44, -6), cam(56.42, 26.55, .95, 48, 4)),
      lines=lanes(0, .1, 3.0),
      pins=[dict(lon=56.6, lat=26.35, icon="ship", label="भारतीय जहाज़", cls="amber", t=W(s, "भारतीय", 1)), dict(lon=56.25, lat=26.6, icon="ship", label="भारतीय जहाज़", cls="amber", t=W(s, "भारतीय", 1) + .3)],
      rings=[dict(lon=56.6, lat=26.35, r=28, t=W(s, "गोलियां"), color="red", pulse=True), dict(lon=56.25, lat=26.6, r=28, t=W(s, "गोलियां") + .2, color="red", pulse=True)],
      labels=[dict(text="ईरान: “अनजाने में”", x=560, y=170, t=W(s, "अनजाने"), cls="light", size=42), dict(text="भारत ने राजदूत तलब किया", x=1360, y=170, t=W(s, "राजदूत"), cls="red", size=42)],
      caption=dict(k="अप्रैल", text="भारतीय जहाज़ों पर गोलीबारी", t=W(s, "गोलियां")), id="india_ships_fired")
T.add(W(s, "जून"), "sat", map="hormuz", filter=F_DARK, cam=mv(cam(57.8, 25.0, 3.0, 44, -6), cam(57.7, 25.1, 2.6, 48, 4)),
      pins=[dict(lon=57.9, lat=24.9, icon="fire", label="tanker पर US हमला", cls="red", t=W(s, "अमेरिकी"))],
      labels=[dict(text="कम से कम 3 भारतीय नाविकों की मौत", x=960, y=170, t=W(s, "तीन"), cls="red", size=48)],
      caption=dict(k="जून", text="Oman के पास", t=W(s, "ओमान")), id="sailors")
T.add(W(s, "नवंबर"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.4, 26.55, 1.0, 46, -4), cam(56.42, 26.55, .9, 50, 6)),
      lines=lanes(0, .1, 3.0), ships=[dict(pts=LANE_OUT, n=3, speed=.012, size=11, color="#fdba74"), dict(pts=LANE_IN, n=3, speed=.011, size=11, color="#86efac", off=.2)],
      caption=dict(k="4 नवंबर", text="भारतीय जहाज़ों को छूट का एलान", t=W(s, "भारतीय", 3)), id="india_exempt")
T.add(W(s, "यानी"), "climax", map="india", filter=F_DARK, cam=cam(78, 22, 20, 30), wash="climax", top="भारत इस जंग में शामिल नहीं था…",
      big="क़ीमत हर घर ने चुकाई", bigHi=True, tBig=W(s, "पर", 4), id="india_price", sfx="boom_small")
chapter("ch7", 7, "दूसरा रास्ता?", "gulf", mv(cam(46, 25.5, 16, 38, -6), cam(47, 25.5, 14, 42, 4)))

# =====================================================================================
# S13 — BYPASS
# =====================================================================================
s = "s13"
T.add(W(s, "तो"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(48, 25.5, 20, 20, 0), cam(48, 25.5, 17, 30, 0)),
      header=dict(text="Hormuz से बचने का रास्ता?", t=W(s, "Hormuz")),
      labels=[dict(text="है… लेकिन छोटा", x=960, y=920, t=W(s, "है", 2), cls="light", size=52)], id="bypass_q")
T.add(W(s, "सऊदी"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(44, 24.6, 18, 30, -4), cam(44, 24.5, 16.5, 34, 4)),
      lines=[dict(pts=EW_PIPE, t=W(s, "East-West"), d=4.0, color="yellow", w=5)],
      pins=[dict(lon=ABQAIQ[0], lat=ABQAIQ[1], icon="oil", label="पूर्वी तेल क्षेत्र", cls="dark", t=W(s, "पूर्व")),
            dict(lon=YANBU[0], lat=YANBU[1], icon="ship", label="Yanbu · Red Sea", cls="amber", t=W(s, "Yanbu"))],
      header=dict(text="East-West pipeline", t=W(s, "East-West")), id="ew_pipe")
T.add(W(s, "UAE"), "sat", map="hormuz", filter=F_SAT, cam=mv(cam(55.1, 24.5, 4.4, 28, -6), cam(55.2, 24.5, 4.0, 32, 6)),
      lines=[dict(pts=ADCOP, t=W(s, "Habshan"), d=1.6, color="yellow", w=5)],
      pins=[dict(lon=HABSHAN[0], lat=HABSHAN[1], icon="oil", label="Habshan", cls="dark", t=W(s, "Habshan")),
            dict(lon=FUJAIRAH[0], lat=FUJAIRAH[1], icon="ship", label="Fujairah", cls="amber", t=W(s, "Fujairah"))],
      labels=[dict(text="Hormuz के बाहर →", x=1100, y=230, t=W(s, "बाहर"), cls="light", size=44)], id="adcop")
T.add(W(s, "लेकिन", 2), "bars", map="gulf", filter=F_BG, cam=cam(50, 25, 12, 25), src="EIA (अनुमान)",
      header=dict(text="रोज़ कितना तेल? (barrel)", t=W(s, "लेकिन", 2)), max=20,
      items=[dict(name="pipelines की ख़ाली क्षमता", v=2.6, label="26 लाख", t=W(s, "26"), color="#f5d142"),
             dict(name="Hormuz से रोज़", v=20, label="2 करोड़", t=W(s, "दो"), color="#c53636")], id="bars_bypass")
T.add(W(s, "और"), "sat", map="gulf", filter=F_SAT, cam=mv(cam(41, 14.5, 11, 30, -6), cam(42, 14, 10, 36, 4)),
      fills=[dict(name="Yemen", color="#c53636", alpha=.25, t=W(s, "Yemen"))],
      pins=[dict(lon=43.3, lat=12.7, label="Bab el-Mandeb", cls="dark", t=W(s, "Red", 2)),
            dict(lon=41.6, lat=15.0, icon="fire", label="Houthi हमले", cls="red", t=W(s, "Houthi"))],
      labels=[dict(text="Red Sea भी सुरक्षित नहीं", x=960, y=170, t=W(s, "सुरक्षित"), cls="red", size=48)], id="red_sea")
T.add(W(s, "Kuwait"), "paper", relief="relief_me", cam=mv(pcam(51.5, 27.2, 1.35), pcam(52.8, 26.8, 1.5)),
      highlights=[dict(name="Kuwait", color="#c53636", t=W(s, "Kuwait")), dict(name="Qatar", color="#c53636", t=W(s, "Qatar")), dict(name="Bahrain", color="#c53636", t=W(s, "Bahrain"))],
      labels=[dict(text="कुवैत", lon=47.4, lat=29.6, t=W(s, "Kuwait"), size=36), dict(text="क़तर", lon=51.1, lat=25.1, t=W(s, "Qatar"), size=36),
              dict(text="बहरीन", lon=50.1, lat=26.5, t=W(s, "Bahrain"), size=30), dict(text="कोई pipeline नहीं", x=960, y=150, t=W(s, "pipeline", 4), cls="red", size=50),
              dict(text="एक ही दरवाज़ा", lon=56.8, lat=25.6, t=W(s, "दरवाजे"), cls="", size=40)],
      rings=[dict(lon=56.4, lat=26.5, r=55, t=W(s, "दरवाजे"), color="red", pulse=True)], id="no_pipeline")
chapter("ch8", 8, "आगे क्या", "hormuz", mv(cam(56.3, 26.5, 3.0, 44, -8), cam(56.4, 26.5, 2.7, 48, 6)))

# =====================================================================================
# S14 — CLOSE
# =====================================================================================
s = "s14"
T.add(W(s, "39"), "climax", map="musandam", filter=F_DARK, cam=cam(56.35, 26.6, 1.1, 36), wash="climax", top="Strait of Hormuz",
      big="39 किमी", bigHi=True, tBig=W(s, "39"), id="close39", sfx="boom_small")
T.add(W(s, "दो"), "sat", map="musandam", filter=F_SAT, cam=mv(cam(56.4, 26.55, 1.0, 46, -8), cam(56.42, 26.55, .9, 50, 4)),
      lines=lanes(W(s, "lanes") - .1, 1.0, 3.4), ships=ships_lanes(6, .012),
      labels=[dict(text="दो lanes · हर एक ≈ 4 किमी", x=960, y=170, t=W(s, "चार"), cls="light", size=48)], id="close_lanes")
T.add(W(s, "और", 1), "sat", map="asia", filter=F_MONO, cam=mv(cam(88, 22, 100, 6, 0), cam(86, 22, 92, 12, 0)),
      lines=[dict(pts=TO_CHINA, t=W(s, "दुनिया", 1) - .3, d=1.0, color="white", w=3), dict(pts=TO_INDIA, t=W(s, "दुनिया", 1) - .2, d=.6, color="yellow", w=3),
             dict(pts=TO_JAPAN, t=W(s, "दुनिया", 1), d=.6, color="white", w=3), dict(pts=TO_KOREA, t=W(s, "दुनिया", 1), d=.6, color="white", w=3),
             dict(pts=TO_EUROPE, t=W(s, "ऊर्जा") - .2, d=.8, color="white", w=3)],
      labels=[dict(text="दुनिया की ऊर्जा", x=960, y=170, t=W(s, "ऊर्जा"), size=50)], id="world_energy")
T.add(W(s, "2026"), "climax", map="hormuz", filter=F_DARK, cam=cam(56.4, 26.5, 3, 30), wash="climax", big="2026", tBig=W(s, "2026"),
      red="धमकी अब सिर्फ़ धमकी नहीं", tRed=W(s, "धमकी", 2), id="close2026")
T.add(W(s, "यह"), "split", **photo("lpg2"), cap="Mehsana, Gujarat · 2026 में cylinder की कतार", pos="50% 60%", map="hormuz", filter=F_BG, cam=cam(56.4, 26.5, 3, 30), wash="crimson",
      copy=[[tok("रास्ता बंद", W(s, "बंद", 1), "box")], [tok("→ तेल का बाज़ार", W(s, "बाजार"), "dbox")], [tok("→ आपकी रसोई", W(s, "रसोई"), "box")]], id="market_kitchen")
T.add(W(s, "इसीलिए"), "sat", map="asia", filter=F_SAT, cam=mv(cam(85, 28, 100, 6, 0), cam(84, 28, 94, 12, 0)),
      pins=[dict(lon=77.2, lat=28.6, label="भारत", cls="amber", t=W(s, "भारत")), dict(lon=116.4, lat=39.9, label="China", cls="red", t=W(s, "China")),
            dict(lon=139.7, lat=35.7, label="Japan", t=W(s, "Japan"))],
      labels=[dict(text="Europe ←", x=170, y=330, t=W(s, "Europe"), cls="", size=42),
              dict(text="नए रास्ते · बड़े भंडार · नई ऊर्जा", x=960, y=920, t=W(s, "नए"), cls="light", size=46)], id="alternatives")
T.add(W(s, "लेकिन"), "paper", relief="relief_world", cam=mv(pcam(60, 25, .95), pcam(56.4, 26.5, 4.6), W(s, "लेकिन"), W(s, "लकीर")),
      highlights=[dict(name="Iran", color="#c96c4c", t=W(s, "लेकिन")), dict(name="Oman", color="#91ad61", t=W(s, "लेकिन"))],
      lines=[dict(pts=LANE_MID, t=W(s, "नीली"), d=.8, color="blue", w=9)],
      rings=[dict(lon=56.4, lat=26.5, r=60, t=W(s, "खतरनाक"), color="red", pulse=True)],
      labels=[dict(text="एक छोटी सी नीली लकीर", x=960, y=150, t=W(s, "नीली"), size=50)], id="blue_line")
T.add(W(s, "Strait"), "sat", map="hormuz", filter="saturate(1.1) contrast(1.08) brightness(.9)", cam=mv(cam(56.2, 26.5, 2.8, 46, -20), cam(56.4, 26.5, 2.3, 52, 14)),
      lines=lanes(0, .1, 3.0), ships=ships_lanes(6, .012),
      header=dict(text="Strait of Hormuz", t=W(s, "Strait")),
      labels=[dict(text="जहाँ भूगोल, राजनीति बन जाता है", x=960, y=930, t=W(s, "जहां"), cls="light", size=50)], id="final_orbit")
b = B("end")
T.add(b["start"], "card", kind="end", title="Strait of Hormuz",
      sub="स्रोत: EIA · IEA · S&P Global Platts · Reuters · Wikipedia<br/>Imagery: Esri, Maxar, Earthstar Geographics · Photos: Wikimedia Commons",
      map="hormuz", filter="saturate(.8) brightness(.5)", cam=mv(cam(56.4, 26.5, 2.6, 50, 14), cam(56.4, 26.5, 2.4, 54, 24)), fadeEnd=False, id="end", sfx="title")

data = T.write(AUD["total"])
