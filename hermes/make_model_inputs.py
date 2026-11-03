#!/usr/bin/env python3
"""Write the Dakota inputs for the alternative models (models.py):
<model>/morris_r20, <model>/sobol_N80_s3 and <model>/calib_v0fixed, mirroring
the CFSM inputs one level up. Bounds are the screening ranges; after Morris,
prune the Sobol and calibration variable blocks to the influential group as
was done for the CFSM (its Sobol and calibration use 5 and 4 of 7 parameters).
Run:  python3 make_model_inputs.py [model ...]
"""
import pathlib
import sys

import models

HERE = pathlib.Path(__file__).resolve().parent
# name: (default, lower, upper); desired_speed is screened, then fixed at 1.55
BOUNDS = {
    "desired_speed": (1.2, 0.8, 1.8),
    "radius": (0.20, 0.12, 0.25),          # <= 0.26 so 350 agents fit the holding area
    "time_gap": (1.0, 0.10, 1.20),
    "strength_neighbor_repulsion": (8.0, 0.2, 15.0),
    "range_neighbor_repulsion": (0.1, 0.02, 0.50),
    "strength_geometry_repulsion": (5.0, 1.0, 10.0),
    "range_geometry_repulsion": (0.02, 0.01, 0.20),
    "range_x_scale": (20.0, 5.0, 40.0),
    "range_y_scale": (8.0, 2.0, 16.0),
    "theta_max_upper_bound": (1.57, 0.30, 1.57),
    "agent_buffer": (0.0, 0.0, 0.20),
    "pushout_strength": (0.3, 0.0, 1.0),
    "wall_buffer_distance": (0.1, 0.02, 0.30),
    "anticipation_time": (1.0, 0.1, 2.0),
    "reaction_time": (0.5, 0.1, 1.0),
    "body_force": (120000.0, 30000.0, 240000.0),
    "friction": (240000.0, 60000.0, 480000.0),
    "mass": (80.0, 60.0, 100.0),
    "agent_scale": (2000.0, 500.0, 5000.0),
    "obstacle_scale": (2000.0, 500.0, 5000.0),
    "force_distance": (0.08, 0.02, 0.20),
    "time_horizon": (2.0, 0.5, 4.0),
    "step_size": (0.5, 0.1, 1.0),
    "sigma": (0.3, 0.1, 0.6),
    "time_uncertainty": (0.5, 0.1, 1.0),
    "velocity_uncertainty_x": (0.2, 0.05, 0.5),
    "velocity_uncertainty_y": (0.2, 0.05, 0.5),
}
RESP = "'flow_2.4' 'density_2.4' 'speed_2.4' 'flow_3.6' 'density_3.6' 'speed_3.6' 'flow_5.0' 'density_5.0' 'speed_5.0'"
WEIGHTS = "7.6 3.2 977   3.4 4.3 517   1.45 6.0 252"


def interface(model):
    return f"""interface
  fork
    analysis_drivers = 'env HERMES_MODEL={model} python3 driver.py'
    parameters_file  = 'params.in'
    results_file     = 'results.out'
    work_directory named 'runs/run' directory_tag
    link_files = '../../driver.py' '../../observables.py' '../../scenario.py' '../../models.py' '../../exp_observables.json'
  asynchronous evaluation_concurrency = 1
"""


def responses(calibration):
    if calibration:
        return f"responses\n  calibration_terms = 9\n    descriptors {RESP}\n    weights = {WEIGHTS}\n  no_gradients\n  no_hessians\n"
    return f"responses\n  response_functions = 9\n    descriptors {RESP}\n  no_gradients\n  no_hessians\n"


def row(label, names, i):
    return f"    {label:<14}" + "  ".join(f"{BOUNDS[n][i]:g}" for n in names)


def morris(model, names):
    k = len(names)
    return f"""# Morris one-at-a-time screening of the {k} {model} parameters on the Hermes
# bottleneck observables; samples = 20 * (n_vars + 1).
# Run:  HERMES_WIDTHS=2.4,3.6,5.0 dakota -i dakota.in -o dakota.out

environment
  tabular_data
    tabular_data_file = 'morris_samples.dat'

method
  psuade_moat
    samples = {20 * (k + 1)}
    partitions = 3
    seed = 12

variables
  continuous_design = {k}
    descriptors  {' '.join(repr(n) for n in names)}
{row('lower_bounds', names, 1)}
{row('upper_bounds', names, 2)}

{interface(model)}
{responses(False)}"""


def sobol(model, names):
    k = len(names)
    return f"""# Sobol indices, 80 base samples, seed 3, all {k} {model} parameters:
# cost 80*({k}+2) = {80 * (k + 2)} evaluations. Prune to the Morris group first.
# Run:  HERMES_WIDTHS=2.4,3.6,5.0 dakota -i dakota.in -o dakota.out

environment
  tabular_data
    tabular_data_file = 'sobol_samples.dat'

method
  sampling
    sample_type lhs
    samples = 80
    seed = 3
    variance_based_decomp

variables
  uniform_uncertain = {k}
    descriptors  {' '.join(repr(n) for n in names)}
{row('lower_bounds', names, 1)}
{row('upper_bounds', names, 2)}

{interface(model)}
{responses(False)}"""


def calib(model, names):
    free = [n for n in names if n != "desired_speed"]
    k = len(free)
    return f"""# {model} calibration with desired_speed FIXED at the measured free speed 1.55 m/s
# (b = 3.0 and 4.4 held out). Residuals = sim - experiment for flow, density,
# speed per width; 2 seeds averaged; weights = 1/sigma^2 as for the CFSM.
# Run:  HERMES_RESIDUALS=1 JPS_N_SEEDS=2 HERMES_WIDTHS=2.4,3.6,5.0 dakota -i dakota.in -o dakota.out

environment
  tabular_data
    tabular_data_file = 'calib_history.dat'

method
  efficient_global
    seed = 5
    max_iterations = 60
    convergence_tolerance = 1.e-4

variables
  continuous_design = {k}
    descriptors  {' '.join(repr(n) for n in free)}
{row('initial_point', free, 0)}
{row('lower_bounds', free, 1)}
{row('upper_bounds', free, 2)}
  continuous_state = 1
    descriptors    'desired_speed'
    initial_state   1.55

{interface(model)}
{responses(True)}"""


def main():
    # gcfm has no Dakota inputs: it needs dt <= 2 ms (README, other operational models)
    for model in sys.argv[1:] or [m for m in models.MODELS if m != "gcfm"]:
        names = models.param_names(model)
        for stage, fn in [("morris_r20", morris), ("sobol_N80_s3", sobol), ("calib_v0fixed", calib)]:
            d = HERE / model / stage
            d.mkdir(parents=True, exist_ok=True)
            (d / "dakota.in").write_text(fn(model, names))
            print(d / "dakota.in")


if __name__ == "__main__":
    main()
