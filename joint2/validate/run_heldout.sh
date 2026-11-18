#!/usr/bin/env bash
# Hermes widths left out of the calibration, 5 seeds, sigma-normalised residuals.
C=~/workspace/PedestrianDynamics/jupedsim-dakota-calibration; V=$C/joint2/validate
for s in A_a0.5 C_a0.5; do
  (cd $V/heldout_$s && HERMES_WIDTHS=3.0,4.4 HERMES_RESIDUALS=1 HERMES_NORMALIZE=1 JPS_N_SEEDS=5 JPS_WORKERS=6 \
     $C/py2 $C/hermes/driver.py params.in results.out > log.txt 2>&1) &
done
wait
