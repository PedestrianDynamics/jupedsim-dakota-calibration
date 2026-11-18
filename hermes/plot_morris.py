"""Figure 3: Morris screening, mean |elementary effect| per parameter and
observable, computed from the sample table on trajectory pairs where no run
failed. Usage: python3 plot_morris.py [morris_r20 | avm/morris_r20 ...] [out.png]
Writes <parent of sample dir>/morris.png and .pdf."""
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import figstyle as fs

HERE = pathlib.Path(__file__).parent
SRC = sys.argv[1] if len(sys.argv) > 1 else "morris"  # e.g. morris_r20 or avm/morris_r20
resp = ["flow_2.4", "density_2.4", "speed_2.4", "flow_3.6", "density_3.6", "speed_3.6", "flow_5.0", "density_5.0", "speed_5.0"]

# --- Data ---
header = open(HERE / SRC / "morris_samples.dat").readline().split()  # %eval_id interface <params> <responses>
names = header[2:-9]
k = len(names)
d = np.loadtxt(HERE / SRC / "morris_samples.dat", skiprows=1, usecols=range(2, 2 + k + 9))
X, Y = d[:, :k], d[:, k:]
rng = np.ptp(X, 0)
acc = [[[] for _ in resp] for _ in names]
for a in range(len(X) - 1):
    b = a + 1
    if b % (k + 1) == 0 or (Y[a, [0, 3, 6]] == 0).any() or (Y[b, [0, 3, 6]] == 0).any():
        continue
    dx = X[b] - X[a]; i = int(np.argmax(np.abs(dx)))
    for j in range(9):
        acc[i][j].append(abs(Y[b, j] - Y[a, j]) / abs(dx[i] / rng[i]))
cnt = np.array([len(acc[i][0]) for i in range(k)])
ee = np.array([[np.mean(acc[i][j]) for j in range(9)] for i in range(k)])
mu = ee / ee.max(0)  # per observable, scaled to the strongest parameter
n_fail = int((Y[:, [0, 3, 6]] == 0).any(1).sum())

# --- Plot ---
fs.apply()
fig, ax = plt.subplots(figsize=(9, 0.5 * k + 1.6), dpi=150)
im = ax.imshow(mu, cmap="Blues", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(9), [r.replace("_", " ") + " m" for r in resp], rotation=45, ha="right")
ax.set_yticks(range(k), [f"{n.replace('_', ' ')}  (n={c})" for n, c in zip(names, cnt)])
for i in range(k):
    for j in range(9):
        ax.text(j, i, f"{mu[i, j]:.2f}", ha="center", va="center", fontsize=8, color="white" if mu[i, j] > 0.6 else fs.GREY)
ax.set_title("Morris screening: mean |elementary effect|, scaled to the strongest parameter per observable")
fs.panel(ax, frame=False)
cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cb.outline.set_visible(False); cb.ax.tick_params(length=0, labelcolor=fs.GREY)
lead = names[int(np.argmax(mu.mean(1)))].replace("_", " ")
fs.note(fig, f"{lead} has the strongest mean effect; {n_fail} of {len(Y)} evaluations failed and their steps are discarded", y=1.0)

# --- Save ---
fs.save(fig, (HERE / SRC).parent / "morris.png")
if len(sys.argv) > 2:
    fig.savefig(sys.argv[2], dpi=150, bbox_inches="tight")
print("ok")
