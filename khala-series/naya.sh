#!/usr/bin/env bash
# bash naya.sh [folder]  -> after setup.sh: the part "rl" of the working folder, for Episode 1 with the people of the reference video (30 pictures a second, hard cuts).
# The faces (web/engine/faces/o_*.jpg/json) are not in this repository. Make them from your own video with the scripts in reference/ and put them into work/web/engine/faces.
set -e
cd "$(dirname "$0")"; H=$PWD; W=$(cd "${1:-work}" && pwd); R=$W/rl; mkdir -p "$R/sk/scripts"
cp -r "$H/naya/." "$R/"; rm -rf "$R/scripts"; cp "$W/sk/scripts/"* "$R/sk/scripts/"; cp "$H/naya/scripts/film.py" "$R/sk/scripts/"
ln -sfn ../web "$R/web"; ln -sfn ../web/engine "$R/sk/engine"; ln -sfn ../node_modules "$R/node_modules"
for f in bl.py post.py plan.py run.py fx.py cards.py card.cjs grade.json look.json; do cp "$W/$f" "$R/"; done   # run.py works with the files that lie next to it
for d in sfx voice cards look photos; do [ -e "$W/ep1/$d" ] && cp -r "$W/ep1/$d" "$R/ep1/" || true; done
mkdir -p "$R/t1"; echo "ready: $R   (then: cd rl/ep1 && python3 gen.py && cd .. && ../venv/bin/python run.py ep1/film.json ep1/out --size 1280x720 --spp 2 --jobs 2 --threads 2)"
