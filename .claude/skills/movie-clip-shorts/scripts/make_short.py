#!/usr/bin/env python3
"""Render one movie-clip Short in the "fact card" layout.

Layout (1080x1920, pure black):
  profile header (round avatar + bold name + verified badge, grey @handle)
  YELLOW condensed ALL-CAPS headline (Anton)
  white centered body caption (Inter SemiBold), 3-6 lines
  the movie clip, full width, cover-cropped into a box that ends at y=1535
  black below (platform UI lives there)

Usage:
  py -3.12 make_short.py job.json [--profile profile.json] [--overwrite]
  py -3.12 make_short.py job.json --still        # layout check only: one PNG, no video

Job JSON keys: source, start (seconds or "hh:mm:ss.ms"), duration (default 5),
headline, body, output, optional: focus_x / focus_y (0..1, crop centre),
zoom (>=1), crop_bars ("auto" | false | "w:h:x:y"), fps ("source" or number),
segments: [{start, end | duration, source?, focus_x?, focus_y?, zoom?, crop_bars?}, ...]
  = a small edit: the shots play in order with hard cuts (replaces start/duration),
music, music_start (s into the song), music_drop (song second of the drop, or "auto": the song is
  started so the drop lands on the cut to the last shot; drop_at = another second in the Short),
  music_lufs, movie_lufs,
audio: "no_music" (default with music: the film's score removed, speech + sound effects kept -
         needs split_sound.py --setup, else falls back to "auto")
       | "auto" (voices only if someone speaks, else song only) | "voice" (voices only)
       | "original" (full movie sound, only for clips without music) | "mute" (song only),
gain_db, title, description.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
FONTS = ASSETS / "fonts"
EMOJI_DIR = ASSETS / "emoji"
W, H = 1080, 1920
BLACK = (0, 0, 0)
YELLOW = (255, 240, 0)          # sampled from the reference: (248-255, 240-247, 0)
WHITE = (255, 255, 255)
HANDLE_GREY = (180, 180, 180)   # sampled: 176-183
CLIP_BOTTOM = 1535              # measured: 1527-1542 on every top Short
CLIP_TOP_MIN, CLIP_TOP_MAX = 815, 862   # measured range of the clip's top edge
TARGET_LUFS = -14.0                 # YouTube Shorts playback level
VOICE_MODEL = "Kim_Vocal_2.onnx"     # audio-separator model that keeps the voices of a film mix
LAYOUT = features.check("raqm") and ImageFont.Layout.RAQM or ImageFont.Layout.BASIC


def font(name, size):
    p = Path(name) if Path(name).is_absolute() else FONTS / name
    return ImageFont.truetype(str(p), int(round(size)), layout_engine=LAYOUT)


# ---------------------------------------------------------------- emoji
EMOJI_RE = re.compile(
    "(?:[\U0001F1E6-\U0001F1FF]{2})|"
    "(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF]"
    "[\uFE0F\U0001F3FB-\U0001F3FF]*(?:\u200D[\U0001F300-\U0001FAFF\u2600-\u27BF][\uFE0F\U0001F3FB-\U0001F3FF]*)*)")


def emoji_image(seq):
    cps = [f"{ord(c):x}" for c in seq]
    names = ["-".join(cps), "-".join(c for c in cps if c != "fe0f")]
    for n in names:
        p = EMOJI_DIR / f"{n}.png"
        if p.exists():
            return Image.open(p).convert("RGBA")
    for n in names:  # fetch once from Twemoji (CC-BY 4.0) and cache
        url = f"https://cdn.jsdelivr.net/gh/jdecked/twemoji@15.1.0/assets/72x72/{n}.png"
        try:
            data = urllib.request.urlopen(url, timeout=15).read()
            p = EMOJI_DIR / f"{n}.png"
            p.write_bytes(data)
            return Image.open(p).convert("RGBA")
        except Exception:
            pass
    print(f"  ! emoji {seq!r} not found, dropped", file=sys.stderr)
    return None


def tokenize(text):
    """-> list of words; each word = list of ('t', str) / ('e', seq) pieces."""
    words = []
    for raw in text.split():
        pieces, pos = [], 0
        for m in EMOJI_RE.finditer(raw):
            if m.start() > pos:
                pieces.append(("t", raw[pos:m.start()]))
            pieces.append(("e", m.group(0)))
            pos = m.end()
        if pos < len(raw):
            pieces.append(("t", raw[pos:]))
        words.append(pieces)
    return words


def piece_w(p, f, size):
    return f.getlength(p[1]) if p[0] == "t" else size * 1.08


def word_w(word, f, size):
    return sum(piece_w(p, f, size) for p in word)


def wrap(words, f, size, maxw):
    space = f.getlength(" ")
    lines, cur, cw = [], [], 0
    for w in words:
        ww = word_w(w, f, size)
        if cur and cw + space + ww > maxw:
            lines.append(cur); cur, cw = [w], ww
        else:
            cw = cw + space + ww if cur else ww
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def draw_line(img, d, line, f, size, cx, baseline, color):
    space = f.getlength(" ")
    total = sum(word_w(w, f, size) for w in line) + space * (len(line) - 1)
    x = cx - total / 2
    for i, w in enumerate(line):
        for p in w:
            if p[0] == "t":
                d.text((x, baseline), p[1], font=f, fill=color, anchor="ls")
            else:
                em = emoji_image(p[1])
                if em is not None:
                    s = int(round(size * 0.98))
                    em = em.resize((s, s), Image.LANCZOS)
                    img.alpha_composite(em, (int(round(x + size * 0.05)), int(round(baseline - s * 0.86))))
            x += piece_w(p, f, size)
        x += space


# ---------------------------------------------------------------- header pieces
def default_avatar(size):
    ss = 4
    S = size * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=(58, 59, 62, 255))
    fg = (176, 179, 184, 255)
    r = S * 0.19
    d.ellipse((S / 2 - r, S * 0.40 - r, S / 2 + r, S * 0.40 + r), fill=fg)
    d.ellipse((S * 0.18, S * 0.66, S * 0.82, S * 1.22), fill=fg)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S - 1, S - 1), fill=255)
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (S, S), 0), mask))
    return im.resize((size, size), Image.LANCZOS)


def avatar_image(path, size):
    if not path or not Path(path).exists():
        return default_avatar(size)
    src = Image.open(path).convert("RGBA")
    s = min(src.size)
    src = src.crop(((src.width - s) // 2, (src.height - s) // 2, (src.width - s) // 2 + s, (src.height - s) // 2 + s))
    ss = 4
    big = src.resize((size * ss, size * ss), Image.LANCZOS)
    mask = Image.new("L", big.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, big.width - 1, big.height - 1), fill=255)
    big.putalpha(mask)
    return big.resize((size, size), Image.LANCZOS)


def verified_badge(size):
    """White scalloped rosette with a black tick (as on the reference)."""
    ss = 6
    S = size * ss
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    pts = []
    for i in range(360):
        a = math.radians(i)
        r = S * 0.5 * (0.90 + 0.10 * math.cos(8 * a))
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=(255, 255, 255, 255))
    lw = S * 0.11
    d.line([(S * 0.29, S * 0.52), (S * 0.44, S * 0.66), (S * 0.72, S * 0.37)], fill=(0, 0, 0, 255), width=int(lw), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- layout
HEADERS = {"big": dict(top=168, d=126), "small": dict(top=180, d=90)}


def layout(job, prof, header="big", cap_max=120, body_size=56, pitch_k=1.22, gap_hb=68, gap_bc=24):
    """Returns (list of draw ops, clip_top)."""
    hd = HEADERS[header]
    top, D = hd["top"], hd["d"]
    ops = []
    # header
    nsz, hsz = D * 0.40, D * 0.38
    fn, fh = font("InterDisplay-Bold.ttf", nsz), font("InterDisplay-Regular.ttf", hsz)
    name, handle = prof.get("name", "Your Channel"), prof.get("handle", "@yourchannel")
    if handle and not handle.startswith("@"):
        handle = "@" + handle
    bsz = int(round(nsz * 0.86)) if prof.get("verified", True) else 0
    gap = D * 0.17
    nw = fn.getlength(name) + (bsz + nsz * 0.16 if bsz else 0)
    tw = max(nw, fh.getlength(handle))
    x0 = (W - (D + gap + tw)) / 2
    tx = x0 + D + gap
    nb = top + D * 0.47
    ops.append(("avatar", (int(round(x0)), top), D))
    ops.append(("text", (tx, nb), name, fn, WHITE))
    if bsz:
        cap = fn.getbbox("H", anchor="ls")
        cy = nb + (cap[1] + cap[3]) / 2
        ops.append(("badge", (int(round(tx + fn.getlength(name) + nsz * 0.16)), int(round(cy - bsz / 2))), bsz))
    ops.append(("text", (tx, top + D * 0.86), handle, fh, HANDLE_GREY))
    y = top + D
    # headline (Anton, ALL CAPS, fit width)
    head = job["headline"].strip().upper()
    probe = font("Anton-Regular.ttf", 100)
    capr = -probe.getbbox("H", anchor="ls")[1] / 100.0
    size = cap_max / capr
    maxw = 905
    hl = [head]
    if probe.getlength(head) * size / 100 > maxw:
        size = max(maxw * 100 / probe.getlength(head), 70 / capr)
        if probe.getlength(head) * size / 100 > maxw:   # still too wide: two lines
            words = head.split()
            best = min(range(1, len(words)), key=lambda k: abs(probe.getlength(" ".join(words[:k])) - probe.getlength(" ".join(words[k:]))))
            hl = [" ".join(words[:best]), " ".join(words[best:])]
            size = min(cap_max / capr, maxw * 100 / max(probe.getlength(s) for s in hl))
    fhd = font("Anton-Regular.ttf", size)
    cap_h = capr * size
    y += 74 if header == "big" else 62
    for i, s in enumerate(hl):
        base = y + cap_h
        ops.append(("ctext", (W / 2, base), s, fhd, YELLOW))
        y = base + (cap_h * 0.22 if i < len(hl) - 1 else 0)
    # body
    fb = font("InterDisplay-Bold.ttf", body_size)
    lines = wrap(tokenize(job["body"].strip()), fb, body_size, 970)
    pitch = body_size * pitch_k
    y += gap_hb
    base = y + body_size * 0.76
    for ln in lines:
        ops.append(("line", ln, fb, body_size, base))
        base += pitch
    last_bottom = base - pitch + body_size * 0.22
    clip_top = int(round(last_bottom + gap_bc))
    return ops, clip_top, len(lines)


def fit_layout(job, prof):
    tries = [
        dict(header="big"),
        dict(header="big", body_size=53, gap_hb=60),
        dict(header="small", body_size=53, gap_hb=56),
        dict(header="small", cap_max=104, body_size=50, gap_hb=50, pitch_k=1.26),
        dict(header="small", cap_max=96, body_size=48, gap_hb=46, pitch_k=1.26),
        dict(header="small", cap_max=88, body_size=45, gap_hb=42, pitch_k=1.26),
        dict(header="small", cap_max=80, body_size=42, gap_hb=38, pitch_k=1.24),
    ]
    for t in tries:
        ops, ct, n = layout(job, prof, **t)
        if ct <= CLIP_TOP_MAX:
            break
    else:
        print(f"  ! caption too long: clip starts at y={ct}. Shorten the body (aim for 25-40 words).", file=sys.stderr)
    shift = 0
    if ct < CLIP_TOP_MIN:  # short text: push the text block down a little (reference never starts higher than ~165)
        shift = min(CLIP_TOP_MIN - ct, 60)
    return ops, ct + shift, shift, n, t


def render_card(ops, shift, prof):
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    for op in ops:
        k = op[0]
        if k == "avatar":
            (x, y), D = op[1], op[2]
            img.alpha_composite(avatar_image(prof.get("avatar"), D), (x, y + shift))
        elif k == "badge":
            (x, y), s = op[1], op[2]
            img.alpha_composite(verified_badge(s), (x, y + shift))
        elif k == "text":
            (x, y), s, f, c = op[1], op[2], op[3], op[4]
            d.text((x, y + shift), s, font=f, fill=c, anchor="ls")
        elif k == "ctext":
            (x, y), s, f, c = op[1], op[2], op[3], op[4]
            d.text((x, y + shift), s, font=f, fill=c, anchor="ms")
        elif k == "line":
            _, ln, f, size, base = op
            draw_line(img, d, ln, f, size, W / 2, base + shift, WHITE)
    return img


# ---------------------------------------------------------------- style 2: "reaction" (JustSpoody-like)
# measured on 5 of the channel's top Shorts (1080x1920): justified caption on top, the clip in a box with
# 42 px side margins, a tweet-style comment section under it (avatar, bold name, gold badge, @handle, 1-3
# lines), and the creator's green-screen reaction cam at the bottom, cut off by the frame edge. 60 fps.
R = dict(text_x0=80, text_x1=1009, text_squeeze=0.85, text_pitch=77.5, clip_x=42, clip_w=996, clip_h=586,
         clip_top=735, text_gap=26, avatar_d=108, avatar_x=76, name_x=200, comment_x=73, comment_x1=1010,
         comment_size=42, comment_pitch=52, name_size=38, handle_size=28, cam_head_top=1600, cam_head_w=175)
GOLD = (217, 184, 68)
REACT_GREY = (149, 149, 149)


def gold_badge(size):
    """Gold scalloped rosette with a dark tick (the reaction channel's badge colour)."""
    im = verified_badge(size)
    a = im.getchannel("A")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al:
                k = (r + g + b) / 765.0          # white -> gold, black tick -> dark brown
                px[x, y] = (int(GOLD[0] * k + 25 * (1 - k)), int(GOLD[1] * k + 20 * (1 - k)), int(GOLD[2] * k + 10 * (1 - k)), al)
    im.putalpha(a)
    return im


def draw_jline(img, d, line, f, size, x0, x1, baseline, color, justify, emoji_out=None):
    """one line, justified between x0 and x1 (or centred when justify is False)"""
    widths = [word_w(w, f, size) for w in line]
    space = f.getlength(" ")
    if justify and len(line) > 1:
        gap = (x1 - x0 - sum(widths)) / (len(line) - 1)
        x = x0
    else:
        gap = space
        x = (x0 + x1) / 2 - (sum(widths) + space * (len(line) - 1)) / 2
    for w, ww in zip(line, widths):
        xx = x
        for p in w:
            if p[0] == "t":
                d.text((xx, baseline), p[1], font=f, fill=color, anchor="ls")
            else:
                es = int(round(size * 0.98))
                if emoji_out is not None:
                    emoji_out.append((p[1], xx + size * 0.05, baseline - es * 0.86, es))
                else:
                    em = emoji_image(p[1])
                    if em is not None:
                        img.alpha_composite(em.resize((es, es), Image.LANCZOS), (int(round(xx + size * 0.05)), int(round(baseline - es * 0.86))))
            xx += piece_w(p, f, size)
        x += ww + gap


def has_cam(job):
    c = job.get("cam")
    return bool(c) and str(c).strip().lower() not in ("none", "no", "off", "false", "skip")


def reaction_card(job, prof):
    """-> (card RGBA, (clip_x, clip_top, clip_w, clip_h), n_caption_lines)"""
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    text = (job.get("top_text") or job["body"]).strip()
    # their caption font is a semi-condensed Myriad: Source Sans 3 SemiBold (Adobe's open Myriad cousin) at the
    # measured glyph height, drawn wide and squeezed to 85 % width
    sq = R["text_squeeze"]
    tw = (R["text_x1"] - R["text_x0"]) / sq
    for size in (55, 52, 49, 46):
        ft = font("SourceSans3-Semibold.ttf", size)
        lines = wrap(tokenize(text), ft, size, tw)
        pitch = R["text_pitch"] * size / 55
        if len(lines) <= 6 or size == 46:
            break
    clip_top = R["clip_top"]
    first = clip_top - R["text_gap"] - pitch * (len(lines) - 1)
    if first < 300:                      # very long caption: push the clip down instead of starting too high
        clip_top += int(300 - first)
        first = 300
        print(f"  ! caption has {len(lines)} lines - shorten it, the clip moved down to y={clip_top}", file=sys.stderr)
    comment = (job.get("comment") or "").strip()
    fc_ = font("SourceSans3-Regular.ttf", R["comment_size"])
    cl = wrap(tokenize(comment), fc_, R["comment_size"], R["comment_x1"] - R["comment_x"]) if comment else []
    if not has_cam(job):
        # no reaction cam: nothing sits in the bottom third, so the whole block (caption, clip, comment) is
        # centred on the screen instead of hanging from the top
        top = first - size * 0.75
        bottom = clip_top + R["clip_h"] + (165 + (len(cl) - 1) * R["comment_pitch"] + 12 if cl else 140)
        sh = max(0, int((H - top - bottom) / 2))
        clip_top += sh
        first += sh
    wide = Image.new("RGBA", (int(W / sq), H), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wide)
    emojis = []
    for k, ln in enumerate(lines):
        draw_jline(wide, dw, ln, ft, size, R["text_x0"] / sq, R["text_x1"] / sq, first + k * pitch, WHITE,
                   justify=k < len(lines) - 1, emoji_out=emojis)
    img.alpha_composite(wide.resize((W, H), Image.LANCZOS))
    for seq, ex, ey, es in emojis:          # emoji are pasted after the squeeze so they stay round
        em = emoji_image(seq)
        if em is not None:
            img.alpha_composite(em.resize((es, es), Image.LANCZOS), (int(round(ex * sq)), int(round(ey))))
    # comment section under the clip
    cb = clip_top + R["clip_h"]
    D = R["avatar_d"]
    img.alpha_composite(avatar_image(prof.get("avatar"), D), (R["avatar_x"], cb + 26))
    fn = font("SourceSans3-Bold.ttf", R["name_size"])
    name = prof.get("name", "Your Channel")
    handle = prof.get("handle", "@yourchannel")
    handle = handle if handle.startswith("@") else "@" + handle
    nb = cb + 71
    d.text((R["name_x"], nb), name, font=fn, fill=WHITE, anchor="ls")
    if prof.get("verified", True):
        bs = 34
        cap = fn.getbbox("H", anchor="ls")
        img.alpha_composite(gold_badge(bs), (int(R["name_x"] + fn.getlength(name) + 10), int(nb + (cap[1] + cap[3]) / 2 - bs / 2)))
    d.text((R["name_x"], cb + 111), handle, font=font("SourceSans3-Regular.ttf", R["handle_size"]), fill=REACT_GREY, anchor="ls")
    if cl:
        if len(cl) > 3:
            print(f"  ! comment wraps to {len(cl)} lines - keep it to 1-2 (about 12-22 words)", file=sys.stderr)
        for k, ln in enumerate(cl):
            _left_line(img, d, ln, fc_, R["comment_size"], R["comment_x"], cb + 165 + k * R["comment_pitch"])
    return img, (R["clip_x"], clip_top, R["clip_w"], R["clip_h"]), len(lines)


def _left_line(img, d, line, f, size, x, baseline):
    space = f.getlength(" ")
    for w in line:
        for p in w:
            if p[0] == "t":
                d.text((x, baseline), p[1], font=f, fill=WHITE, anchor="ls")
            else:
                em = emoji_image(p[1])
                if em is not None:
                    es = int(round(size * 0.98))
                    img.alpha_composite(em.resize((es, es), Image.LANCZOS), (int(round(x + size * 0.05)), int(round(baseline - es * 0.86))))
            x += piece_w(p, f, size)
        x += space


# ---------------------------------------------------------------- style 3: "custom" (any channel, from a style file)
def hex_rgb(c, default=WHITE):
    if isinstance(c, (list, tuple)):
        return tuple(int(v) for v in c[:3])
    c = str(c or "").lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if len(c) == 6 else default


def custom_card(job, prof, st, base):
    """Draw a layout described by a style file (see SKILL.md "Any other style").
    -> (card RGBA, (clip_x, clip_y, clip_w, clip_h), n_text_lines, cam_defaults)"""
    bgv = st.get("background", "#000000")
    if isinstance(bgv, str) and not bgv.startswith("#") and (base / bgv).exists():
        img = Image.open(base / bgv).convert("RGBA").resize((W, H), Image.LANCZOS)
    else:
        img = Image.new("RGBA", (W, H), hex_rgb(bgv, BLACK) + (255,))
    d = ImageDraw.Draw(img)
    c = st["clip"]
    clip = (int(c["x"]), int(c["y"]), int(c["w"]) // 2 * 2, int(c["h"]) // 2 * 2)
    nlines, cam_def = 0, {}
    for el in st.get("elements", []):
        t = el.get("type")
        if t == "text":
            text = (job.get(el.get("field", "body")) or el.get("text") or "").strip()
            if not text:
                continue
            if el.get("upper"):
                text = text.upper()
            sq = float(el.get("squeeze", 1.0))
            x0, x1 = float(el.get("x0", 60)), float(el.get("x1", 1020))
            size = float(el.get("size", 52))
            min_size = float(el.get("min_size", size * 0.75))
            while True:
                f = font(el.get("font", "InterDisplay-Bold.ttf"), size)
                lines = wrap(tokenize(text), f, size, (x1 - x0) / sq)
                if len(lines) <= int(el.get("max_lines", 6)) or size <= min_size:
                    break
                size -= 2
            pitch = size * float(el.get("pitch", 1.25))
            y = float(el.get("y", 300))
            anchor = el.get("anchor", "top")
            if anchor == "above_clip":
                y = clip[1] - float(el.get("gap", 26))
                anchor = "bottom"
            elif anchor == "below_clip":
                y = clip[1] + clip[3] + float(el.get("gap", 20))
                anchor = "top"
            asc = f.getbbox("H", anchor="ls")[1]
            first = y - asc if anchor == "top" else y - pitch * (len(lines) - 1)
            col = hex_rgb(el.get("color"), WHITE)
            align = el.get("align", "center")
            layer = Image.new("RGBA", (int(W / sq), H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            ems = []
            for k, ln in enumerate(lines):
                bl = first + k * pitch
                if align == "left":
                    lw = sum(word_w(w, f, size) for w in ln) + f.getlength(" ") * (len(ln) - 1)
                    draw_jline(layer, dl, ln, f, size, x0 / sq, x0 / sq + lw, bl, col, justify=False, emoji_out=ems)
                elif align == "right":
                    lw = sum(word_w(w, f, size) for w in ln) + f.getlength(" ") * (len(ln) - 1)
                    draw_jline(layer, dl, ln, f, size, x1 / sq - lw, x1 / sq, bl, col, justify=False, emoji_out=ems)
                else:
                    draw_jline(layer, dl, ln, f, size, x0 / sq, x1 / sq, bl, col,
                               justify=(align == "justify" and k < len(lines) - 1), emoji_out=ems)
            if el.get("stroke"):
                # outlined captions (many meme / clip channels): thick dark outline under the glyphs
                o = Image.new("RGBA", layer.size, (0, 0, 0, 0))
                a_ = layer.getchannel("A").filter(ImageFilter.MaxFilter(int(el["stroke"]) * 2 + 1))
                o.putalpha(a_)
                o = Image.composite(Image.new("RGBA", layer.size, hex_rgb(el.get("stroke_color", "#000000")) + (255,)), o, a_)
                o.alpha_composite(layer)
                layer = o
            img.alpha_composite(layer.resize((W, H), Image.LANCZOS) if sq != 1.0 else layer)
            for seq, ex, ey, es in ems:
                em = emoji_image(seq)
                if em is not None:
                    img.alpha_composite(em.resize((es, es), Image.LANCZOS), (int(round(ex * sq)), int(round(ey))))
            nlines += len(lines)
        elif t == "profile":
            D = int(el.get("avatar", 100))
            name = prof.get("name", "Your Channel")
            handle = prof.get("handle", "@yourchannel")
            handle = handle if handle.startswith("@") else "@" + handle
            fn = font(el.get("name_font", "InterDisplay-Bold.ttf"), el.get("name_size", D * 0.4))
            fh = font(el.get("handle_font", "InterDisplay-Regular.ttf"), el.get("handle_size", D * 0.3))
            badge = el.get("badge", "white") if prof.get("verified", True) else "none"
            bs = int(el.get("badge_size", fn.size * 0.9))
            gap = float(el.get("gap", D * 0.18))
            tw_ = max(fn.getlength(name) + (bs + 10 if badge != "none" else 0), fh.getlength(handle) if el.get("show_handle", True) else 0)
            x = float(el.get("x", 60))
            if el.get("center"):
                x = W / 2 - (D + gap + tw_) / 2
            y = float(el.get("y", 150))
            img.alpha_composite(avatar_image(prof.get("avatar"), D), (int(x), int(y)))
            tx = x + D + gap
            nb = y + D * (0.47 if el.get("show_handle", True) else 0.62)
            d.text((tx, nb), name, font=fn, fill=hex_rgb(el.get("name_color"), WHITE), anchor="ls")
            if badge != "none":
                b = gold_badge(bs) if badge == "gold" else verified_badge(bs)
                cap = fn.getbbox("H", anchor="ls")
                img.alpha_composite(b, (int(tx + fn.getlength(name) + 10), int(nb + (cap[1] + cap[3]) / 2 - bs / 2)))
            if el.get("show_handle", True):
                d.text((tx, nb + fh.size * 1.35), handle, font=fh, fill=hex_rgb(el.get("handle_color"), HANDLE_GREY), anchor="ls")
        elif t == "cam":
            cam_def = dict(head_top=float(el.get("head_top", 1600)), head_w=float(el.get("head_w", 175)), x=float(el.get("x", 0)))
        elif t == "box":
            # a plain rounded panel (cards behind text etc.)
            d.rounded_rectangle([el["x0"], el["y0"], el["x1"], el["y1"]], radius=int(el.get("radius", 0)),
                                fill=hex_rgb(el.get("color"), (20, 20, 20)) + (int(el.get("alpha", 255)),))
    return img, clip, nlines, cam_def


def cam_fit(cam, t):
    """Find the person in a green-screen frame: key colour, head top, head centre and width (source pixels)."""
    import numpy as np
    raw = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-ss", f"{t:.3f}", "-i", str(cam), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    info = probe(cam)
    a = np.frombuffer(raw, np.uint8).reshape(info["h"], info["w"], 3).astype(np.int32)
    h, w = a.shape[:2]
    corners = np.concatenate([a[: h // 12, : w // 12].reshape(-1, 3), a[: h // 12, -w // 12:].reshape(-1, 3)])
    key = np.median(corners, axis=0).astype(int)
    person = np.abs(a - key).sum(2) > 120
    rows = np.where(person.mean(1) > 0.01)[0]
    top = int(rows[0]) if len(rows) else 0
    band = person[top: top + max(8, int(h * 0.13))]      # the head (shoulders start lower)
    widths = band.sum(1)
    head_w = float(np.percentile(widths[widths > 0], 90)) if (widths > 0).any() else w * 0.2
    cx = float(np.median(np.where(band)[1])) if band.any() else w / 2
    return "0x%02x%02x%02x" % tuple(key), top, cx, head_w, info


def watermark_layer(prof, clip_top):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wm = prof.get("watermark", True)
    if not wm:
        return None
    text = wm if isinstance(wm, str) else prof.get("name", "")
    if not text:
        return None
    d = ImageDraw.Draw(img)
    f = font("InterDisplay-SemiBold.ttf", 30)
    d.text((44, CLIP_BOTTOM - 44), text, font=f, fill=(255, 255, 255, 56), anchor="ls")
    return img


# ---------------------------------------------------------------- video helpers
def ffbin(name):
    p = shutil.which(name)
    if not p:
        sys.exit(f"{name} not found on PATH")
    return p


def parse_time(t):
    if isinstance(t, (int, float)):
        return float(t)
    parts = [float(p) for p in str(t).strip().split(":")]
    s = 0.0
    for p in parts:
        s = s * 60 + p
    return s


def probe(src):
    out = subprocess.run([ffbin("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(src)],
                         capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        sys.exit(f"ffprobe failed on {src}:\n{out.stderr}")
    j = json.loads(out.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit("no video stream in source")
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "24/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 24.0
    sar = v.get("sample_aspect_ratio", "1:1")
    try:
        sn, sd = [int(x) for x in sar.split(":")]
        sarf = sn / sd if sn and sd else 1.0
    except Exception:
        sarf = 1.0
    rot = 0
    for sd_ in v.get("side_data_list", []) or []:
        if "rotation" in sd_:
            rot = int(sd_["rotation"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    return dict(w=w, h=h, sar=sarf, fps=fps, rfr=v.get("r_frame_rate"), audio=a is not None,
                channels=int(a.get("channels", 2)) if a else 0,
                hdr=v.get("color_transfer") in ("smpte2084", "arib-std-b67"),
                pix=v.get("pix_fmt"), codec=v.get("codec_name"),
                duration=float(j["format"].get("duration", 0) or 0))


def detect_bars(src, start, dur):
    cmd = [ffbin("ffmpeg"), "-hide_banner", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
           "-vf", "cropdetect=limit=0.09:round=2:reset=0", "-an", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    if not m:
        return None
    return tuple(int(x) for x in m[-1])


def nice_fps(f):
    for std in (23.976, 24, 25, 29.97, 30, 50, 59.94, 60):
        if abs(f - std) < 0.02:
            return {23.976: "24000/1001", 29.97: "30000/1001", 59.94: "60000/1001"}.get(std, str(std))
    return f"{f:.3f}"


def frac(f):
    if "/" in str(f):
        a, b = str(f).split("/")
        return float(a) / float(b)
    return float(f)


def bars_for(src, info, start, dur, bars):
    """crop rectangle w,h,x,y that removes baked-in letterbox bars"""
    sw, sh, cx, cy = info["w"], info["h"], 0, 0
    if bars == "auto":
        c = detect_bars(src, start, dur)
        if c and (c[1] < sh * 0.97 or c[0] < sw * 0.97) and c[0] > sw * 0.5 and c[1] > sh * 0.4:
            sw, sh, cx, cy = c
            # bars are symmetric; a logo/watermark inside one bar (Movieclips, JoBlo...) makes the detector
            # keep that bar - trust the cleaner side instead
            if cy > 0 and sh > info["h"] - 2 * cy + 6:
                sh = info["h"] - 2 * cy
            elif cy == 0 and sh < info["h"] - 6:   # top bar has the logo: use the bottom bar size
                bottom = info["h"] - sh
                cy, sh = bottom, info["h"] - 2 * bottom
            if cx > 0 and sw > info["w"] - 2 * cx + 6:
                sw = info["w"] - 2 * cx
            sh -= sh % 2
    elif isinstance(bars, str) and bars.count(":") == 3:
        sw, sh, cx, cy = [int(x) for x in bars.split(":")]
    return sw, sh, cx, cy


def shot_vf(info, crop, clip_h, zoom, fx, fy, fps, clip_w=W):
    """filter chain: source frame -> cover-cropped clip box (W x clip_h)"""
    sw, sh, cx, cy = crop
    dispw = sw * info["sar"]
    s = max(clip_w / dispw, clip_h / sh) * max(1.0, float(zoom))
    nw, nh = int(math.ceil(dispw * s / 2) * 2), int(math.ceil(sh * s / 2) * 2)
    ox, oy = int(round((nw - clip_w) * float(fx))), int(round((nh - clip_h) * float(fy)))
    vf = []
    if info["hdr"]:
        vf.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    if (sw, sh) != (info["w"], info["h"]):
        vf.append(f"crop={sw}:{sh}:{cx}:{cy}")
    # same frame rate as the source: keep EVERY frame and rebuild clean timestamps (the fps filter reads the
    # millisecond-rounded timestamps of web downloads as jitter and drops/repeats frames = choppy motion)
    retime = f"setpts=N/({fps})/TB" if abs(info["fps"] - frac(fps)) < 0.02 else f"fps={fps}"
    vf += [f"scale={nw}:{nh}:flags=lanczos", "setsar=1", f"crop={clip_w}:{clip_h}:{ox}:{oy}", retime, "format=yuv420p"]
    return vf, s


def get_shots(job, base):
    """the edit: job["segments"] = [{start, end | duration, source?, focus_x?, focus_y?, zoom?, crop_bars?}, ...]
    played in order with hard cuts; without it, one shot from start/duration"""
    segs = job.get("segments") or [{"start": job.get("start", 0), "duration": float(job.get("duration", 5.0))}]
    shots = []
    for i, g in enumerate(segs):
        src = Path(g.get("source", job.get("source", "")))
        src = src if src.is_absolute() else (base / src)
        st = parse_time(g.get("start", 0))
        d = parse_time(g["end"]) - st if "end" in g else float(g.get("duration", 0))
        if d < 0.2:
            sys.exit(f"shot {i + 1}: needs end or duration (got {d:.2f}s)")
        shots.append(dict(src=src, start=st, dur=d,
                          fx=g.get("focus_x", job.get("focus_x", 0.5)), fy=g.get("focus_y", job.get("focus_y", 0.5)),
                          zoom=g.get("zoom", job.get("zoom", 1.0)), bars=g.get("crop_bars", job.get("crop_bars", "auto"))))
    return shots


def lufs_file(path, af="aresample=48000", ss=0.0, dur=None):
    cmd = [ffbin("ffmpeg"), "-hide_banner", "-ss", f"{ss:.3f}"] + (["-t", f"{dur:.3f}"] if dur else []) + \
          ["-i", str(path), "-vn", "-af", af + ",ebur128", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    mi = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    v = float(mi[-1]) if mi else -70.0
    return v


def voice_only(edit, tmp):
    """split the movie sound: keep the voices, drop the score (and the rest). Returns the voice wav."""
    wav = tmp / "movie.wav"
    subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-i", str(edit), "-vn", "-ac", "2", "-ar", "44100", str(wav)], check=True)
    try:
        from audio_separator.separator import Separator
    except ImportError:
        sys.exit("voice separation needs: py -3.12 -m pip install \"audio-separator[cpu]\" audioread\n"
                 "(or set \"audio\": \"mute\" to use the song only)")
    sep = Separator(output_dir=str(tmp), model_file_dir=str(Path.home() / ".cache" / "audio-separator-models"),
                    output_single_stem="Vocals", log_level=40)
    sep.load_model(model_filename=VOICE_MODEL)
    outs = sep.separate(str(wav))
    voc = Path(outs[0])
    voc = voc if voc.is_absolute() else tmp / voc
    return wav, voc


def has_speech(voc, mix_lufs):
    """a spoken line worth keeping: the voice stem is loud enough AND Whisper hears words in it"""
    v = lufs_file(voc)
    if v < -45 or v < mix_lufs - 14:
        return False, v, ""
    try:
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(str(voc), vad_filter=True)
        text = " ".join(x.text.strip() for x in segs if x.no_speech_prob < 0.6).strip()
    except Exception as e:
        print(f"  (whisper check skipped: {e})")
        text = "?"
    return len(text.split()) >= 2 or text == "?", v, text


def check_profile(prof):
    """Loud warnings while the first-run setup (SKILL.md step 0) hasn't been done."""
    if not prof.get("setup_done") or prof.get("name", "Your Channel") == "Your Channel":
        print("  ! profile not set up - ask the user for their profile picture, name, @handle and style first "
              "(SKILL.md step 0); rendering with the placeholder", file=sys.stderr)
    av = prof.get("avatar")
    if av:
        try:
            im = Image.open(av)
            if min(im.size) < 200:
                print(f"  ! profile picture is only {im.size[0]}x{im.size[1]} - it will look soft; ask for a bigger one", file=sys.stderr)
            elif max(im.size) > 1.6 * min(im.size):
                print("  ! profile picture is far from square - it is centre-cropped to a circle, check the face isn't cut", file=sys.stderr)
        except Exception as e:
            print(f"  ! profile picture can't be opened ({av}): {e} - using the placeholder", file=sys.stderr)
            prof["avatar"] = ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--profile", default=str(SKILL / "profile.json"))
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--still", action="store_true", help="only render a layout still (PNG) with one source frame")
    a = ap.parse_args()

    jobp = Path(a.job).resolve()
    job = json.loads(jobp.read_text(encoding="utf-8"))
    base = jobp.parent
    prof = json.loads(Path(a.profile).read_text(encoding="utf-8")) if Path(a.profile).exists() else {}
    if prof.get("avatar") and not Path(prof["avatar"]).is_absolute():
        prof["avatar"] = str((Path(a.profile).resolve().parent / prof["avatar"]).resolve())
    for k in ("cams",):
        if prof.get(k) and not Path(prof[k]).is_absolute():
            prof[k] = str((Path(a.profile).resolve().parent / prof[k]).resolve())
    check_profile(prof)
    job.setdefault("duration", prof.get("duration", 5.0))

    shots = get_shots(job, base)
    infos = {}
    for k, g in enumerate(shots):
        if not g["src"].exists():
            sys.exit(f"source not found: {g['src']}")
        if g["src"] not in infos:
            infos[g["src"]] = probe(g["src"])
        info = infos[g["src"]]
        if info["duration"] and g["start"] + g["dur"] > info["duration"] + 0.01:
            sys.exit(f"shot {k + 1}: {g['start']:.2f}+{g['dur']:.2f} runs past the end of the source ({info['duration']:.2f}s)")
    out = Path(job.get("output") or (jobp.stem + ".mp4"))
    out = out if out.is_absolute() else (base / out)
    if out.exists() and not (a.overwrite or a.still):
        sys.exit(f"{out} exists - pass --overwrite or pick a new name")
    out.parent.mkdir(parents=True, exist_ok=True)

    style = job.get("style", prof.get("style", "fact"))
    if style == "both":
        style = "fact"
    cam_def = {}
    if style == "reaction":
        card, (clip_x, clip_top, clip_w, clip_h), nlines = reaction_card(job, prof)
        wm, used = None, {"header": "reaction"}
    elif style == "custom":
        sf = job.get("style_file") or prof.get("style_file")
        if not sf:
            sys.exit('style "custom" needs "style_file" (made with style_tool.py study <channel link>)')
        sfp = Path(sf) if Path(sf).is_absolute() else (base / sf if (base / sf).exists() else SKILL / sf)
        st = json.loads(sfp.read_text(encoding="utf-8"))
        card, (clip_x, clip_top, clip_w, clip_h), nlines, cam_def = custom_card(job, prof, st, sfp.parent)
        if st.get("fps") and not job.get("fps_out"):
            job["fps_out"] = st["fps"]
        wm, used = (watermark_layer(prof, clip_top) if st.get("watermark") else None), {"header": "custom:" + sfp.parent.name}
    else:
        ops, clip_top, shift, nlines, used = fit_layout(job, prof)
        clip_x, clip_w, clip_h = 0, W, CLIP_BOTTOM - clip_top
    print(f"layout: {style} header={used.get('header')} lines={nlines} clip box x={clip_x} y={clip_top}..{clip_top + clip_h} ({clip_w}x{clip_h})")
    if style not in ("reaction", "custom"):
        card = render_card(ops, shift, prof)
        wm = watermark_layer(prof, clip_top)

    info0 = infos[shots[0]["src"]]
    fps = job.get("fps", "source")
    fps = nice_fps(info0["fps"]) if fps == "source" else str(fps)
    if frac(fps) > 60.5:
        fps = "60"
    fpsf = frac(fps)
    out_fps = str(job.get("fps_out") or ("60" if style == "reaction" else fps))
    warned, max_s = set(), 0.0
    for k, g in enumerate(shots):
        info = infos[g["src"]]
        crop = bars_for(g["src"], info, g["start"], g["dur"], g["bars"])
        if crop != (info["w"], info["h"], 0, 0):
            print(f"shot {k + 1}: letterbox bars -> crop {crop[0]}x{crop[1]}+{crop[2]}+{crop[3]}")
        g["vf"], s = shot_vf(info, crop, clip_h, g["zoom"], g["fx"], g["fy"], fps, clip_w)
        g["frames"] = max(1, int(round(g["dur"] * fpsf)))
        max_s = max(max_s, s)
        if g["src"] not in warned:
            warned.add(g["src"])
            if min(info["w"], info["h"] * 16 / 9) < 1280:
                print(f"  ! {g['src'].name} is only {info['w']}x{info['h']} - find a higher-quality source (1080p+) before posting")
    if max_s > 1.6:
        print(f"  ! clip is upscaled {max_s:.2f}x - quality will suffer, prefer a 1080p/4K source")
    dur = sum(g["frames"] for g in shots) / fpsf
    if len(shots) > 1:
        print("edit: " + " | ".join(f"{g['start']:.2f}-{g['start'] + g['dur']:.2f}" for g in shots) + f"  = {dur:.2f}s")

    tmp = Path(tempfile.mkdtemp(prefix="mcs_"))
    card_p = tmp / "card.png"
    card.convert("RGB").save(card_p)

    if a.still:
        g = shots[0]
        fr = tmp / "f.png"
        subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-ss", f"{g['start'] + g['dur'] / 2:.3f}", "-i", str(g["src"]),
                        "-frames:v", "1", "-vf", ",".join(g["vf"][:-2]), str(fr)], check=True)
        still = card.copy()
        still.alpha_composite(Image.open(fr).convert("RGBA"), (clip_x, clip_top))
        if wm:
            still.alpha_composite(wm)
        sp = out.with_suffix(".still.png")
        still.convert("RGB").save(sp)
        print(f"still -> {sp}")
        return

    # 1) cut the edit: every shot -> a lossless piece of exactly N frames, then hard cuts between them
    pieces = []
    for k, g in enumerate(shots):
        info = infos[g["src"]]
        n, d = g["frames"], g["frames"] / fpsf
        p = tmp / f"shot{k}.mkv"
        cmd = [ffbin("ffmpeg"), "-v", "error", "-y", "-ss", f"{g['start']:.3f}", "-t", f"{d + 0.5:.3f}", "-i", str(g["src"])]
        pre = "aresample=48000"
        if info["audio"]:
            if info.get("channels", 2) > 2:   # 5.1/7.1 film mix -> stereo, keep the centre (dialogue) strong
                pre += ",pan=stereo|FL=FL+0.707*FC+0.5*BL+0.5*SL|FR=FR+0.707*FC+0.5*BR+0.5*SR"
            amap = "0:a:0"
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            amap = "1:a"
        # tiny fades at each cut so the sound never clicks
        af = (f"{pre},aformat=sample_fmts=s16:channel_layouts=stereo,atrim=0:{d:.4f},apad=whole_dur={d:.4f},"
              f"afade=t=in:d=0.006,afade=t=out:st={max(0, d - 0.006):.4f}:d=0.006")
        cmd += ["-map", "0:v:0", "-map", amap, "-vf", ",".join(g["vf"]), "-frames:v", str(n), "-af", af,
                "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-c:a", "pcm_s16le", str(p)]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"shot {k + 1} failed:\n" + r.stderr[-2000:])
        pieces.append(p)
    edit = tmp / "edit.mkv"
    lst = tmp / "shots.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces), encoding="utf-8")
    r = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(edit)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("joining the shots failed:\n" + r.stderr[-2000:])

    # 2) which movie sound goes under/with the song
    music = job.get("music")
    if music:
        music = Path(music) if Path(music).is_absolute() else (base / music)
        if not music.exists():
            sys.exit(f"music not found: {music}")
    has_audio = any(infos[g["src"]]["audio"] for g in shots)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import split_sound
    mode = job.get("audio") or (("no_music" if split_sound.ready() else "auto") if music else "original")
    if mode not in ("no_music", "auto", "voice", "original", "mute"):
        sys.exit('audio must be "no_music", "auto", "voice", "original" or "mute"')
    if mode == "no_music" and not split_sound.ready():
        print("  ! the speech/music/effects splitter is not set up (py -3.12 scripts/split_sound.py --setup)"
              " - falling back to \"auto\" (voices only if someone speaks, else song only)")
        mode = "auto"
    if not has_audio:
        mode = "mute"
    movie_in, why = None, ""
    if mode == "auto" and not music:
        mode = "original"
    if mode == "no_music":
        # the film's own score out, everything else (voices, gunshots, hits, footsteps) stays
        st = split_sound.split(edit, tmp / "stems")
        movie_in = tmp / "speech_effects.wav"
        subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-i", str(st["speech"]), "-i", str(st["effects"]),
                        "-filter_complex", "amix=inputs=2:normalize=0", "-c:a", "pcm_f32le", str(movie_in)], check=True)
        why = f" (score removed: music stem {lufs_file(st['music']):.1f} LUFS, kept speech + effects)"
    elif mode in ("auto", "voice"):
        mix_wav, voc = voice_only(edit, tmp)
        if mode == "auto":
            keep, vl, text = has_speech(voc, lufs_file(mix_wav))
            mode = "voice" if keep else "mute"
            why = f" (voice stem {vl:.1f} LUFS, heard: {text[:60] or 'nothing'})"
        movie_in = voc if mode == "voice" else None
    elif mode == "original":
        movie_in = edit
    print(f"movie sound: {mode}{why}" + (" + song" if music else ""))

    # 3) final render: card + edit + watermark + sound
    inputs = ["-loop", "1", "-framerate", out_fps, "-t", f"{dur:.3f}", "-i", str(card_p), "-i", str(edit)]
    nxt = 2
    fc = f"[1:v]setpts=N/({fps})/TB[clip];[0:v][clip]overlay={clip_x}:{clip_top}:shortest=1[o0]"
    last = "o0"
    cam = job.get("cam") if has_cam(job) else None
    if cam:
        # the creator's green-screen reaction: keyed, sized by the head, head top at y=1600, centred, cut by the frame
        cam = Path(cam) if Path(cam).is_absolute() else (base / cam)
        if not cam.exists() and prof.get("cams"):
            cam = Path(prof["cams"]) / job["cam"]      # a bare file name is looked up in the profile's cams folder
        if not cam.exists():
            sys.exit(f"cam not found: {cam}")
        cs = float(job.get("cam_start", 0))
        key, htop, hcx, hw, cinfo = cam_fit(cam, float(job.get("cam_fit_at", 0.3)))   # neutral pose at the start of the take
        sc = float(job.get("cam_head_w", cam_def.get("head_w", R["cam_head_w"]))) / hw
        cw = int(round(cinfo["w"] * sc / 2) * 2)
        chh = int(round(cinfo["h"] * sc / 2) * 2)
        cx = int(round(W / 2 - hcx * sc + float(job.get("cam_x", cam_def.get("x", 0)))))
        cy = int(round(float(job.get("cam_head_top", cam_def.get("head_top", R["cam_head_top"]))) - htop * sc))
        sim = float(job.get("cam_similarity", 0.15))
        inputs += ["-ss", f"{cs:.3f}", "-t", f"{dur:.3f}", "-i", str(cam)]
        fc += (f";[{nxt}:v]setpts=PTS-STARTPTS,fps={out_fps},scale={cw}:{chh}:flags=lanczos,format=yuv444p,"
               f"chromakey={key}:{sim}:0.06,despill=type=green:mix=0.6:expand=0.05,format=yuva420p[cam]"
               f";[{last}][cam]overlay={cx}:{cy}:format=auto:eof_action=repeat[oc]")
        last, nxt = "oc", nxt + 1
        print(f"cam: key {key}, head {hw:.0f}px wide at y={htop} -> scaled x{sc:.3f}, placed at {cx},{cy}")
    if wm:
        wm_p = tmp / "wm.png"
        wm.save(wm_p)
        inputs += ["-loop", "1", "-framerate", out_fps, "-t", f"{dur:.3f}", "-i", str(wm_p)]
        fc += f";[{last}][{nxt}:v]overlay=0:0:format=auto[o1]"
        last, nxt = "o1", nxt + 1
    fc += f";[{last}]format=yuv420p[v]"
    # loudness targets before the mix: movie sound / voices on top, song as a bed under it
    movie_target = -14.0 if not music else float(job.get("movie_lufs", -17.5 if mode == "no_music" else -15.0))
    music_target = -14.0 if not movie_in else float(job.get("music_lufs", {"voice": -20.0, "no_music": -15.5}.get(mode, -18.0)))
    a_in, fa, labels, ai = [], [], [], 0
    if movie_in:
        g_db = float(job.get("gain_db", 0)) + max(-20.0, min(26.0, movie_target - lufs_file(movie_in)))
        a_in += ["-i", str(movie_in)]
        fa.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g_db:.2f}dB[mv]")
        labels.append("[mv]")
        ai += 1
    if music:
        ms = float(job.get("music_start", 0))
        if job.get("music_drop") is not None:
            # start the song so its drop lands on the cut to the payoff (last) shot - or at "drop_at" seconds
            md = job["music_drop"]
            if md == "auto":
                import music_tools
                ds = [d for _, d in music_tools.find_drops(music)]
                md = next((d for d in ds if d >= ms), ds[0] if ds else None)
            if md is not None:
                cut = sum(g["frames"] for g in shots[:-1]) / fpsf if len(shots) > 1 else dur * 0.4
                at = float(job.get("drop_at", cut))
                ms = max(0.0, float(md) - at)
                print(f"song: drop at {float(md):.2f}s of the song lands {at:.2f}s into the Short -> song starts at {ms:.2f}s")
        a_in += ["-ss", f"{ms:.3f}", "-t", f"{dur:.3f}", "-i", str(music)]
        mg = max(-30.0, min(30.0, music_target - lufs_file(music, ss=ms, dur=dur)))
        fa.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,volume={mg:.2f}dB,"
                  f"afade=t=in:d=0.15,afade=t=out:st={max(0, dur - 0.35):.3f}:d=0.35[mu]")
        labels.append("[mu]")
    sound = tmp / "sound.wav"
    if labels:
        mix_wav = tmp / "mix.wav"
        mix = labels[0] if len(labels) == 1 else f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0"
        fa.append(f"{mix}{',' if len(labels) > 1 else ''}apad=whole_dur={dur:.4f},atrim=0:{dur:.4f}[a]")
        r = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", *a_in, "-filter_complex", ";".join(fa), "-map", "[a]",
                            "-c:a", "pcm_f32le", str(mix_wav)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit("sound mix failed:\n" + r.stderr[-2000:])
        # master: the limiter eats loud hits (gunshots), so measure AFTER it and correct until the Short sits at -14
        fade = f"afade=t=in:d=0.02,afade=t=out:st={max(0, dur - 0.06):.3f}:d=0.06"
        g = 0.0
        for _ in range(4):
            subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-i", str(mix_wav), "-af",
                            f"volume={g:.2f}dB,alimiter=limit=0.75:level=false,{fade}", "-c:a", "pcm_s16le", "-ar", "48000",
                            str(sound)], check=True)
            err = TARGET_LUFS - lufs_file(sound)
            if abs(err) < 0.4 or g >= 12:
                break
            g = min(12.0, g + err)
    else:
        subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-f", "lavfi", "-t", f"{dur:.3f}", "-i",
                        "anullsrc=r=48000:cl=stereo", "-c:a", "pcm_s16le", str(sound)], check=True)
    inputs += ["-i", str(sound)]
    fc += f";[{nxt}:a]anull[a]"
    cmd = [ffbin("ffmpeg"), "-hide_banner", "-v", "error", "-y", *inputs, "-filter_complex", fc,
           "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-3000:])

    # check the export
    o = probe(out)
    dec = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-i", str(out), "-f", "null", "-"], capture_output=True, text=True)
    report = dict(output=str(out), size=f"{o['w']}x{o['h']}", fps=round(o["fps"], 3), duration=round(o["duration"], 3),
                  audio=o["audio"], integrated_lufs=round(lufs_file(out), 1), decode_errors=dec.stderr.strip()[:500] or None,
                  sources=sorted({f"{p.name}: {i['w']}x{i['h']} {i['codec']} {'HDR->SDR' if i['hdr'] else 'SDR'}" for p, i in infos.items()}),
                  shots=[f"{g['start']:.3f}-{g['start'] + g['frames'] / fpsf:.3f}" for g in shots],
                  movie_sound=mode, music=music.name if music else None, music_start=round(ms, 2) if music else None,
                  upscale=round(max_s, 2), clip_box=f"{clip_w}x{clip_h}@{clip_x},{clip_top}", style=style, fps_out=out_fps, body_lines=nlines)
    # smooth motion check: every frame of the clip box should be a new picture (repeated frames = choppy)
    md = subprocess.run([ffbin("ffmpeg"), "-hide_banner", "-i", str(out), "-vf",
                         f"crop={clip_w - 8}:{clip_h - 8}:{clip_x + 4}:{clip_top + 4},mpdecimate=hi=64*4:lo=64*2:frac=0.2", "-f", "null", "-"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    fr = re.findall(r"frame=\s*(\d+)", md)
    total = int(round(dur * fpsf))
    report["unique_frames"] = f"{fr[-1] if fr else '?'}/{total}"
    if fr and int(fr[-1]) < 0.85 * total:
        print(f"  ! only {fr[-1]} of {total} frames are new pictures - check for repeated frames (or a very still shot)")
    ok = o["w"] == W and o["h"] == H and abs(o["duration"] - dur) < 0.08 and not report["decode_errors"]
    report["pass"] = ok
    # check frames: start, middle, end + the middle of every shot
    marks, t0 = [("a", 0.1), ("b", dur / 2), ("c", max(0, dur - 0.15))], 0.0
    if len(shots) > 1:
        for k, g in enumerate(shots):
            marks.append((f"shot{k + 1}", t0 + g["frames"] / fpsf / 2))
            t0 += g["frames"] / fpsf
    for tag, t in marks:
        subprocess.run([ffbin("ffmpeg"), "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(out), "-frames:v", "1",
                        str(out.with_suffix(f".check_{tag}.jpg"))])
    out.with_suffix(".report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    try:  # the skill's memory: every finished Short is logged so feedback and views can be tied to it
        sys.path.insert(0, str(Path(__file__).parent))
        import learn
        n = learn.log_short(job, jobp, out, report)
        print(f"logged as Short #{n} (learn.py)")
    except Exception as e:
        print(f"  ! could not log the Short in memory/: {e}")
    if not os.environ.get("MCS_KEEP_TMP"):
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        print(f"temp kept: {tmp}")


if __name__ == "__main__":
    main()
