#!/usr/bin/env bash
# Re-evaluate the best anisotropy-0.5 sets with 5 seeds.
C=~/workspace/PedestrianDynamics/jupedsim-dakota-calibration; V=$C/joint2/validate
one() {  # name radius T k D kw Dw aniso
  d=$V/$1_a$8; mkdir -p $d; cd $d
  for f in joint/driver_joint.py hermes/driver.py hermes/observables.py hermes/scenario.py hermes/exp_observables.json crowdqueue/driver_cq.py crowdqueue/observables_cq.py crowdqueue/scenario_cq.py crowdqueue/exp_observables_cq.json; do ln -sf $C/$f .; done
  printf '1.55 desired_speed\n%s radius\n%s time_gap\n%s strength_neighbor\n%s range_neighbor\n%s strength_geometry\n%s range_geometry\n%s neighbor_repulsion_anisotropy\n' $2 $3 $4 $5 $6 $7 $8 > params.in
  JPS_WORKERS=6 JPS_N_SEEDS=5 $C/py2 driver_joint.py params.in results.out > log.txt 2>&1
}
C5="0.155487 0.956310 2.833333 0.149534 5.953704 0.020816"   # aniso05_seed5 eval 30
D5="0.151783 0.752606 4.981481 0.078642 5.067558 0.039582"   # aniso05_seed11 eval 30
one C $C5 0.5 &
one D $D5 0.5 &
wait
