# -*- coding: utf-8 -*-
"""Official IVFC 2026 algorithm entry point.

The environment starts the image with:

    python -m sdk.server --agent /app/agent.py

`DrivingAgent` implements the exact `reset` / `run_step` / `close` contract.
Keeping this file thin means the competition only ever imports one module and
the framework can evolve without changing the entry point.
"""
import os
import sys

# `/app` contains both `sdk/` and `ivfc_agent/` in the built image.  Adding it
# explicitly also makes `python agent.py` work during local development.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.runtime import DrivingAgent  # noqa: E402


class Agent(DrivingAgent):
    """Thin subclass; all behavior lives in `ivfc_agent.runtime`."""

    def __init__(self):
        super().__init__()
        # 单体镜像：容器启动时把模型加载进 GPU 一次（1~2 分钟可接受），
        # 避免官方 Reset 硬编码 120s 超时。Reset 会复用已加载的 backend。
        if os.environ.get('IVFC_PRELOAD_ON_START', '1') == '1':
            from ivfc_agent.controller import TrajectoryController
            if getattr(self, 'controller', None) is None:
                self.controller = TrajectoryController(self.config.control)
            # 单层安全由 runtime._init_perception 创建；preload 不重复实例化。
            self._init_backend()
