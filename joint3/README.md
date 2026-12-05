# Second joint calibration on JuPedSim 2.0

Recalibration of `CollisionFreeSpeedModel` after the first 2.0 defaults
(`../joint2/`) began to stall CrowdQueue gates on master (jupedsim #1762).
The result is the JuPedSim 2.0 default set, described in the article "How
the CollisionFreeSpeedModel defaults were calibrated" on jupedsim.org.

- JuPedSim: commit in `JUPEDSIM_COMMIT` plus `release.diff`, the release of
  stuck agents (jupedsim branch `csm-deadlock-release`).
- `port/`: the Hermes, CrowdQueue and joint drivers ported to the 2.0 route
  API. Objective as in `../joint2/`: 30 sigma-normalised residuals plus a
  stall term, 5 per stalled or failed run. Desired speed fixed at 1.55 m/s,
  `neighbor_repulsion_anisotropy` at 0.5.
- `aniso05_seed{5,11}/`: Dakota `efficient_global` studies, started by
  `run_aniso05.sh`.
- `validate/`: the best set of each study re-evaluated with 5 seeds and on
  the held-out Hermes widths 3.0 and 4.4 m (`run_validate.sh`). E is
  evaluation 31 of `aniso05_seed5`, F evaluation 33 of `aniso05_seed11`.

The defaults are set E rounded to three digits.
