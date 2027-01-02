#!/bin/bash
# ./py.sh view.py veer        quick test
# ./py.sh view.py veer hq     final picture
: "${FILM3D_ROOT:=/tmp/film3d}"; export FILM3D_ROOT PYTHONPATH=$FILM3D_ROOT/bpylib:$(dirname "$0"); mkdir -p $FILM3D_ROOT/b3/{o,hq,tex,out}; exec python3 "$@"
