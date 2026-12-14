# -*- coding: utf-8 -*-
"""Driving backends.

`rule_backend` is always importable and is the fallback.  `automot_backend`
imports torch/transformers lazily and is only used when the full AutoMoT image
and checkpoint are present.
"""

from .base import BackendUnavailable, DrivingBackend, ModelInput, TrajectoryPrediction  # noqa: F401

__all__ = [
    'BackendUnavailable',
    'DrivingBackend',
    'ModelInput',
    'TrajectoryPrediction',
    'create_backend',
]


def create_backend(settings):
    """Factory: choose rule / automot / auto without importing torch eagerly."""
    from .factory import create_backend as _create

    return _create(settings)
