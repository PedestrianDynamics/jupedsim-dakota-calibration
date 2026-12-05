#!/usr/bin/env bash
# Best sets of joint3 re-evaluated with 5 seeds, and on the held-out Hermes widths 3.0 and 4.4 m.
C=~/workspace/PedestrianDynamics/jupedsim-dakota-calibration; V=$C/joint3/validate
one() {  # name radius T k D kw Dw
  d=$V/$1; mkdir -p $d/heldout; cd $d
  for f in driver_joint.py driver.py observables.py scenario.py exp_observables.json driver_cq.py observables_cq.py scenario_cq.py exp_observables_cq.json; do ln -sf $C/joint3/port/$f .; done
  printf '1.55 desired_speed\n%s radius\n%s time_gap\n%s strength_neighbor\n%s range_neighbor\n%s strength_geometry\n%s range_geometry\n0.5 neighbor_repulsion_anisotropy\n' $2 $3 $4 $5 $6 $7 > params.in
  JPS_WORKERS=6 JPS_N_SEEDS=5 $C/py3 driver_joint.py params.in results.out > log.txt 2>&1
  cd heldout; cp ../params.in .
  HERMES_WIDTHS=3.0,4.4 HERMES_RESIDUALS=1 HERMES_NORMALIZE=1 JPS_N_SEEDS=5 JPS_WORKERS=6 $C/py3 $C/joint3/port/driver.py params.in results.out > log.txt 2>&1
}
E="0.1185871056 1.010631001 3.339506173 0.1292043896 5.771262003 0.05157064472"   # aniso05_seed5 eval 31
F="0.1135116598 1.001577503 1.944444444 0.1745541838 1.939986283 0.101611797"   # aniso05_seed11 eval 33
one E $E &
one F $F &
wait
