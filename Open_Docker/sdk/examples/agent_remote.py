# -*- coding: utf-8 -*-
"""Official IVFC entry point for remote AutoMoT inference.

强制 backend=remote（镜像 ENV 可能覆盖失败时兜底），其余逻辑与 agent.py 一致。
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.runtime import DrivingAgent  # noqa: E402

# 远端模式：强制覆盖，避免任何镜像/环境把 backend 改回 rule/auto。
os.environ['IVFC_BACKEND'] = 'remote'


class Agent(DrivingAgent):
    """Thin subclass; all behavior lives in `ivfc_agent.runtime`."""
