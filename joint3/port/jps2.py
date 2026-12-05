"""JuPedSim 2.0 helpers shared by the Hermes and CrowdQueue scenarios.

2.0 builds the walkable area with a GeometryBuilder, places stages and agents
in a region, takes per-agent parameters as a model State and writes only
HDF5 trajectories. These helpers keep the scenario files close to their
1.4.2 form.
"""
import os
import pathlib

import h5py
import jupedsim as jps
import pandas as pd
import pedpy


def build_simulation(polygon, dt, out_file, every_nth_frame):
    """Simulation of CollisionFreeSpeedModel on one region; returns (sim, region_id, writer)."""
    builder = jps.GeometryBuilder()
    region = builder.add_region(polygon=polygon, height=0.0)
    writer = jps.Hdf5TrajectoryWriter(output_file=pathlib.Path(out_file), every_nth_frame=every_nth_frame)
    # JPS_WIR: wall influence radius of the floor field [m]; unset keeps the build's default
    extra = {"floorfield_options": jps.FloorfieldOptions(wall_influence_radius=float(os.environ["JPS_WIR"]))} if os.environ.get("JPS_WIR") else {}
    sim = jps.Simulation(
        model=jps.CollisionFreeSpeedModel(), geometry=builder.build(), dt=dt, trajectory_writer=writer, **extra
    )
    return sim, region, writer


def cfsm_state(desired_speed, radius, time_gap, strength_neighbor, range_neighbor,
               strength_geometry, range_geometry, neighbor_repulsion_anisotropy):
    return jps.CollisionFreeSpeedModelState(
        desired_speed=desired_speed, radius=radius, time_gap=time_gap,
        strength_neighbor_repulsion=strength_neighbor, range_neighbor_repulsion=range_neighbor,
        strength_geometry_repulsion=strength_geometry, range_geometry_repulsion=range_geometry,
        neighbor_repulsion_anisotropy=neighbor_repulsion_anisotropy,
    )


def load_h5(path):
    """JuPedSim 2.0 HDF5 trajectory as pedpy TrajectoryData."""
    with h5py.File(path) as f:
        rows = f["trajectory"][:]
        fps = 1.0 / (float(f.attrs["dt"]) * int(f.attrs["every_nth_frame"]))
    data = pd.DataFrame({
        "id": rows["id"].astype(int), "frame": rows["frame"].astype(int),
        "x": rows["x"].astype(float), "y": rows["y"].astype(float),
    })
    return pedpy.TrajectoryData(data=data, frame_rate=fps)
