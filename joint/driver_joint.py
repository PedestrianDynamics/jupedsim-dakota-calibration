#!/usr/bin/env python3
"""Joint Dakota driver: Hermes (3 widths) + CrowdQueue baseline runs, sigma-normalised
residuals concatenated (9 + 21 = 30), plus one stall term (31 in total).
Usage: python3 driver_joint.py params.in results.out
Env:   JOINT_STALL_WEIGHT  residual per stalled or failed run (default 5, i.e. 25 in the
                           squared norm, about one observable off by 5 sigma)"""
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path.cwd()  # Dakota work directory, where all drivers are linked
params, results = sys.argv[1], sys.argv[2]
env = dict(os.environ, HERMES_RESIDUALS="1", HERMES_NORMALIZE="1", HERMES_WIDTHS="2.4,3.6,5.0",
           HERMES_STATUS_FILE="hermes_evaluation_status.json",
           CQ_RESIDUALS="1", CQ_RUNS="090_c_12_h0,110_c_12_h0,170_q_12_h0,190_q_34_h0,270_c_34_h0,030_c_56_h0,150_q_56_h0",
           CQ_STATUS_FILE="crowdqueue_evaluation_status.json",
           JPS_N_SEEDS=os.environ.get("JPS_N_SEEDS", "2"))
subprocess.run([sys.executable, str(HERE / "driver.py"), params, "res_hermes.out"], check=True, env=env)
subprocess.run([sys.executable, str(HERE / "driver_cq.py"), params, "res_cq.out"], check=True, env=env)
# a stalled run keeps partial observables that can look fine, so stalls are penalised explicitly
hermes = json.load(open("hermes_evaluation_status.json"))["records"]
cq = json.load(open("crowdqueue_evaluation_status.json"))["records"]
n_stalled = sum(r["status"] != "completed" for r in hermes) + sum(r["status"] in ("stalled", "failed") for r in cq)
with open(results, "w") as out:
    out.write(open("res_hermes.out").read()); out.write(open("res_cq.out").read())
    out.write(f"{float(os.environ.get('JOINT_STALL_WEIGHT', '5')) * n_stalled:.5f} stalls\n")
