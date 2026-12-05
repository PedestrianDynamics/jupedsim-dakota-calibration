#!/usr/bin/env bash
# EGO studies at neighbor_repulsion_anisotropy 0.5 on master + the CSM deadlock release,
# both optimizer seeds side by side (same set-up as ../joint2/run_aniso05.sh).
cd "$(dirname "$0")"
for s in 5 11; do
  (cd "aniso05_seed$s" && JPS_WORKERS=6 JPS_N_SEEDS=3 ~/opt/dakota/bin/dakota -i dakota.in -o dakota.out > console.log 2>&1) &
done
wait
