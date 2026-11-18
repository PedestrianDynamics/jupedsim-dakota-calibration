"""Figure 1: measurement setup, archive walkable area, trajectories, flow line,
density area, simulation geometry and initial agents, for b = 2.4 and 5.0 m.
Usage: python3 plot_setup.py [out.png]"""
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import observables as obs
import pedpy
import scenario

import figstyle as fs

HERE = pathlib.Path(__file__).parent

fs.apply()
fig, axes = plt.subplots(1, 2, figsize=(14, 7.6), dpi=150)
for i, (ax, b) in enumerate(zip(axes, (2.4, 5.0))):
    f = HERE.parent / "data" / f"ao-{int(b*100)}-400.h5"
    traj = obs.load_experiment(f)
    wa_exp = pedpy.load_walkable_area_from_ped_data_archive_hdf5(f)
    line = pedpy.MeasurementLine([(obs.GAP_CENTER - b / 2, obs.FLOW_LINE_Y), (obs.GAP_CENTER + b / 2, obs.FLOW_LINE_Y)])
    pedpy.plot_measurement_setup(
        traj=traj, walkable_area=wa_exp, measurement_lines=[line], measurement_areas=[obs.AREA],
        axes=ax, traj_alpha=0.12, traj_width=0.3, ml_color=fs.RED, ml_width=3, ma_color=fs.BLUE, ma_alpha=0.15, ma_line_color=fs.BLUE)
    sim_geo = scenario.geometry(b)  # simulation geometry (walls closed to the sides) as dashed outline
    for j, ring in enumerate([sim_geo.exterior, *sim_geo.interiors]):
        ax.plot(*ring.xy, ls="--", lw=1.2, color="black", label="simulation geometry" if j == 0 else None)
    pts = np.array(scenario.waiting_positions(1, 0.2))
    ax.plot(pts[:, 0], pts[:, 1], ".", color=fs.CUBE[2], ms=2.5, alpha=0.8, label="initial agents (simulation)")
    ax.axvline(-2.2, color="grey", ls=":", label="camera window"); ax.axvline(4.0, color="grey", ls=":")
    ax.plot([], [], color=fs.RED, lw=3, label="flow line"); ax.fill([], [], color=fs.BLUE, alpha=0.3, label="density and speed area")
    ax.plot([], [], color="black", lw=1.5, alpha=0.5, label="archive area, trajectories")
    ax.set_title(fs.letter(i) + f"b = {b} m")
    ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]" if i == 0 else "")
    ax.set_aspect("equal")
    fs.panel(ax)
handles, names = axes[0].get_legend_handles_labels()
fig.legend(handles, names, loc="lower center", ncol=6, bbox_to_anchor=(0.5, -0.01), **fs.LEGEND)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fs.save(fig, HERE / "setup.png")
if len(sys.argv) > 1:
    fig.savefig(sys.argv[1], dpi=150, bbox_inches="tight")
print("fig1 ok")
