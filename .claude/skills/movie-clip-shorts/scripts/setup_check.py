#!/usr/bin/env python3
"""Check (and, after the user says yes, install) everything movie-clip-shorts needs.

  py -3.12 scripts/setup_check.py                      # what's there, what's missing (installs nothing)
  py -3.12 scripts/setup_check.py --install core       # install the missing tools of one group
  py -3.12 scripts/setup_check.py --install all        # core + online + finder + voice + study (not the sound splitter)

Groups:
  core    - needed for every Short: Python 3.10+, ffmpeg + ffprobe, Pillow, numpy
  online  - official clips, songs, channel styles, profile from a channel link: yt-dlp
  finder  - find the scene in a movie file: scenedetect + opencv (shot cuts), faster-whisper (quotes)
  voice   - "audio": "auto" / "voice" (keep the movie's voices): audio-separator
  study   - read the on-video captions of viral channels (caption_study.py): RapidOCR (~15 MB)
  sound   - "audio": "no_music" (remove the score, keep effects): run  scripts/split_sound.py --setup
            (downloads ~150 MB model + torch; separate on purpose, it's the big one)

Nothing is bundled inside the skill: ffmpeg, yt-dlp and the Python packages are installed from their
official sources (winget / Homebrew / apt / pip). The versions methodmaxxer's own setup runs are listed
below so you can match them, but any recent version works.
"""
import argparse, importlib.metadata as md, platform, shutil, subprocess, sys

# what methodmaxxer's own PC runs (Dec 2026) - a known-good combination
METHODMAXXER = {
    "python": "3.12", "ffmpeg": "9.0", "yt-dlp": "2026.12 (nightly)", "Pillow": "13.0", "numpy": "2.5",
    "scenedetect": "0.7", "opencv-python": "5.1", "faster-whisper": "1.2", "audio-separator": "0.49", "rapidocr_onnxruntime": "1.4",
}

PIP = {  # group -> [(pip name, import-check name)]
    "core": [("Pillow", "Pillow"), ("numpy", "numpy")],
    "finder": [("scenedetect", "scenedetect"), ("opencv-python", "opencv-python"),
               ("faster-whisper", "faster-whisper")],
    "voice": [("audio-separator[cpu]", "audio-separator"), ("audioread", "audioread")],
    "study": [("rapidocr_onnxruntime", "rapidocr_onnxruntime")],
}
WIN = platform.system() == "Windows"
MAC = platform.system() == "Darwin"


def pkg_version(name):
    try:
        return md.version(name)
    except md.PackageNotFoundError:
        return None


def tool_version(name):
    p = shutil.which(name)
    if not p:
        return None
    try:
        out = subprocess.run([p, "-version" if name.startswith("ff") else "--version"],
                             capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
        line = out[0] if out else "found"
        if name.startswith("ff") and " version " in line:
            line = line.split(" version ")[1].split()[0].split("-")[0]
        return line[:40]
    except Exception:
        return "found"


def system_install_cmd(tool):
    if WIN:
        return ["winget", "install", "-e", "--id", {"ffmpeg": "Gyan.FFmpeg", "yt-dlp": "yt-dlp.yt-dlp"}[tool],
                "--accept-package-agreements"]
    if MAC:
        return ["brew", "install", tool]
    if tool == "ffmpeg":
        return ["sudo", "apt", "install", "-y", "ffmpeg"]
    return [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"]


def check():
    rows, missing = [], {}
    py_ok = sys.version_info >= (3, 10)
    rows.append(("core", "python", platform.python_version() if py_ok else f"{platform.python_version()} (too old, need 3.10+)"))
    if not py_ok:
        missing.setdefault("core", []).append("python")
    for t in ("ffmpeg", "ffprobe"):
        v = tool_version(t)
        rows.append(("core", t, v))
        if not v:
            missing.setdefault("core", []).append("ffmpeg")
    v = tool_version("yt-dlp")
    rows.append(("online", "yt-dlp", v))
    if not v:
        missing.setdefault("online", []).append("yt-dlp")
    for grp, pkgs in PIP.items():
        for pip_name, name in pkgs:
            v = pkg_version(name)
            rows.append((grp, name, v))
            if not v:
                missing.setdefault(grp, []).append(pip_name)
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
    try:
        import split_sound
        rows.append(("sound", "score splitter", "set up" if split_sound.ready() else None))
    except Exception:
        rows.append(("sound", "score splitter", None))

    print(f"{'group':<8}{'tool':<22}{'this PC':<44}methodmaxxer uses")
    for grp, name, v in rows:
        print(f"{grp:<8}{name:<22}{(v or 'MISSING'):<44}{METHODMAXXER.get(name, '')}")
    for k in list(missing):
        missing[k] = list(dict.fromkeys(missing[k]))
    if missing:
        print("\nmissing:", "; ".join(f"{g}: {', '.join(m)}" for g, m in missing.items()))
        print("ask the user, then:  setup_check.py --install <group>   (or --install all)")
    else:
        print("\neverything for core / online / finder / voice / study is installed.")
    return missing


def install(groups, missing):
    if "python" in missing.get("core", []):
        sys.exit("Python is older than 3.10 - install Python 3.12 from python.org (or winget install Python.Python.3.12) first.")
    for g in groups:
        for item in missing.get(g, []):
            if item in ("ffmpeg", "yt-dlp"):
                cmd = system_install_cmd(item)
            else:
                cmd = [sys.executable, "-m", "pip", "install", "-U", item]
            print("+", " ".join(cmd))
            if subprocess.run(cmd).returncode:
                print(f"  ! {item} failed - install it by hand (see the command above)")
    if any(i in ("ffmpeg", "yt-dlp") for g in groups for i in missing.get(g, [])):
        print("\nffmpeg / yt-dlp were installed as system tools: open a NEW terminal (or restart the app) so they're on PATH,"
              " then run setup_check.py again.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--install", choices=["core", "online", "finder", "voice", "study", "all"])
    a = ap.parse_args()
    miss = check()
    if a.install:
        install(["core", "online", "finder", "voice", "study"] if a.install == "all" else [a.install], miss)
