#!/usr/bin/env python3
"""Validate a calibrated alternative model (models.py) on all five widths,
six seeds, as validate.py does for the CFSM. Reads the best parameters from
the model's calib_v0fixed/dakota.out unless a JSON file is given.
Usage: python3 validate_model.py MODEL [best_params.json]
Output: MODEL/validation/validation.json and MODEL/validation.png
"""
import json
import pathlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import driver
import models

HERE = pathlib.Path(__file__).parent
WIDTHS, SEEDS, CAL = [2.4, 3.0, 3.6, 4.4, 5.0], [1, 2, 3, 4, 5, 6], {2.4, 3.6, 5.0}
OBS = ("flow", "density", "speed")


def best_from_dakota(path):
    """Parse '<<<<< Best parameters' of a Dakota calibration output; state variables included."""
    text = open(path).read()
    block = text.rsplit("<<<<< Best parameters", 1)[1]
    out = {}
    for line in block.splitlines()[1:]:
        m = re.match(r"\s*(\S+)\s+(\S+)\s*$", line)
        if not m:
            break
        out[m.group(2)] = float(m.group(1))
    return out


def report(model, kw, sim, status, out):
    """Write validation.json and validation.png and print the width table."""
    exp = {float(k): v for k, v in json.load(open(HERE / "exp_observables.json")).items()}
    base = {v["b"]: v["sim"] for v in json.load(open(HERE.parent / "results/baseline.json")).values()}
    json.dump({"model": model, "params": kw, "sim": sim, "status": status}, open(out / "validation.json", "w"), indent=1)

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    labels = {"flow": "flow J [1/s]", "density": "density [1/m$^2$]", "speed": "speed [m/s]"}
    print(f"{'b':>4} {'':>4} | {'J_exp':>6} {'J_cal':>6} | {'rho_exp':>7} {'rho_cal':>7} | {'v_exp':>5} {'v_cal':>5}")
    for ax, k in zip(axes, labels):
        ax.plot(WIDTHS, [exp[w][k] for w in WIDTHS], "ko-", label="experiment")
        ax.plot(WIDTHS, [base[w][k] for w in WIDTHS], "s--", color="gray", label="CFSM defaults")
        m = [np.mean(sim[w][k]) for w in WIDTHS]; s = [np.std(sim[w][k], ddof=1) for w in WIDTHS]
        ax.errorbar(WIDTHS, m, yerr=s, fmt="^-", color="C3", capsize=3, label=f"{model} calibrated")
        for w in WIDTHS:
            if w not in CAL: ax.axvline(w, color="C3", ls=":", lw=0.8)
        ax.set_xlabel("bottleneck width b [m]"); ax.set_ylabel(labels[k])
    for w in WIDTHS:
        tag = "cal" if w in CAL else "VAL"
        print(f"{w:4.1f} {tag:>4} | {exp[w]['flow']:6.2f} {np.mean(sim[w]['flow']):6.2f} | {exp[w]['density']:7.2f} {np.mean(sim[w]['density']):7.2f} | {exp[w]['speed']:5.2f} {np.mean(sim[w]['speed']):5.2f}")
    n_ok = sum(a["status"] == "completed" for a in status)
    print(f"{n_ok} of {len(status)} runs completed")
    axes[0].legend(); axes[0].set_title("dotted: held-out widths")
    fig.tight_layout(); fig.savefig(HERE / model / "validation.png", dpi=150)


if __name__ == "__main__":
    model = sys.argv[1]
    if len(sys.argv) > 2:
        kw = json.load(open(sys.argv[2]))
    else:
        kw = best_from_dakota(HERE / model / "calib_v0fixed" / "dakota.out")
    kw = {k: v for k, v in kw.items() if k in models.param_names(model)}
    kw.setdefault("desired_speed", 1.55)
    print(model, kw)
    out = HERE / model / "validation"; out.mkdir(exist_ok=True)
    jobs = [(w, s, str(out / f"b{w}_s{s}.sqlite"), kw, model) for w in WIDTHS for s in SEEDS]
    with ProcessPoolExecutor(10) as ex:
        res = list(ex.map(driver.one, *zip(*jobs)))
    sim = {w: {k: [r[k] for (ww, *_), r in zip(jobs, res) if ww == w] for k in OBS} for w in WIDTHS}
    report(model, kw, sim, [r["_audit"] for r in res], out)
    for f in out.glob("*.sqlite"): f.unlink()
