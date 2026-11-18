"""Figure 5: experiment with acceptance band (6 % flow, 10 % density, 10 % speed),
default model, and the two calibrated sets (mean and full range over six seeds).
Usage: python3 plot_validation.py [out.png]   (PDF and PNG also land in hermes/)"""
import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import figstyle as fs

HERE = pathlib.Path(__file__).parent
RES = HERE.parent / "results"
W, CAL = [2.4, 3.0, 3.6, 4.4, 5.0], {2.4, 3.6, 5.0}
REL = {"flow": 0.06, "density": 0.10, "speed": 0.10}

# --- Data ---
exp = {float(k): v for k, v in json.load(open(HERE / "exp_observables.json")).items()}
base = {v["b"]: v["sim"] for v in json.load(open(RES / "baseline.json")).values()}
valA = json.load(open(RES / "validation_seed5.json"))["sim"]
valB = json.load(open(RES / "validation_seed9.json"))["sim"]
labels = {"flow": "flow J [1/s]", "density": r"density [1/m$^2$]", "speed": "speed [m/s]"}
sets = ((valA, fs.RED, "^", "-", "set A calibrated (long gap, weak repulsion)"),
        (valB, fs.BLUE, "v", "--", "set B calibrated (short gap, strong repulsion)"))

# --- Plot ---
fs.apply()
fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), dpi=150)
for i, (ax, k) in enumerate(zip(axes, labels)):
    e = np.array([exp[w][k] for w in W])
    ax.fill_between(W, e * (1 - REL[k]), e * (1 + REL[k]), color="0.88", lw=0, label="acceptance band")
    ax.plot(W, e, "o-", color="black", lw=2, ms=6, zorder=5, label="experiment")
    ax.plot(W, [base[w][k] for w in W], "s--", color="grey", ms=5, lw=1.5, label="CFSM defaults")
    for val, col, mk, ls, lab in sets:
        m = np.array([np.mean(val[str(w)][k]) for w in W])
        lo = np.array([np.min(val[str(w)][k]) for w in W]); hi = np.array([np.max(val[str(w)][k]) for w in W])
        ax.errorbar(W, m, yerr=[m - lo, hi - m], color=col, marker=mk, ls=ls, capsize=3, ms=6, lw=1.6, elinewidth=1, label=lab)
    for w in W:
        if w not in CAL:
            ax.axvline(w, color="lightgrey", ls=":", lw=1, zorder=0)
    ax.set_title(fs.letter(i) + labels[k])
    ax.set_xlabel("bottleneck width b [m]", labelpad=6)
    ax.set_xticks(W); ax.set_ylim(bottom=0)
    fs.panel(ax)
axes[0].text(3.0, axes[0].get_ylim()[1] * 0.97, "dotted: held out", ha="left", va="top", fontsize=8.5, color=fs.GREY)
handles, names = axes[0].get_legend_handles_labels()
fig.legend(handles, names, loc="lower center", ncol=5, fontsize=9, bbox_to_anchor=(0.5, -0.1), **fs.LEGEND)
dev = {lab.split()[1]: 100 * (np.mean(val["5.0"]["flow"]) / exp[5.0]["flow"] - 1) for val, _, _, _, lab in sets}
fs.note(fig, "both sets overshoot the held-out 3.0 m flow and fall short at 5.0 m "
        f"(A {dev['A']:+.0f} %, B {dev['B']:+.0f} %)", y=0.985)
fig.tight_layout(rect=(0, 0, 1, 0.97))

# --- Save ---
fs.save(fig, HERE / "validation.png")
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=150, bbox_inches="tight")
print("fig5 ok")
