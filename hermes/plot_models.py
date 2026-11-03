"""Model comparison figure for the note: experiment with acceptance band, CFSM
defaults, CFSM set A, and the calibrated AVM, CFSM V3 and WarpDriver (six-seed
mean, min-max bars). Also prints the six-seed weighted residual norm of every
set on the three calibration widths, as defined in the note.
Usage: python3 plot_models.py [out.png]   (PDF and PNG also land in hermes/)"""
import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).parent
RES = HERE.parent / "results"
W, CAL = [2.4, 3.0, 3.6, 4.4, 5.0], [2.4, 3.6, 5.0]
REL = {"flow": 0.06, "density": 0.10, "speed": 0.10}

# --- Data ---
exp = {float(k): v for k, v in json.load(open(HERE / "exp_observables.json")).items()}
base = {v["b"]: v["sim"] for v in json.load(open(RES / "baseline.json")).values()}
sets = {
    "CFSM, set A": json.load(open(RES / "validation_seed5.json"))["sim"],
    "CFSM, set B": json.load(open(RES / "validation_seed9.json"))["sim"],
    "AVM": json.load(open(HERE / "avm/validation/validation.json"))["sim"],
    "CFSM V3": json.load(open(HERE / "cfsm_v3/validation/validation.json"))["sim"],
    "WarpDriver": json.load(open(HERE / "warp/validation/validation.json"))["sim"],
}
for name, val in sets.items():
    f = sum(((np.mean(val[str(w)][k]) - exp[w][k]) / (REL[k] * exp[w][k])) ** 2 for w in CAL for k in REL)
    bad = [(w, k) for w in W for k in REL if abs(np.mean(val[str(w)][k]) / exp[w][k] - 1) > REL[k]]
    print(f"{name:12s} six-seed weighted norm {np.sqrt(f):5.2f}   outside tolerance: {len(bad)} of 15  {bad}")

# --- Style Setup ---
import figstyle as fs

fs.apply()
cube = fs.CUBE
# colour and marker: meaning is encoded twice
style = {
    "CFSM, set A": dict(color=fs.RED, marker="^", ls="-"),
    "AVM": dict(color=fs.BLUE, marker="o", ls="-"),
    "CFSM V3": dict(color=fs.ORANGE, marker="v", ls="--"),
    "WarpDriver": dict(color=cube[0], marker="s", ls=":", mec=cube[3]),
}
labels = {"flow": "flow J [1/s]", "density": r"density [1/m$^2$]", "speed": "speed [m/s]"}

# --- Plot ---
fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), dpi=150)
for i, (ax, k) in enumerate(zip(axes, labels)):
    e = np.array([exp[w][k] for w in W])
    ax.fill_between(W, e * (1 - REL[k]), e * (1 + REL[k]), color="0.88", lw=0, label="acceptance band")
    ax.plot(W, e, "o-", color="black", lw=2, ms=6, zorder=5, label="experiment")
    ax.plot(W, [base[w][k] for w in W], "s--", color="grey", ms=5, lw=1.5, label="CFSM defaults")
    for name, st in style.items():
        val = sets[name]
        m = np.array([np.mean(val[str(w)][k]) for w in W])
        lo = np.array([np.min(val[str(w)][k]) for w in W]); hi = np.array([np.max(val[str(w)][k]) for w in W])
        ax.errorbar(W, m, yerr=[m - lo, hi - m], capsize=3, ms=6, lw=1.6, elinewidth=1, label=f"{name} calibrated", **st)
    for w in W:
        if w not in CAL:
            ax.axvline(w, color="lightgrey", ls=":", lw=1, zorder=0)
    ax.set_title(fs.letter(i) + labels[k])
    ax.set_xlabel("bottleneck width b [m]", labelpad=6)
    ax.set_xticks(W)
    fs.panel(ax)
axes[0].text(3.0, axes[0].get_ylim()[1] * 0.97, "dotted: held out", ha="left", va="top", fontsize=8.5, color="dimgrey")

handles, names = axes[0].get_legend_handles_labels()
fig.legend(handles, names, loc="lower center", ncol=4, fontsize=9.5, bbox_to_anchor=(0.5, -0.14), **fs.LEGEND)
def misses(n):
    return {(w, k) for w in W for k in REL if abs(np.mean(sets[n][str(w)][k]) / exp[w][k] - 1) > REL[k]}
shared = sorted(misses("AVM") & misses("CFSM, set A"))
fs.note(fig, "AVM runs next to set A; both miss the " + " and ".join(f"{w} m {k}" for w, k in shared), y=0.985)
fig.tight_layout(rect=(0, 0, 1, 0.97))

# --- Save ---
fs.save(fig, HERE / "models_validation.png")
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=150, bbox_inches="tight")
print("ok")
