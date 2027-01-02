#!/bin/bash
# wait.sh more minutes : returns when so many more shots are done, the time is over or nothing moves for 25 minutes
cd /tmp/film3d/b3; c0=$(ls f3/sc*/[0-9]*/done | wc -l); l=$c0; t=$(date +%s); tl=$t
while :; do c=$(ls f3/sc*/[0-9]*/done | wc -l); n=$(date +%s); [ $c -ne $l ] && { l=$c; tl=$n; }
 [ $((c-c0)) -ge $1 ] && break; [ $((n-t)) -ge $(($2*60)) ] && break; [ $((n-tl)) -ge 1500 ] && { echo "NO PROGRESS"; break; }; [ $c -ge 401 ] && break; sleep 30; done
date +%T; echo "total $c of 401"; for m in 01 02 03 04 05 06 07 08 09 10 11 12; do echo -n "sc$m $(ls f3/sc$m/*/done 2>/dev/null | wc -l)/$(cat ok/sc$m) clips $(ls f3/sc$m/out/*.mp4 2>/dev/null | wc -l) | "; done; echo; pgrep -f worker | wc -l; pgrep -f "film.py sc" | wc -l; pgrep -f comploop | wc -l; free -m | sed -n 2p; dmesg | grep -c "Killed process"; df -h . | tail -1; cat o/janitor.txt | tail -3; grep -a Traceback -A8 f3/sc*/log_*.txt | tail -5
