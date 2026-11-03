#!/bin/zsh
# Part-1 chain for one alternative model: Morris screening and EGO calibration
# in parallel, then validation on all five widths. Sobol only with SOBOL=1
# (its input still lists every parameter; prune to the Morris group first).
# Usage: ./run_models.sh cfsm_v3|avm|sfm|warp
set -e
setopt null_glob
command -v dakota >/dev/null || export PATH=~/opt/dakota/bin:$PATH
H=$(cd "$(dirname "$0")" && pwd)
M=$1
[ -d "$H/$M" ] || { echo "unknown model $M"; exit 1 }
builtin cd "$H/$M"
W=2.4,3.6,5.0
for d in morris_r20 calib_v0fixed; do rm -rf "$d/runs" "$d/dakota.rst" "$d"/LHS_* "$d"/*.dat "$d/dakota.out" "$d/console.log" "$d"/fort.*; done
( builtin cd morris_r20 && HERMES_WIDTHS=$W dakota -i dakota.in -o dakota.out > console.log 2>&1 ) &
( builtin cd calib_v0fixed && HERMES_RESIDUALS=1 JPS_N_SEEDS=2 HERMES_WIDTHS=$W dakota -i dakota.in -o dakota.out > console.log 2>&1 ) &
wait
echo "$M morris+calib done $(date)"
if [ -n "$SOBOL" ]; then
  ( builtin cd sobol_N80_s3 && rm -rf runs dakota.rst LHS_* fort.* && HERMES_WIDTHS=$W dakota -i dakota.in -o dakota.out > console.log 2>&1 )
  echo "$M sobol done $(date)"
fi
python3 "$H/validate_model.py" "$M" > logs_validation.txt
for d in morris_r20 calib_v0fixed sobol_N80_s3; do rm -rf "$d/runs" "$d/dakota.rst" "$d"/LHS_* "$d"/fort.*; done
echo "$M ALL DONE $(date)"
