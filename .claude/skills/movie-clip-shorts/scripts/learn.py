#!/usr/bin/env python3
"""The skill's memory - it gets better with every Short the user makes.

Everything lives in memory/ inside the skill folder (the user's own data, never shipped):
  channels.json      every channel the user ever gave (reference / competitor / style / own / inspiration),
                     when, why, and whether its captions were studied (caption_study.py)
  feedback.jsonl     anything the user SAID about a Short or the skill (never asked for), word for word
  lessons.md         the rules learned from that feedback - read before writing every Short; they win over
                     the defaults in SKILL.md / caption-guide.md
  shorts.jsonl       every rendered Short (make_short.py logs it): headline, caption, comment, style, song,
                     shots, + its views once learn.py sync finds it on the channel
  studies/           caption studies of channels (caption_study.py)

  py -3.12 scripts/learn.py brief                 # READ BEFORE WRITING: lessons, recent feedback, channels,
                                                  #   what works on their own channel, what to do now
  py -3.12 scripts/learn.py channel add <url> --role competitor --note "..."
  py -3.12 scripts/learn.py channel list
  py -3.12 scripts/learn.py feedback "the caption is too long" --area caption --short 12 [--verdict bad]
  py -3.12 scripts/learn.py lesson add "Captions max 30 words" --area caption --why "user, Short 12: too long"
  py -3.12 scripts/learn.py lesson list | lesson drop <n>
  py -3.12 scripts/learn.py sync                  # read the user's OWN channel: views + on-video text of every
                                                  #   Short (caption_study.py), tie them to the logged Shorts
  py -3.12 scripts/learn.py perf                  # what the user's best Shorts do differently from the weakest
  py -3.12 scripts/learn.py result 12 --views 250000 [--note "..."]   # only if the user volunteers numbers
  py -3.12 scripts/learn.py shorts [--last 20]
"""
import argparse, json, re, sys
from datetime import date, datetime
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
MEM = SKILL / "memory"
CHANNELS, FEEDBACK, LESSONS, SHORTS = MEM / "channels.json", MEM / "feedback.jsonl", MEM / "lessons.md", MEM / "shorts.jsonl"
AREAS = ["caption", "headline", "comment", "topic", "fact", "cuts", "music", "sound", "layout", "cam", "source", "title", "process", "other"]
SYNC_EVERY_DAYS = 3  # re-read the user's own channel this often


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def read_jsonl(p):
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(p, rows):
    MEM.mkdir(exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def append_jsonl(p, row):
    MEM.mkdir(exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- channels
def norm_url(url):
    m = re.search(r"youtube\.com/(@[\w.\-]+)", url)
    if m:
        return f"https://www.youtube.com/{m.group(1)}"
    if url.startswith("@"):
        return "https://www.youtube.com/" + url
    return url.rstrip("/")


def load_channels():
    return json.loads(CHANNELS.read_text(encoding="utf-8")) if CHANNELS.exists() else []


def add_channel(url, role="reference", note="", studied=None):
    """add or update a channel; returns the entry. Safe to call from other scripts."""
    MEM.mkdir(exist_ok=True)
    chs, u = load_channels(), norm_url(url)
    e = next((c for c in chs if c["url"].lower() == u.lower()), None)
    if not e:
        e = dict(url=u, handle=u.rsplit("/", 1)[-1], roles=[], notes=[], added=str(date.today()))
        chs.append(e)
    if role and role not in e["roles"]:
        e["roles"].append(role)
    if note and note not in e["notes"]:
        e["notes"].append(note)
    if studied:
        e["studied"], e["studied_on"] = studied, str(date.today())
    CHANNELS.write_text(json.dumps(chs, indent=1, ensure_ascii=False), encoding="utf-8")
    return e


# ---------------------------------------------------------------- lessons (a readable markdown list)
def load_lessons():
    if not LESSONS.exists():
        return []
    out = []
    for l in LESSONS.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- \[(\w+)\] (.+?)(?:  _\((.*)\)_)?$", l)
        if m:
            out.append(dict(area=m.group(1), rule=m.group(2), why=m.group(3) or ""))
    return out


def save_lessons(ls):
    MEM.mkdir(exist_ok=True)
    head = ("# Lessons learned from the user (read before every Short - these beat the defaults)\n\n"
            "One rule per line: `- [area] rule  _(why, when)_`. Edit freely; newest last.\n\n")
    LESSONS.write_text(head + "".join(f"- [{x['area']}] {x['rule']}" + (f"  _({x['why']})_" if x["why"] else "") + "\n"
                                      for x in ls), encoding="utf-8")


# ---------------------------------------------------------------- shorts log
def log_short(job, job_path, out_path, report=None):
    """called by make_short.py after every finished render; returns the Short's number"""
    rows = read_jsonl(SHORTS)
    key = str(Path(out_path).resolve())
    old = next((r for r in rows if r["output"] == key), None)
    row = old or dict(n=(max([r["n"] for r in rows], default=0) + 1), first_render=now())
    row.update(output=key, job=str(Path(job_path).resolve()), rendered=now(), renders=row.get("renders", 0) + 1,
               style=job.get("style", "profile default"), headline=job.get("headline", ""),
               caption=job.get("body") or job.get("top_text", ""), comment=job.get("comment", ""),
               title=job.get("title", ""), music=Path(str(job.get("music", ""))).name if job.get("music") else "",
               shots=len(job.get("segments") or [1]), duration=(report or {}).get("duration"),
               topic=job.get("topic", ""), movie=job.get("movie", ""))
    if old:
        rows = [row if r is old else r for r in rows]
    else:
        rows.append(row)
    write_jsonl(SHORTS, rows)
    return row["n"]


def cmd_shorts(a):
    for r in read_jsonl(SHORTS)[-a.last:]:
        perf = f"{r['views']:,} views" if r.get("views") else "no views yet"
        print(f"#{r['n']} {r['rendered'][:10]} {perf}  {r['headline'] or '-'} | "
              f"{r['caption'][:80]} | {r['comment'][:50]}  -> {Path(r['output']).name}")


def update_short(n, **kw):
    rows = read_jsonl(SHORTS)
    hit = [r for r in rows if r["n"] == n]
    if not hit:
        sys.exit(f"no Short #{n} - see: learn.py shorts")
    hit[0].update({k: v for k, v in kw.items() if v not in (None, "")})
    write_jsonl(SHORTS, rows)
    return hit[0]


# ---------------------------------------------------------------- the user's own channel, measured
def own_url():
    own = [c for c in load_channels() if "shorts-channel" in c["roles"]]  # where the movie Shorts are posted
    if own:
        return own[-1]["url"]
    prof = SKILL / "profile.json"
    if prof.exists():
        u = json.loads(prof.read_text(encoding="utf-8")).get("channel_url")
        if u:
            return norm_url(u)
    own = [c for c in load_channels() if "own" in c["roles"]]
    return own[0]["url"] if own else None


def own_study():
    u = own_url()
    if not u:
        return None
    p = MEM / "studies" / u.rsplit("/", 1)[-1].lstrip("@") / "captions.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _txt(s, role):
    return " ".join(b["text"] for b in s.get("blocks", []) if b["role"] == role)


def _feat(s):
    cap, head, com = _txt(s, "caption"), _txt(s, "headline"), _txt(s, "comment")
    w = lambda t: len(re.findall(r"[A-Za-z0-9'’$%]+", t))
    return dict(cap_words=w(cap), head_words=w(head), has_head=bool(head), com_words=w(com), has_com=bool(com),
                emoji=bool(re.search("[\U0001F300-\U0001FAFF☀-➿]", cap + com)), number=bool(re.search(r"\d", cap + head)),
                quote=bool(re.search(r"[\"“”]", cap)), question="?" in cap + head,
                opener=" ".join(re.findall(r"[A-Za-z']+", cap)[:2]).lower())


def perf_lines():
    d = own_study()
    if not d:
        return ["  own channel not read yet (learn.py sync)"]
    sh = [s for s in d["top"] if s.get("views") is not None and (_txt(s, "caption") or _txt(s, "headline"))]
    if len(sh) < 4:
        return [f"  only {len(sh)} Shorts with text on {d['channel']} - too few to compare yet"]
    sh.sort(key=lambda s: -s["views"])
    q = max(1, len(sh) // 4)
    top, bot = sh[:q], sh[-q:]
    med = sorted(s["views"] for s in sh)[len(sh) // 2]
    out = [f"  {d['channel']}: {len(sh)} Shorts with text, median {med:,} views (read {d['studied']}); "
           f"top quarter = {top[-1]['views']:,}+ views, bottom quarter = {bot[0]['views']:,} or less"]
    ft, fb = [_feat(s) for s in top], [_feat(s) for s in bot]
    m = lambda fs, k: sorted(f[k] for f in fs)[len(fs) // 2]
    pc = lambda fs, k: f"{sum(f[k] for f in fs) * 100 // len(fs)}%"
    out.append(f"  caption words  top {m(ft, 'cap_words')} vs bottom {m(fb, 'cap_words')}   |  headline  top {pc(ft, 'has_head')} "
               f"({m(ft, 'head_words')} words) vs bottom {pc(fb, 'has_head')}   |  comment  top {pc(ft, 'has_com')} vs bottom {pc(fb, 'has_com')}")
    out.append(f"  numbers top {pc(ft, 'number')} vs {pc(fb, 'number')}  |  "
               f"quotes top {pc(ft, 'quote')} vs {pc(fb, 'quote')}  |  '?' top {pc(ft, 'question')} vs {pc(fb, 'question')}")
    out.append("  openers top: " + ", ".join(sorted({f['opener'] for f in ft if f['opener']})[:8]) +
               "  |  bottom: " + ", ".join(sorted({f['opener'] for f in fb if f['opener']})[:8]))
    out.append("  best:")
    for s in top[:4]:
        out.append(f"    {s['views']:>10,}  {_txt(s, 'headline') or '-'} | {_txt(s, 'caption')[:110]}" +
                   (f" | c: {_txt(s, 'comment')[:50]}" if _txt(s, 'comment') else ""))
    out.append("  weakest:")
    for s in bot[-3:]:
        out.append(f"    {s['views']:>10,}  {_txt(s, 'headline') or '-'} | {_txt(s, 'caption')[:110]}")
    if len(sh) < 12:
        out.append("  (few Shorts yet: treat these as hints, not rules)")
    return out


def _norm(t):
    return set(re.findall(r"[a-z0-9]+", (t or "").lower()))


def cmd_sync(a):
    u = own_url()
    if not u:
        sys.exit("no own channel yet - profile.json channel_url (profile_tool.py from-channel <link>) or "
                 "learn.py channel add <link> --role own")
    if a.channel:
        add_channel(a.channel, role="shorts-channel", note="where the movie Shorts are posted")
        u = norm_url(a.channel)
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).parent / "caption_study.py"), "study", u, "--n", "0",
                        "--scan", str(a.scan), "--role", "own", "--note", "the user's own channel"])
    if r.returncode:
        sys.exit(f"could not read the Shorts of {u}. If the movie Shorts are posted on another channel: "
                 "learn.py sync --channel <that channel's link> (remembered from then on). No Shorts posted yet = "
                 "nothing to measure, that's fine.")
    d = own_study()
    rows, hits = read_jsonl(SHORTS), 0
    for row in rows:  # tie logged Shorts to their uploads by the words of their on-video text
        mine = _norm(row.get("caption")) | _norm(row.get("headline"))
        if len(mine) < 4:
            continue
        best = max(d["top"], key=lambda s: len(mine & _norm(_txt(s, "caption") + " " + _txt(s, "headline"))), default=None)
        if best and len(mine & _norm(_txt(best, "caption") + " " + _txt(best, "headline"))) >= 0.6 * len(mine):
            row.update(views=best["views"], url=best["url"], results_on=str(date.today()))
            hits += 1
    write_jsonl(SHORTS, rows)
    print(f"own channel read; {hits} logged Short(s) matched to their uploads")
    print("\n".join(perf_lines()))


# ---------------------------------------------------------------- brief
def cmd_brief(a):
    ls, fb, sh, chs = load_lessons(), read_jsonl(FEEDBACK), read_jsonl(SHORTS), load_channels()
    print("=== LESSONS (follow these; they beat the defaults) ===")
    for i, x in enumerate(ls, 1):
        if not a.area or x["area"] in (a.area, "process", "other"):
            print(f"{i:>3}. [{x['area']}] {x['rule']}")
    if not ls:
        print("  none yet")
    print("\n=== RECENT FEEDBACK (word for word) ===")
    for f in fb[-8:]:
        print(f"  {f['when'][:10]} [{f['area']}{'/' + f['verdict'] if f.get('verdict') else ''}]"
              f"{' Short #' + str(f['short']) if f.get('short') else ''}: {f['text']}")
    if not fb:
        print("  none yet")
    print("\n=== CHANNELS ===")
    for c in chs:
        st = f"captions studied {c['studied_on']}" if c.get("studied") else "NOT studied (caption_study.py study)"
        print(f"  {c['handle']:<24} {','.join(c['roles']):<22} {st}  {'; '.join(c['notes'])[:60]}")
    if not chs:
        print("  none yet")
    with_views = [r for r in sh if r.get("views")]
    if with_views:
        with_views.sort(key=lambda r: -r["views"])
        print("\n=== OWN SHORTS BY VIEWS (copy what the winners did) ===")
        for r in with_views[:5] + ([None] + with_views[-3:] if len(with_views) > 8 else []):
            if r is None:
                print("  ...")
                continue
            print(f"  #{r['n']} {r['views']:>10,}  {r['headline'] or '-'} | {r['caption'][:90]}")
    print("\n=== YOUR CHANNEL - WHAT WORKS (measured, write like the top) ===")
    print("\n".join(perf_lines()))
    print("\n=== TO DO (yourself, without asking) ===")
    todo = []
    d = own_study()
    if own_url() and (not d or (date.today() - date.fromisoformat(d["studied"])).days >= SYNC_EVERY_DAYS):
        todo.append("start in the background: learn.py sync   (own channel " + ("never read" if not d else f"last read {d['studied']}") + ")")
    unstudied = [c for c in chs if not c.get("studied") and "own" not in c["roles"] and set(c["roles"]) & {"reference", "competitor"}]
    if unstudied:
        todo.append("when there's time, study captions (background): " + ", ".join(c["handle"] for c in unstudied[:5]))
    print("\n".join("  - " + x for x in todo) or "  nothing")

def main():
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("brief"); s.add_argument("--area", choices=AREAS)
    s = sp.add_parser("channel"); s.add_argument("action", choices=["add", "list"]); s.add_argument("url", nargs="?")
    s.add_argument("--role", default="reference", choices=["reference", "competitor", "style", "own", "shorts-channel", "inspiration", "music"])
    s.add_argument("--note", default="")
    s = sp.add_parser("feedback"); s.add_argument("text"); s.add_argument("--area", default="other", choices=AREAS)
    s.add_argument("--short", type=int); s.add_argument("--verdict", choices=["good", "ok", "bad"])
    s = sp.add_parser("lesson"); s.add_argument("action", choices=["add", "list", "drop"]); s.add_argument("rule", nargs="?")
    s.add_argument("--area", default="other", choices=AREAS); s.add_argument("--why", default="")
    s = sp.add_parser("result"); s.add_argument("n", type=int); s.add_argument("--views", type=int)
    s.add_argument("--likes", type=int); s.add_argument("--note", default=""); s.add_argument("--not-posted", action="store_true")
    s = sp.add_parser("sync"); s.add_argument("--scan", type=int, default=300)
    s.add_argument("--channel", help="the channel the movie Shorts are posted on, if not the profile's")
    sp.add_parser("perf")
    s = sp.add_parser("shorts"); s.add_argument("--last", type=int, default=20)
    a = ap.parse_args()

    if a.cmd == "brief":
        cmd_brief(a)
    elif a.cmd == "channel":
        if a.action == "add":
            if not a.url:
                sys.exit("channel add needs a link")
            e = add_channel(a.url, a.role, a.note)
            print(f"saved: {e['handle']} ({', '.join(e['roles'])})")
        else:
            for c in load_channels():
                print(f"{c['handle']:<24} {','.join(c['roles']):<22} added {c['added']}  "
                      f"{'studied ' + c['studied_on'] if c.get('studied') else 'not studied'}  {'; '.join(c['notes'])}")
    elif a.cmd == "feedback":
        append_jsonl(FEEDBACK, dict(when=now(), area=a.area, text=a.text, short=a.short, verdict=a.verdict))
        if a.short and a.verdict:
            update_short(a.short, verdict=a.verdict)
        print("saved. If it is a rule for next time, also: learn.py lesson add \"<rule>\" --area " + a.area)
    elif a.cmd == "lesson":
        ls = load_lessons()
        if a.action == "add":
            if not a.rule:
                sys.exit("lesson add needs the rule text")
            ls.append(dict(area=a.area, rule=a.rule.strip(), why=(a.why + ", " if a.why else "") + str(date.today())))
            save_lessons(ls)
            print(f"lesson {len(ls)} saved")
        elif a.action == "drop":
            i = int(a.rule) - 1
            print("dropped:", ls.pop(i)["rule"])
            save_lessons(ls)
        else:
            for i, x in enumerate(ls, 1):
                print(f"{i:>3}. [{x['area']}] {x['rule']}  ({x['why']})")
    elif a.cmd == "result":
        r = update_short(a.n, views=a.views, likes=a.likes, result_note=a.note, results_on=str(date.today()),
                         posted=False if a.not_posted else None)
        print(f"#{r['n']}: {r.get('views') or 'not posted'}")
    elif a.cmd == "sync":
        cmd_sync(a)
    elif a.cmd == "perf":
        print("\n".join(perf_lines()))
    elif a.cmd == "shorts":
        cmd_shorts(a)


if __name__ == "__main__":
    main()
