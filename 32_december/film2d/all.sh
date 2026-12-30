#!/bin/bash
# render every shot that is not in v/ yet, 4 at a time
cd "$(dirname "$0")"; for k in 0 1 2 3; do node run.js v v $(seq $k 4 401) > log/v$k.txt 2>&1 & done; wait; ls v/*.mp4 | wc -l; grep -h "FAIL\|ERR" log/v?.txt
