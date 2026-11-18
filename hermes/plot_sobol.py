"""Figure 4: main and total Sobol indices, parameter x observable, parsed from
<SRC>/dakota.out. Usage: python3 plot_sobol.py [sobol_N160_s3] [out.png]"""
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import figstyle as fs

HERE = pathlib.Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else "sobol"

# --- Data ---
txt = (HERE / SRC / "dakota.out").read_text()
resp, params, main, total = [], [], [], []
for line in txt.splitlines():
    m = re.match(r"\s*(\S+) Sobol' indices:", line)
    if m:
        resp.append(m.group(1)); main.append([]); total.append([]); params = []
        continue
    row = line.split()
    if resp and len(row) == 3 and row[2] not in ("Main", "Total"):
        try:
            main[-1].append(float(row[0])); total[-1].append(float(row[1])); params.append(row[2])
        except ValueError:
            pass
main, total = np.array(main).T, np.array(total).T

# --- Plot ---
fs.apply()
fig, axes = plt.subplots(1, 2, figsize=(13, 0.5 * len(params) + 1.8), dpi=150, sharey=True, gridspec_kw={"wspace": 0.06})
for i, (ax, m, t) in enumerate(zip(axes, (main, total), ("main (first order)", "total"))):
    im = ax.imshow(np.clip(m, 0, 1), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(resp)), [r.replace("_", " ") + " m" for r in resp], rotation=45, ha="right")
    for r in range(len(params)):
        for c in range(len(resp)):
            ax.text(c, r, f"{m[r, c]:.2f}", ha="center", va="center", fontsize=8, color="white" if m[r, c] > 0.5 else fs.GREY)
    ax.set_title(fs.letter(i) + f"Sobol {t} indices")
    fs.panel(ax, frame=False)
axes[0].set_yticks(range(len(params)), [p.replace("_", " ") for p in params])
cb = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.02)
cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelcolor=fs.GREY)
lead = {r: params[int(np.argmax(total[:, j]))].replace("_", " ") for j, r in enumerate(resp)}
fs.note(fig, f"{lead['flow_3.6']} dominates flow and speed, {lead['density_3.6']} dominates density", y=1.02)

# --- Save ---
fs.save(fig, HERE / "sobol.png")
if len(sys.argv) > 2:
    fig.savefig(sys.argv[2], dpi=150, bbox_inches="tight")
print("ok")
