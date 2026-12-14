# -*- coding: utf-8 -*-
"""AutoMoT agent 架构移植的数据流/数值自测（不加载模型、不连 CARLA）。

用合成 ModelInput 验证：
1. tick() 是否正确对齐 AutoMoT input_data 的键名与形状
2. control_pid() 是否按 MOTAgent 公式输出 steer/throttle/brake
3. infer() 是否把 direct_control 透传到 TrajectoryPrediction.meta
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'sdk' / 'examples'
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ivfc_agent.contracts import ModelInput, TrajectoryPrediction  # noqa: E402
from ivfc_agent.models import automot_backend as _ab  # noqa: E402
from ivfc_agent.models.automot_agent_backend import AutomotAgentBackend  # noqa: E402


def fake_infer(self, model_input):
    """替代 InterleaveInferencer：返回固定的 6/20 点，便于数值检查。"""
    traj = np.array([[1.0, 0.0], [2.0, 0.0], [3.0, 0.0],
                     [4.0, 0.0], [5.0, 0.0], [6.0, 0.0]], dtype=np.float32)
    route = np.zeros((20, 2), dtype=np.float32)
    route[:, 0] = np.arange(20, dtype=np.float32)
    return TrajectoryPrediction(
        traj=traj, route=route, decision='straight', source='fake_model',
        meta={'target_speed': 4.0})


_ab.AutomotBackend.infer = fake_infer

img = np.full((256, 512, 3), 128, dtype=np.uint8)
mi = ModelInput(
    frame_idx=0, timestamp=0.0,
    rgb_sequence=[img.copy() for _ in range(4)],
    lidar_bev=np.zeros((1, 256, 256), dtype=np.float32),
    target_point=np.array([10.0, 0.0], dtype=np.float32),
    next_target_point=np.array([20.0, 0.0], dtype=np.float32),
    speed=1.0,
    ego_pose=(232.7, 98.4, 1.595),
)

backend = AutomotAgentBackend(settings=SimpleNamespace(backend='automot_agent'))
# 不调 load()（避免模型权重），手工初始化 PID（与 MOTAgent.setup 参数一致）
from ivfc_agent.models.automot_agent_backend import _LateralPIDController, _PIDController  # noqa: E402
backend.turn_controller = _LateralPIDController(
    k_p=3.118, speed_offset=1.195, default_lookahead=24, inference_mode=True)
backend.speed_controller = _PIDController(k_p=1.75, k_i=1.0, k_d=2.0, n=20)
backend.brake_speed = 0.4
backend.brake_ratio = 1.1
backend.clip_delta = 1.0
backend.clip_throttle = 1.0

tick = backend.tick(mi)
print('--- tick keys ---')
for k, v in tick.items():
    shape = getattr(v, 'shape', None)
    print(' ', k, type(v).__name__, shape if shape is not None else (len(v) if isinstance(v, list) else v))

pred = backend.infer(mi)
dc = pred.meta.get('direct_control')
print('--- control_pid output ---')
print('  source           :', pred.source)
print('  architecture     :', pred.meta.get('agent_architecture'))
print('  steer            :', round(dc['steer'], 4))
print('  throttle         :', round(dc['throttle'], 4))
print('  brake            :', dc['brake'])
print('  traj shape       :', pred.traj.shape)
print('  route shape      :', pred.route.shape)

assert set(dc) == {'throttle', 'brake', 'steer', 'reverse', 'hand_brake'}
assert pred.traj.shape == (6, 2) and pred.route.shape == (20, 2)
assert -1.0 <= dc['steer'] <= 1.0 and 0.0 <= dc['throttle'] <= 1.0
print('SELFTEST OK')
