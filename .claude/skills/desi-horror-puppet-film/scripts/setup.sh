#!/usr/bin/env bash
# Installs what the film engine needs into the project folder. Safe to run again.   bash setup.sh <project folder>
set -e
mkdir -p "${1:-.}" && cd "${1:-.}"
for c in node npm ffmpeg ffprobe python3; do command -v $c >/dev/null || { echo "MISSING: $c - install it first"; exit 1; }; done
ffmpeg -hide_banner -filters 2>/dev/null | grep -q rubberband || echo "WARNING: this ffmpeg has no rubberband filter; character voice pitch will fail"
[ -f package.json ] || echo '{"private":true}' > package.json
[ -d node_modules/three ] && [ -d node_modules/@fontsource/anton ] && [ -d node_modules/@fontsource/poppins ] || npm i --silent --no-audit --no-fund three@0.170 @fontsource/anton@5 @fontsource/poppins@5
if ! node -e "require('playwright')" 2>/dev/null; then npm i --silent --no-audit --no-fund playwright && npx playwright install chromium; fi
python3 - 2>/dev/null <<'P' || pip install -q numpy scipy soundfile opencv-python-headless piper-tts || pip install -q --break-system-packages numpy scipy soundfile opencv-python-headless piper-tts
import numpy, scipy, soundfile, cv2, importlib.util as u
assert u.find_spec('piper_tts') or u.find_spec('piper')
P
[ -f .gitignore ] || printf 'node_modules/\nout/\n' > .gitignore
echo "ready"
