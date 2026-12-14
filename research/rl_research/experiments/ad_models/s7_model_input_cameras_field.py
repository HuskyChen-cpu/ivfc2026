#!/usr/bin/env python3
"""Formal-ish S7 `ModelInputCameras` field proposal (isolated, SDK unchanged).

This is the next step after `ModelInputWithCameras` wrapper:

    @dataclass
    class ModelInputCameras(ModelInput):
        cameras: list[CameraInput] | None = None

It keeps `isinstance(x, ModelInput)` true, preserves `dataclasses.replace`,
and adds the 6-camera field. The SDK itself is NOT modified.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any

from s7_camera_model_input import CameraInput, wrap_model_input
from sparsedrivev2_camera_bundle import CameraBundle

from contracts import ModelInput


@dataclass
class ModelInputCameras(ModelInput):
    cameras: list[CameraInput] | None = None

    @classmethod
    def from_model_input(cls, base: ModelInput, bundle: CameraBundle) -> "ModelInputCameras":
        kwargs: dict[str, Any] = {f.name: getattr(base, f.name) for f in fields(ModelInput)}
        wrapped = wrap_model_input(base, bundle)
        return cls(cameras=wrapped.cameras, **kwargs)
