#!/usr/bin/env bash
# Re-evaluate the best joint sets with 5 seeds at anisotropy 0, 0.5 and 1.
C=~/workspace/PedestrianDynamics/jupedsim-dakota-calibration; V=$C/joint2/validate
one() {  # name radius T k D kw Dw aniso
  d=$V/$1_a$8; mkdir -p $d; cd $d
  for f in joint/driver_joint.py hermes/driver.py hermes/observables.py hermes/scenario.py hermes/exp_observables.json crowdqueue/driver_cq.py crowdqueue/observables_cq.py crowdqueue/scenario_cq.py crowdqueue/exp_observables_cq.json; do ln -sf $C/$f .; done
  printf '1.55 desired_speed\n%s radius\n%s time_gap\n%s strength_neighbor\n%s range_neighbor\n%s strength_geometry\n%s range_geometry\n%s neighbor_repulsion_anisotropy\n' $2 $3 $4 $5 $6 $7 $8 > params.in
  JPS_WORKERS=6 JPS_N_SEEDS=5 $C/py2 driver_joint.py params.in results.out > log.txt 2>&1
}
A="0.1397119342 0.6696159122 4.388888889 0.1135665295 2.604595336 0.0103909465"   # aniso0_seed5 eval 43
B="0.1113168724 1.126817558 5.154320988 0.1417146776 2.487311385 0.03124142661"   # aniso0_seed11 eval 29
(for a in 0.0 0.5 1.0; do one A $A $a; done) &
(for a in 0.0 0.5 1.0; do one B $B $a; done) &
wait
