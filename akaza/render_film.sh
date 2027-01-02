#!/usr/bin/env bash
# Renders the whole film to out/akaza_full.mp4. Needs node + playwright, python3 (numpy, Pillow) and ffmpeg.
# FRAMES=dir keeps the drawn frames; FROM/TO redraws only part of them.
set -euo pipefail; cd "$(dirname "$0")"; N=1839; F=${FRAMES:-$(mktemp -d)}; A=${FROM:-0}; B=${TO:-$N}; mkdir -p out "$F"
L=$(( (B-A+3)/4 )); for i in 0 1 2 3; do s=$((A+i*L)); e=$((s+L<B?s+L:B)); [ $s -lt $e ] && { node tools/frames.js scenes/film.html "$F" $s $e & P[$i]=$!; }; done; for p in "${P[@]}"; do wait $p; done
python3 tools/mix_film.py "$F/mix.wav"; python3 tools/finish.py "$F" $N "$F/mix.wav" out/akaza_full.mp4; [ -n "${FRAMES:-}" ] || rm -rf "$F"
