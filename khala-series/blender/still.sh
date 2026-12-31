#!/bin/bash
# still.sh DATA OUT RES SPP SIZE shot ...  -> first frame of each shot, two at a time, graded
cd "$(dirname "$0")"; D=$1; O=$2; R=$3; N=$4; Z=$5; shift 5; mkdir -p $O
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'f=$(venv/bin/python -c "import json;print(json.load(open(\"'$D'/s$(printf %02d {}).json\"))[\"a\"])"); timeout 200 venv/bin/python bl.py '$D' '$O'/{} --shot {} --frames $f --res '$R' --spp '$N' --size '$Z' --threads 2 2>&1 | grep -i "error\|frame\|Trace"; venv/bin/python post.py '$O'/{} '$O'/{}/$(printf f%05d.exr $f):$f:{}; mv '$O'/{}/*.jpg '$O'/s$(printf %02d {}).jpg'
