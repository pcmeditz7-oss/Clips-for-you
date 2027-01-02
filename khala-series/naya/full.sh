#!/bin/bash
# full.sh : every shot, up to three rounds (finished frames are skipped)
cd "$(dirname "$0")"; for r in 1 2 3; do echo "round $r $(date +%H:%M:%S)"; ../venv/bin/python run.py ep1/film.json ep1/out --size 1280x720 --spp 2 --jobs 3 --threads 2 --only $(seq 0 310); done; echo "ALL DONE $(date +%H:%M:%S)"
