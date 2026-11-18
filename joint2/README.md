# Joint calibration on JuPedSim 2.0

Recalibration of `CollisionFreeSpeedModel` for the JuPedSim 2.0 default
parameters (jupedsim issue #1723), written up in part 3 of the notes series
"Calibrating a pedestrian model against real data" on pedestriandynamics.org.

- JuPedSim: main branch, commit in `JUPEDSIM_COMMIT`. Put the built package
  in `../jps-stage/` and run everything through `../py2`.
- Objective: the 30 sigma-normalised residuals of `../joint/` (Hermes 2.4,
  3.6, 5.0 m and seven CrowdQueue h0 runs) plus a stall term, 5 per stalled
  or failed run. Desired speed fixed at 1.55 m/s.
- `aniso{0,1,05}_seed{5,11}/`: Dakota `efficient_global` studies with
  `neighbor_repulsion_anisotropy` fixed at 0, 1 and 0.5 (`dakota.in`,
  `dakota.out`, `joint_history.dat`). `run_level.sh` and `run_aniso05.sh`
  start them.
- `validate/`: best sets re-evaluated with 5 seeds (`run_validate.sh`,
  `run_validate05.sh`) and on the held-out Hermes widths 3.0 and 4.4 m
  (`run_heldout.sh`, `heldout_*`).
- `plot_results.py`: `figures/calibration_results.png`.

The proposed defaults are set C of `aniso05_seed5` (evaluation 30) with
anisotropy 0.5.
