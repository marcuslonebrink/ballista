#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$PWD" in *" "*) echo "Use a path without spaces for ngspice" >&2; exit 1;; esac
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for model in sweep clock_cal direct_transients diagnostics run_hybrid analyze_report; do
    echo "Running $model"
    python3 "models/$model.py"
done
