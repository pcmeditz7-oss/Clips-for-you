#!/bin/bash
# resumable full render: finished shots are skipped
cd "$(dirname "$0")/../ep"; seq 0 256 | xargs -P4 -n3 node ../tools/film.js kit f1080 1920 1080 24 v >> f1080/log.txt 2>&1
