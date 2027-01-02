#!/usr/bin/env bash
# Renders scene 1 to out/scene01.mp4. Needs node + playwright, python3 (numpy, Pillow) and ffmpeg.
set -euo pipefail; cd "$(dirname "$0")"; N=165; F=$(mktemp -d); mkdir -p out
for i in 0 1 2 3; do node tools/frames.js scenes/s01.html "$F" $((i*42)) $(( (i+1)*42 < N ? (i+1)*42 : N )) & P[$i]=$!; done; for p in "${P[@]}"; do wait $p; done
python3 tools/mix_s01.py "$F/mix.wav"; python3 tools/finish.py "$F" $N "$F/mix.wav" out/scene01.mp4; rm -rf "$F"
