#!/bin/bash
# The finished episode as 9:16 parts for Instagram.  bash ep1/insta.sh   (run in the series folder, after the film is rendered)
# 1 where are the heads and hands in every frame  2 some wide shots again as upright pictures  3 words, labels, cards  4 picture  5 sound and joining  6 covers
set -e
export PUPPET_NM=$PWD/node_modules; PY=venv/bin/python; T=ep1/out/work/timeline.json; V=ep1/vout; LAST=$($PY -c "import json; print(len(json.load(open('$T'))['shots']) - 1)")
[ -f ep1/v/heads/$LAST.json ] || node ep1/heads.cjs $T ep1/v/heads 0 $LAST
$PY ep1/vcam.py; mkdir -p $V/work $V/frames ep1/v/parts; cp ep1/out/work/tl_v.json $V/work/timeline.json
ln -sfn $PWD/ep1/out/work/photos $V/work/photos; ln -sfn $PWD/ep1/out/titles $V/titles; ln -sf $PWD/ep1/out/work/mix.wav $V/work/mix.wav
UPRIGHT=1 $PY run.py ep1/film.json $V --size 720x1280 --spp 2 --jobs 2 --threads 2 --only $($PY -c "import sys; sys.path.insert(0, 'ep1'); from vcam import V; print(*V)")
node ep1/vtitles.cjs; $PY ep1/vcards.py
$PY ep1/vert.py 1 2 3 4 5 6 7 8 9 10
python3 ep1/vsound.py 1 2 3 4 5 6 7 8 9 10 --join
$PY ep1/vcover.py 1:688:90 2:2735 3:4000 4:5575 5:5510 6:7990 7:9490 8:10972:260 9:12340:330 10:14672:170
