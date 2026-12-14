# -*- coding: utf-8 -*-
"""IVFC 2026 driving-agent framework.

The package is intentionally split into small modules so that the lightweight
rule-based image and the heavy AutoMoT image share exactly the same public
agent contract:

    Agent.reset(request) -> None
    Agent.run_step(request) -> {throttle, brake, steer, reverse, hand_brake}
    Agent.close() -> None

Only NumPy is required at import time.  Torch / Transformers / AutoMoT are
imported lazily by :mod:`ivfc_agent.models.automot_backend`.
"""

from .contracts import (  # noqa: F401
    BEVConfig,
    DrivingBackend,
    EgoState,
    ModelInput,
    Observation,
    SensorSample,
    TrajectoryPrediction,
)
from .config import AgentConfig  # noqa: F401

__all__ = [
    'AgentConfig',
    'BEVConfig',
    'DrivingBackend',
    'EgoState',
    'ModelInput',
    'Observation',
    'SensorSample',
    'TrajectoryPrediction',
]
