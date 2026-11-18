"""Figure 2: experiment vs default-parameter simulation, N(t) curves and J(b).
Usage: python3 plot_baseline.py [out.png]   (PDF and PNG also land in hermes/)"""
import glob
import json
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import observables as obs

import figstyle as fs

HERE = pathlib.Path(__file__).parent
DATA = HERE.parent / "data"

# --- Data ---
bl = json.load(open(HERE / "baseline/baseline.json"))
bs = sorted(v["b"] for v in bl.values())
flow = {key: [next(v[key]["flow"] for v in bl.values() if v["b"] == b) for b in bs] for key in ("exp", "sim")}

# --- Plot ---
fs.apply()
cols = fs.CUBE[::-1][:5]
fig, ax = plt.subplots(1, 2, figsize=(12, 4.4), dpi=150, gridspec_kw=dict(width_ratios=[1.3, 1]))
for c, f in zip(cols, sorted(glob.glob(str(DATA / "ao-*.h5")))):
    k = re.search(r"ao-(\d+)-", f).group(1); b = int(k) / 100
    e = obs.compute(obs.load_experiment(f), b)
    s = obs.compute(obs.load_simulation(HERE / "baseline" / f"sim_{k}.sqlite"), b)
    ax[0].plot(e["t"] - e["t"][e["n"] > 0][0], e["n"], color=c, lw=2, label=f"b = {b} m")
    ax[0].plot(s["t"] - s["t"][s["n"] > 0][0], s["n"], color=c, lw=1.5, ls="--")
ax[0].set_xlabel("time since first crossing [s]"); ax[0].set_ylabel("people crossed N")
ax[0].set_title(fs.letter(0) + "N(t): experiment (solid), CFSM defaults (dashed)")
fs.legend(ax[0], loc="lower right", title="width")
ax[1].plot(bs, flow["exp"], "o-", color="black", lw=2, ms=6, label="experiment")
ax[1].plot(bs, flow["sim"], "s--", color="grey", lw=1.5, ms=5, label="CFSM defaults")
for b, e, s in zip(bs, flow["exp"], flow["sim"]):
    ax[1].annotate(f"×{e / s:.1f}", (b, (e + s) / 2), ha="center", va="center", fontsize=8.5, color=fs.GREY)
ax[1].set_xlabel("bottleneck width b [m]"); ax[1].set_ylabel("flow J [1/s]"); ax[1].set_xticks(bs); ax[1].set_ylim(bottom=0)
ax[1].set_title(fs.letter(1) + "flow against width")
fs.legend(ax[1], loc="upper left")
for a in ax:
    fs.panel(a)
ratio = max(e / s for e, s in zip(flow["exp"], flow["sim"]))
fs.note(fig, f"the defaults deliver a third to a half of the measured flow, worst at 5.0 m (×{ratio:.1f})", y=0.99)
fig.tight_layout(rect=(0, 0, 1, 0.96))

# --- Save ---
fs.save(fig, HERE / "baseline.png")
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=150, bbox_inches="tight")
print("fig2 ok")
