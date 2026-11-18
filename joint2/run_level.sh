#!/usr/bin/env bash
# Run the EGO studies of one anisotropy level, one seed after the other.
set -e
cd "$(dirname "$0")"
for s in 5 11; do
  (cd "aniso$1_seed$s" && JPS_WORKERS=6 JPS_N_SEEDS=2 ~/opt/dakota/bin/dakota -i dakota.in -o dakota.out > console.log 2>&1)
done
