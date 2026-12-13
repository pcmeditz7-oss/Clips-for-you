#!/usr/bin/env python3
"""Split a film soundtrack into SPEECH / MUSIC / EFFECTS (cinematic source separation).

Used by make_short.py ("audio": "no_music") to take the movie's own score out while keeping the voices,
gunshots, punches, footsteps... so the trending song is the only music in the Short.

Model: BandIt Plus trained on Divide-and-Remaster (speech / music / effects), run with the code of
ZFTurbo's Music-Source-Separation-Training (MIT). One-time setup (about 150 MB + torch CPU):

  py -3.12 scripts/split_sound.py --setup

Usage:
  py -3.12 scripts/split_sound.py in.wav -o outdir      # -> outdir/speech.wav, music.wav, effects.wav
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

HOME = Path(os.environ.get("MCS_CACHE", Path.home() / ".cache" / "movie-clip-shorts"))
REPO = HOME / "msst"
MODELS = HOME / "models"
CFG = MODELS / "config_dnr_bandit_bsrnn_multi_mus64.yaml"
CKPT = MODELS / "model_bandit_plus_dnr_sdr_11.47.chpt"
REL = "https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v.1.0.3/"
PIP = ["torch", "torchaudio", "spafe", "pytorch_lightning", "ml_collections", "pyyaml", "einops", "librosa", "soundfile"]


def setup():
    HOME.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    if not REPO.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1",
                        "https://github.com/ZFTurbo/Music-Source-Separation-Training.git", str(REPO)], check=True)
    for f in (CFG, CKPT):
        if not f.exists():
            print(f"downloading {f.name} ...")
            subprocess.run(["curl", "-sL", "-o", str(f), REL + f.name], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *PIP], check=True)
    print(f"ready: {HOME}")


def ready():
    return REPO.exists() and CFG.exists() and CKPT.exists() and CKPT.stat().st_size > 100_000_000


def split(src, outdir, device=None):
    """src: any audio/video file. Writes speech.wav, music.wav, effects.wav (44.1 kHz stereo) into outdir."""
    if not ready():
        sys.exit("sound splitter not set up - run: py -3.12 scripts/split_sound.py --setup")
    import numpy as np
    import torch, yaml, soundfile as sf
    from ml_collections import ConfigDict
    sys.path.insert(0, str(REPO))
    # models/bandit/core/__init__.py pulls in the training stack (asteroid, metrics, datasets) - register the
    # package without running it, so only the model code itself is imported
    import types
    if "models.bandit.core" not in sys.modules:
        pkg = types.ModuleType("models.bandit.core")
        pkg.__path__ = [str(REPO / "models" / "bandit" / "core")]
        sys.modules["models.bandit.core"] = pkg
    from models.bandit.core.model import MultiMaskMultiSourceBandSplitRNNSimple

    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    cfg = ConfigDict(yaml.load(open(CFG, encoding="utf-8"), Loader=yaml.FullLoader))
    sr = int(cfg.audio.sample_rate)
    raw = subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-i", str(src), "-vn", "-ac", "2", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy()          # (2, T)

    model = MultiMaskMultiSourceBandSplitRNNSimple(**cfg.model)
    sd = torch.load(str(CKPT), map_location="cpu", weights_only=True)   # tensors only, never runs pickled code
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    model.load_state_dict(sd)
    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(dev).eval()

    # overlapping windows with a fade-weighted overlap-add (chunk = the model's training length)
    chunk, T = int(cfg.audio.chunk_size), x.shape[1]
    hop = chunk // 2
    pad = max(0, chunk - T)
    xp = np.pad(x, ((0, 0), (0, pad + chunk)))
    stems = list(cfg.model.stems)
    acc = np.zeros((len(stems), 2, xp.shape[1]), np.float32)
    wsum = np.zeros(xp.shape[1], np.float32)
    win = np.hanning(chunk).astype(np.float32) + 1e-3
    with torch.no_grad():
        for s0 in range(0, max(1, T + pad - hop), hop):
            seg = torch.from_numpy(xp[:, s0:s0 + chunk][None]).to(dev)
            y = model(seg)[0].cpu().numpy()                           # (stems, 2, chunk)
            acc[:, :, s0:s0 + chunk] += y * win
            wsum[s0:s0 + chunk] += win
    out = acc[:, :, :T] / wsum[:T]
    paths = {}
    for i, name in enumerate(stems):
        p = outdir / f"{name}.wav"
        sf.write(str(p), out[i].T, sr, subtype="FLOAT")
        paths[name] = p
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("-o", default="stems")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()
    if a.setup:
        setup()
        return
    if not a.src:
        ap.error("give an input file (or --setup)")
    for k, v in split(a.src, a.o, "cpu" if a.cpu else None).items():
        print(k, v)


if __name__ == "__main__":
    main()
