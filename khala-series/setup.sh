#!/usr/bin/env bash
# bash setup.sh [folder]  -> a ready working folder for the series (default: work). Needs node, ffmpeg and Python 3.13 (for bpy, Blender as a Python module).
set -e
cd "$(dirname "$0")"; H=$PWD; SK=$H/../.claude/skills/desi-horror-puppet-film; mkdir -p "${1:-work}"; W=$(cd "${1:-work}" && pwd)
bash "$SK/scripts/setup.sh" "$W"
mkdir -p "$W/web/engine" "$W/sk"; cp -r "$SK/engine/." "$W/web/engine/"; cp -r "$H/engine/." "$W/web/engine/"; cp -r "$SK/scripts" "$W/sk/"; cp "$H/scripts/film.py" "$W/sk/scripts/"; ln -sfn ../web/engine "$W/sk/engine"
cp "$H"/blender/* "$W/"; cp -r "$H/cast" "$H/trial" "$H/ep1" "$W/"
[ -x "$W/venv/bin/python" ] || python3.13 -m venv "$W/venv"
"$W/venv/bin/python" -c 'import bpy, cv2, OpenEXR' 2>/dev/null || "$W/venv/bin/pip" install -q bpy==5.3.1 numpy opencv-python-headless OpenEXR
echo "ready: $W"
