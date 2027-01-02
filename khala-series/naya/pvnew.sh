#!/bin/bash
# pvnew.sh OUT.jpg COLS shots... : make the script and timeline again, then these pictures in their own folder, and a sheet
cd $(dirname $0); o=$1; c=$2; shift 2; (cd ep1 && python3 gen.py >/dev/null && python3 ../sk/scripts/film.py timeline film.json --out out | tail -1); rm -rf ep1/pv2; PV=ep1/pv2 ../venv/bin/python ep1/blpv.py "$@" 2>&1 | grep -v CUEW | grep -i "fail\|export"; PV=ep1/pv2 ../venv/bin/python ep1/sheet.py $o $c $(cd ep1/pv2; ls *.jpg | sed 's/.jpg//')
