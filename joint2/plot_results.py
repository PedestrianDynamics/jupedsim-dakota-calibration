"""Results of the JuPedSim 2.0 joint calibration of CollisionFreeSpeedModel.

Run from joint2/:  ../py2 plot_results.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib import gridspec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
XU = Path.home() / "workspace/PedestrianDynamics/xu2019-fig11-csm/data"
SIGMA = {"flow": 0.06, "density": 0.10, "speed": 0.10}


def residuals(path):
    """name -> sigma-normalised residual from a Dakota results file."""
    return {name: float(value) for value, name in (line.split() for line in open(path))}


def xu_curve(path):
    runs = json.load(open(path))
    widths = sorted({r["w"] for r in runs})
    J = [np.mean([r["J"] for r in runs if r["w"] == w and r["finished"]] or [np.nan]) for w in widths]
    stuck = [sum(not r["finished"] for r in runs if r["w"] == w) for w in widths]
    return np.array(widths), np.array(J), stuck


def main():
    """Four views: Xu J(w), validation norms, Hermes flow, CrowdQueue errors.

    Saves
    -----
    figures/calibration_results.pdf, figures/calibration_results.png
    """
    # --- Style Setup ---
    sns.set_theme(font_scale=1.0, style="whitegrid", font="DejaVu Sans")
    c_new, c_alt, c_old = "#d73027", "#4575b4", "grey"

    # --- Plot ---
    fig = plt.figure(figsize=(14, 10), dpi=150)
    gs = gridspec.GridSpec(2, 2)
    gs.update(wspace=0.25, hspace=0.32, left=0.07, right=0.98, top=0.93, bottom=0.07)
    ax_xu, ax_norm, ax_hermes, ax_cq = (plt.subplot(gs[i, j]) for i in range(2) for j in range(2))
    fig.suptitle("CollisionFreeSpeedModel on JuPedSim 2.0: joint calibration and validation",
                 fontsize=14, y=0.98, color="dimgrey")

    # (a) Xu et al. 2019 bottleneck, not used in the calibration
    exp = np.loadtxt(XU / "experiment.txt")
    ax_xu.plot(exp[:, 0], exp[:, 1], "k^", ms=7, label="experiment (Xu et al. 2019)")
    for name, label, color, style in (
        ("baseline", "Table 1 parameters, T = 0.45 s, isotropic", c_old, "s--"),
        ("setC_aniso05", "set C, anisotropy 0.5 (proposed)", c_new, "o-"),
    ):
        w, J, stuck = xu_curve(XU / "v2" / f"{name}.json")
        ax_xu.plot(w, J, style, color=color, lw=2, ms=6, label=label)
        for wi, Ji, si in zip(w, J, stuck):
            if si:
                ax_xu.annotate(f"{si}/10 deadlocked", (wi, Ji), xytext=(6, -14), textcoords="offset points",
                               fontsize=8, color=color)
    ax_xu.set_xlabel("bottleneck width w [m]", color="dimgrey")
    ax_xu.set_ylabel("flow J [1/s]", color="dimgrey")
    ax_xu.set_title("(a) Xu 2019 bottleneck, 10 seeds per width (held out)", color="dimgrey", loc="left")

    # (b) 5-seed re-evaluation of the calibration objective
    cases = [("A_a0.0", "A, anisotropy 0"), ("B_a0.0", "B, anisotropy 0"),
             ("A_a0.5", "A, anisotropy 0.5"), ("B_a0.5", "B, anisotropy 0.5"),
             ("D_a0.5", "D, anisotropy 0.5"), ("C_a0.5", "C, anisotropy 0.5 (proposed)"),
             ("A_a1.0", "A, anisotropy 1"), ("B_a1.0", "B, anisotropy 1")]
    x_max = 900
    for y, (case, label) in enumerate(cases):
        r = np.array(list(residuals(HERE / "validate" / case / "results.out").values()))
        parts = [(r[:9] ** 2).sum(), (r[9:30] ** 2).sum(), r[30] ** 2]
        left = 0
        for part, color, part_label in zip(parts, ("#91bfdb", "#4575b4", "#d73027"),
                                           ("Hermes", "CrowdQueue", "stall penalty")):
            ax_norm.barh(y, min(part, x_max - left), left=left, color=color, height=0.6,
                         label=part_label if y == 0 else None)
            left += part
        stalls = int(round(r[30] / 5))
        ax_norm.text(min(left, x_max) + 10, y, f"{left:.0f}" + (f"  ({stalls} stalled run{'s' if stalls > 1 else ''})" if stalls else ""),
                     va="center", fontsize=8, color="dimgrey")
    ax_norm.axvline(241, color="k", ls=":", lw=1)
    ax_norm.text(245, len(cases) - 0.4, "1.4.2 joint set: 241", fontsize=8, color="dimgrey")
    ax_norm.set_yticks(range(len(cases)), [label for _, label in cases])
    ax_norm.invert_yaxis()
    ax_norm.set_xlim(0, x_max + 250)
    ax_norm.set_xlabel(r"sum of squared $\sigma$-normalised residuals", color="dimgrey")
    ax_norm.set_title("(b) calibration objective, 5 seeds (50 runs each)", color="dimgrey", loc="left")

    # (c) Hermes flow per width; 3.0 and 4.4 m are held out
    exp_h = json.load(open(ROOT / "hermes" / "exp_observables.json"))
    widths = [2.4, 3.0, 3.6, 4.4, 5.0]
    ax_hermes.plot(widths, [exp_h[f"{w:.1f}"]["flow"] for w in widths], "k^", ms=7, label="experiment (Hermes 2009)")
    for case, label, color, marker in (("A_a0.5", "set A, anisotropy 0.5", c_alt, "s"),
                                       ("C_a0.5", "set C, anisotropy 0.5 (proposed)", c_new, "o")):
        res = residuals(HERE / "validate" / case / "results.out") | residuals(HERE / "validate" / f"heldout_{case}" / "results.out")
        flow = [exp_h[f"{w:.1f}"]["flow"] * (1 + SIGMA["flow"] * res[f"flow_{w:.1f}"]) for w in widths]
        ax_hermes.plot(widths, flow, "-", color=color, lw=1.5, alpha=0.6)
        for w, f in zip(widths, flow):
            held_out = w in (3.0, 4.4)
            ax_hermes.plot(w, f, marker, ms=7, color=color, mfc="white" if held_out else color,
                           label=label if w == widths[0] else None)
    ax_hermes.text(0.03, 0.93, "open markers: widths not used in the calibration",
                   transform=ax_hermes.transAxes, fontsize=8, color="dimgrey")
    ax_hermes.set_xlabel("bottleneck width b [m]", color="dimgrey")
    ax_hermes.set_ylabel("flow J [1/s]", color="dimgrey")
    ax_hermes.set_title("(c) Hermes bottleneck, 5 seeds", color="dimgrey", loc="left")

    # (d) CrowdQueue relative errors per run
    runs = ["090_c_12_h0", "110_c_12_h0", "170_q_12_h0", "190_q_34_h0", "270_c_34_h0", "030_c_56_h0", "150_q_56_h0"]
    for k, (obs, marker) in enumerate((("flow", "o"), ("density", "s"), ("speed", "D"))):
        for case, color, offset in (("A_a0.5", c_alt, -0.12), ("C_a0.5", c_new, 0.12)):
            res = residuals(HERE / "validate" / case / "results.out")
            err = [100 * SIGMA[obs] * res[f"{obs}_{run}"] for run in runs]
            ax_cq.plot(np.arange(len(runs)) + offset + (k - 1) * 0.04, err, marker, color=color, ms=6,
                       mfc=color if obs == "flow" else "white",
                       label=f"{obs}, set {case[0]}")
    ax_cq.axhline(0, color="k", lw=1)
    ax_cq.set_xticks(range(len(runs)), [r.replace("_h0", "") for r in runs], rotation=30)
    ax_cq.set_ylabel("simulation / experiment − 1 [%]", color="dimgrey")
    ax_cq.set_title("(d) CrowdQueue 0.5 m gate, 5 seeds", color="dimgrey", loc="left")

    legend_places = {ax_xu: dict(loc="upper left"), ax_norm: dict(loc="center right", bbox_to_anchor=(1.0, 0.45)),
                     ax_hermes: dict(loc="lower right"),
                     ax_cq: dict(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3)}
    for ax, place in legend_places.items():
        ax.tick_params(axis="both", which="both", length=0, labelcolor="dimgrey")
        ax.legend(fontsize=8, frameon=True, facecolor="white", framealpha=0.8, edgecolor="lightgrey",
                  labelcolor="dimgrey", **place)
    sns.despine(left=True, bottom=True)

    # --- Save ---
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(out / f"calibration_results.{ext}", dpi=150, bbox_inches="tight")


if __name__ == "__main__":
    main()
