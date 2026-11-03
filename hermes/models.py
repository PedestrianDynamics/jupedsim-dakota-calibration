"""Alternative JuPedSim operational models for the Hermes bottleneck.

The Dakota descriptors are the JuPedSim field names; a name is looked up in
the model dataclass first and in the agent-parameter dataclass second, so
model-level and per-agent parameters share one parameter file. The CFSM V2
path in scenario.run is unchanged; these models are selected with
HERMES_MODEL (driver) or scenario.run_model.
"""
import dataclasses

import jupedsim as jps

MODELS = {
    "cfsm_v3": (jps.CollisionFreeSpeedModelV3, jps.CollisionFreeSpeedModelV3AgentParameters),
    "avm": (jps.AnticipationVelocityModel, jps.AnticipationVelocityModelAgentParameters),
    "sfm": (jps.SocialForceModel, jps.SocialForceModelAgentParameters),
    "warp": (jps.WarpDriverModel, jps.WarpDriverModelAgentParameters),
    "gcfm": (jps.GeneralizedCentrifugalForceModel, jps.GeneralizedCentrifugalForceModelAgentParameters),
}
# not calibratable: set by the scenario or the simulation
RESERVED = {"position", "journey_id", "stage_id", "orientation", "velocity", "rng_seed", "speed", "desired_direction"}


def _names(cls):
    return [f.name for f in dataclasses.fields(cls) if f.name not in RESERVED]


def param_names(name):
    """Calibratable parameter names of a model, model-level first."""
    model_cls, agent_cls = MODELS[name]
    return _names(model_cls) + _names(agent_cls)


def _radius(agent_cls, agent_kw):
    """Half the insertion spacing. GCFM agents are ellipses; at rest their
    semi-axes are a_min along the orientation and b_max across it."""
    if agent_cls is jps.GeneralizedCentrifugalForceModelAgentParameters:
        d = agent_cls()
        return max(agent_kw.get("a_min", d.a_min), agent_kw.get("b_max", d.b_max))
    return agent_kw.get("radius", agent_cls().radius)


def build(name, params, seed):
    """Return (model, make_agent(journey_id, stage_id, position), radius)."""
    model_cls, agent_cls = MODELS[name]
    unknown = set(params) - set(param_names(name))
    if unknown:
        raise KeyError(f"{name}: unknown parameters {sorted(unknown)}")
    model_kw = {k: v for k, v in params.items() if k in _names(model_cls)}
    if model_cls is jps.AnticipationVelocityModel:
        model_kw["rng_seed"] = seed
    agent_kw = {k: v for k, v in params.items() if k in _names(agent_cls)}
    radius = _radius(agent_cls, agent_kw)

    def make_agent(journey_id, stage_id, position):
        return agent_cls(journey_id=journey_id, stage_id=stage_id, position=position, **agent_kw)

    return model_cls(**model_kw), make_agent, radius
